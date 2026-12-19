/* HIBI Chopper (wilba WT45-H1): the Symbols branch of the master keymap (matt-keyboards/wt45-h1/KEYMAP.md).
 * Same keys as the VIA keymap written on 2026-12-19 (layers drawn from that readback by tools/via_to_qmk.py), plus
 * two things the stock firmware can't do:
 *   - SYS_TT, the 1u key between the Spaces: hold for System while held; tap to lock System on, tap again to unlock.
 *     (QMK's TT() needs TAPPING_TOGGLE taps, 5 on the stock build.) It no longer taps Enter.
 *   - SPD_1K / 2K / 4K, System's U I O: tap to set a mouse speed and keep it (4000 clears it), hold for that speed
 *     only while held. Same code as the Waffling60 and the Corne (matt-keyboards/MOUSE.md).
 * VIA still works: these keys show as 0x7E00 to 0x7E03 there. Matrix order, 4 x 12 (no LAYOUT macro): row 3 is
 * Ctrl Alt Cmd, -, Space, -, middle key, -, Space, Cmd Alt Ctrl. */
#include QMK_KEYBOARD_H

enum layers { _BASE, _NAV, _SYM, _SYS };

#define SPD_1K QK_KB_0
#define SPD_2K QK_KB_1
#define SPD_4K QK_KB_2
#define SYS_TT QK_KB_3

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    [_BASE] = {
        {KC_TAB         , KC_Q           , KC_W           , KC_E           , KC_R           , KC_T           , KC_Y           , KC_U           , KC_I           , KC_O           , KC_P           , KC_BSPC},
        {HYPR_T(KC_ESC) , LSFT_T(KC_A)   , LCTL_T(KC_S)   , LALT_T(KC_D)   , LGUI_T(KC_F)   , HYPR_T(KC_G)   , HYPR_T(KC_H)   , RGUI_T(KC_J)   , RALT_T(KC_K)   , RCTL_T(KC_L)   , KC_NO          , HYPR_T(KC_ENT)},
        {KC_LSFT        , KC_LSFT        , KC_Z           , KC_X           , KC_C           , KC_V           , KC_B           , KC_N           , KC_M           , KC_COMM        , KC_DOT         , KC_RSFT},
        {KC_LCTL        , KC_LALT        , KC_LGUI        , KC_NO          , LT(_NAV, KC_SPC), KC_NO          , SYS_TT         , KC_NO          , LT(_NAV, KC_SPC), KC_RGUI        , KC_RALT        , KC_RCTL}
    },
    [_NAV] = {
        {G(KC_H)        , KC_HOME        , KC_UP          , KC_END         , _______        , _______        , KC_ASTR        , KC_7           , KC_8           , KC_9           , KC_MINS        , KC_PLUS},
        {LT(_SYM, KC_ENT), KC_LEFT        , KC_DOWN        , KC_RGHT        , _______        , _______        , KC_SLSH        , KC_4           , KC_5           , KC_6           , KC_NO          , LT(_SYM, KC_ENT)},
        {_______        , _______        , KC_PGUP        , _______        , KC_PGDN        , _______        , _______        , KC_0           , KC_1           , KC_2           , KC_3           , _______},
        {_______        , _______        , MO(_SYM)       , KC_NO          , LT(_SYM, KC_BSPC), KC_NO          , _______        , KC_NO          , LT(_SYM, KC_BSPC), KC_DOT         , KC_EQL         , _______}
    },
    [_SYM] = {
        {KC_GRV         , KC_EXLM        , KC_AT          , KC_HASH        , KC_DLR         , KC_PERC        , KC_ASTR        , KC_SLSH        , KC_PLUS        , KC_UNDS        , KC_MINS        , KC_CIRC},
        {KC_TILD        , KC_AMPR        , KC_LBRC        , KC_LCBR        , KC_LPRN        , KC_QUOT        , KC_DQUO        , KC_RPRN        , KC_RCBR        , KC_RBRC        , KC_NO          , _______},
        {_______        , _______        , KC_BSLS        , KC_PIPE        , KC_COLN        , KC_LT          , KC_SCLN        , KC_EQL         , KC_GT          , KC_QUES        , KC_DOT         , _______},
        {_______        , _______        , _______        , KC_NO          , _______        , KC_NO          , _______        , KC_NO          , _______        , _______        , _______        , _______}
    },
    [_SYS] = {
        {_______        , MS_WHLU        , MS_UP          , MS_WHLD        , _______        , _______        , _______        , SPD_1K         , SPD_2K         , SPD_4K         , KC_UP          , KC_MPLY},
        {_______        , MS_LEFT        , MS_DOWN        , MS_RGHT        , MS_BTN1        , MS_BTN3        , _______        , MS_BTN1        , MS_BTN2        , KC_LEFT        , _______        , KC_RGHT},
        {_______        , _______        , MS_WHLL        , _______        , MS_WHLR        , _______        , _______        , _______        , KC_MPRV        , KC_MNXT        , KC_DOWN        , KC_VOLU},
        {_______        , _______        , _______        , _______        , MS_BTN1        , _______        , _______        , _______        , MS_BTN2        , KC_MUTE        , KC_VOLD        , _______}
    }
};

/* Mouse speed keys. Tap: set the speed and keep it (4000 clears it, so the pointer ramps again). Hold: that speed
 * only while held. Speeds come from config.h: 16 / 32 / 64 per 16 ms report = 1000 / 2000 / 4000 per second. */
#define SPEED_NONE 2
static uint8_t  speed_set = SPEED_NONE; /* the tapped speed: 0, 1, or none */
static uint8_t  speed_held;             /* bit per speed key that is down */
static uint8_t  speed_used;             /* bit per speed key another key was pressed under (so it was a hold) */
static uint16_t speed_time[3];

static void speed_apply(void) {
    for (uint8_t i = 0; i < 3; i++) unregister_code(MS_ACL0 + i);
    uint8_t now = speed_set;
    for (uint8_t i = 0; i < 3; i++) {
        if (speed_held & (1 << i)) now = i;
    }
    if (speed_held || now != SPEED_NONE) register_code(MS_ACL0 + now);
}

static bool speed_process(uint16_t keycode, keyrecord_t *record) {
    if (keycode < SPD_1K || keycode > SPD_4K) {
        if (record->event.pressed) speed_used |= speed_held;
        return true;
    }
    uint8_t n = keycode - SPD_1K;
    if (record->event.pressed) {
        speed_held |= 1 << n;
        speed_used &= ~(1 << n);
        speed_time[n] = record->event.time;
    } else {
        speed_held &= ~(1 << n);
        if (!(speed_used & (1 << n)) && TIMER_DIFF_16(record->event.time, speed_time[n]) < 200) speed_set = n;
    }
    speed_apply();
    return false;
}

/* System on the middle key. Press: System on. Release: a tap (no other key pressed, under the tapping term) flips
 * the lock; System stays on while locked. Holding it while locked changes nothing. */
static bool     sys_locked;
static bool     sys_tap;
static uint16_t sys_time;

bool process_record_user(uint16_t keycode, keyrecord_t *record) {
    if (keycode == SYS_TT) {
        if (record->event.pressed) {
            sys_tap  = true;
            sys_time = record->event.time;
            layer_on(_SYS);
        } else {
            if (sys_tap && TIMER_DIFF_16(record->event.time, sys_time) < TAPPING_TERM) sys_locked = !sys_locked;
            if (!sys_locked) layer_off(_SYS);
        }
        return false;
    }
    if (record->event.pressed) sys_tap = false;
    return speed_process(keycode, record);
}
