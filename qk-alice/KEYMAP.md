# QK Alice Duo (Qwertykeys, split, tri-mode)

USB 0x4F57:0x4110 ("QK ALICE"), plain VIA (protocol 12, not Vial), 5x16 matrix, 4 layers, layout options 11.
Edited live over VIA with the tools in `tools/` (VID=0x4f57 PID=0x4110 ROWS=5 COLS=16); no firmware build.
Firmware: see `FIRMWARE.md` (1.0.6 on the board, the latest as of 2026-12-07). The board isn't in VIA's own list:
its VIA definition is `backup/qk-alice-duo-via-definition.json`, from Qwertykeys' configurator (cfg.qwertykeys.com).
Load it in VIA's Design tab to edit the board there. Layout options 11 = split Backspace, one Left Shift, the split
Right Shift (Shift + Fn), 60% layout.

- `backup/qk-alice-via-backup-2026-11-24.json` and `backup/qk-alice-via-backup-2026-12-07.json`: the old keymap
  (identical). Put it back from `tools/`:
  `VID=0x4f57 PID=0x4110 ROWS=5 COLS=16 node apply.cjs ../backup/qk-alice-via-backup-2026-12-07.json`
- **On the board since 2026-12-07: the Symbols branch of the master keymap** (`qk-alice-symbols-target.json`, built by
  `tools/build_symbols.py` from the board's dump and the Neo Ergo's Symbols readback). Readback in
  `backup/qk-alice-via-symbols-2026-12-07.json`, matches the target key for key. Picture `KEYMAP-symbols.pdf`
  (orange = changed), drawn by `tools/gen_print.py` from the VIA definition.

Layers: 0 Base, 1 Nav, 2 Symbols, 3 System, the same as the Neo Ergo.
- Base: the old keymap already had the master's home row mods and Hyper on Caps and Enter. Changed: Esc instead of
  Grave Escape top left, Hyper on G and H, both Space halves tap Space and hold Nav, the left column's ⏯ also holds System.
- Nav: hold either Space half; the other half then taps Backspace and holds Symbols. Symbols also on Space then Caps or
  Enter (they still tap Enter). System: the Fn right of Right Shift, or hold the left column's ⏯.
- Info (Qwertykeys key 0x7E0D, types the board's status including the battery level in wireless mode): Fn + either
  Space, where it was on the old keymap. Info LEDs (0x7E0C, the pod's status display on/off) isn't on any key.
- Kept as they were, passing through on every layer: left column ⏭ (bottom), Vol −, Mute and Vol + at the top middle,
  and the two Split RGB keys beside G and H (mode, on/off). The ⌘ ⌥ ⌃ right of Space keep Base; on Nav and System they
  take the Neo Ergo's ← → keys. (4,0 and 4,14 aren't keys in this layout.)
- Built key by key from the Neo Ergo before the VIA definition turned up; checked against it afterwards.
