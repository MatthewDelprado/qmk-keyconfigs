"""Build the Symbols branch of the master keymap for the Neo Ergo (wired) as a VIA target:
python3 build_symbols.py CURRENT.json OUT.json   (CURRENT.json: a dump of the board, layers already 0 Base 1 Nav 2 Fn 3 Lighting)

The Symbols branch (2026-11-29) splits the old Fn layer in two:
  2 Symbols: the old Fn symbols in the same spots; ~ moves from Caps to ;. Reached by holding both Space halves
             (one holds Nav, the other taps Backspace / holds Symbols), or by holding Space and then Caps or Enter.
  3 System:  everything else from the old Fn (F-keys, media, Ins/Del, HHKB arrows on [ ; ' /, the left column's ⏭ ⏮)
             plus the underglow controls, which drop one row so the F-keys keep the number row: Effect, Hue, RGB on
             Q-T, Bri on A S, Sat on D F, NKRO on G, Speed on J K. Held on every Fn key (the 1u Fn and both left-column
             Fn keys, the ⏯ one still taps ⏯).
On Nav, Caps and Enter tap Enter and hold Symbols. Plain VIA can't set Hold On Other Key Press, so hold Caps or Enter a
beat before the symbol key.
Matrix mapping and board-only keys: see build_master.py."""
import json, sys, copy
BACKUP, OUT = sys.argv[1:3]
src = json.load(open(BACKUP))

