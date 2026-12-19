"""Corne: the master mouse layer (../MOUSE.md, 2026-12-17) on top of a board dump.
usage: python3 tools/build_mouse.py DUMP.json OUT.json
- Mouse (layer 4) is also held on the right outer home key (tap Enter; it held Hyper, which stays on G H and Esc),
  so both thumbs are free to click. The right outer thumb keeps Enter / hold Mouse as well.
- On Mouse: left Space thumb = left click, right Space thumb = right click; G middle, J left, K right; L passes through.
  Pointer E S D F, wheel W R / X V, speeds U I O stay."""
import json, sys
d = json.load(open(sys.argv[1])); k = d['keymap']
assert k[0][5][0] == 0x2f28, 'right outer home key is not Enter/Hyper'
k[0][5][0] = 0x4428                 # LT(4, KC_ENT)
k[4][3][5] = 0xd1                   # left Space thumb: left click
k[4][7][5] = 0xd2                   # right Space thumb: right click
k[4][1][5] = 0xd3                   # G: middle click
k[4][5][4] = 0xd1                   # J: left click (already)
k[4][5][3] = 0xd2                   # K: right click (already)
k[4][5][2] = 0x01                   # L: passes through
json.dump(d, open(sys.argv[2], 'w'), indent=1)
print('wrote', sys.argv[2])
