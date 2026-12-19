"""Draw a board for the master page from its own VIA readback: every key as an x-slot with its real legend on each layer.
Used by build.py for boards whose drawing should be exactly what is on the board."""
import json, os, runpy, sys
MK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASIC = {0x28:'Enter',0x29:'Esc',0x2a:'Bksp',0x2b:'Tab',0x2c:'Space',0x2d:'-',0x2e:'=',0x2f:'[',0x30:']',0x31:'\\',0x33:';',0x34:"'",0x35:'`',
 0x36:',',0x37:'.',0x38:'/',0x39:'Caps',0x46:'PrtSc',0x49:'Ins',0x4a:'Home',0x4b:'PgUp',0x4c:'Del',0x4d:'End',0x4e:'PgDn',0x4f:'→',0x50:'←',0x51:'↓',0x52:'↑',
 0xe0:'⌃',0xe1:'Shift',0xe2:'⌥',0xe3:'⌘',0xe4:'⌃',0xe5:'Shift',0xe6:'⌥',0xe7:'⌘'}
for i in range(26): BASIC[0x04+i] = chr(65+i)
for i in range(10): BASIC[0x1e+i] = '1234567890'[i]
for i in range(12): BASIC[0x3a+i] = f'F{i+1}'
ACT = {0xa8:('Mute',''),0xa9:('Vol +',''),0xaa:('Vol −',''),0xab:('⏭','next'),0xac:('⏮','prev'),0xae:('⏯','play'),
 0xcd:('Ms ↑',''),0xce:('Ms ↓',''),0xcf:('Ms ←',''),0xd0:('Ms →',''),0xd1:('L click',''),0xd2:('R click',''),0xd3:('M click',''),
 0xd9:('Wh ↑','wheel'),0xda:('Wh ↓','wheel'),0xdb:('Wh ←','wheel'),0xdc:('Wh →','wheel'),0xdd:('1000','speed'),0xde:('2000','speed'),0xdf:('4000','speed'),
 0x7c00:('Boot',''),0x080b:('⌘H','hide app'),0x7013:('NKRO',''),0x7820:('RGB',''),0x7821:('Effect +',''),0x7822:('Effect −',''),
 0x7823:('Hue +',''),0x7824:('Hue −',''),0x7825:('Sat +',''),0x7826:('Sat −',''),0x7827:('Bri +',''),0x7828:('Bri −',''),0x7829:('Speed +',''),0x782a:('Speed −','')}
SH = dict(zip('1234567890-=[]\;\'`,./', '!@#$%^&*()_+{}|:"~<>?'))
NAMES = {1:'Nav', 2:'Symbols', 3:'System'}
def tap(v):
    return ACT[v][0] if v in ACT else BASIC.get(v, '?')
def mods(m):
    if m & 0x0f == 0x0f: return 'Hyper'
    return ''.join(s for b, s in ((1,'⌃'),(2,'⇧'),(4,'⌥'),(8,'⌘')) if m & b)
def kind(l):
    if l in ('⌃','⌥','⌘','Shift'): return 'mod'
    if len(l) == 1 and l.isalpha(): return None
    if l in '←→↑↓': return 'act'
    if len(l) == 1 and l.isdigit(): return 'num'
    if len(l) == 1: return 'sym'
    if l == 'Space': return None
    return 'act'
