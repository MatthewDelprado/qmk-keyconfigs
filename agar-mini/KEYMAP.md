# KBDfans Agar Mini BLE: master keymap (ZMK Studio)

The Agar Mini runs ZMK, not QMK. The keymap lives on the board and is edited live through ZMK Studio (zmk.studio in Chrome, over USB). Nothing here is compiled.

- **On the board since 2026-12-15: the Symbols branch of the master keymap** (`agar-mini-symbols-target.json`), the same
  split as the Neo Ergo, Corne, Neo65, QK Alice Duo, EC 60 and Kara. Readback `backup/agar-mini-zmk-symbols-2026-12-15.json`
  matches the target key for key; the board just before is `backup/agar-mini-zmk-before-symbols-2026-12-15.json`
  (the 2026-11-23 layout, same as `agar-mini-matt-v3.json`; the 2026-11-27 target `agar-mini-matt-target.json` was never
  written on its own, and the Symbols target is built on top of it).
- `KEYMAP.pdf` / `KEYMAP.html`: printable sheet. Page 1 is the current layout, page 2 the layout before 2026-11-22.
- `backup/`: the board before the master (2026-11-22) raw (`.json`), readable (`.txt`) and as a restore target, plus the
  two 2026-12-15 dumps above.

## Layers

| ZMK layer | Name | Reached by |
|---|---|---|
| 0 | Base | always on. Home row mods, Hyper on Esc, Enter, G and H. Both Spaces tap Space and hold Nav |
| 1 | spare | nothing reaches it (a leftover copy of the old Fn layer) |
| 2 | Nav | hold either Space. Numpad on the right, arrows and Home/End/PgUp/PgDn on the left, ⌘H on Tab, Del on the Bksp key, = beside it, . on the right ⌘; both Shifts stay Shift |
| 3 | Symbols | on Nav, hold the other Space (taps Bksp), the left ⌘, or Esc or Enter (both tap Enter). Space must go down first |
| 4 | System | hold the 1u Fn key right of Right Shift. Arrows on P L ; . (the master's System arrows, one column left because the Agar has no ' or /), USB on H, Bluetooth 1–2 on J K, Bluetooth 3 on M, media; stock otherwise (firmware keys Studio can't show) |

Higher layers win, so Symbols (3) sits above Nav (2) and System (4) above both.

Symbols keeps every symbol of the old Fn layer in its place, plus the arrows on P, L, ; and the full stop. Brackets:
[ ] on R U, { } on D K, ( ) on F J. $ is Symbols + S, / is Symbols + the key after P, ? is Symbols + comma. (The master
puts [ ] on S L; the Agar differs because its arrows take L.) The keys that were media on the old Fn are plain Bksp, Enter,
⇧, ⌘ and ⌃ on Symbols.

System got its arrows back on 2026-12-15 (the factory layer had them there; they were cleared in November for Bluetooth 3,
which moved to M, over a factory key Studio can't show: Restore Stock Settings brings that one back). Media is on System, in the same spots as on the old Fn: Enter ⏯, Bksp ⏭, Right Shift Vol+, right ⌘ Mute, right ⌃ Vol−.

## Tools (`tools/`)

Talk to the board over ZMK Studio's serial RPC; close zmk.studio first, since only one app can hold the port.

```bash
cd ~/Documents/git/matt-keyboards/agar-mini/tools && ./setup.sh   # once: installs + patches the client
node dump.mjs out.json && python3 decode.py out.json                 # read the board
node apply.mjs ../agar-mini-symbols-target.json                      # write only the keys that differ, then save
python3 gen_print.py NOW.json ../backup/agar-mini-zmk-backup-2026-11-22.json ../KEYMAP.html
# PDF: Chrome --headless=new --no-pdf-header-footer --print-to-pdf=../KEYMAP.pdf file://.../KEYMAP.html
```

The board must be unlocked in ZMK Studio for writes.

## Restore the old layout

1. In zmk.studio, **Restore Stock Settings**. This brings back the keys only firmware can set (mouse keys on layer 1, striped keys on layer 4).
2. Close zmk.studio, then `node apply.mjs ../backup/agar-mini-restore-target.json`.
