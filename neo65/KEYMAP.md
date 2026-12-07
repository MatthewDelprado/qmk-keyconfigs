# Neo65 Core Plus (Neo Studio, tri-mode)

USB 0x36B0:0x30BB ("Neo65 Core Plus"), plain VIA (protocol 12, not Vial), 6x16 matrix, 4 layers.
Edited live over VIA with the tools in `../qk-alice/tools` (VID=0x36b0 PID=0x30bb ROWS=6 COLS=16); no firmware build.
The board only answers VIA over the cable, in USB mode (the toggle under the Caps Lock keycap). Firmware recovery is
in the GMK repo's memory notes (cold boot holding Esc into the LUFA-MS bootloader, then copy the .bin onto the volume).

- `backup/neo65-core-plus-via-definition.json`: the VIA definition (layout + matrix), from Neo Studio's
  `Neo65_Core_Plus.json`. Load it in VIA's Design tab to edit the board there.
- Layout options on the board: 9 = split Backspace (\ and Del on the top row), plain Enter and Left Shift,
  Esc/⌥/⌘ 1.5-1-1.5 bottom row.
- `backup/neo65-via-backup-2026-12-07.json`: the keymap before the Symbols branch (picture: `KEYMAP-current.pdf`).
  Put it back from `../qk-alice/tools`:
  `VID=0x36b0 PID=0x30bb ROWS=6 COLS=16 node apply.cjs ../../neo65/backup/neo65-via-backup-2026-12-07.json`
- **On the board since 2026-12-07: the Symbols branch of the master keymap** (`neo65-symbols-target.json`, built by
  `tools/build_symbols.py` from the board's own dump). Readback in `backup/neo65-via-symbols-2026-12-07.json`, matches
  the target key for key; picture `KEYMAP-symbols.pdf` (orange = changed from the old keymap).

Layers: 0 Base, 1 Nav, 2 Symbols, 3 System, the same as the Neo Ergo and the Corne.
- Base: home row mods (A ⇧, S ⌃, D ⌥, F ⌘ / J ⌘, K ⌥, L ⌃, ; ⇧), Esc/Hyper on Caps, Enter/Hyper, G and H Hyper,
  Space taps Space and holds Nav. Right Shift stays Shift (the Neo65 has no key right of it).
- Nav (hold Space): arrows and Home/End/PgUp/PgDn on the left, numpad on the right, Bksp on Esc, . on right ⌘.
- Symbols (hold Space, then Caps or Enter, or roll the thumb from Space onto the left ⌘): on Nav Caps and Enter still tap Enter.
  The left ⌘ route is part of the model for every one-Space board since 2026-12-07. Space must go down first: ⌘ first
  and then Space is still Nav with ⌘ held (for ⌘ + arrows), and both at the same instant counts as ⌘ first.
  Hold Caps or Enter a moment before the symbol, because plain VIA can't set Hold On Other Key Press. Caps then Space
  (the other order) gives Hyper.
- System (hold the key right of ↑, or the right column's ⏯, which still taps ⏯): F-keys, media, Ins, Del, the HHKB
  arrows on [ ; ' /, the arrow keys as ⏮ Vol+ Vol− ⏭, and the board's wireless keys where they were (Tab USB,
  Q W E Bluetooth 1–3, R 2.4G, D battery). Careful: System + Q/W/E/R moves the board off USB.

Rebuild: `python3 tools/build_symbols.py CURRENT.json neo65-symbols-target.json` (CURRENT.json: a fresh dump; matrix
spots with no key in this layout keep what the board has). Sheets: `python3 tools/gen_print.py KEYMAP.json OUT.html
[current|symbols] [COMPARE.json]`, then print to PDF from Chrome.

Hardware quirk: the PCB sits on pogo pins over the USB daughterboard, and a poor contact kills keys (K and , in
2026-08; F typing for only ~3 s after plugging in, 2026-12-07). Lift the PCB off the pins and reseat it before
blaming the keymap; the VIA keymap survives a reseat.
