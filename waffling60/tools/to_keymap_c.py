"""Write a VIA dump/target's 4 layers into the QMK keymap.c (LAYOUT_all) for the Waffling60:
python3 to_keymap_c.py KEYMAP.json ../qmk/keyboards/4pplet/waffling60/rev_e_ansi/keymaps/matt/keymap.c
Replaces the block between `const uint16_t PROGMEM keymaps` and the encoder map. Layers: 0 Base, 1 Nav, 2 Symbols, 3 System."""
import json, re, sys
KM = json.load(open(sys.argv[1]))['keymap']
ORDER = [(0, c) for c in range(14)] + [(1, 13)] + [(1, c) for c in range(13)] + [(2, 12)] + [(2, c) for c in range(12)] + [(2, 13)] \
      + [(3, 0)] + [(3, c) for c in range(2, 14)] + [(4, c) for c in (0, 1, 2, 4, 6, 8, 11, 12, 13)]
ROWS = [15, 14, 13, 13, 9]
LAYERS = ['_BASE', '_NAV', '_SYM', '_SYS']

B = {0x28: 'KC_ENT', 0x29: 'KC_ESC', 0x2a: 'KC_BSPC', 0x2b: 'KC_TAB', 0x2c: 'KC_SPC', 0x2d: 'KC_MINS', 0x2e: 'KC_EQL', 0x2f: 'KC_LBRC',
     0x30: 'KC_RBRC', 0x31: 'KC_BSLS', 0x33: 'KC_SCLN', 0x34: 'KC_QUOT', 0x35: 'KC_GRV', 0x36: 'KC_COMM', 0x37: 'KC_DOT', 0x38: 'KC_SLSH',
     0x49: 'KC_INS', 0x4a: 'KC_HOME', 0x4b: 'KC_PGUP', 0x4c: 'KC_DEL', 0x4d: 'KC_END', 0x4e: 'KC_PGDN', 0x4f: 'KC_RGHT', 0x50: 'KC_LEFT',
     0x51: 'KC_DOWN', 0x52: 'KC_UP', 0xa8: 'KC_MUTE', 0xa9: 'KC_VOLU', 0xaa: 'KC_VOLD', 0xab: 'KC_MNXT', 0xac: 'KC_MPRV', 0xae: 'KC_MPLY',
     0xcd: 'MS_UP', 0xce: 'MS_DOWN', 0xcf: 'MS_LEFT', 0xd0: 'MS_RGHT', 0xd1: 'MS_BTN1', 0xd2: 'MS_BTN2', 0xd3: 'MS_BTN3',
     0xd9: 'MS_WHLU', 0xda: 'MS_WHLD', 0xdb: 'MS_WHLL', 0xdc: 'MS_WHLR',
     0xe0: 'KC_LCTL', 0xe1: 'KC_LSFT', 0xe2: 'KC_LALT', 0xe3: 'KC_LGUI', 0xe5: 'KC_RSFT', 0xe7: 'KC_RGUI'}
for i in range(26): B[0x04 + i] = 'KC_' + chr(65 + i)
for i in range(10): B[0x1e + i] = 'KC_' + '1234567890'[i]
for i in range(12): B[0x3a + i] = f'KC_F{i+1}'
SH = dict(zip(['KC_1', 'KC_2', 'KC_3', 'KC_4', 'KC_5', 'KC_6', 'KC_7', 'KC_8', 'KC_9', 'KC_0', 'KC_MINS', 'KC_EQL', 'KC_LBRC', 'KC_RBRC',
               'KC_BSLS', 'KC_SCLN', 'KC_QUOT', 'KC_GRV', 'KC_COMM', 'KC_DOT', 'KC_SLSH'],
              ['KC_EXLM', 'KC_AT', 'KC_HASH', 'KC_DLR', 'KC_PERC', 'KC_CIRC', 'KC_AMPR', 'KC_ASTR', 'KC_LPRN', 'KC_RPRN', 'KC_UNDS',
               'KC_PLUS', 'KC_LCBR', 'KC_RCBR', 'KC_PIPE', 'KC_COLN', 'KC_DQUO', 'KC_TILD', 'KC_LABK', 'KC_RABK', 'KC_QUES']))
MT = {0x0f: 'HYPR_T', 0x01: 'LCTL_T', 0x02: 'LSFT_T', 0x04: 'LALT_T', 0x08: 'LGUI_T', 0x11: 'RCTL_T', 0x12: 'RSFT_T', 0x14: 'RALT_T', 0x18: 'RGUI_T'}
MODS = {0x08: 'LGUI', 0x01: 'LCTL', 0x04: 'LALT', 0x02: 'LSFT'}
def name(v):
    if v == 1: return '_______'
    if v == 0: return 'XXXXXXX'
    if v == 0x7c00: return 'QK_BOOT'
    if v == 0x7e40: return 'LED_CAL'
    if 0x7e00 <= v <= 0x7e02: return ('SPD_1K', 'SPD_2K', 'SPD_4K')[v - 0x7e00]
    if v < 0x100: return B[v]
    if v < 0x2000:
        m, b = v >> 8, B[v & 0xff]
        return SH[b] if m == 2 and b in SH else f'{MODS[m]}({b})'
    if v < 0x4000: return f'{MT[(v >> 8) & 0x1f]}({B[v & 0xff]})'
    if v < 0x5000: return f'LT({LAYERS[(v >> 8) & 0xf]}, {B[v & 0xff]})'
    if 0x5220 <= v < 0x5240: return f'MO({LAYERS[v & 0x1f]})'
    raise ValueError(hex(v))

TITLE = ['Base', 'Nav (hold either Space)', 'Symbols (on Nav: the other Space, the left Cmd, Caps or Enter)',
         'System (hold Fn, or the middle key)']
blocks = []
for l in range(4):
    names = [name(KM[l][r][c]) for r, c in ORDER]
    lines, i = [], 0
    for n in ROWS:
        lines.append('        ' + ', '.join(names[i:i + n])); i += n
    blocks.append(f'    /* {l} {TITLE[l]} */\n    [{LAYERS[l]}] = LAYOUT_all(\n' + ',\n'.join(lines) + '\n    )')
new = 'const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {\n' + ',\n\n'.join(blocks) + '\n};\n\n'
src = open(sys.argv[2]).read()
a = src.index('const uint16_t PROGMEM keymaps'); b = src.index('#if defined(ENCODER_MAP_ENABLE)')
open(sys.argv[2], 'w').write(src[:a] + new + src[b:])
print('wrote', sys.argv[2])
