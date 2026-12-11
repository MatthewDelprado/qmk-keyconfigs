import AppKit
import LayerCore
import LayerUI
import ServiceManagement

// `LayerOverlay --render <board-id> <layer> <out.png> [keymap.json]` renders an overlay without the keyboard.
if CommandLine.arguments.count >= 5, CommandLine.arguments[1] == "--render" {
    let a = CommandLine.arguments
    guard let p = BoardProfile.bundled().first(where: { $0.id == a[2] }), let layer = Int(a[3]) else {
        FileHandle.standardError.write("unknown board or layer\n".data(using: .utf8)!); exit(1)
    }
    struct F: Decodable { var keymap: [[[UInt16]]] }
    let f = try JSONDecoder().decode(F.self, from: Data(contentsOf: URL(fileURLWithPath: a.count > 5 ? a[5] : a[4] + ".json")))
    let km = Keymap(layers: f.keymap.map { $0.flatMap { $0 } }, rows: p.layout.rows, cols: p.layout.cols)
    let c = OverlayContent.make(profile: p, keymap: km, layer: layer, state: UInt32(1 << layer) | 2, ghosts: true)
    let png = MainActor.assumeIsolated { renderPNG(c) }
    try png!.write(to: URL(fileURLWithPath: a[4]))
    exit(0)
}

// `LayerOverlay --dump-keymap <board-id>` reads the keymap from the board (read-only) and prints it as JSON.
if CommandLine.arguments.count >= 3, CommandLine.arguments[1] == "--dump-keymap" {
    guard let p = BoardProfile.bundled().first(where: { $0.id == CommandLine.arguments[2] }) else { exit(1) }
    RawKeymapRead.read(profile: p) { r in
        switch r {
        case .success(let km):
            let layers = km.layers.map { l in (0..<km.rows).map { Array(l[($0 * km.cols)..<(($0 + 1) * km.cols)]) } }
            print(String(data: try! JSONEncoder().encode(["keymap": layers]), encoding: .utf8)!)
            exit(0)
        case .failure(let e):
            FileHandle.standardError.write("\(e)\n".data(using: .utf8)!); exit(2)
        }
    }
    RunLoop.main.run()
}

// `LayerOverlay --listen <board-id> [seconds]` prints console lines and layer events, for checking the HID path.
var listenWatcher: ConsoleWatcher?
if CommandLine.arguments.count >= 3, CommandLine.arguments[1] == "--listen" {
    guard let p = BoardProfile.bundled().first(where: { $0.id == CommandLine.arguments[2] }) else { exit(1) }
    let secs = Double(CommandLine.arguments.count > 3 ? CommandLine.arguments[3] : "30") ?? 30
    var reader = ConsoleLineReader()
    let w = ConsoleWatcher(profile: p)
    w.onReport = { bytes in
        for line in reader.feed(bytes) { print(line, LayerEvent(line: line).map { "→ layer \($0.highest)" } ?? ""); fflush(stdout) }
    }
    w.start()
    listenWatcher = w
    DispatchQueue.main.asyncAfter(deadline: .now() + secs) { exit(w.connected ? 0 : 3) }
    RunLoop.main.run()
}

// `LayerOverlay --watch-matrix <board-id> [seconds]` polls a matrix board over VIA and prints the layer it works out.
var matrixWatcher: MatrixWatcher?
if CommandLine.arguments.count >= 3, CommandLine.arguments[1] == "--watch-matrix" {
    guard let p = BoardProfile.bundled().first(where: { $0.id == CommandLine.arguments[2] }) else { exit(1) }
    let secs = Double(CommandLine.arguments.count > 3 ? CommandLine.arguments[3] : "30") ?? 30
    var tracker = MatrixLayerTracker(tappingTerm: p.tappingTerm)
    var km: Keymap?, last = LayerEvent(highest: 0, state: 0), lastDown: [Int] = []
    let m = MatrixWatcher(profile: p)
    m.onKeymap = { km = $0; print("keymap: \($0.layers.count) layers") }
    m.onDown = { down in
        guard let km else { return }
        if down != lastDown { print("down:", down.map { "\($0 / km.cols),\($0 % km.cols)" }.joined(separator: " ")); lastDown = down }
        let e = tracker.update(down: down, at: ProcessInfo.processInfo.systemUptime, keymap: km)
        if e != last { print("→ layer \(e.highest) (\(p.labeler.layerName(Int(e.highest)))) state \(String(e.state, radix: 2))"); last = e }
        fflush(stdout)
    }
    m.onState = { print("state: \($0)") }
    m.start()
    matrixWatcher = m
    DispatchQueue.main.asyncAfter(deadline: .now() + secs) { exit(km == nil ? 3 : 0) }
    RunLoop.main.run()
}

