"""Printable sheet of a Waffling60 VIA dump/target:
python3 gen_print.py KEYMAP.json OUT.html [COMPARE.json] [TITLE]
Orange = different from COMPARE.json (e.g. the board before the change). Layers: 0 Base, 1 Nav, 2 Symbols, 3 System."""
import json, sys, html
KM = json.load(open(sys.argv[1]))['keymap']
CMP = json.load(open(sys.argv[3]))['keymap'] if len(sys.argv) > 3 and sys.argv[3] != '-' else None
TITLE = sys.argv[4] if len(sys.argv) > 4 else 'Waffling60 Rev E ANSI'

# (row, col, x, y, w) in key units, from key_pos in the GMK matt keymap
GEO = [(0, c, c, 0, 1) for c in range(14)] + [(1, 13, 14, 0, 1)]
GEO += [(1, 0, 0, 1, 1.5)] + [(1, c, 0.5 + c, 1, 1) for c in range(1, 13)] + [(2, 12, 13.5, 1, 1.5)]
GEO += [(2, 0, 0, 2, 1.75)] + [(2, c, 0.75 + c, 2, 1) for c in range(1, 12)] + [(2, 13, 12.75, 2, 2.25)]
GEO += [(3, 0, 0, 3, 2.25)] + [(3, c, 0.25 + c, 3, 1) for c in range(2, 12)] + [(3, 12, 12.25, 3, 1.75), (3, 13, 14, 3, 1)]
GEO += [(4, 0, 0, 4, 1.5), (4, 1, 1.5, 4, 1), (4, 2, 2.5, 4, 1.5), (4, 4, 4, 4, 3), (4, 6, 7, 4, 1), (4, 8, 8, 4, 3),
        (4, 11, 11, 4, 1.5), (4, 12, 12.5, 4, 1), (4, 13, 13.5, 4, 1.5)]

B = {0x28: 'Enter', 0x29: 'Esc', 0x2a: 'Bksp', 0x2b: 'Tab', 0x2c: 'Space', 0x2d: '-', 0x2e: '=', 0x2f: '[', 0x30: ']', 0x31: '\\',
     0x33: ';', 0x34: "'", 0x35: '`', 0x36: ',', 0x37: '.', 0x38: '/', 0x49: 'Ins', 0x4a: 'Home', 0x4b: 'PgUp', 0x4c: 'Del', 0x4d: 'End',
     0x4e: 'PgDn', 0x4f: '→', 0x50: '←', 0x51: '↓', 0x52: '↑', 0xa8: 'Mute', 0xa9: 'Vol+', 0xaa: 'Vol−', 0xab: '⏭', 0xac: '⏮',
     0xae: '⏯', 0xe0: '⌃', 0xe1: '⇧', 0xe2: '⌥', 0xe3: '⌘', 0xe5: '⇧', 0xe7: '⌘'}
for i in range(26): B[0x04 + i] = chr(65 + i)
for i in range(10): B[0x1e + i] = '1234567890'[i]
for i in range(12): B[0x3a + i] = f'F{i+1}'
SH = dict(zip('1234567890-=[]\\;\'`,./', '!@#$%^&*()_+{}|:"~<>?'))
NAMES = {1: 'Nav', 2: 'Symbols', 3: 'System'}
SPECIAL = {0x7c00: 'Boot', 0x7e40: 'LED cal', 0x7700: 'Macro 0', 0x7e00: 'Spd 1k', 0x7e01: 'Spd 2k', 0x7e02: 'Spd 4k',
           0xcd: 'Ms ↑', 0xce: 'Ms ↓', 0xcf: 'Ms ←', 0xd0: 'Ms →', 0xd1: 'L click', 0xd2: 'R click', 0xd3: 'M click',
           0xd9: 'Wh ↑', 0xda: 'Wh ↓', 0xdb: 'Wh ←', 0xdc: 'Wh →'}
def mods(m):
    if m & 0x0f == 0x0f: return 'Hyper'
    return ''.join(s for b, s in ((1, '⌃'), (2, '⇧'), (4, '⌥'), (8, '⌘')) if m & b)
def label(v):
    if v == 0: return ('', '')
    if v == 1: return (None, '')
    if v in SPECIAL: return (SPECIAL[v], '')
    if v < 0x100: return (B.get(v, hex(v)), '')
    if v < 0x2000:
        m, b = v >> 8, B.get(v & 0xff, '?')
        return (SH[b], '') if m == 2 and b in SH else (mods(m) + b, '')
    if v < 0x4000: return (B.get(v & 0xff, '?'), 'hold ' + mods((v >> 8) & 0x1f))
    if v < 0x5000: return (B.get(v & 0xff, '?'), 'hold ' + NAMES.get((v >> 8) & 0xf, '?'))
    if 0x5220 <= v < 0x5240: return (NAMES.get(v & 0x1f, '?'), 'hold')
    return (hex(v), '')

U = 46
def plate(l):
    out = [f'<svg viewBox="0 0 {15 * U + 4} {5 * U + 4}" width="{15 * U + 4}">']
    for r, c, x, y, w in GEO:
        v = KM[l][r][c]; main, sub = label(v); trans = main is None
        if trans: main = label(KM[0][r][c])[0]
        ch = CMP is not None and CMP[l][r][c] != v
        fill = '#ffd9a8' if ch else ('#f4f4f4' if trans else '#fff')
        col = '#bbb' if trans else '#111'
        out.append(f'<rect x="{x * U + 3}" y="{y * U + 3}" width="{w * U - 4}" height="{U - 4}" rx="5" fill="{fill}" stroke="{"#e07b00" if ch else "#999"}"/>')
        out.append(f'<text x="{(x + w / 2) * U + 1}" y="{y * U + (22 if sub else 28)}" fill="{col}" font-size="13" text-anchor="middle">{html.escape(main or "")}</text>')
        if sub: out.append(f'<text x="{(x + w / 2) * U + 1}" y="{y * U + 38}" fill="#666" font-size="9" text-anchor="middle">{html.escape(sub)}</text>')
    out.append('</svg>')
    return ''.join(out)

HOW = ['always on', 'hold either Space', 'on Nav: the other Space, the left ⌘, Caps or Enter', 'hold Fn, or the middle key; mouse keys too']
body = ''.join(f'<h2>{l} {["Base", "Nav", "Symbols", "System"][l]} <small>{HOW[l]}</small></h2>{plate(l)}' for l in range(4))
note = '<p>Orange = different from the board before. Grey = passes through to Base.</p>' if CMP else '<p>Grey = passes through to Base.</p>'
open(sys.argv[2], 'w').write(f'''<!doctype html><meta charset=utf-8><title>{html.escape(TITLE)}</title>
<style>body{{font:14px -apple-system,sans-serif;margin:24px;color:#111}} h1{{font-size:20px;margin:0 0 4px}} h2{{font-size:15px;margin:18px 0 6px}}
small{{color:#666;font-weight:400;margin-left:6px}} svg text{{font-family:-apple-system,sans-serif}} @page{{size:A4 portrait;margin:12mm}}</style>
<h1>{html.escape(TITLE)}</h1>{note}{body}''')
print('wrote', sys.argv[2])
