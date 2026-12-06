"""mc6502.py - Peter Jennings' MicroChess (docs/microchess/Microchess6502.txt) run as it is in tests/mos6502.py:
go(game) gives the original's move for the position of a python/mchess47ref.py Game (the side to move at the bottom,
as after MicroChess's E for black), without the opening book."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, 'python')]
import mos6502                                                   # noqa: E402
import mchess47ref as R                                          # noqa: E402

_ASM = None


def _asm():
    global _ASM
    if _ASM is None:
        _ASM = mos6502.asm(open(os.path.join(ROOT, 'docs', 'microchess', 'Microchess6502.txt')).read())
    return _ASM


def board_bytes(g):
    """BOARD and BK ($50-$6F) for the Game g: the side to move's 16 pieces, then the other's, in MicroChess squares
    (the side to move's view: turned for black, 0x77 - q); a piece taken $CC."""
    out = []
    for first in ((1, 17) if g.side > 0 else (17, 1)):
        for i in range(16):
            s = g.pl[first + i]
            if not s:
                out.append(0xCC)
            else:
                q = R.s2mc(s)
                out.append(q if g.side > 0 else 0x77 - q)
    return out


def go(g, steps=False):
    """(BESTP, BESTM as a mailbox square, BESTV) of the 6502 GO, or None when it resigns (MATE)."""
    code, mem, sym = _asm()
    c = mos6502.CPU(code, mem, sym)
    for i, v in enumerate(board_bytes(g)):
        c.m[0x50 + i] = v
    c.m[sym['OMOVE']] = 0xFF
    c.m[sym['SP2']] = 0xC8
    c.m[0x7F71] = 0x18                                           # the ACIA ready (the dots RETP prints)
    pc = c.run(sym['GO'], stop=(sym['MV2'],))
    if pc != sym['MV2']:
        return None
    q = c.m[sym['BESTM']]
    s = R.mc2s(q if g.side > 0 else 0x77 - q)
    r = (c.m[sym['BESTP']], s, c.m[sym['BESTV']])
    return (r, c.steps) if steps else r
