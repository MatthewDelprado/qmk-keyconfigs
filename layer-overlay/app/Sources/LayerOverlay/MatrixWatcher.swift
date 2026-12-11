import Foundation
import IOKit.hid
import LayerCore

/// For `.matrix` boards (firmware we can't change, like the Neo Ergo): keeps the VIA interface (0xFF60) open, reads
/// the keymap once, then asks the board which switches are down about 30 times a second. Read-only.
///
/// VIA, the app at usevia.app, talks to the board over the same interface, and every app with it open sees every reply.
/// So while this polls, VIA can read our replies as answers to its own questions and show junk. Two guards:
/// - `paused` (menu: "Pause for VIA") closes the interface until it's turned off again.
/// - If a reply arrives that isn't to one of our questions, another app is talking to the board: back off for 30 s.
final class MatrixWatcher {
    let profile: BoardProfile
    var onKeymap: ((Keymap) -> Void)?
    var onKeymapError: ((String) -> Void)?
    var onDown: (([Int]) -> Void)?
    var onState: ((State) -> Void)?

    enum State: Equatable { case notConnected, polling, paused, backingOff }
    private(set) var state = State.notConnected   // main thread

    var paused: Bool {
        get { lock.withLock { _paused } }
        set { lock.withLock { _paused = newValue } }
    }
    func reloadKeymap() { lock.withLock { _wantKeymap = true } }

    static let pollInterval = 0.03
    static let backoff = 30.0

    private let lock = NSLock()
    private var _paused = false
    private var _wantKeymap = true
    private final class Inbox { var reports: [[UInt8]] = [] }

    init(profile: BoardProfile) { self.profile = profile }

    func start() {
        let t = Thread { [weak self] in self?.run() }
        t.name = "matrix \(profile.id)"
        t.start()
    }

    private func set(_ s: State) {
        DispatchQueue.main.async { [weak self] in
            guard let self, state != s else { return }
            state = s
            onState?(s)
        }
    }

    private func run() {
        let mgr = IOHIDManagerCreate(kCFAllocatorDefault, IOOptionBits(kIOHIDOptionsTypeNone))
        IOHIDManagerSetDeviceMatching(mgr, [
            kIOHIDVendorIDKey: profile.vendorId, kIOHIDProductIDKey: profile.productId,
            kIOHIDPrimaryUsagePageKey: 0xFF60, kIOHIDPrimaryUsageKey: 0x61,
        ] as CFDictionary)
        log("\(profile.name): polling the switch matrix over VIA (no firmware layer reports on this board)")
        while true {
            if paused { set(.paused); Thread.sleep(forTimeInterval: 0.5); continue }
            guard let set = IOHIDManagerCopyDevices(mgr) as? Set<IOHIDDevice>, let dev = set.first else {
                self.set(.notConnected); Thread.sleep(forTimeInterval: 2); continue
            }
            let why = session(dev)
            if why == .foreignTraffic {
                log("\(profile.name): another app is talking to the board over VIA; pausing for \(Int(Self.backoff)) s")
                self.set(.backingOff)
                Thread.sleep(forTimeInterval: Self.backoff)
            } else if why == .gone {
                self.set(.notConnected)
                DispatchQueue.main.async { [weak self] in self?.onDown?([]) }
                Thread.sleep(forTimeInterval: 1)
            }
        }
    }

    private enum End { case gone, foreignTraffic, paused }

    /// One open of the interface, until the board goes, the user pauses, or another app starts talking to it.
    private func session(_ dev: IOHIDDevice) -> End {
        let rc = IOHIDDeviceOpen(dev, IOOptionBits(kIOHIDOptionsTypeNone))
        guard rc == kIOReturnSuccess else { log("\(profile.name): VIA interface open failed (\(rc))"); return .gone }
        defer { IOHIDDeviceClose(dev, IOOptionBits(kIOHIDOptionsTypeNone)) }
        let inbox = Inbox()
        let buf = UnsafeMutablePointer<UInt8>.allocate(capacity: 64)
        defer { buf.deallocate() }
        let ctx = Unmanaged.passUnretained(inbox).toOpaque()
        IOHIDDeviceRegisterInputReportCallback(dev, buf, 64, { ctx, result, _, _, _, report, length in
            guard result == kIOReturnSuccess, let ctx else { return }
            Unmanaged<Inbox>.fromOpaque(ctx).takeUnretainedValue().reports.append(Array(UnsafeBufferPointer(start: report, count: length)))
        }, ctx)
        let loop = CFRunLoopGetCurrent()!
        IOHIDDeviceScheduleWithRunLoop(dev, loop, CFRunLoopMode.defaultMode.rawValue)
        defer {
            IOHIDDeviceRegisterInputReportCallback(dev, buf, 64, nil, nil)
            IOHIDDeviceUnscheduleFromRunLoop(dev, loop, CFRunLoopMode.defaultMode.rawValue)
        }

        var foreign = false
        /// Sends `req` and waits for its reply. Replies to anything else mean another app is using the interface.
        func exchange(_ req: [UInt8], timeout: Double = 0.25) throws -> [UInt8]? {
            inbox.reports.removeAll()
            let r = IOHIDDeviceSetReport(dev, kIOHIDReportTypeOutput, 0, req, req.count)
            guard r == kIOReturnSuccess else { throw RawKeymapRead.Failure.sendFailed(r) }
            let deadline = Date().addingTimeInterval(timeout)
            while Date() < deadline {
                CFRunLoopRunInMode(.defaultMode, 0.005, true)
                for rep in inbox.reports where !VIA.isReply(rep, to: req) && !VIA.isReply(rep, to: VIA.matrixState()) {
                    foreign = true
                }
                if let reply = inbox.reports.first(where: { VIA.isReply($0, to: req) }) { return reply }
            }
            return nil
        }

        var start = 3
        if let r = try? exchange(VIA.protocolVersion()), let v = VIA.parseProtocolVersion(r) {
            start = MatrixState.dataStart(protocolVersion: v)
            log("\(profile.name): VIA protocol \(v)")
        }
        set(.polling)
        var misses = 0, keymapRetryAt = Date.distantPast
        while true {
            if paused { return .paused }
            let want = lock.withLock { _wantKeymap }
            if want, Date() >= keymapRetryAt {
                do {
                    let km = try KeymapReader.read(rows: profile.layout.rows, cols: profile.layout.cols) { try exchange($0, timeout: 1) }
                    lock.withLock { _wantKeymap = false }
                    log("\(profile.name): keymap read, \(km.layers.count) layers")
                    DispatchQueue.main.async { [weak self] in self?.onKeymap?(km) }
                } catch {
                    log("\(profile.name): keymap not read (\(error)); trying again in 15 s")
                    let msg = "\(error)"
                    DispatchQueue.main.async { [weak self] in self?.onKeymapError?(msg) }
                    keymapRetryAt = Date().addingTimeInterval(15)
                }
            }
            do {
                if let reply = try exchange(VIA.matrixState()),
                   let down = MatrixState.down(reply, rows: profile.layout.rows, cols: profile.layout.cols, start: start) {
                    misses = 0
                    DispatchQueue.main.async { [weak self] in self?.onDown?(down) }
                } else {
                    misses += 1
                    if misses >= 10 { log("\(profile.name): no matrix replies; reconnecting"); return .gone }
                }
            } catch {
                return .gone
            }
            if foreign { DispatchQueue.main.async { [weak self] in self?.onDown?([]) }; return .foreignTraffic }
            let until = Date().addingTimeInterval(Self.pollInterval)
            while Date() < until { CFRunLoopRunInMode(.defaultMode, 0.005, true) }
        }
    }
}
