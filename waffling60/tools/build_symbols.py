"""Build the Symbols-branch master keymap for the 4pplet Waffling60 Rev E ANSI as a VIA target:
python3 build_symbols.py CURRENT.json OUT.json   (CURRENT.json: a dump of the board, qk-alice/tools/dump.cjs)

Board: 4pplet Waffling60 Rev E ANSI HS, USB 0x4444:0x0015, VIA protocol 12 (modern QMK keycodes), 5x14 matrix,
4 layers, 17-LED underglow drawn by the GMK `matt` keymap (one colour scheme per layer number). Layout option 25.
Physical layout (HHKB top three rows, from key_pos in the GMK keymap):
  top:    Esc 0,0 | 1..= 0,1-0,12 | \\ 0,13 | Del 1,13
  Q row:  Tab 1,0 | Q..] 1,1-1,12 | Bksp 2,12
  A row:  Caps 2,0 | A..' 2,1-2,11 | Enter 2,13
  Z row:  Shift 3,0 | Z../ 3,2-3,11 | Right Shift 3,12 (taps ↑) | Fn 3,13
  bottom: ⌃ 4,0 | ⌥ 4,1 | ⌘ 4,2 | Space 4,4 (3u) | 1u 4,6 | Space 4,8 (3u) | ← 4,11 ↓ 4,12 → 4,13

Layers: 0 Base, 1 Nav, 2 Symbols, 3 System (same numbering as the Neo Ergo, Corne and Neo65).
  Both Spaces tap Space and hold Nav; on Nav the other Space taps Backspace and holds Symbols. Space then the left ⌘,
  Caps or Enter also gives Symbols. The 1u middle key taps Enter and holds System; so does the Fn key (hold only).
  Board-only keys kept: Right Shift taps ↑ (hold Shift), and ← ↓ → bottom right (hold ⌘ ⌥ ⌃) in place of the
  master's right ⌘ / ⌃. On Nav ← is the numpad dot; on System the arrows are ⏮ Vol+ Vol− ⏭ (as before, and as on the
  Neo65), Esc is Boot and B is LED calibration. System also carries the master mouse layer (../MOUSE.md): move on
  W A S D, wheel on Q E (up, down) and Z C (left, right), left click on the left Space, F and J, right click on the
  right Space and K, middle click on G, speeds 1000 / 2000 / 4000 on U I O (tap sets, hold for now; keymap.c).
The home row mod keycodes for S D F J K L are the same ones the firmware's +50 ms tapping term already lists; A ; G H
are new and run on the default term until keymap.c is updated and flashed."""
import json, sys, copy
CUR, OUT = sys.argv[1:3]
src = json.load(open(CUR))

