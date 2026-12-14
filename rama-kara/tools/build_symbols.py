"""Build the Symbols-branch master keymap for the Rama Works KARA as a VIA target:
python3 build_symbols.py CURRENT.json OUT.json   (CURRENT.json: a dump of the board, qk-alice/tools/dump.cjs)

Board: Rama Works KARA (HHKB, atmega32u4), USB 0x5241:0x4B52, our own QMK build (GMK repo,
wilba_tech/rama_works_kara keymap `matt`), VIA protocol 12, 5x14 matrix, 4 layers.
Matrix (LAYOUT_60_hhkb):
  top:    Esc..= 0,0-0,12 | \\ 0,13 | Del 2,13
  Q row:  Tab..] 1,0-1,12 | Bksp 1,13
  A row:  Caps 2,0 | A..' 2,1-2,11 | Enter 2,12
  Z row:  Shift 3,0 | Z../ 3,2-3,11 | Right Shift 3,12 | Fn 3,13
  bottom: ⌥ 4,1 | ⌘ 4,2 | Space 4,7 | ⌘ 4,11 | ⌃ 4,12

Layers: 0 Base, 1 Nav, 2 Symbols, 3 System, the same Symbols branch as the EC 60 and the Neo65:
  Nav: hold Space. Symbols: hold Space, then roll the thumb onto the left ⌘, or hold Caps or Enter (they still tap Enter).
  System: hold Fn. F-keys, media, Ins, Del, HHKB arrows, plus the Kara's lighting keys from its old RGB layer, dropped
  one row as on the Neo Ergo: Effect and Hue 1/2 on Q-Y, Brightness, Saturation 1/2 and Speed on A-K,
  ripple floor on Z X. The lighting keycodes are copied from the board's old layer 3 (custom 0x7E00 range).
The lighting settings themselves live in their own EEPROM block; writing the keymap over VIA leaves them alone."""
import json, sys, copy
CUR, OUT = sys.argv[1:3]
src = json.load(open(CUR))

