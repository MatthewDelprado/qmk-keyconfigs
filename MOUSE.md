# Master mouse layer

The rules every board's mouse layer follows (set 2026-12-17). A board's own KEYMAP.md says which keys that means there.

- **Move:** on the board's own arrow keys (Agar W A S D, Corne E S D F).
- **Wheel:** either side of Up for up/down (Agar Q E, Corne W R); the outer bottom pair for left/right (Agar Z C, Corne X V).
- **Click:** on split-space boards, left Space = left click and right Space = right click. F or J also left, K right,
  G middle (the Corne still has its earlier G J / K / L).
- **Speed, U I O:** 1000, 2000, 4000. Tap sets the speed and it stays; hold uses it only while held, then goes back to
  the tapped one. 4000 is the default, ramping up over about 0.6 s.
- **Hold key:** one that leaves both thumbs free for the Space clicks.

## Where each board is

| Board | State |
|---|---|
| Agar Mini | Built and flashed 2026-12-17 (`agar-mini/KEYMAP.md`); speeds being tested. |
| Corne v4 | The older layer (`corne-v4/KEYMAP.md`): hold-only Accel keys, no Space clicks, and its hold key is a right thumb, which gets in the way of right click. Needs a new hold key and our firmware for tap/hold speeds. |
| Others | No mouse layer yet. Neo Ergo, Neo65 and QK Alice run vendor firmware, so tap/hold speeds may not be possible. |
