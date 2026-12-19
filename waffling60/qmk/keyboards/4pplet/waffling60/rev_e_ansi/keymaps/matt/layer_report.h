// Layer report: tells a host app which layers are active.
// Each change goes out on the QMK console (HID usage page 0xFF31) as one text line:
//   "LAYER <highest> <state as 8 hex digits>\n"   e.g. "LAYER 2 00000006"
// Optionally also "KEY <keycode as 4 hex digits> <1 down | 0 up>\n" for each key, if keymap.c calls
// layer_report_key(keycode, record->event.pressed) from process_record_user() (used to peek at the base layer).
// The console is its own USB interface, so Vial, VIA and the raw HID scripts never see it.
// Use: add layer_report.c to SRC, set CONSOLE_ENABLE = yes, and call layer_report_task()
// from housekeeping_task_user().
#pragma once
#include "quantum.h"

void layer_report_task(void);
// Sends one report. Weak, so tests can capture reports instead.
void layer_report_emit(uint8_t highest, layer_state_t state);

// Reports a key going down or up. Call from process_record_user() and return true as usual.
void layer_report_key(uint16_t keycode, bool pressed);
void layer_report_key_emit(uint16_t keycode, bool pressed);
