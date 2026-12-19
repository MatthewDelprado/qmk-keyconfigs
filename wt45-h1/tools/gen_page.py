"""Commentable web page of a Chopper keymap (one element per key, stable ids for comments):
python3 gen_page.py TARGET.json OUT.html [BEFORE.json]
Reuses gen_print.py's layout and labels."""
import runpy, sys, os, html, json
SRC, OUT = sys.argv[1:3]; BEFORE = sys.argv[3] if len(sys.argv) > 3 else None
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['gen_print.py', SRC, os.devnull, 'symbols'] + ([BEFORE] if BEFORE else [])
g = runpy.run_path(os.path.join(HERE, 'gen_print.py'))
keys, label, km, CMP, X0, Y0, VW, VH = (g[n] for n in ('keys', 'label', 'km', 'CMP', 'X0', 'Y0', 'VW', 'VH'))
L = [('base', 0, 'Base', 'Always on', {}),
     ('nav', 1, 'Nav', 'Hold either Space', {(3, 4): 'Space'}),
     ('sym', 2, 'Symbols', 'Hold Space, then the other Space, the left ⌘, Caps or Enter', {(3, 4): 'Space', (3, 8): 'Space'}),
     ('sys', 3, 'System + mouse', 'Hold the key between the Spaces, or tap it to lock System on (tap again to unlock)', {(3, 6): 'System'})]
def board(lid, n, title, how, held):
    out, ch = [], 0
    for x, y, w, h, r, rx, ry, (row, col) in keys:
        m, s, t, sh = label(km[n][row][col])
        if (row, col) in held: m, s, t, sh = held[(row, col)], 'held', 'held', ''
        c = CMP is not None and CMP[n][row][col] != km[n][row][col]; ch += c
        st = f'left:{(x-X0)/VW*100:.3f}%;top:{(y-Y0)/VH*100:.3f}%;width:{w/VW*100:.3f}%;height:{h/VH*100:.3f}%'
        out.append(f'<div class="k {t or "pass"}{" c" if c else ""}" id="{lid}-{row}-{col}" style="{st}" title="{lid} {row},{col}">'
                   f'{f"<i>{html.escape(sh)}</i>" if sh else ""}<b>{html.escape(m)}</b>{f"<small>{html.escape(s)}</small>" if s else ""}</div>')
    return (f'<section class=layer id="layer-{lid}"><h2>{title} <span>{how}{f" · {ch} changed" if CMP else ""}</span></h2>'
            f'<div class=scroll><div class=pw><div class=plate style="aspect-ratio:{VW}/{VH}">{"".join(out)}</div></div></div></section>')
TWEAKS = [('fn', 'No Fn key: the 1u key between the Spaces is System. Hold it for System while held, or tap it to lock System on so both Spaces click; tap again to unlock. (Our own firmware: the stock one needed 5 taps.) It no longer taps Enter. The bottom-right key stays Control.'),
 ('mods', 'Right Shift and the right Command, Option and Control are plain keys (no arrow mod-taps).'),
 ('rshift', 'No ⇧ on the right home row: the master puts it on ;, which this board doesn\'t have.'),
 ('punct', '; : \' " / ? are on Symbols only (B, C, G, H, U, comma), where the master has them.'),
 ('nav', 'Nav: + on Bksp and = on the right Option (the master\'s ; and / spots are missing). Backspace is the other Space.'),
 ('sym', 'Symbols: ^ on Bksp and ~ on Caps, as on the Agar Mini.'),
 ('arrows', 'System arrows: ↑ P, ← L, ↓ full stop, → Enter. Media on the right edge. Mouse as on every board: W A S D, wheel Q E / Z C, Spaces click, F J left, K right, G middle, speeds U I O (tap to set, or hold).'),
 ('fkeys', 'No F-keys: no number row to put them on, as on the Agar.')]
STATUS = 'On the board since 2026-12-19, on our own firmware since the same day (readback matched).' if json.load(open(SRC)).get('savedAt') else 'A proposal: nothing is written to the board yet.'
page = f'''<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>HIBI Chopper keymap</title>
<meta name="claude:search" content="A keymap proposal for a 40% keyboard, drawn as four keyboard layers (Base, Nav, Symbols, System with mouse keys) with every key as its own box. Keys changed from the old keymap have an orange outline, and a list of board-specific tweaks sits above. Like a keyboard layout chart or VIA keymap printout.">
<link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#f1efe9,#16181c);--ink:light-dark(#17191d,#eceae4);--mut:light-dark(#62656c,#a3a39d);--plate:#23262c;--cap:#f6f4ee;--mod:#cfcabe;--act:#dbe7f5;--acc:#e4572e;--line:light-dark(#d8d5cc,#33363c)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,system-ui,sans-serif;overflow-x:clip}}
.band{{padding:clamp(20px,3vw,40px) max(4vw,16px);max-width:1240px;margin:auto}}
h1,h2{{font-family:"Space Grotesk",Inter,sans-serif;line-height:1.1;margin:0}}h1{{font-size:clamp(30px,5vw,44px)}}h2{{font-size:20px;margin:28px 0 10px}}h2 span{{font:400 14px Inter,sans-serif;color:var(--mut);margin-left:8px}}
p.lead{{color:var(--mut);max-width:70ch}}ul{{padding-left:20px;max-width:80ch}}li{{margin:6px 0}}
.scroll{{overflow-x:auto}}.pw{{background:var(--plate);border-radius:14px;padding:8px;min-width:620px}}.plate{{position:relative}}
.k{{position:absolute;padding:3px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.k::before{{content:"";position:absolute;inset:3px;border-radius:7px;background:var(--cap);z-index:0}}
.k>*{{position:relative;z-index:1;color:#1b1d21}}.k b{{font-size:clamp(11px,1.4vw,16px);font-weight:600;line-height:1.1}}.k small{{font-size:10.5px;color:#555;line-height:1.1}}
.k i{{position:absolute;top:7px;left:10px;font-style:normal;font-size:11px;color:#777}}
.k.mod::before{{background:var(--mod)}}.k.act::before{{background:var(--act)}}.k.held::before{{background:var(--acc)}}.k.held>*{{color:#fff}}
.k.pass::before{{background:#2f3339}}.k.none::before{{background:transparent}}
.k.c::after{{content:"";position:absolute;inset:3px;border-radius:7px;border:2.5px solid var(--acc);z-index:2;pointer-events:none}}
.key{{display:flex;gap:16px;flex-wrap:wrap;color:var(--mut);font-size:14px;margin-top:8px}}.key span::before{{content:"";display:inline-block;width:14px;height:10px;border-radius:3px;margin-right:6px;vertical-align:-1px;background:var(--c)}}
</style></head><body><main class=band>
<h1>HIBI Chopper keymap</h1>
<p class=lead>The master keymap (Symbols branch, with the mouse layer) on the HIBI Chopper (wilba WT45-H1, 40%, split 2.25u / 1u / 2.75u space). {STATUS} Comment on any key or tweak.</p>
<h2>This board's own tweaks</h2><ul>{"".join(f'<li id="tweak-{i}">{html.escape(t)}</li>' for i, t in TWEAKS)}</ul>
<div class=key><span style="--c:#cfcabe">modifier or layer</span><span style="--c:#dbe7f5">action</span><span style="--c:#e4572e">held to reach this layer</span><span style="--c:#2f3339">passes through to the layer below</span><span style="--c:transparent;outline:2px solid #e4572e;border-radius:3px">changed from the old keymap</span></div>
{"".join(board(*l) for l in L)}
</main></body></html>'''
open(OUT, 'w').write(page); print('wrote', OUT)
