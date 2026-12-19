"""Build the Master Keymap page (layout C: a sidebar of boards, a page per board):
python3 build.py OLD_PAGE.html OUT.html
Takes the state JSON (layers, rules, open questions, hand-drawn boards) from the live page, adds each board's status
(fleet.json) and the master's change history, draws the boards listed in DRAWN straight from their VIA readbacks,
and wraps it in shell.css + main.js. OUT is page content only: the artifact tool adds the page skeleton. The page saves itself from its own Edit mode, so edit fleet.json and rebuild
only for status changes."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boards as bd
HERE = os.path.dirname(os.path.abspath(__file__)); MK = bd.MK
OLD, OUT = sys.argv[1:3]
h = open(OLD).read()
S = json.loads(re.search(r'<script type="application/json" id="state">(.*?)</script>', h, re.S).group(1))
F = json.load(open(os.path.join(HERE, 'fleet.json')))
S['fleet'], S['changes'] = F['fleet'], F['changes']
S['intro'] = F['intro']
def auto_held(dump, one_space_cmd=None):
    km = json.load(open(dump))['keymap']; base = km[0]
    spaces = [(r, c) for r, row in enumerate(base) for c, v in enumerate(row) if v == 0x412c]
    sysk = [(r, c) for r, row in enumerate(base) for c, v in enumerate(row) if v == 0x5223 or (0x4300 <= v < 0x4400)]
    held = {'nav': {spaces[0]: 'Space'}, 'sym': {s: 'Space' for s in spaces}, 'sys': {s: 'Fn' if base[s[0]][s[1]] == 0x5223 else bd.label(base[s[0]][s[1]])['l'] for s in sysk}}
    if len(spaces) == 1 and one_space_cmd: held['sym'][one_space_cmd] = '⌘'
    return held
def ec(p): return os.path.join(MK, p)
WAFF_CUSTOM = {0x7e00: ('1000', 'speed', 'act'), 0x7e01: ('2000', 'speed', 'act'), 0x7e02: ('4000', 'speed', 'act'), 0x7e40: ('LED cal', 'underglow', 'act')}
D = F['drawn']
new = []
d = D['ec60']; dump = ec(d['dump'])
new.append(bd.board('ec60', 'Cipulot EC 60', dump, bd.geometry(ec('cipulot-ec60/tools/gen_print.py'), dump), auto_held(dump, (4, 2)), d['desc']))
d = D['chopper']; dump = ec(d['dump'])
CHOP_CUSTOM = {0x7e00: ('1000', 'speed', 'act'), 0x7e01: ('2000', 'speed', 'act'), 0x7e02: ('4000', 'speed', 'act'), 0x7e03: ('System', 'hold, tap to lock', 'mod')}
held = auto_held(dump); held['sys'] = {(3, 6): 'System'}
new.append(bd.board('chopper', 'HIBI Chopper', dump, bd.geometry(ec('wt45-h1/tools/gen_print.py'), dump), held, d['desc'], CHOP_CUSTOM))
new[-1]['how'] = {'sys': 'Hold the key between the Spaces, or tap it to lock System on (tap again to unlock)'}  # board-only caption
d = D['qkalice']; dump = ec(d['dump'])
new.append(bd.board('qkalice', 'QK Alice Duo', dump, bd.geometry(ec('qk-alice/tools/gen_print.py'), dump), auto_held(dump, None), d['desc'],
                    {0x7e0d: ('Info', 'battery', 'act'), 0x7e0e: ('RGB mode', 'split', 'act'), 0x7e0f: ('RGB on/off', 'split', 'act')}))
d = D['waffling60']; dump = ec(d['dump'])
new.append(bd.board('waffling60', 'Waffling60', dump, bd.waffling_geometry(), auto_held(dump), d['desc'], WAFF_CUSTOM))
ids = {b['id'] for b in new}
S['boards'] = [b for b in S['boards'] if b['id'] not in ids] + new
for b in S['boards']:   # shorter sidebar names for the layout-only boards
    b['name'] = {'fruitbar': 'Fruitbar 40%', 'plain40': 'Plain 40%', 'gk61': 'GK61 Pro'}.get(b['id'], b['name'])
S['title'] = 'Master keymap'
state = json.dumps(S, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
css, js = open(os.path.join(HERE, 'shell.css')).read(), open(os.path.join(HERE, 'main.js')).read()
SEARCH = ('A reference and tracker for one keyboard layout rolled out across many mechanical keyboards. A sidebar lists the master '
          'and every board with status dots; each board has its own page with its keyboard layers drawn key by key (Base, Nav, '
          'Symbols, System), how it differs from the master, and the master changes it hasn\'t had yet. Like a keymap chart or a VIA layout, plus a rollout checklist.')
reset = ':root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui,-apple-system,sans-serif}img{max-width:100%}[hidden]{display:none!important}'
fonts = 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Space+Grotesk:wght@500;600&display=swap'
page = ('<title>Master Keymap</title><meta name="claude:search" content="' + SEARCH.replace('"', '&quot;') + '"><meta name="claude:viewport-fit-sides" content="cover">'
        '<link rel="stylesheet" href="' + fonts + '"><style id="css">' + css + '</style>'
        '<div class="shell"><nav class="side" id="side" aria-label="Boards"></nav><main class="main" id="app"></main></div>'
        '<script type="application/json" id="state">' + state + '</script><script id="main">' + js + '</script>')
open(OUT, 'w').write(page)
print('wrote', OUT, len(page), 'bytes;', len(S['boards']), 'drawings;', len(S['fleet']), 'boards')
