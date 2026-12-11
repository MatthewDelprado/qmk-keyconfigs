"""Build the Symbols-branch master keymap for the Neo65 Core Plus as a VIA target:
python3 build_symbols.py CURRENT.json OUT.json   (CURRENT.json: a dump of the board, qk-alice/tools/dump.cjs)

Board: Neo65 Core Plus (tri-mode), USB 0x36B0:0x30BB, plain VIA (protocol 12), 6x16 matrix, 4 layers. Layout options
on the board (9): split Backspace (\\ and Del on the top row), plain Enter and Left Shift, Esc/⌥/⌘ 1.5-1-1.5 bottom row.
Matrix (from backup/neo65-core-plus-via-definition.json):
  top:    Esc 0,0 | 1..= 1,1-1,12 | \\ 1,14 | Del 1,13 | right column 1,15
  Q row:  Tab 2,0 | Q..] 2,1-2,12 | Bksp 2,13 | right column 3,14
  A row:  Caps 3,0 | A..' 3,1-3,11 | Enter 3,13 | right column 3,15
  Z row:  Shift 4,0 | Z../ 4,2-4,11 | Right Shift 4,13 | ↑ 4,14 | key right of ↑ 2,15
  bottom: ⌃ 5,0 | ⌥ 5,1 | ⌘ 5,2 | Space 5,5 | ⌘ 5,10 | ← 5,13 ↓ 5,14 → 5,15

Layers: 0 Base, 1 Nav, 2 Symbols, 3 System, the same Symbols branch as the Neo Ergo:
  Nav: hold Space. Symbols: hold Space, then Caps or Enter (they still tap Enter), or roll the thumb from Space onto
  the left ⌘ (Space must go down first; ⌘ then Space is still ⌘ + Nav). System: hold the key right of ↑
  (it held a layer before too), or the right column's ⏯ key. Right Shift stays Shift: the Neo65 has no key right of it.
  System: F-keys, media, Ins, Del, HHKB arrows, plus the board's own wireless keys where they were (Tab USB, Q W E
  Bluetooth 1-3, R 2.4G, D battery).
Plain VIA can't set Hold On Other Key Press: hold Caps or Enter a moment before the symbol key."""
import json, sys, copy
CUR, OUT = sys.argv[1:3]
src = json.load(open(CUR))

