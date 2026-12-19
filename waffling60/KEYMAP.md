# 4pplet Waffling60 Rev E ANSI HS

USB 0x4444:0x0015 ("waffling60 Rev E ANSI HS"), VIA protocol 12 (modern QMK keycodes), 5x14 matrix, 4 layers,
layout options 25, a rotary encoder and 17-LED underglow. The firmware is our own build of the GMK `matt` keymap
(`keyboards/4pplet/waffling60/rev_e_ansi/keymaps/matt` on branch `feat/waffling60-matt-keymap`): per-layer underglow
presets from `underglow.json` with ripple layer changes, +50 ms tapping term for the home row mods, hold-on-other-key
only for the arrow mod-taps. MCU is an APM32: bootloader `314b:0106`, flash with
`dfu-util -a 0 -d 314b:0106 -s 0x08000000:leave -D <bin>` and replug. A reflash resets the VIA keymap to keymap.c.
Edited live over VIA with the tools in `../qk-alice/tools` (VID=0x4444 PID=0x0015 ROWS=5 COLS=14).

- `backup/waffling60-via-backup-2026-12-17.json`: the keymap before the Symbols branch (its own layout, never on the
  master: home row mods on S D F / J K L only, left Space and the middle key held the old Fn layer, right Space held a
  number-row layer). Put it back from `../qk-alice/tools`:
  `VID=0x4444 PID=0x0015 ROWS=5 COLS=14 node apply.cjs ../../waffling60/backup/waffling60-via-backup-2026-12-17.json`
- **On the board since 2026-12-17: the Symbols branch of the master keymap** (`waffling60-symbols-target.json`, built by
  `tools/build_symbols.py` from the board's own dump). Readback `backup/waffling60-via-symbols-2026-12-17.json` matches
  the target key for key; sheet `KEYMAP.pdf` / `KEYMAP.html` (orange = changed from the old keymap), picture of the
  proposal `PROPOSAL.png`.
- **Flashed 2026-12-17** with our build from `qmk/` (keymap.c = the VIA target above + the master mouse layer on System).
  The flash reset VIA to keymap.c; readback `backup/waffling60-via-mouse-2026-12-17.json` matches the target key for key.
  The flash also reset VIA's layout options to 0; set back to 25 over VIA (command 0x03 0x02). The earlier readback
  `backup/waffling60-via-symbols-2026-12-17.json` is the Symbols branch before the mouse keys.

Layers: 0 Base, 1 Nav, 2 Symbols, 3 System, as on the Neo Ergo, Corne and Neo65.
- Base: the master. Home row mods (A ⇧, S ⌃, D ⌥, F ⌘ / J ⌘, K ⌥, L ⌃, ; ⇧), Esc/Hyper on Caps, Enter/Hyper, G and H
  Hyper. Board-only: Right Shift taps ↑ (hold Shift); ← ↓ → bottom right hold ⌘ ⌥ ⌃ in place of the right ⌘ / ⌃.
- Space bar (3u, 1u, 3u): both Spaces tap Space and hold Nav. The 1u middle key taps Enter and holds System.
- Nav (hold either Space): the master's Nav. The other Space taps Backspace and holds Symbols; so do Caps and Enter
  (tap Enter), and the left ⌘ (roll from Space). ← is the numpad dot (the master's right ⌘ spot).
- Symbols: the master's Symbols layer, unchanged.
- System (hold Fn, or the middle key): F-keys, media, Ins, Del, the HHKB arrows on [ ; ' /, Vol+ on Right Shift, and
  ⏮ Vol− ⏭ on ← ↓ → (as the old Fn layer had them). Board-only: Boot on Esc, LED calibration on B (on Z until the
  mouse keys took it). No lighting keys (the underglow is driven by the firmware's presets); no Mute.
- Mouse, on System since 2026-12-17 (the master mouse layer, `../MOUSE.md`, the same keys as the Agar Mini): move on
  W A S D, wheel on Q E (up, down) and Z C (left, right), left click on the left Space, F and J, right click on the
  right Space and K, middle click on G. Speeds on U I O: 1000 / 2000 / 4000 per second (tap sets it and it stays, hold
  uses it only while held); untapped, the pointer ramps to 4000 in about 0.6 s. The speeds are firmware (keymap.c
  `speed_process`, config.h `MOUSEKEY_*`); the keys are custom keycodes QK_KB_0-2 (0x7E00-0x7E02 in VIA).
- Underglow by layer number (preset "teal purple pink spin", since 2026-12-17): Base spins three nodes (teal, purple, pink) that each fade to dark before the next rises; Nav teal with purple rings, Symbols purple with teal rings, System pink with teal rings.
- Encoder (not set over VIA): Base volume, Nav screen brightness (it was the old Fn layer's), the rest pass through.

## Firmware source (since 2026-12-17)

The keymap source now lives here, in `qmk/` (a QMK userspace: `qmk/keyboards/4pplet/waffling60/rev_e_ansi/keymaps/matt`),
copied from GMK's `feat/waffling60-matt-keymap` branch so the board builds without switching GMK's checkout. The layers
in keymap.c are written from the VIA target by `tools/to_keymap_c.py`, so the two always match. The tapping term +50 ms
now covers all eight home row mods and G / H.

```bash
python3 tools/build_symbols.py CURRENT.json waffling60-symbols-target.json
python3 tools/to_keymap_c.py waffling60-symbols-target.json qmk/keyboards/4pplet/waffling60/rev_e_ansi/keymaps/matt/keymap.c
cd ~/Documents/git/GMK && QMK_USERSPACE=~/Documents/git/matt-keyboards/waffling60/qmk qmk compile -e SKIP_GIT=yes -kb 4pplet/waffling60/rev_e_ansi -km matt
```

The build copies `4pplet_waffling60_rev_e_ansi_matt.bin` into `qmk/`. GMK files can be offloaded to iCloud: if the
build stops with "Operation timed out", fetch them first (`find <dir> -flags +dataless -type f -print0 | xargs -0 cat >/dev/null`).

Rebuild: `python3 tools/build_symbols.py CURRENT.json waffling60-symbols-target.json` (CURRENT.json: a fresh dump).
Sheet: `python3 tools/gen_print.py KEYMAP.json OUT.html [COMPARE.json] [TITLE]`, then print to PDF from Chrome.

## Found on the board 2026-12-18 (not from this repo's source)

A dump on 2026-12-18 (`backup/waffling60-via-2026-12-18-found.json`) differs from the 2026-12-17 readback in four
Base keys, changed over VIA by hand or by another session: Right Shift (3,12) is plain ⇧ (was ↑ hold ⇧), the keys
right of the space bar (4,11 / 4,12) are plain ⌘ and ⌃ (were ← hold ⌘ / ↓ hold ⌥), and the key between the Spaces
(4,6) is KC_NO (was Enter hold System). 4,13 is still → hold ⌃. keymap.c still has the old arrow mod-taps, so a
reflash would undo these. Still to do: match the bottom-right keys to the keycaps, decide the middle key, and find
the dead key right of = (maybe a 2U Backspace on 1,13, which is mapped to Del) with a switch watch.
