# Rama Works KARA (HHKB)

USB 0x5241:0x4B52 ("KARA"), atmega32u4, VIA protocol 12, 5x14 matrix, 4 layers. Runs our own QMK build: GMK repo,
`keyboards/wilba_tech/rama_works_kara/keymaps/matt` (Flow Tap 150, reactive ripple lighting; see that folder's
config.h). Edited live over VIA with the tools in `../qk-alice/tools` (VID=0x5241 PID=0x4b52 ROWS=5 COLS=14).

- `backup/rama-kara-via-backup-2026-12-14.json`: the keymap that was on the board before the master. It was an older
  VIA layout, not the `matt` keymap.c: no Hyper on G/H, the stock HHKB Fn layer (F-keys, arrows, numpad) on
  Tri-layer Lower, a partial Nav on layer 2, right ⌥ bottom right, and the RGB layer on Fn + Space. Put it back from
  `../qk-alice/tools`: `VID=0x5241 PID=0x4b52 ROWS=5 COLS=14 node apply.cjs ../../rama-kara/backup/rama-kara-via-backup-2026-12-14.json`
- **On the board since 2026-12-14: the Symbols branch of the master keymap** (`rama-kara-symbols-target.json`, built by
  `tools/build_symbols.py` from the board's own dump). Readback in `backup/rama-kara-via-symbols-2026-12-14.json`
  matches the target key for key; macros unchanged. Written over VIA, no reflash, so the lighting settings
  (effect, colours, ripple) were kept. keymap.c in GMK was updated to match for the next flash.

Layers: 0 Base, 1 Nav, 2 Symbols, 3 System, the same as the EC 60 and the Neo65.
- Base: home row mods (A ⇧, S ⌃, D ⌥, F ⌘ / J ⌘, K ⌥, L ⌃, ; ⇧), Esc/Hyper on Caps, Enter/Hyper, G and H Hyper,
  Space taps Space and holds Nav. Bottom row ⌥ ⌘ Space ⌘ ⌃. Fn (right of Right Shift) holds System.
- Nav (hold Space): arrows and Home/End/PgUp/PgDn on the left, numpad on the right, Bksp on Esc, ⌘H on Tab, . on the right ⌘.
- Symbols (hold Space, then roll the thumb onto the left ⌘, or hold Caps or Enter): on Nav Caps and Enter still tap Enter.
  Space must go down first: ⌘ first and then Space is still Nav with ⌘ held.
  Flow Tap 150 ms: a Space pressed within 150 ms of the previous key is always a tap, so pause a beat before holding it.
- System (hold Fn): F-keys, media, Ins, Del, the HHKB arrows on [ ; ' /, Vol+ on Right Shift, Mute and Vol− on the
  right ⌘ and ⌃, and the lighting keys from the old RGB layer, one row down (as on the Neo Ergo):
  Effect −/+ on Q W, Hue 1 −/+ on E R, Hue 2 −/+ on T Y, Brightness −/+ on A S, Saturation 1 −/+ on D F,
  Saturation 2 −/+ on G H, Effect speed −/+ on J K, ripple floor −/+ on Z X. The old Fn + Space RGB layer is gone.

Rebuild: `python3 tools/build_symbols.py CURRENT.json rama-kara-symbols-target.json` (CURRENT.json: a fresh dump whose
layer 3 is still the old RGB layer, since the lighting keycodes are read from there; to rebuild from today's board, use
`backup/rama-kara-via-backup-2026-12-14.json`). Then `node apply.cjs` as above.

Firmware: `qmk compile -e SKIP_GIT=yes -kb wilba_tech/rama_works_kara -km matt` in GMK (checked 2026-12-14: 23,550 of
28,672 bytes, no warnings). `SKIP_GIT=yes` because GMK sits in iCloud and the build's own `git status` hangs on
offloaded files; a first build may also wait while iCloud downloads the sources. Flash: hold Esc while plugging in,
then `dfu-programmer atmega32u4 erase && dfu-programmer atmega32u4 flash wilba_tech_rama_works_kara_matt.hex &&
dfu-programmer atmega32u4 reset`. A flash resets the lighting settings to config.h's defaults.

**2026-12-16:** the `matt` build now includes Layer Overlay's layer reporter alongside the ripple, and is what is flashed.
A reporter-only build from upstream QMK had replaced it and lost the ripple, so always build from `matt`. Purpose,
build and flash steps: the keymap's `README.md` in GMK.