K = {c: 0x04 + i for i, c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ')}
K.update({c: 0x1e + i for i, c in enumerate('1234567890')})
K.update({'Enter': 0x28, 'Esc': 0x29, 'Bksp': 0x2a, 'Tab': 0x2b, 'Space': 0x2c, '-': 0x2d, '=': 0x2e, '[': 0x2f, ']': 0x30, '\\': 0x31,
          ';': 0x33, "'": 0x34, '`': 0x35, ',': 0x36, '.': 0x37, '/': 0x38, 'Ins': 0x49, 'Home': 0x4a, 'PgUp': 0x4b, 'Del': 0x4c, 'End': 0x4d,
          'PgDn': 0x4e, '→': 0x4f, '←': 0x50, '↓': 0x51, '↑': 0x52, 'Mute': 0xa8, 'Vol+': 0xa9, 'Vol−': 0xaa, '⏭': 0xab, '⏮': 0xac,
          '⏯': 0xae, 'LCtl': 0xe0, 'LSft': 0xe1, 'LAlt': 0xe2, 'LGui': 0xe3, 'RSft': 0xe5, 'RGui': 0xe7,
          '2.4G': 0x7e00, 'BT1': 0x7e01, 'BT2': 0x7e02, 'BT3': 0x7e03, 'USB': 0x7e04, 'Batt': 0x7e05})
for i in range(12): K[f'F{i+1}'] = 0x3a + i
for a, b in zip('!@#$%^&*()_+{}|:"~<>?', '1234567890-=[]\;\'`,./'): K[a] = 0x200 | K[b]
T = 0x0001
def mt(mods, k): return 0x2000 | mods << 8 | K[k]   # mods: 1 ⌃ 2 ⇧ 4 ⌥ 8 ⌘, 0x10 = right hand, 0x0f = Hyper
def lt(layer, k): return 0x4000 | layer << 8 | K[k]
def mo(layer): return 0x5220 | layer
def k(x): return K[x] if isinstance(x, str) else x
NAV, SYM, SYS = 1, 2, 3
SPC_NAV, CMD_H, ENT_SYM = lt(NAV, 'Space'), 0x0800 | K['H'], lt(SYM, 'Enter')

def neo65(rows, right_col, bottom, up=T):
    """rows: the master's first four rows (Kara positions: 15, 14, 13 and 12 keys; the Z row has no Fn here);
    right_col: keys for 1,15 / 3,14 / 3,15 / 2,15 (top to bottom, 2,15 is right of ↑);
    bottom: ⌃ ⌥ ⌘ Space ⌘ ← ↓ → ; up: the ↑ key (4,14)."""
    m = [[0] * 16 for _ in range(6)]
    r0, r1, r2, r3 = rows
    m[0][0] = k(r0[0])
    for c in range(1, 13): m[1][c] = k(r0[c])
    m[1][14], m[1][13] = k(r0[13]), k(r0[14])
    for c in range(13): m[2][c] = k(r1[c])
    m[2][13] = k(r1[13])
    for c in range(12): m[3][c] = k(r2[c])
    m[3][13] = k(r2[12])
    m[4][0] = k(r3[0])
    for c in range(1, 11): m[4][c + 1] = k(r3[c])
    m[4][13] = k(r3[11])
    for (r, c), v in zip([(1, 15), (3, 14), (3, 15), (2, 15)], right_col): m[r][c] = k(v)
    for (r, c), v in zip([(5, 0), (5, 1), (5, 2), (5, 5), (5, 10), (5, 13), (5, 14), (5, 15)], bottom): m[r][c] = k(v)
    m[4][14] = k(up)
    return m

BASE_ROWS = [
    ['Esc', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', '\\', 'Del'],
    ['Tab', 'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '[', ']', 'Bksp'],
    [mt(0x0f, 'Esc'), mt(2, 'A'), mt(1, 'S'), mt(4, 'D'), mt(8, 'F'), mt(0x0f, 'G'),
     mt(0x0f, 'H'), mt(0x18, 'J'), mt(0x14, 'K'), mt(0x11, 'L'), mt(0x12, ';'), "'", mt(0x0f, 'Enter')],
    ['LSft', 'Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', '/', 'RSft']]
base = neo65(BASE_ROWS, ['Vol+', 'Vol−', lt(SYS, '⏯'), mo(SYS)],
             ['LCtl', 'LAlt', 'LGui', SPC_NAV, 'RGui', '←', '↓', '→'], up='↑')

nav = neo65([
    ['Bksp'] + [T] * 14,
    [CMD_H, 'Home', '↑', 'End', T, T, '*', '7', '8', '9', '-', T, T, T],
    [ENT_SYM, '←', '↓', '→', T, T, '/', '4', '5', '6', '+', T, ENT_SYM],
    [T, 'PgUp', T, 'PgDn', T, T, '0', '1', '2', '3', '=', T]],
    [T, T, T, T], [T, T, mo(SYM), T, '.', T, T, T])   # left ⌘ on Nav holds Symbols (the one-Space route, 2026-12-07)

sym = neo65([
    ['`'] + [T] * 14,
    ['`', '!', '@', '#', '$', '%', '*', '/', '+', '_', '-', T, '^', T],
    [T, '&', '[', '{', '(', "'", '"', ')', '}', ']', '~', T, T],
    [T, '\\', '|', ':', '<', ';', '=', '>', '?', '.', T, T]],
    [T, T, T, T], [T] * 8)

system = neo65([
    [T, 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', '⏮', '⏯', '⏭', 'F10', 'Vol−', 'Vol+', 'Ins', 'Del'],
    ['USB', 'BT1', 'BT2', 'BT3', '2.4G', T, T, T, T, T, T, '↑', T, '⏭'],
    [T, T, T, 'Batt', T, T, T, T, T, T, '←', '→', '⏯'],
    [T, T, T, T, T, T, T, T, T, T, '↓', 'Vol+']],
    ['⏭', '⏮', T, T], [T, T, T, T, 'Mute', '⏮', 'Vol−', '⏭'], up='Vol+')   # arrows: ↑ Vol+, ↓ Vol−, ← ⏮, → ⏭

# Matrix spots with no key in this layout keep whatever the board has now.
layers = [base, nav, sym, system]
used = {(0, 0)} | {(1, c) for c in range(1, 16)} | {(2, c) for c in range(16)} | {(3, c) for c in range(16) if c != 12} \
       | {(4, 0), (4, 13), (4, 14)} | {(4, c) for c in range(2, 12)} | {(5, c) for c in (0, 1, 2, 5, 10, 13, 14, 15)}
for l, m in enumerate(layers):
    for r in range(6):
        for c in range(16):
            if (r, c) not in used: m[r][c] = src['keymap'][l][r][c]
out = copy.deepcopy(src)
out['keymap'] = layers
out.pop('savedAt', None); out['note'] = 'Symbols-branch master target for the Neo65 Core Plus: 0 Base, 1 Nav, 2 Symbols, 3 System; macros kept'
json.dump(out, open(OUT, 'w'), indent=1)
print('wrote', OUT)
