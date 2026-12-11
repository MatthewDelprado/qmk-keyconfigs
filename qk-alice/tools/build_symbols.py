"""Build the Symbols branch of the master keymap for the QK Alice Duo as a VIA target:
python3 build_symbols.py ALICE_DUMP.json NEO_ERGO_SYMBOLS.json OUT.json

The Alice Duo (USB 0x4F57:0x4110, plain VIA protocol 12, 5x16 matrix, 4 layers, layout options 11) is the same Alice
layout as the Neo Ergo, whose Symbols branch is on the board since 2026-11-29. Built before the Alice's VIA definition
turned up (backup/qk-alice-duo-via-definition.json, checked afterwards: every physical key matched), so keys are matched by what the Alice's own Base layer has on them (its old keymap already had the master's home row
mods), and each Alice key takes the Neo Ergo's Nav, Symbols and System keys for the same key.

Base changes from the Alice's old keymap: Esc instead of Grave Escape top left, Hyper on G and H, both Space halves
tap Space and hold Nav (on Nav the other half taps Backspace and holds Symbols), the left column's ⏯ also holds System.
Kept as they were: left column Vol+, Vol−, ⏭; Fn right of Right Shift (now System); bottom row ⌃ ⌥ ⌘ and the two
volume keys left of Space, ⌘ ⌥ ↓ ⌃ right of Space; the keys with no Neo Ergo match (Mute, two Qwertykeys keys and
NUBS) keep Base only and pass through on the other layers."""
import json, sys, copy
ALICE, NEO, OUT = sys.argv[1:4]
a = json.load(open(ALICE)); n = json.load(open(NEO))
A, N = a['keymap'], n['keymap']
T = 0x0001
NAV, SYM, SYS = 1, 2, 3
def lt(layer, kc): return 0x4000 | layer << 8 | kc

# Explicit matches (Alice (r, c) -> Neo Ergo (r, c)) where the Base keycodes differ.
manual = {(0, 1): (0, 0),                      # Esc (Grave Escape on the Alice)
          (0, 0): (1, 0), (1, 0): (2, 0),      # left column Vol+, Vol−
          (2, 0): (3, 0),                      # left column ⏯ / hold System
          (4, 6): (4, 6), (4, 8): (4, 7),      # Space halves
          (4, 3): (4, 3), (4, 11): (4, 10),    # ⌘ left and right of Space
          (4, 13): (4, 12), (4, 15): (4, 14)}  # right ⌥ and ⌃ (← and → on the Neo Ergo)
skip = {(4, 4), (4, 5)}                        # volume keys left of Space: Base only
nb = N[0]
def tap(kc): return kc & 0xff if (kc & 0xf000) in (0x2000, 0x4000) else kc
by_full, by_tap = {}, {}
for r in range(5):
    for c in range(15):
        kc = nb[r][c]
        if kc in (0, 1): continue
        by_full.setdefault(kc, (r, c)); by_tap.setdefault(tap(kc), (r, c))
match = {}
for r in range(5):
    for c in range(16):
        kc = A[0][r][c]
        if kc == 0: continue
        if (r, c) in skip: continue
        if (r, c) in manual: match[(r, c)] = manual[(r, c)]
        elif kc in by_full: match[(r, c)] = by_full[kc]
        elif tap(kc) in by_tap and tap(kc) not in (0xa9, 0xaa, 0xae, 0xab, 0xe7): match[(r, c)] = by_tap[tap(kc)]

out = copy.deepcopy(a)
km = [[row[:] for row in layer] for layer in A]
for (r, c), (nr, nc) in match.items():
    for l in (1, 2, 3): km[l][r][c] = N[l][nr][nc]
for r in range(5):
    for c in range(16):
        if A[0][r][c] and (r, c) not in match:
            for l in (1, 2, 3): km[l][r][c] = T
# Base: the master's own keys where the Alice had something else.
base = km[0]
base[0][1] = 0x29                              # Esc
base[2][6], base[2][9] = 0x2f0a, 0x2f0b        # Hyper G, Hyper H
base[4][6] = base[4][8] = lt(NAV, 0x2c)        # Space / Nav, both halves
base[2][0] = lt(SYS, 0xae)                     # ⏯ / System
base[3][15] = 0x5220 | SYS                     # Fn -> System
km[SYS][4][6] = km[SYS][4][8] = 0x7e0d          # Fn + either Space: Qwertykeys' Info (types the status, battery included), as before
out['keymap'] = km
out.pop('savedAt', None)
out['note'] = 'Symbols-branch master target for the QK Alice Duo: 0 Base, 1 Nav, 2 Symbols, 3 System (from the Neo Ergo); macros kept'
json.dump(out, open(OUT, 'w'), indent=1)
unmatched = [(r, c, hex(A[0][r][c])) for r in range(5) for c in range(16) if A[0][r][c] and (r, c) not in match]
print('wrote', OUT, '| matched', len(match), '| no match (pass through):', unmatched)
