"""Add the master mouse layer (../MOUSE.md) to the EC 60's System layer (hold Fn):
python3 build_mouse.py CURRENT.json OUT.json   (CURRENT.json: a dump of the board on the Symbols branch)

Same keys as the Waffling60's System layer. The EC 60 runs Cipulot's stock firmware (mouse keys built in), so this
is a VIA write, no flash; the speed keys are plain KC_ACL0-2, so they work only while held (no tap-to-set).
One 7U Space: it left-clicks while Fn is held (the master's two Space clicks need split Space)."""
import json, sys
CUR, OUT = sys.argv[1:3]
d = json.load(open(CUR)); sys_ = d['keymap'][3]
MS = {'Ms↑': 0xcd, 'Ms↓': 0xce, 'Ms←': 0xcf, 'Ms→': 0xd0, 'Btn1': 0xd1, 'Btn2': 0xd2, 'Btn3': 0xd3,
      'Wh↑': 0xd9, 'Wh↓': 0xda, 'Wh←': 0xdb, 'Wh→': 0xdc, 'Spd1': 0xdd, 'Spd2': 0xde, 'Spd4': 0xdf}
PUT = {(1, 1): 'Wh↑', (1, 2): 'Ms↑', (1, 3): 'Wh↓', (1, 7): 'Spd1', (1, 8): 'Spd2', (1, 9): 'Spd4',
       (2, 1): 'Ms←', (2, 2): 'Ms↓', (2, 3): 'Ms→', (2, 4): 'Btn1', (2, 5): 'Btn3', (2, 7): 'Btn1', (2, 8): 'Btn2',
       (3, 2): 'Wh←', (3, 4): 'Wh→', (4, 6): 'Btn1'}
for (r, c), name in PUT.items():
    assert sys_[r][c] == 0x0001, f'System {r},{c} is not empty: 0x{sys_[r][c]:04x}'
    sys_[r][c] = MS[name]
d.pop('savedAt', None)
json.dump(d, open(OUT, 'w'), indent=1)
print('wrote', OUT, len(PUT), 'keys')