K = {c: 0x04 + i for i, c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ')}
K.update({c: 0x1e + i for i, c in enumerate('1234567890')})
K.update({'Enter': 0x28, 'Esc': 0x29, 'Bksp': 0x2a, 'Tab': 0x2b, 'Space': 0x2c, '-': 0x2d, '=': 0x2e, '[': 0x2f, ']': 0x30, '\\': 0x31,
          ';': 0x33, "'": 0x34, '`': 0x35, ',': 0x36, '.': 0x37, '/': 0x38, 'Ins': 0x49, 'Home': 0x4a, 'PgUp': 0x4b, 'Del': 0x4c, 'End': 0x4d,
          'PgDn': 0x4e, '→': 0x4f, '←': 0x50, '↓': 0x51, '↑': 0x52, 'Mute': 0xa8, 'Vol+': 0xa9, 'Vol−': 0xaa, '⏭': 0xab, '⏮': 0xac,
          '⏯': 0xae, 'LCtl': 0xe0, 'LSft': 0xe1, 'LAlt': 0xe2, 'LGui': 0xe3, 'RCtl': 0xe4, 'RSft': 0xe5, 'RGui': 0xe7})
for i in range(12): K[f'F{i+1}'] = 0x3a + i
for a, b in zip('!@#$%^&*()_+{}|:"~<>?', '1234567890-=[]\\;\'`,./'): K[a] = 0x200 | K[b]
# Lighting keys, read from where they sat on the board's old RGB layer (layer 3).
old = src['keymap'][3]
K.update({'Eff−': old[0][1], 'Eff+': old[0][2], 'Hue1−': old[0][3], 'Hue1+': old[0][4], 'Hue2−': old[0][5], 'Hue2+': old[0][6],
          'Rip−': old[0][9], 'Rip+': old[0][10], 'Bri−': old[0][11], 'Bri+': old[0][12],
          'Sat1−': old[1][3], 'Sat1+': old[1][4], 'Sat2−': old[1][5], 'Sat2+': old[1][6], 'Spd−': old[1][11], 'Spd+': old[1][12]})
assert all(0x7e00 <= K[n] <= 0x7e0f for n in ('Eff−', 'Bri+', 'Rip−', 'Spd+')), 'old layer 3 is not the RGB layer'
T = 0x0001
def mt(mods, k): return 0x2000 | mods << 8 | K[k]   # mods: 1 ⌃ 2 ⇧ 4 ⌥ 8 ⌘, 0x10 = right hand, 0x0f = Hyper
def lt(layer, k): return 0x4000 | layer << 8 | K[k]
def mo(layer): return 0x5220 | layer
def k(x): return K[x] if isinstance(x, str) else x
NAV, SYM, SYS = 1, 2, 3
SPC_NAV, CMD_H, ENT_SYM = lt(NAV, 'Space'), 0x0800 | K['H'], lt(SYM, 'Enter')


def kara(rows, bottom, fn=T):
    """rows: 15, 14, 13 and 12 keys; bottom: ⌥ ⌘ Space ⌘ ⌃; fn: the Fn key right of Right Shift."""
    m = [[0] * 14 for _ in range(5)]
    r0, r1, r2, r3 = rows
    for c in range(14): m[0][c] = k(r0[c])
    m[2][13] = k(r0[14])
    for c in range(14): m[1][c] = k(r1[c])
    for c in range(13): m[2][c] = k(r2[c])
    m[3][0] = k(r3[0])
    for c in range(1, 12): m[3][c + 1] = k(r3[c])
    m[3][13] = k(fn)
    for (r, c), v in zip([(4, 1), (4, 2), (4, 7), (4, 11), (4, 12)], bottom): m[r][c] = k(v)
    return m

base = kara([
    ['Esc', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', '\\', 'Del'],
    ['Tab', 'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '[', ']', 'Bksp'],
    [mt(0x0f, 'Esc'), mt(2, 'A'), mt(1, 'S'), mt(4, 'D'), mt(8, 'F'), mt(0x0f, 'G'),
     mt(0x0f, 'H'), mt(0x18, 'J'), mt(0x14, 'K'), mt(0x11, 'L'), mt(0x12, ';'), "'", mt(0x0f, 'Enter')],
    ['LSft', 'Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', '/', 'RSft']],
    ['LAlt', 'LGui', SPC_NAV, 'RGui', 'RCtl'], fn=mo(SYS))

nav = kara([
    ['Bksp'] + [T] * 14,
    [CMD_H, 'Home', '↑', 'End', T, T, '*', '7', '8', '9', '-', T, T, T],
    [ENT_SYM, '←', '↓', '→', T, T, '/', '4', '5', '6', '+', T, ENT_SYM],
    [T, 'PgUp', T, 'PgDn', T, T, '0', '1', '2', '3', '=', T]],
    [T, mo(SYM), T, '.', T])   # left ⌘ on Nav holds Symbols (the one-Space route); right ⌘ is the numpad dot

sym = kara([
    ['`'] + [T] * 14,
    ['`', '!', '@', '#', '$', '%', '*', '/', '+', '_', '-', T, '^', T],
    [T, '&', '[', '{', '(', "'", '"', ')', '}', ']', '~', T, T],
    [T, '\\', '|', ':', '<', ';', '=', '>', '?', '.', T, T]],
    [T] * 5)

system = kara([
    [T, 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', '⏮', '⏯', '⏭', 'F10', 'Vol−', 'Vol+', 'Ins', 'Del'],
    [T, 'Eff−', 'Eff+', 'Hue1−', 'Hue1+', 'Hue2−', 'Hue2+', T, T, T, T, '↑', T, '⏭'],
    [T, 'Bri−', 'Bri+', 'Sat1−', 'Sat1+', 'Sat2−', 'Sat2+', 'Spd−', 'Spd+', T, '←', '→', '⏯'],
    [T, 'Rip−', 'Rip+', T, T, T, T, T, T, T, '↓', 'Vol+']],
    [T, T, T, 'Mute', 'Vol−'])   # Mute and Vol− bottom right, as on the master

# Matrix spots with no key in this layout keep whatever the board has now.
layers = [base, nav, sym, system]
used = {(0, c) for c in range(14)} | {(1, c) for c in range(14)} | {(2, c) for c in range(14)} \
       | {(3, c) for c in (0, *range(2, 14))} | {(4, c) for c in (1, 2, 7, 11, 12)}
for l, m in enumerate(layers):
    for r in range(5):
        for c in range(14):
            if (r, c) not in used: m[r][c] = src['keymap'][l][r][c]
out = copy.deepcopy(src)
out['keymap'] = layers
out.pop('savedAt', None); out['board'] = 'Rama Works KARA'
out['note'] = 'Symbols-branch master target for the Rama Works KARA: 0 Base, 1 Nav, 2 Symbols, 3 System (with lighting); macros kept'
json.dump(out, open(OUT, 'w'), indent=1)
print('wrote', OUT)
