"""Print keymap.c's four layers from a VIA readback, in matrix order (4 x 12), with QMK names:
python3 tools/via_to_qmk.py backup/wt45-h1-via-symbols-2026-12-19.json
Our firmware's own keys replace two of the readback's: the key between the Spaces (LT(3, Enter)) becomes SYS_TT,
and System's ACL0 / 1 / 2 on U I O become SPD_1K / 2K / 4K."""
import json, sys
km = json.load(open(sys.argv[1]))['keymap']
B = {0: 'KC_NO', 1: '_______', 0x28: 'KC_ENT', 0x29: 'KC_ESC', 0x2a: 'KC_BSPC', 0x2b: 'KC_TAB', 0x2c: 'KC_SPC', 0x2d: 'KC_MINS',
     0x2e: 'KC_EQL', 0x2f: 'KC_LBRC', 0x30: 'KC_RBRC', 0x31: 'KC_BSLS', 0x33: 'KC_SCLN', 0x34: 'KC_QUOT', 0x35: 'KC_GRV',
     0x36: 'KC_COMM', 0x37: 'KC_DOT', 0x38: 'KC_SLSH', 0x4a: 'KC_HOME', 0x4b: 'KC_PGUP', 0x4d: 'KC_END', 0x4e: 'KC_PGDN',
     0x4f: 'KC_RGHT', 0x50: 'KC_LEFT', 0x51: 'KC_DOWN', 0x52: 'KC_UP', 0xa8: 'KC_MUTE', 0xa9: 'KC_VOLU', 0xaa: 'KC_VOLD',
     0xab: 'KC_MNXT', 0xac: 'KC_MPRV', 0xae: 'KC_MPLY', 0xcd: 'MS_UP', 0xce: 'MS_DOWN', 0xcf: 'MS_LEFT', 0xd0: 'MS_RGHT',
     0xd1: 'MS_BTN1', 0xd2: 'MS_BTN2', 0xd3: 'MS_BTN3', 0xd9: 'MS_WHLU', 0xda: 'MS_WHLD', 0xdb: 'MS_WHLL', 0xdc: 'MS_WHLR',
     0xdd: 'SPD_1K', 0xde: 'SPD_2K', 0xdf: 'SPD_4K', 0xe0: 'KC_LCTL', 0xe1: 'KC_LSFT', 0xe2: 'KC_LALT', 0xe3: 'KC_LGUI',
     0xe4: 'KC_RCTL', 0xe5: 'KC_RSFT', 0xe6: 'KC_RALT', 0xe7: 'KC_RGUI'}
for i in range(26): B[4 + i] = 'KC_' + chr(65 + i)
for i in range(10): B[0x1e + i] = 'KC_' + '1234567890'[i]
SH = {0x1e: 'KC_EXLM', 0x1f: 'KC_AT', 0x20: 'KC_HASH', 0x21: 'KC_DLR', 0x22: 'KC_PERC', 0x23: 'KC_CIRC', 0x24: 'KC_AMPR', 0x25: 'KC_ASTR',
      0x26: 'KC_LPRN', 0x27: 'KC_RPRN', 0x2d: 'KC_UNDS', 0x2e: 'KC_PLUS', 0x2f: 'KC_LCBR', 0x30: 'KC_RCBR', 0x31: 'KC_PIPE',
      0x33: 'KC_COLN', 0x34: 'KC_DQUO', 0x35: 'KC_TILD', 0x36: 'KC_LT', 0x37: 'KC_GT', 0x38: 'KC_QUES'}
MT = {0x01: 'LCTL_T', 0x02: 'LSFT_T', 0x04: 'LALT_T', 0x08: 'LGUI_T', 0x0f: 'HYPR_T', 0x11: 'RCTL_T', 0x12: 'RSFT_T', 0x14: 'RALT_T', 0x18: 'RGUI_T'}
LAY = ['_BASE', '_NAV', '_SYM', '_SYS']
def name(v):
    if v in B: return B[v]
    if 0x200 <= v < 0x300 and v & 0xff in SH: return SH[v & 0xff]
    if v == 0x80b: return 'G(KC_H)'
    if 0x2000 <= v < 0x4000: return '%s(%s)' % (MT[(v >> 8) & 0x1f], B[v & 0xff])
    if v == 0x4328: return 'SYS_TT'
    if 0x4000 <= v < 0x5000: return 'LT(%s, %s)' % (LAY[(v >> 8) & 0xf], B[v & 0xff])
    if 0x5220 <= v < 0x5230: return 'MO(%s)' % LAY[v & 0xf]
    raise SystemExit('no name for 0x%04x' % v)
for li, L in enumerate(km):
    print('    [%s] = {' % LAY[li])
    for r, row in enumerate(L):
        cells = ', '.join('%-15s' % name(v) for v in row).rstrip()
        print('        {%s}%s' % (cells, ',' if r < 3 else ''))
    print('    },')
