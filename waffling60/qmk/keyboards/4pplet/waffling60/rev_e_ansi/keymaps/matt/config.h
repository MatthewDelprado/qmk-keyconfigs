#pragma once

// Per-key tap-hold tuning, implemented in keymap.c:
// hold-on-other-key-press only for the arrow mod-taps, +50 ms tapping term for home row mods.
#define HOLD_ON_OTHER_KEY_PRESS_PER_KEY
#define TAPPING_TERM_PER_KEY

// Mouse keys (matt-keyboards/MOUSE.md): one report every 16 ms; full speed 8 x 8 = 64 per report = 4000 per second,
// reached in 38 reports (about 0.6 s). MS_ACL0 / 1 / 2 (the U I O speed keys) give a quarter, half and full speed:
// 1000 / 2000 / 4000 per second.
#define MOUSEKEY_INTERVAL 16
#define MOUSEKEY_MOVE_DELTA 8
#define MOUSEKEY_MAX_SPEED 8
#define MOUSEKEY_TIME_TO_MAX 38