/// How a board's layer reaches the app.
enum Link {
    case console(ConsoleWatcher)   // the firmware reports it (layer_report.c)
    case matrix(MatrixWatcher)     // the app polls the keys over VIA and works it out
    var connected: Bool {
        switch self {
        case .console(let w): return w.connected
        case .matrix(let m): return m.state == .polling || m.state == .paused || m.state == .backingOff
        }
    }
}

final class App: NSObject, NSApplicationDelegate, NSMenuDelegate {
    let defaults = UserDefaults.standard
    let panel = OverlayPanel()
    var boards: [(controller: OverlayController, link: Link)] = []
    var trackers: [String: MatrixLayerTracker] = [:]
    var statusItem: NSStatusItem!
    var timer: DispatchSourceTimer?
    var keymapNote: [String: String] = [:]

    var delay: Double { defaults.object(forKey: "holdDelay") as? Double ?? 3.0 }
    var ghosts: Bool { defaults.object(forKey: "ghosts") as? Bool ?? true }
    /// Per board: layers that don't get the overlay (menu: "Show overlay for").
    func quietLayers(_ board: String) -> Set<Int> { Set(defaults.array(forKey: "quietLayers.\(board)") as? [Int] ?? []) }

    func applicationDidFinishLaunching(_ n: Notification) {
        panel.position = OverlayPanel.Position(rawValue: defaults.string(forKey: "position") ?? "") ?? .bottom
        statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        statusItem.button?.image = NSImage(systemSymbolName: "keyboard", accessibilityDescription: "Layer Overlay")
        let menu = NSMenu()
        menu.delegate = self
        statusItem.menu = menu

        for p in BoardProfile.bundled() {
            let c = OverlayController(profile: p, delay: delay)
            c.presenter = panel
            c.ghosts = ghosts
            c.quietLayers = quietLayers(p.id)
            switch p.source {
            case .console:
                let w = ConsoleWatcher(profile: p)
                w.onReport = { [weak self, weak c] bytes in
                    c?.consoleReport(bytes, at: ProcessInfo.processInfo.systemUptime)
                    self?.schedule()
                }
                w.onConnect = { [weak self, weak c] in if let c { self?.loadKeymap(c) } }
                w.onDisconnect = { [weak c] in c?.reset() }
                w.start()
                boards.append((c, .console(w)))
            case .matrix:
                let m = MatrixWatcher(profile: p)
                m.paused = defaults.bool(forKey: "pausedForVIA.\(p.id)")
                trackers[p.id] = MatrixLayerTracker(tappingTerm: p.tappingTerm)
                keymapNote[p.id] = "reading keymap…"
                m.onKeymap = { [weak self, weak c] km in
                    c?.keymap = km
                    self?.keymapNote[p.id] = "\(km.layers.count) layers"
                }
                m.onKeymapError = { [weak self] e in self?.keymapNote[p.id] = "keymap not read (\(e)); retrying" }
                m.onDown = { [weak self, weak c] down in
                    guard let self, let c, let km = c.keymap else { return }
                    let now = ProcessInfo.processInfo.systemUptime
                    let e = trackers[p.id]!.update(down: down, at: now, keymap: km)
                    if e != c.last { c.handle(e, at: now); schedule() }
                }
                m.onState = { [weak self, weak c] s in
                    if s != .polling { c?.reset(); self?.trackers[p.id]?.reset() }
                    if s == .notConnected { self?.keymapNote[p.id] = "reading keymap…"; m.reloadKeymap() }
                }
                m.start()
                boards.append((c, .matrix(m)))
            }
        }
    }

    /// One timer for all boards, set to the earliest deadline.
    func schedule() {
        timer?.cancel()
        guard let next = boards.compactMap({ $0.controller.nextDeadline }).min() else { return }
        let t = DispatchSource.makeTimerSource(queue: .main)
        t.schedule(deadline: .now() + max(0, next - ProcessInfo.processInfo.systemUptime))
        t.setEventHandler { [weak self] in
            guard let self else { return }
            let now = ProcessInfo.processInfo.systemUptime
            boards.forEach { $0.controller.tick(at: now) }
            schedule()
        }
        t.resume()
        timer = t
    }

