#pragma once

// Mouse keys (matt-keyboards/MOUSE.md): one report every 16 ms; full speed 8 x 8 = 64 per report = 4000 per second,
// reached in 38 reports (about 0.6 s). MS_ACL0 / 1 / 2 (the U I O speed keys) give a quarter, half and full speed:
// 1000 / 2000 / 4000 per second.
#define MOUSEKEY_INTERVAL 16
#define MOUSEKEY_MOVE_DELTA 8
#define MOUSEKEY_MAX_SPEED 8
#define MOUSEKEY_TIME_TO_MAX 38

// VIA's layout options on a fresh EEPROM: 5 = 2.25U Left Shift, 1.75U Right Shift, split 2.25 / 1 / 2.75 space.
#define VIA_EEPROM_LAYOUT_OPTIONS_DEFAULT 0x00000005