def label(v, custom=None):
    """VIA keycode -> master-page key {l, s, t}; None = passes through."""
    if custom and v in custom: l, s, t = custom[v]; return {k: x for k, x in (('l', l), ('s', s), ('t', t)) if x}
    if v == 1: return None
    if v == 0: return {'l': '', 's': 'nothing'}
    if v in ACT: l, s = ACT[v]; return {k: x for k, x in (('l', l), ('s', s), ('t', 'act')) if x}
    if v < 0x100:
        l = BASIC.get(v, f'0x{v:02x}'); k = {'l': l}; t = kind(l)
        if l in ('Esc', 'Tab', 'Bksp', 'Enter', 'Del', 'Caps'): t = 'mod'
        if t: k['t'] = t
        return k
    if v < 0x2000:
        m, b = v >> 8, BASIC.get(v & 0xff, '?')
        if m == 2 and b in SH: return {'l': SH[b], 't': 'sym'}
        return {'l': mods(m) + b, 't': 'act'}
    if v < 0x4000:
        b = tap(v & 0xff); m = mods((v >> 8) & 0x0f)
        if len(b) == 1 and b not in '←→↑↓': return {'l': b, 's': m}
        return {'l': b, 's': 'hold ' + m, 't': 'mod' if b in ('Esc', 'Enter', 'Tab', 'Bksp') else 'act'}
    if v < 0x5000:
        b = tap(v & 0xff); k = {'l': b, 's': 'hold ' + NAMES.get((v >> 8) & 0xf, '?')}
        if b != 'Space': k['t'] = 'mod'
        return k
    if v == 0x5223: return {'l': 'Fn', 's': 'hold System', 't': 'mod'}
    if 0x5220 <= v < 0x5240: return {'l': NAMES.get(v & 0x1f, '?'), 's': 'hold', 't': 'mod'}
    if 0x7700 <= v < 0x7720: return {'l': f'Macro {v - 0x7700}', 't': 'act'}
    return {'l': f'0x{v:04x}', 't': 'act'}
LAYERS = ['base', 'nav', 'sym', 'sys']
def geometry(gen_print, dump, mode='symbols'):
    sys.argv = ['gen_print.py', dump, os.devnull, mode]
    g = runpy.run_path(gen_print)
    return g['keys'], g['X0'], g['Y0'], g['VW'], g['VH']
def waffling_geometry():
    G = runpy.run_path(os.path.join(MK, 'waffling60/tools/gen_print.py'), run_name='x') if False else None
    GEO = [(0, c, c, 0, 1) for c in range(14)] + [(1, 13, 14, 0, 1)]
    GEO += [(1, 0, 0, 1, 1.5)] + [(1, c, 0.5 + c, 1, 1) for c in range(1, 13)] + [(2, 12, 13.5, 1, 1.5)]
    GEO += [(2, 0, 0, 2, 1.75)] + [(2, c, 0.75 + c, 2, 1) for c in range(1, 12)] + [(2, 13, 12.75, 2, 2.25)]
    GEO += [(3, 0, 0, 3, 2.25)] + [(3, c, 0.25 + c, 3, 1) for c in range(2, 12)] + [(3, 12, 12.25, 3, 1.75), (3, 13, 14, 3, 1)]
    GEO += [(4, 0, 0, 4, 1.5), (4, 1, 1.5, 4, 1), (4, 2, 2.5, 4, 1.5), (4, 4, 4, 4, 3), (4, 6, 7, 4, 1), (4, 8, 8, 4, 3),
            (4, 11, 11, 4, 1.5), (4, 12, 12.5, 4, 1), (4, 13, 13.5, 4, 1.5)]
    keys = [(x, y, w, 1, 0, 0, 0, (r, c)) for r, c, x, y, w in GEO]
    return keys, 0, 0, 15, 5
def board(bid, name, dump, geo, held, desc, custom=None):
    """held: {layer: {(r,c): label}} for the keys you hold to reach a layer."""
    km = json.load(open(dump))['keymap']
    keys, X0, Y0, VW, VH = geo
    slots, G = [], {}
    for x, y, w, h, r, rx, ry, (row, col) in keys:
        sid = f'{row}-{col}'; k = {}
        for li, lid in enumerate(LAYERS):
            v = label(km[li][row][col], custom)
            if lid == 'base' and v and v.get('t') in ('num', 'sym'): v = {k2: x for k2, x in v.items() if k2 != 't'}
            if (row, col) in held.get(lid, {}): v = {'l': held[lid][(row, col)], 's': 'held', 't': 'held'}
            if v is not None: k[lid] = v
        slots.append({'x': sid, 'w': w, 'k': k, 'own': False})
        G[sid] = [round(x - X0, 4), round(y - Y0, 4), w, h] + ([r, round(rx - x, 4), round(ry - y, 4)] if r else [])
    return {'id': bid, 'name': name, 'desc': desc, 'rows': [slots], 'geo': {'size': [round(VW, 4), round(VH, 4)], 'keys': G}, 'drawn_from': os.path.relpath(dump, MK)}