K = {c: 0x04 + i for i, c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ')}
K.update({c: 0x1e + i for i, c in enumerate('1234567890')})
K.update({'Enter': 0x28, 'Esc': 0x29, 'Bksp': 0x2a, 'Tab': 0x2b, 'Space': 0x2c, '-': 0x2d, '=': 0x2e, '[': 0x2f, ']': 0x30, '\\': 0x31,
          ';': 0x33, "'": 0x34, '`': 0x35, ',': 0x36, '.': 0x37, '/': 0x38, 'Ins': 0x49, 'Home': 0x4a, 'PgUp': 0x4b, 'Del': 0x4c, 'End': 0x4d,
          'PgDn': 0x4e, '→': 0x4f, '←': 0x50, '↓': 0x51, '↑': 0x52, 'Mute': 0xa8, 'Vol+': 0xa9, 'Vol−': 0xaa, '⏭': 0xab, '⏮': 0xac,
          '⏯': 0xae, 'LCtl': 0xe0, 'LSft': 0xe1, 'LAlt': 0xe2, 'LGui': 0xe3, 'Boot': 0x7c00, 'LEDcal': 0x7e40,
          'Ms↑': 0xcd, 'Ms↓': 0xce, 'Ms←': 0xcf, 'Ms→': 0xd0, 'Btn1': 0xd1, 'Btn2': 0xd2, 'Btn3': 0xd3,
          'Wh↑': 0xd9, 'Wh↓': 0xda, 'Wh←': 0xdb, 'Wh→': 0xdc, 'Spd1': 0x7e00, 'Spd2': 0x7e01, 'Spd4': 0x7e02})   # Spd = QK_KB_0-2, keymap.c
for i in range(12): K[f'F{i+1}'] = 0x3a + i
for a, b in zip('!@#$%^&*()_+{}|:"~<>?', '1234567890-=[]\\;\'`,./'): K[a] = 0x200 | K[b]
T = 0x0001
def mt(mods, k): return 0x2000 | mods << 8 | K[k]   # mods: 1 ⌃ 2 ⇧ 4 ⌥ 8 ⌘, 0x10 = right hand, 0x0f = Hyper
def lt(layer, k): return 0x4000 | layer << 8 | K[k]
def mo(layer): return 0x5220 | layer
def k(x): return K[x] if isinstance(x, str) else x
NAV, SYM, SYS = 1, 2, 3
SPC_NAV, CMD_H, ENT_SYM, BKSP_SYM = lt(NAV, 'Space'), 0x0800 | K['H'], lt(SYM, 'Enter'), lt(SYM, 'Bksp')

def waffle(rows, bottom):
    """rows: the master's first four rows (Kara positions: 15, 14, 13 and 13 keys);
    bottom: ⌃ ⌥ ⌘ Space middle Space ← ↓ →."""
    m = [[0] * 14 for _ in range(5)]
    r0, r1, r2, r3 = rows
    for c in range(14): m[0][c] = k(r0[c])
    m[1][13] = k(r0[14])
    for c in range(13): m[1][c] = k(r1[c])
    m[2][12] = k(r1[13])
    for c in range(12): m[2][c] = k(r2[c])
    m[2][13] = k(r2[12])
    m[3][0] = k(r3[0])
    for c in range(1, 11): m[3][c + 1] = k(r3[c])
    m[3][12], m[3][13] = k(r3[11]), k(r3[12])
    for c, v in zip((0, 1, 2, 4, 6, 8, 11, 12, 13), bottom): m[4][c] = k(v)
    return m

UP_SFT, LEFT_CMD, DOWN_ALT, RIGHT_CTL = mt(0x12, '↑'), mt(0x18, '←'), mt(0x14, '↓'), mt(0x11, '→')
base = waffle([
    ['Esc', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', '\\', 'Del'],
    ['Tab', 'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '[', ']', 'Bksp'],
    [mt(0x0f, 'Esc'), mt(2, 'A'), mt(1, 'S'), mt(4, 'D'), mt(8, 'F'), mt(0x0f, 'G'),
     mt(0x0f, 'H'), mt(0x18, 'J'), mt(0x14, 'K'), mt(0x11, 'L'), mt(0x12, ';'), "'", mt(0x0f, 'Enter')],
    ['LSft', 'Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', '/', UP_SFT, mo(SYS)]],
    ['LCtl', 'LAlt', 'LGui', SPC_NAV, lt(SYS, 'Enter'), SPC_NAV, LEFT_CMD, DOWN_ALT, RIGHT_CTL])

nav = waffle([
    ['Bksp'] + [T] * 14,
    [CMD_H, 'Home', '↑', 'End', T, T, '*', '7', '8', '9', '-', T, T, T],
    [ENT_SYM, '←', '↓', '→', T, T, '/', '4', '5', '6', '+', T, ENT_SYM],
    [T, 'PgUp', T, 'PgDn', T, T, '0', '1', '2', '3', '=', T, T]],
    [T, T, mo(SYM), BKSP_SYM, T, BKSP_SYM, '.', T, T])

sym = waffle([
    ['`'] + [T] * 14,
    ['`', '!', '@', '#', '$', '%', '*', '/', '+', '_', '-', T, '^', T],
    [T, '&', '[', '{', '(', "'", '"', ')', '}', ']', '~', T, T],
    [T, '\\', '|', ':', '<', ';', '=', '>', '?', '.', T, T, T]],
    [T] * 9)

system = waffle([   # + the master mouse layer (../MOUSE.md, 2026-12-17): move W A S D, wheel Q E / Z C, clicks, speeds U I O
    ['Boot', 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', '⏮', '⏯', '⏭', 'F10', 'Vol−', 'Vol+', 'Ins', 'Del'],
    [T, 'Wh↑', 'Ms↑', 'Wh↓', T, T, T, 'Spd1', 'Spd2', 'Spd4', T, '↑', T, '⏭'],
    [T, 'Ms←', 'Ms↓', 'Ms→', 'Btn1', 'Btn3', T, 'Btn1', 'Btn2', T, '←', '→', '⏯'],
    [T, 'Wh←', T, 'Wh→', T, 'LEDcal', T, T, T, T, '↓', 'Vol+', T]],
    [T, T, T, 'Btn1', T, 'Btn2', '⏮', 'Vol−', '⏭'])   # Spaces: left click, right click

# Matrix spots with no key in this layout keep whatever the board has now.
layers = [base, nav, sym, system]
NOKEY = [(3, 1), (4, 3), (4, 5), (4, 7), (4, 9), (4, 10)]
for l, m in enumerate(layers):
    for r, c in NOKEY: m[r][c] = src['keymap'][l][r][c]
out = copy.deepcopy(src)
out['keymap'] = layers
out['board'] = 'Waffling60 Rev E ANSI'
out.pop('savedAt', None); out['note'] = 'Symbols-branch master target for the Waffling60 Rev E ANSI: 0 Base, 1 Nav, 2 Symbols, 3 System'
json.dump(out, open(OUT, 'w'), indent=1)
print('wrote', OUT)