    func loadKeymap(_ c: OverlayController, attempt: Int = 0) {
        keymapNote[c.profile.id] = "reading keymap…"
        RawKeymapRead.read(profile: c.profile) { [weak self] r in
            guard let self else { return }
            switch r {
            case .success(let km):
                c.keymap = km
                keymapNote[c.profile.id] = "\(km.layers.count) layers"
                log("\(c.profile.name): keymap read, \(km.layers.count) layers")
            case .failure(let e):
                keymapNote[c.profile.id] = "keymap not read (\(e)); retrying"
                log("\(c.profile.name): keymap not read (\(e)), attempt \(attempt + 1)")
                if attempt < 20 {   // Vial may have it: try again in 15 s
                    DispatchQueue.main.asyncAfter(deadline: .now() + 15) { self.loadKeymap(c, attempt: attempt + 1) }
                }
            }
        }
    }

    // MARK: menu

    func menuNeedsUpdate(_ menu: NSMenu) {
        menu.removeAllItems()
        for (c, link) in boards {
            var note = link.connected ? (keymapNote[c.profile.id] ?? "connected") : "not connected"
            if case .matrix(let m) = link {
                switch m.state {
                case .paused: note = "paused for VIA"
                case .backingOff: note = "another app is using VIA; waiting 30 s"
                case .polling: note += " · watching keys over VIA"
                case .notConnected: break
                }
            }
            menu.addItem(NSMenuItem(title: "\(c.profile.name): \(note)", action: nil, keyEquivalent: ""))
        }
        for (bi, (c, link)) in boards.enumerated() {
            guard case .matrix(let m) = link else { continue }
            let i = NSMenuItem(title: "Pause for VIA (\(c.profile.name))", action: #selector(togglePauseForVIA(_:)), keyEquivalent: "")
            i.target = self; i.tag = bi; i.state = m.paused ? .on : .off
            i.toolTip = "Turn on before editing the \(c.profile.name) in VIA (usevia.app): the app and VIA share the same channel to the keyboard. Turn off afterwards; the keymap is read again."
            menu.addItem(i)
        }
        menu.addItem(.separator())

        let delayMenu = NSMenu()
        for s in [1.0, 2.0, 3.0, 4.0, 5.0] {
            let i = NSMenuItem(title: "\(Int(s)) s", action: #selector(setDelay(_:)), keyEquivalent: "")
            i.target = self; i.tag = Int(s); i.state = delay == s ? .on : .off
            delayMenu.addItem(i)
        }
        let d = NSMenuItem(title: "Show after holding", action: nil, keyEquivalent: ""); d.submenu = delayMenu
        menu.addItem(d)
        for (bi, (c, _)) in boards.enumerated() {
            let layers = c.keymap.map { 1..<$0.layers.count } ?? 1..<(max(2, (c.profile.labeler.layerNames.keys.max() ?? 1) + 1))
            let sub = NSMenu()
            for l in layers {
                let i = NSMenuItem(title: c.profile.labeler.layerName(l), action: #selector(toggleLayer(_:)), keyEquivalent: "")
                i.target = self; i.tag = bi * 100 + l
                i.state = c.quietLayers.contains(l) ? .off : .on
                sub.addItem(i)
            }
            let title = boards.count > 1 ? "Show overlay for (\(c.profile.name))" : "Show overlay for"
            let item = NSMenuItem(title: title, action: nil, keyEquivalent: ""); item.submenu = sub
            menu.addItem(item)
        }
        add(menu, "Base-key ghosts", #selector(toggleGhosts), on: ghosts)
        add(menu, "Show at top of screen", #selector(togglePosition), on: panel.position == .top)

        let preview = NSMenu()
        for (bi, (c, _)) in boards.enumerated() {
            guard let km = c.keymap else { continue }
            for l in 1..<km.layers.count {
                let i = NSMenuItem(title: "\(c.profile.name): \(c.profile.labeler.layerName(l))", action: #selector(previewLayer(_:)), keyEquivalent: "")
                i.target = self; i.tag = bi * 100 + l
                preview.addItem(i)
            }
        }
        let pv = NSMenuItem(title: "Preview a layer", action: nil, keyEquivalent: ""); pv.submenu = preview
        pv.isEnabled = !preview.items.isEmpty
        menu.addItem(pv)
        add(menu, "Reload keymap", #selector(reloadKeymaps))
        menu.addItem(.separator())
        add(menu, "Open at login", #selector(toggleLogin), on: SMAppService.mainApp.status == .enabled)
        add(menu, "About Layer Overlay…", #selector(showAbout))
        menu.addItem(NSMenuItem(title: "Quit Layer Overlay", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q"))
    }

    func add(_ m: NSMenu, _ title: String, _ sel: Selector, on: Bool? = nil) {
        let i = NSMenuItem(title: title, action: sel, keyEquivalent: "")
        i.target = self
        if let on { i.state = on ? .on : .off }
        m.addItem(i)
    }

    @objc func setDelay(_ i: NSMenuItem) {
        defaults.set(Double(i.tag), forKey: "holdDelay")
        boards.forEach { $0.controller.delay = Double(i.tag) }
    }
    @objc func toggleLayer(_ i: NSMenuItem) {
        let c = boards[i.tag / 100].controller, l = i.tag % 100
        var q = c.quietLayers
        if q.contains(l) { q.remove(l) } else { q.insert(l) }
        c.quietLayers = q
        defaults.set(q.sorted(), forKey: "quietLayers.\(c.profile.id)")
    }
    @objc func toggleGhosts() {
        defaults.set(!ghosts, forKey: "ghosts")
        boards.forEach { $0.controller.ghosts = ghosts }
    }
    @objc func togglePosition() {
        panel.position = panel.position == .top ? .bottom : .top
        defaults.set(panel.position.rawValue, forKey: "position")
    }
    @objc func previewLayer(_ i: NSMenuItem) {
        let c = boards[i.tag / 100].controller, l = i.tag % 100
        if let content = c.content(layer: l, state: UInt32(1 << l)) {
            panel.show(content)
            DispatchQueue.main.asyncAfter(deadline: .now() + 3) { [weak self] in
                if c.shownLayer == nil { self?.panel.hide() }
            }
        }
    }
    @objc func reloadKeymaps() {
        for (c, link) in boards where link.connected {
            switch link {
            case .console: loadKeymap(c)
            case .matrix(let m): keymapNote[c.profile.id] = "reading keymap…"; m.reloadKeymap()
            }
        }
    }
    @objc func togglePauseForVIA(_ i: NSMenuItem) {
        guard case .matrix(let m) = boards[i.tag].link else { return }
        let c = boards[i.tag].controller
        m.paused.toggle()
        defaults.set(m.paused, forKey: "pausedForVIA.\(c.profile.id)")
        if !m.paused { keymapNote[c.profile.id] = "reading keymap…"; m.reloadKeymap() }   // pick up edits made in VIA
    }
    @objc func showAbout() {
        let a = NSAlert()
        a.messageText = "Layer Overlay"
        let v = Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String
        a.informativeText = Self.aboutText(version: v, boards: boards.map { $0.controller.profile })
        NSApp.activate(ignoringOtherApps: true)
        a.runModal()
    }
    static func aboutText(version: String?, boards: [BoardProfile]) -> String {
        var t = "Hold a layer for a few seconds and this shows that layer's keys. \(version.map { "Version \($0). " } ?? "")\n\n"
        for p in boards {
            switch p.source {
            case .console:
                t += "\(p.name): its firmware reports every layer change on a separate channel (the QMK console). Nothing else on the Mac is affected, and VIA or Vial work as normal.\n\n"
            case .matrix:
                t += "\(p.name): its firmware can't be changed, so the app asks the keyboard over VIA which keys are held, about 30 times a second, and works out the layer from the keymap.\n\n"
                t += "VIA (usevia.app) uses the same channel, so while the app is polling, VIA can show wrong values. Before editing the \(p.name) in VIA, choose \"Pause for VIA (\(p.name))\" in this menu, and turn it off when you're done; the keymap is read again then. If the app notices another app talking to the keyboard, it also stops for 30 seconds by itself.\n\n"
            }
        }
        t += "The app reads the keymap when a keyboard connects (and on Reload keymap). It never writes to a keyboard."
        return t
    }
    @objc func toggleLogin() {
        do {
            if SMAppService.mainApp.status == .enabled { try SMAppService.mainApp.unregister() }
            else { try SMAppService.mainApp.register() }
        } catch {
            let a = NSAlert(); a.messageText = "Couldn't change Open at login"; a.informativeText = "\(error.localizedDescription)\nMove the app to Applications and try again."
            a.runModal()
        }
    }
}

let app = NSApplication.shared
let delegate = App()
app.delegate = delegate
app.setActivationPolicy(.accessory)
app.run()
