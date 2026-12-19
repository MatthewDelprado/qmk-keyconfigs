"""Build the Symbols-branch master keymap, with the mouse layer, for the HIBI Chopper (wilba.tech WT45-H1 PCB):
python3 build_symbols.py CURRENT.json OUT.json   (CURRENT.json: a dump from qk-alice/tools/dump.cjs)

Board: USB 0x6582:0x0045, VIA protocol 12, 4x12 matrix, 4 layers, layout options 5 (2.25U Left Shift, 1.75U Right
Shift, split 2.25U / 1U / 2.75U space). Rows: Tab Q-P Bksp | Caps A-L Enter | Shift Z-M , . Shift |
⌃ ⌥ ⌘ Space mid Space ⌘ ⌥ ⌃. No ; ' / [ ] keys and no Fn key.

Its own tweaks on the master:
- Base: no Fn key, so the 1U key between the Spaces taps Enter and holds System (the user's call, 2026-12-19: the
  bottom-right key stays ⌃). Since 2026-12-19 our own firmware (qmk/keymaps/matt) puts SYS_TT there instead: hold,
  or tap to lock System; this script still builds the VIA keymap the firmware's layers were made from. Right Shift and the right ⌘ ⌥ ⌃ are plain. No ; key, so no ⇧ on the right home row.
- Nav: + (the master's ; spot) goes on the Bksp key, = (the master's / spot) on the right ⌥. Bksp is the other Space.
- Symbols: ^ on the Bksp key (the master's ] spot), ~ on Caps (the master's ; spot), as on the Agar Mini.
  ; : ' " / ? are on Symbols only (B C G H U ,), where the master has them.
- System: mouse as on the Agar and Waffling60; arrows ↑ P, ← L, ↓ ., → Enter (no ; ' /); media on the right edge.
  No F-keys (no number row), like the Agar."""
import json, sys
CUR, OUT = sys.argv[1:3]
d = json.load(open(CUR)); km = d['keymap']
K = {c: 0x04 + i for i, c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ')}
K.update({c: 0x1e + i for i, c in enumerate('1234567890')})
K.update({'Enter': 0x28, 'Esc': 0x29, 'Bksp': 0x2a, 'Tab': 0x2b, 'Space': 0x2c, '-': 0x2d, '=': 0x2e, '[': 0x2f, ']': 0x30, '\\': 0x31,
          ';': 0x33, "'": 0x34, '`': 0x35, ',': 0x36, '.': 0x37, '/': 0x38, 'Home': 0x4a, 'PgUp': 0x4b, 'Del': 0x4c, 'End': 0x4d,
          'PgDn': 0x4e, '→': 0x4f, '←': 0x50, '↓': 0x51, '↑': 0x52, 'Mute': 0xa8, 'Vol+': 0xa9, 'Vol−': 0xaa, '⏭': 0xab, '⏮': 0xac, '⏯': 0xae,
          'LCtl': 0xe0, 'RCtl': 0xe4, 'LSft': 0xe1, 'LAlt': 0xe2, 'LGui': 0xe3, 'RSft': 0xe5, 'RAlt': 0xe6, 'RGui': 0xe7,
          'Ms↑': 0xcd, 'Ms↓': 0xce, 'Ms←': 0xcf, 'Ms→': 0xd0, 'Btn1': 0xd1, 'Btn2': 0xd2, 'Btn3': 0xd3,
          'Wh↑': 0xd9, 'Wh↓': 0xda, 'Wh←': 0xdb, 'Wh→': 0xdc, 'Spd1': 0xdd, 'Spd2': 0xde, 'Spd4': 0xdf})
for a, b in zip('!@#$%^&*()_+{}|:"~<>?', '1234567890-=[]\;\'`,./'): K[a] = 0x200 | K[b]
T = 0x0001
def k(x): return K[x] if isinstance(x, str) else x
def mt(m, x): return 0x2000 | m << 8 | K[x]
def lt(l, x): return 0x4000 | l << 8 | K[x]
def mo(l): return 0x5220 | l
NAV, SYM, SYS = 1, 2, 3
HY = 0x0f
# Matrix spots with no key in this layout (1,10 2,1 3,3 3,5 3,7) keep what the board has.
def put(layer, rows):
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            if v is not None: km[layer][r][c] = k(v)
_ = None
put(0, [['Tab', 'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', 'Bksp'],
        [mt(HY, 'Esc'), mt(2, 'A'), mt(1, 'S'), mt(4, 'D'), mt(8, 'F'), mt(HY, 'G'), mt(HY, 'H'), mt(0x18, 'J'), mt(0x14, 'K'), mt(0x11, 'L'), _, mt(HY, 'Enter')],
        ['LSft', _, 'Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', 'RSft'],
        ['LCtl', 'LAlt', 'LGui', _, lt(NAV, 'Space'), _, lt(SYS, 'Enter'), _, lt(NAV, 'Space'), 'RGui', 'RAlt', 'RCtl']])
put(1, [[0x080b, 'Home', '↑', 'End', T, T, '*', '7', '8', '9', '-', '+'],
        [lt(SYM, 'Enter'), '←', '↓', '→', T, T, '/', '4', '5', '6', _, lt(SYM, 'Enter')],
        [T, _, 'PgUp', T, 'PgDn', T, T, '0', '1', '2', '3', T],
        [T, T, mo(SYM), _, lt(SYM, 'Bksp'), _, T, _, lt(SYM, 'Bksp'), '.', '=', T]])
put(2, [['`', '!', '@', '#', '$', '%', '*', '/', '+', '_', '-', '^'],
        ['~', '&', '[', '{', '(', "'", '"', ')', '}', ']', _, T],
        [T, _, '\\', '|', ':', '<', ';', '=', '>', '?', '.', T],
        [T, T, T, _, T, _, T, _, T, T, T, T]])
put(3, [[T, 'Wh↑', 'Ms↑', 'Wh↓', T, T, T, 'Spd1', 'Spd2', 'Spd4', '↑', '⏯'],
        [T, 'Ms←', 'Ms↓', 'Ms→', 'Btn1', 'Btn3', T, 'Btn1', 'Btn2', '←', _, '→'],
        [T, _, 'Wh←', T, 'Wh→', T, T, T, '⏮', '⏭', '↓', 'Vol+'],
        [T, T, T, _, 'Btn1', _, T, _, 'Btn2', 'Mute', 'Vol−', T]])
d['layoutOptions'] = 5; d.pop('savedAt', None); d['board'] = 'HIBI Chopper (WT45-H1)'
json.dump(d, open(OUT, 'w'), indent=1)
print('wrote', OUT)
