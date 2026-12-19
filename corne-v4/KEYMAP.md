# Corne v4 (foostan, v4.1, Vial)

USB 0x4653:0x0004, Vial protocol 6 (modern QMK keycodes), 8x7 matrix, 6 layers, VialRGB.
Edited live over VIA with the tools in `../qk-alice/tools` (VID=0x4653 PID=0x0004 ROWS=8 COLS=7).
Since 2026-11-27 it runs our own build of the factory Vial firmware with a layer report for the Layer Overlay app
(`firmware/`, `../layer-overlay`); factory backups of both halves are in `firmware/backup/`.

- `backup/corne-v4-vial-backup-2026-11-25.json`: the factory keymap as it arrived (picture: `KEYMAP-current.pdf`).
  Put it back with `node ../qk-alice/tools/apply.cjs backup/corne-v4-vial-backup-2026-11-25.json`.
- `corne-v4-matt-target-standard-thumbs.json`: the master keymap with standard thumbs (⌥ ⌘ Space/Nav | Space/Nav Fn ⌘),
  closest to the other boards. Built by `tools/build_master.py BACKUP OUT standard` (picture: `PROPOSAL.pdf`);
  readback in `backup/corne-v4-vial-master-2026-11-25.json`.
- `corne-v4-matt-target-split-thumbs.json`: the same keymap with split thumbs, on the board for a trial since 2026-11-25:
  ⌘⌘, Space/Nav, Backspace | Enter (hold Fn), Space/Nav, ⇧⇧. The outer thumbs are Vial macros 0 and 1, which tap left ⌘ or left ⇧
  twice for double-tap hotkeys. Built with `... split` (picture: `KEYMAP-split-thumbs.pdf`); readback in
  `backup/corne-v4-vial-split-thumbs-2026-11-27.json` (the 2026-11-25 one is from before the Nav/Fn swap). Writing macros needs Vial unlocked (hold Tab + Q when asked).
- Switch between them with `node ../qk-alice/tools/apply.cjs <target>`; it also rewrites the macro buffer.

Hyper on G and H as well as Esc and Enter (master rule, 2026-11-25).
Nav cluster one key right of the master (Corne only, 2026-11-28): ← ↓ → on S D F, ↑ on E, Home W, End R, PgUp X, PgDn V;
⌘H and Enter stay on Tab and Esc, and Q A Z are empty on Nav. Readback: `backup/corne-v4-vial-split-thumbs-nav-right-2026-11-28.json`.
Layers: 0 Base, 1 Nav (hold a Space thumb), 2 Fn, 3 Lighting (from Fn). Standard thumbs: Fn is the right middle thumb, Nav either inner thumb.
With one Space thumb held for Nav, the other Space thumb is Backspace on a tap and Fn on a hold. Nav sits below Fn on purpose:
the higher layer wins, so holding both Space thumbs gives the whole Fn layer. (Fn and Nav swapped numbers on 2026-11-27; the
2026-11-25 readbacks in `backup/` are from before the swap.)
Split thumbs: Fn is held on the Enter thumb, Nav on either middle thumb, Lighting is Fn + the Backspace thumb. (The left inner thumb was Delete until 2026-11-27, when it was changed to Backspace in Vial.)
Layers 4 and 5 were the factory ones and nothing reached them; since 2026-12-11 layer 4 is Mouse (see below).
Home row mods run on Vial's tapping term (200 ms); this firmware has no Flow Tap.

## Symbols branch (on the board since 2026-11-29; thumbs changed 2026-12-11, see the next section)

The old Fn layer is split in two. Layers: 0 Base, 1 Nav, 2 Symbols, 3 System.
- **Symbols:** every old Fn symbol in the same spot; ~ moves from the left outer key to ;. Hold the Enter thumb, or both
  middle thumbs. The Enter thumb stays on Symbols here even though Fn holds System on the other boards: it's the
  Corne's best symbol route. On Nav, the left outer key and the right outer home key tap Enter and hold Symbols.