K = {c: 0x04 + i for i, c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ')}
K.update({c: 0x1e + i for i, c in enumerate('1234567890')})
K.update({'Enter': 0x28, 'Esc': 0x29, 'Bksp': 0x2a, 'Tab': 0x2b, 'Space': 0x2c, '-': 0x2d, '=': 0x2e, '[': 0x2f, ']': 0x30, '\\': 0x31,
          ';': 0x33, "'": 0x34, '`': 0x35, ',': 0x36, '.': 0x37, '/': 0x38, 'Ins': 0x49, 'Home': 0x4a, 'PgUp': 0x4b, 'Del': 0x4c, 'End': 0x4d,
          'PgDn': 0x4e, '→': 0x4f, '←': 0x50, '↓': 0x51, '↑': 0x52, 'Mute': 0xa8, 'Vol+': 0xa9, 'Vol−': 0xaa, '⏭': 0xab, '⏮': 0xac,
          '⏯': 0xae, 'LCtl': 0xe0, 'LSft': 0xe1, 'LAlt': 0xe2, 'LGui': 0xe3, 'RSft': 0xe5, 'RGui': 0xe7,
          'RGB': 0x7820, 'Eff+': 0x7821, 'Eff−': 0x7822, 'Hue+': 0x7823, 'Hue−': 0x7824, 'Sat+': 0x7825, 'Sat−': 0x7826,
          'Bri+': 0x7827, 'Bri−': 0x7828, 'Spd+': 0x7829, 'Spd−': 0x782a, 'NKRO': 0x7013})
for i in range(12): K[f'F{i+1}'] = 0x3a + i
for a, b in zip('!@#$%^&*()_+{}|:"~<>?', '1234567890-=[]\\;\'`,./'): K[a] = 0x200 | K[b]
T = 0x0001                                  # pass through to Base
def mt(mods, k): return 0x2000 | mods << 8 | K[k]   # mods: 1 ⌃ 2 ⇧ 4 ⌥ 8 ⌘, 0x10 = right hand, 0x0f = Hyper
def lt(layer, k): return 0x4000 | layer << 8 | K[k]
def mo(layer): return 0x5220 | layer
def k(x): return K[x] if isinstance(x, str) else x
NAV, SYM, SYS = 1, 2, 3
SPC_NAV, CMD_H = lt(NAV, 'Space'), 0x0800 | K['H']
BKSP_SYM = lt(SYM, 'Bksp')                  # on Nav: the other Space half
ENT_SYM = lt(SYM, 'Enter')                  # on Nav: Caps and Enter

def neo(rows, left_col, extra):
    """rows: the master's 5 rows (HHKB positions, same shape as the master page); returns a 5x15 Neo matrix.
    left_col: keys for r1c0..r4c0. extra: {(r, c): key} for the board-only keys."""
    m = [[T] * 15 for _ in range(5)]
    r0, r1, r2, r3, r4 = rows
    for c in range(7): m[0][c] = k(r0[c])
    for c in range(7, 13): m[0][c + 1] = k(r0[c])
    m[1][14], m[0][14] = k(r0[13]), k(r0[14])
    for c in range(13): m[1][c + 1] = k(r1[c])
    m[2][13] = k(r1[13])
    for c in range(12): m[2][c + 1] = k(r2[c])
    m[2][14] = k(r2[12])
    for c in range(6): m[3][c + 1] = k(r3[c])
    for c in range(6, 13): m[3][c + 2] = k(r3[c])
    alt, cmd, spl, spr, rcmd, rctl = r4
    m[4][2], m[4][3], m[4][6], m[4][7], m[4][10], m[4][14] = k(alt), k(cmd), k(spl), k(spr), k(rcmd), k(rctl)
    for i, v in enumerate(left_col): m[1 + i][0] = k(v)
    for (r, c), v in extra.items(): m[r][c] = k(v)
    return m

base = neo([
    ['Esc', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', '\\', 'Del'],
    ['Tab', 'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '[', ']', 'Bksp'],
    [mt(0x0f, 'Esc'), mt(2, 'A'), mt(1, 'S'), mt(4, 'D'), mt(8, 'F'), mt(0x0f, 'G'),
     mt(0x0f, 'H'), mt(0x18, 'J'), mt(0x14, 'K'), mt(0x11, 'L'), mt(0x12, ';'), "'", mt(0x0f, 'Enter')],
    ['LSft', 'Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', '/', 'RSft', mo(SYS)],
    ['LAlt', 'LGui', SPC_NAV, SPC_NAV, 'RGui', mt(0x11, '→')]],
    ['Vol+', 'Vol−', lt(SYS, '⏯'), mo(SYS)],
    {(4, 1): 'LCtl', (3, 7): 'B', (4, 12): mt(0x14, '←')})

nav = neo([
    ['Bksp'] + [T] * 14,
    [CMD_H, 'Home', '↑', 'End', T, T, '*', '7', '8', '9', '-', T, T, T],
    [ENT_SYM, '←', '↓', '→', T, T, '/', '4', '5', '6', '+', T, ENT_SYM],
    [T, 'PgUp', T, 'PgDn', T, T, '0', '1', '2', '3', '=', T, T],
    [T, T, BKSP_SYM, BKSP_SYM, '.', T]],
    [T, T, T, T], {})

sym = neo([
    ['`'] + [T] * 14,
    ['`', '!', '@', '#', '$', '%', '*', '/', '+', '_', '-', T, '^', T],
    [T, '&', '[', '{', '(', "'", '"', ')', '}', ']', '~', T, T],
    [T, '\\', '|', ':', '<', ';', '=', '>', '?', '.', T, T, T],
    [T, T, T, T, T, T]],
    [T, T, T, T],
    {(3, 7): ';'})                              # the right-hand B gives ; like the left B

system = neo([
    [T, 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', '⏮', '⏯', '⏭', 'F10', 'Vol−', 'Vol+', 'Ins', 'Del'],
    [T, 'Eff−', 'Eff+', 'Hue−', 'Hue+', 'RGB', T, T, T, T, T, '↑', T, '⏭'],
    [T, 'Bri−', 'Bri+', 'Sat−', 'Sat+', 'NKRO', T, 'Spd−', 'Spd+', T, '←', '→', '⏯'],
    [T, T, T, T, T, T, T, T, T, T, '↓', 'Vol+', T],
    [T, T, T, T, 'Mute', 'Vol−']],
    ['⏭', '⏮', T, T], {})

# Matrix spots with no key in this layout keep whatever the board has now.
NOKEY = [(0, 7), (4, 0 + 4), (4, 5), (4, 8), (4, 9), (4, 11), (4, 13)]
layers = [base, nav, sym, system]
for l, m in enumerate(layers):
    for r, c in NOKEY: m[r][c] = src['keymap'][l][r][c]
out = copy.deepcopy(src)
out['keymap'] = layers
out.pop('savedAt', None); out['note'] = 'Symbols branch target for the Neo Ergo (wired): 0 Base, 1 Nav, 2 Symbols, 3 System; macros kept'
json.dump(out, open(OUT, 'w'), indent=1)
print('wrote', OUT)
