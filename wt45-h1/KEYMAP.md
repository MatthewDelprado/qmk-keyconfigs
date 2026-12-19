# HIBI Chopper (wilba.tech WT45-H1 PCB)

An old 40%, back in use 2026-12-19. USB 0x6582:0x0045 ("WT45-H1", wilba.tech), atmega32u4 (atmel-dfu), VIA protocol 12,
4x12 matrix, 4 layers. Since 2026-12-19 it runs our own QMK build (`qmk/keymaps/matt`, VIA on), before that wilba's
stock firmware. QMK: `keyboards/wilba_tech/wt45_h1` in GMK. Still edited live over VIA with `../qk-alice/tools`
(`VID=0x6582 PID=0x0045 ROWS=4 COLS=12`); a VIA edit isn't in keymap.c until you copy it there.

- Layout options 5: 2.25U Left Shift, 1.75U Right Shift, split 2.25U / 1U / 2.75U space. Rows: Tab Q-P Bksp |
  Caps A-L Enter | Shift Z-M , . Shift | ⌃ ⌥ ⌘ Space mid Space ⌘ ⌥ ⌃. No ; ' / [ ] keys and no Fn key.
- `backup/wt45-h1-via-definition.json`: VIA definition from the-via/keyboards `v3/wilba_tech/wt45_h1/wt45_h1.json`.
- `backup/wt45-h1-via-backup-2026-12-19.json`: the old keymap (picture `KEYMAP-current.pdf`): Hyper-Tab, home row
  mods without ⇧, Right Shift tapping ↑, ← ↓ → holding ⌘ ⌥ ⌃, numbers and F-keys on layer 2. Put it back with
  `VID=0x6582 PID=0x0045 ROWS=4 COLS=12 node apply.cjs ../../wt45-h1/backup/wt45-h1-via-backup-2026-12-19.json`.
- **On the board since 2026-12-19: the Symbols branch of the master keymap with the mouse layer**
  (`wt45-h1-symbols-target.json`, built by `tools/build_symbols.py` from the board's dump). Readback
  `backup/wt45-h1-via-symbols-2026-12-19.json`, 0 mismatches. Pictures: `KEYMAP-symbols.pdf` (orange = changed) and
  the commentable artifact https://claude.ai/artifact/Txd12aRppn9zpvgmpzBPtG (made by `tools/gen_page.py`).

- **Our own firmware since 2026-12-19** (`qmk/keymaps/matt`, `firmware/wilba_tech_wt45_h1_matt.hex`, 16.7 of 28.7 KB).
  Same keys as the VIA keymap above (layers made from its readback by `tools/via_to_qmk.py`), plus two keys the stock
  firmware can't do (QMK's TT() needs 5 taps there, and that can't be changed over VIA):
  - `SYS_TT` (0x7E03 in VIA), the key between the Spaces: hold for System while held, **tap to lock System on, tap
    again to unlock**, so both Spaces click while mousing. It no longer taps Enter (Enter is on the home row). The
    board has no lights, so nothing shows the lock: if keys act oddly, tap the middle key.
  - `SPD_1K / 2K / 4K` (0x7E00 to 0x7E02), System's U I O: tap to set a speed and keep it (4000 clears it), hold for
    that speed only while held. Mouse timing from `MOUSE.md` (16 ms reports, full speed in 0.6 s).
  - VIA layout options default to 5. The macro (⇧⌃⌘S, macro 0, on no key) was written back over VIA after the flash.
  Expected keymap `wt45-h1-firmware-target.json`; readback `backup/wt45-h1-via-firmware-2026-12-19.json`, 0 mismatches.
  Build: `tools/build_firmware.sh` (copies the keymap into GMK, compiles with SKIP_GIT). Flash: hold Tab while
  plugging in (or press S1 on the back), then `dfu-programmer atmega32u4 erase --force`, `flash <hex>`, `launch`.
  If it stays in the bootloader (USB name "ATm32U4DFU"), run `launch` again. Going back to stock: build
  `wilba_tech/wt45_h1:via` from the-via/qmk_userspace_via.

Layers: 0 Base, 1 Nav, 2 Symbols, 3 System + mouse.

Its own tweaks on the master (no ; ' / [ ] keys, no Fn key):
- System is on the 1U key between the Spaces: hold, or tap to lock (our firmware; it tapped Enter on the stock one). The bottom-right key stays ⌃ (the user's call).
  Right Shift and the right ⌘ ⌥ ⌃ are plain.
- No ⇧ on the right home row (the master's ; key). ; : ' " / ? are on Symbols only, where the master has them.
- Nav: + on Bksp and = on the right ⌥. Backspace is the other Space.
- Symbols: ^ on Bksp and ~ on Caps, as on the Agar Mini.
- System: mouse as on the Agar and Waffling60 (W A S D, wheel Q E / Z C, left Space and F J left click, right Space
  and K right, G middle; speeds U I O, tap to set or hold). Tap the middle key to lock System and both Spaces
  click; holding it instead takes a thumb, so only the other Space clicks. Arrows ↑ P, ← L, ↓ ., → Enter; ⏯ on Bksp, ⏮ ⏭ on M ,, Vol+ on Right Shift,
  Mute and Vol− on the right ⌘ ⌥. No F-keys (no number row), like the Agar.

Rebuild: `python3 tools/build_symbols.py CURRENT.json wt45-h1-symbols-target.json`. Sheets: `python3 tools/gen_print.py
KEYMAP.json OUT.html [current|symbols] [COMPARE.json]`; web page: `python3 tools/gen_page.py KEYMAP.json OUT.html [COMPARE.json]`.