- **System:** the old Lighting plus the arrows (↑ ← → ↓), Vol + and Mute. Enter thumb + Backspace thumb, where Lighting
  was. Lighting keys match the other boards: Effect, Hue, RGB on Q–T, Bri on A S, Sat on D F, Speed on J K.
- Built by `tools/build_symbols.py` from the board's own dump into `corne-v4-symbols-target-split-thumbs.json`;
  readback `backup/corne-v4-vial-symbols-2026-11-29.json`, picture `KEYMAP-symbols.pdf`.
- The master as it was just before: `backup/corne-v4-vial-before-symbols-2026-11-29.json`. Put it back from
  `qk-alice/tools` with `VID=0x4653 PID=0x0004 ROWS=8 COLS=7 node apply.cjs ../../corne-v4/backup/corne-v4-vial-before-symbols-2026-11-29.json`.
- The Layer Overlay app names the layers Base, Nav, Symbols, System and Mouse (`corne-v4.profile.json`).

## Mouse layer and new thumbs (edited by hand in Vial, read off the board 2026-12-11)

This is the current keymap. The board was changed by hand, so `tools/build_symbols.py` and
`corne-v4-symbols-target-split-thumbs.json` no longer match it; the dump below is the record.
- **Thumbs,** left to right: Esc, ⌘, Space/Nav | Space/Nav, ⌘, Enter/Mouse. The ⌘⌘ and ⇧⇧ macro thumbs and the
  Enter-holds-Symbols thumb are gone (the macros are still in the buffer, unused), and Space moved to the inner thumbs.
- **Symbols:** hold both Space thumbs (one holds Nav, the other taps Backspace and holds Symbols). On Nav, the left
  outer home key and the right outer home key still tap Enter and hold Symbols.
- **System:** the left Space thumb pressed on Symbols, so right Space thumb, then the left outer home key, then the
  left Space thumb. The old Enter thumb + Backspace thumb route went with the old thumbs.
- **Mouse (layer 4):** hold the right outer thumb (tap: Enter). The pointer sits in the Nav cluster's shape on E S D F,
  the wheel on W R (up, down) and X V (left, right), left click on G and J, right click on K, middle click on L, and the
  speed steps Accel 0, 1, 2 on U I O. Every other key passes through.
- On Nav, the right outer thumb now passes through (it was ".").
- Readback: `backup/corne-v4-vial-mouse-2026-12-11.json`; picture `KEYMAP-mouse.pdf`
  (`python3 tools/gen_print.py backup/corne-v4-vial-mouse-2026-12-11.json KEYMAP-mouse.html mouse`).
  Put it back from `qk-alice/tools` with `VID=0x4653 PID=0x0004 ROWS=8 COLS=7 node apply.cjs ../../corne-v4/backup/corne-v4-vial-mouse-2026-12-11.json`.

## The master mouse layer (written over Vial 2026-12-17)

The current keymap. Mouse (layer 4) now follows `../MOUSE.md`:
- **Hold:** the right outer home key (tap: Enter). It held Hyper; Hyper stays on G, H and Esc. The right outer thumb
  still taps Enter and holds Mouse too.
- **Clicks:** left Space thumb = left click, right Space thumb = right click, J left, K right, G middle. L passes through
  (it was middle click).
- Unchanged: pointer E S D F, wheel W R / X V, speed steps Accel 0 / 1 / 2 on U I O.
- **Not done:** speeds that a tap sets and keeps. That needs the firmware from commit 39c66cc (reverted in 4c844d4)
  flashed to both halves, which wipes the keymap; put this one back afterwards with `apply.cjs`. Until then U I O
  work only while held.
- Built by `tools/build_mouse.py` from the board's dump (`backup/corne-v4-vial-before-mouse-2026-12-17.json`) into
  `corne-v4-mouse-target.json`; readback `backup/corne-v4-vial-mouse-2026-12-17.json` (matches); picture `KEYMAP-mouse.pdf`
  (`python3 tools/gen_print.py backup/corne-v4-vial-mouse-2026-12-17.json KEYMAP-mouse.html mouse`), proposal `PROPOSAL-mouse.png`.
