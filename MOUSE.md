# Master mouse layer

The rules every board's mouse layer follows (set 2026-12-17). A board's own KEYMAP.md says which keys that means there.

- **Move:** on the board's own arrow keys (Agar W A S D, Corne E S D F).
- **Wheel:** either side of Up for up/down (Agar Q E, Corne W R); the outer bottom pair for left/right (Agar Z C, Corne X V).
- **Click:** on split-space boards, left Space = left click and right Space = right click; on one-Space boards,
  Space = left click. F or J also left, K right,
  G middle.
- **Speed, U I O:** 1000, 2000, 4000. Tap sets the speed and it stays; hold uses it only while held, then goes back to
  the tapped one. 4000 is the default, ramping up over about 0.6 s.
- **Hold key:** one that leaves both thumbs free for the Space clicks.
- **Implementing it:** on ZMK see the Agar's firmware (layer-overlay `firmware/agar-mini/mouse.dtsi`). On QMK, custom
  keycodes that latch the `KC_ACL` keys do tap/hold: commit 39c66cc has a built, unflashed Corne version.

## Where each board is

| Board | State |
|---|---|
| Agar Mini | Built, flashed and confirmed working 2026-12-17 (`agar-mini/KEYMAP.md`). The reference board. |
| Corne v4 | Keymap on the master 2026-12-17 over Vial (`corne-v4/KEYMAP.md`): held on the right outer home key, Space thumbs click, G middle. Speeds still hold-only (tap-to-set needs the 39c66cc firmware flashed). |
| Waffling60 | Flashed 2026-12-17 (`waffling60/KEYMAP.md`): on System under Fn, same keys as the Agar, tap/hold speeds. |
| Cipulot EC 60 | On the master 2026-12-18 over VIA (`cipulot-ec60/KEYMAP.md`): on System under Fn, same keys as the Waffling60, Space left-clicks (one 7U Space). Speeds hold-only (stock firmware). |
| HIBI Chopper | On the master 2026-12-19 (`wt45-h1/KEYMAP.md`): on System, on the 1u key between the Spaces. Our own firmware since the same day: hold that key for System, or tap it to lock System so both Spaces click; tap again to unlock. Speeds tap to set or hold. |
| Others | No mouse layer yet. Neo Ergo, Neo65 and QK Alice run vendor firmware, so tap/hold speeds may not be possible. |
