import Foundation

/// For boards whose firmware can't report layers (plain VIA, closed source, like the Neo Ergo): the app asks the board
/// which switches are down (VIA's `id_switch_matrix_state`, the command VIA's own key tester uses) and works out the
/// layer from the keymap, the way QMK would. Read-only.
public extension VIA {
    /// Asks from row 0. VIA protocol 12 and later echo that row offset back before the data.
    static func matrixState() -> [UInt8] { pad([0x02, 0x03, 0x00]) }
}

public enum MatrixState {
    /// Where the row data starts in a reply: after the command bytes, plus the echoed row offset from VIA protocol 12
    /// (the Neo Ergo) onwards. Older firmware (the Corne's Vial) starts right after the command bytes.
    public static func dataStart(protocolVersion: Int) -> Int { protocolVersion >= 12 ? 3 : 2 }

    /// Keys that are down, as `row * cols + col`, or nil if `reply` isn't a matrix-state reply.
    /// QMK packs each row big-endian in `cols / 8 + 1` bytes.
    public static func down(_ reply: [UInt8], rows: Int, cols: Int, start: Int = 3) -> [Int]? {
        guard reply.count >= 2, reply[0] == 0x02, reply[1] == 0x03 else { return nil }
        let per = cols / 8 + 1
        guard reply.count >= start + rows * per else { return nil }
        var out: [Int] = []
        for row in 0..<rows {
            var v = 0
            for b in 0..<per { v = v << 8 | Int(reply[start + row * per + b]) }
            for c in 0..<cols where v & (1 << c) != 0 { out.append(row * cols + c) }
        }
        return out
    }
}

/// Turns "which switches are down" into the layer state QMK would have.
/// - MO and LM keys turn their layer on while held.
/// - LT and TT keys count as held once they've been down for the tapping term (the overlay waits seconds, so the
///   finer points of QMK's tap-or-hold decision don't matter here).
/// - Each key's action comes from the layers that were on when it went down, as in QMK. A key pressed while an
///   earlier layer-tap key is still undecided waits until that's settled, the way QMK buffers it.
/// Pure: times are passed in.
public struct MatrixLayerTracker: Sendable {
    public var tappingTerm: Double
    struct Held: Sendable { var key: Int; var since: Double; var code: UInt16? }
    private var held: [Held] = []

    public init(tappingTerm: Double = 0.2) { self.tappingTerm = tappingTerm }

    public mutating func reset() { held = [] }

    public mutating func update(down: [Int], at t: Double, keymap: Keymap) -> LayerEvent {
        let now = Set(down)
        held.removeAll { !now.contains($0.key) }
        for k in down where !held.contains(where: { $0.key == k }) { held.append(Held(key: k, since: t, code: nil)) }
        var state: UInt32 = 0
        var settled = true
        for i in held.indices {
            if held[i].code == nil {
                guard settled else { continue }
                held[i].code = Self.lookup(keymap, key: held[i].key, state: state)
            }
            guard let code = held[i].code, let (layer, waits) = Self.layerHold(code), layer < 32 else { continue }
            if !waits || t - held[i].since >= tappingTerm - 1e-9 { state |= 1 << UInt32(layer) } else { settled = false }
        }
        let highest = state == 0 ? 0 : UInt8(31 - state.leadingZeroBitCount)
        return LayerEvent(highest: highest, state: state)
    }

    /// The keycode QMK would use for `key` with `state` on: the highest active layer that isn't transparent.
    static func lookup(_ km: Keymap, key: Int, state: UInt32) -> UInt16 {
        for l in stride(from: km.layers.count - 1, through: 0, by: -1) where l == 0 || state & (1 << UInt32(l)) != 0 {
            guard key < km.layers[l].count else { continue }
            let c = km.layers[l][key]
            if c != 0x0001 { return c }   // KC_TRNS falls through
        }
        return 0
    }

    /// The layer a held key turns on, and whether it waits for the tapping term first.
    static func layerHold(_ c: UInt16) -> (Int, Bool)? {
        switch c {
        case 0x4000..<0x5000: return (Int((c >> 8) & 0xF), true)    // LT(layer, kc)
        case 0x5000..<0x5200: return (Int((c >> 5) & 0xF), false)   // LM(layer, mod)
        case 0x5220..<0x5240: return (Int(c & 0x1F), false)         // MO(layer)
        case 0x52C0..<0x52E0: return (Int(c & 0x1F), true)          // TT(layer)
        default: return nil
        }
    }
}
