# Cipulot EC 60 (electro-capacitive)

USB 0x6369:0x6B84 ("EC 60", Cipulot), VIA protocol 12, 5x15 matrix, 4 layers. Edited live over VIA with the tools in
`../qk-alice/tools` (VID=0x6369 PID=0x6b84 ROWS=5 COLS=15); no firmware build. The VIA definition also has Cipulot's
menus (switch actuation, Tap Dance, Combos, SOCD, DKS, QMK Settings); the tools here only touch the keymap and
macros, so actuation settings are left as they are.

- `backup/cipulot-ec60-via-definition.json`: the VIA definition (layout + matrix), from the-via/keyboards
  `v3/cipulot/ec_60/ec_60.json`. VIA knows the board already; this copy is for the sheets.
- Layout options: the board shipped with 140 (one Right Shift). Set to **172** on 2026-12-09 to match the keys:
  split Backspace (\ and Del on the top row, Backspace where \ usually is), plain Left Shift,
  Right Shift 1.75U + Fn 1U, ANSI Enter, 7U bottom row (⌃ ⌥ ⌘ | Space | ⌘ ⌥ ⌃).
- `backup/cipulot-ec60-via-backup-2026-12-09.json`: the keymap before the master (picture: `KEYMAP-current.pdf`).
  It was an older home-row-mod setup: Esc/Hyper on Caps, ⌃ ⌥ ⌘ on S D F and ⌘ ⌥ ⌃ on J K L (no ⇧ on A or ;,
  no Hyper G/H), Nav with F-keys on Space, and Tri-layer Upper on Fn. Put it back from `../qk-alice/tools`:
  `VID=0x6369 PID=0x6b84 ROWS=5 COLS=15 node apply.cjs ../../cipulot-ec60/backup/cipulot-ec60-via-backup-2026-12-09.json`
  (apply.cjs doesn't write layout options; the old value was 140).
- **On the board since 2026-12-09: the Symbols branch of the master keymap** (`cipulot-ec60-symbols-target.json`, built by
  `tools/build_symbols.py` from the board's own dump). Readback in `backup/cipulot-ec60-via-symbols-2026-12-09.json`,
  matches the target key for key; picture `KEYMAP-symbols.pdf` (orange = changed from the old keymap).

Layers: 0 Base, 1 Nav, 2 Symbols, 3 System, the same as the Neo65, the Neo Ergo and the Corne.
- Base: home row mods (A ⇧, S ⌃, D ⌥, F ⌘ / J ⌘, K ⌥, L ⌃, ; ⇧), Esc/Hyper on Caps, Enter/Hyper, G and H Hyper,
  Space taps Space and holds Nav. Right Shift stays Shift; Fn (right of it) holds System.
- Nav (hold Space): arrows and Home/End/PgUp/PgDn on the left, numpad on the right, Bksp on Esc, . on the right ⌘.
- Symbols (hold Space, then roll the thumb onto the left ⌘, or hold Caps or Enter): on Nav Caps and Enter still tap Enter.
  Space must go down first: ⌘ first and then Space is still Nav with ⌘ held (for ⌘ + numbers and arrows).
  Hold Caps or Enter a moment before the symbol, because plain VIA can't set Hold On Other Key Press.
- System (hold Fn): F-keys, media, Ins, Del, the HHKB arrows on [ ; ' /, Vol+ on Right Shift, Mute and Vol− on the right ⌘ and ⌥.
  No lighting: the EC 60 has none.

Rebuild: `python3 tools/build_symbols.py CURRENT.json cipulot-ec60-symbols-target.json` (CURRENT.json: a fresh dump;
matrix spots with no key in this layout keep what the board has; the target sets layout options 172, written
separately with VIA command 0x03 0x02). Sheets: `python3 tools/gen_print.py KEYMAP.json OUT.html [current|symbols]
[COMPARE.json]`, then print to PDF from Chrome.

The VIA raw matrix read (`../layer-overlay/tools/matrix-watch.cjs`) showed no presses on this board in a 40 s
try (2026-12-09; untested whether the firmware answers it or the presses were missed). The Fn spot (3,14) came from the VIA definition and the old keymap instead.

## The master mouse layer (written over VIA 2026-12-18)

The master mouse layer (`../MOUSE.md`) is on System (hold Fn), the same keys as the Waffling60. The stock firmware
already has mouse keys, so it was a VIA write with no flash. Built by `tools/build_mouse.py` from a fresh dump
(`cipulot-ec60-mouse-target.json`); before: `backup/cipulot-ec60-via-before-mouse-2026-12-18.json` (identical to the
2026-12-09 Symbols readback); after: `backup/cipulot-ec60-via-mouse-2026-12-18.json`, 0 mismatches against the target.
Picture: `KEYMAP-mouse.pdf` (orange = new).

- Move W A S D; wheel Q / E up and down, Z / C left and right.
- Clicks: Space and F or J left, K right, G middle. One 7U Space, so no right-click thumb.
- Speeds U I O (KC_ACL0-2, 1k / 2k / 4k) work only while held: the stock firmware can't latch a tapped speed.
- The HHKB arrows, media keys and F-keys stay where they were.
