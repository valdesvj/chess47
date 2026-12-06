"""mchess47sim.py - run build/MCHESS47.txt in the C47 simulator (c47sim.py) as chess47sim.py runs CHESS47.
  run(keys)     the screens shown while MCHESS47 waits for a key, and the simulator (its registers, matrices)
  board(c)      the pieces' numbers on the mailbox (as mchess47ref.Game.bb)
  python3 python/mchess47sim.py   writes docs/MCHESS47_*.png and prints the step counts"""
import os, sys
from decimal import Decimal as D

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import c47sim                                                    # noqa: E402
import chess47sim as S                                           # noqa: E402

PROG = os.environ.get('MCHESS47_PROG') or os.path.join(ROOT, 'build', 'MCHESS47.txt')
UP, DOWN, LEFT, RIGHT, PICK, HAND, MODE, END, NEW, AUTO, TWO = 53, 73, 62, 64, 63, 85, 72, 82, 52, 54, 74


def run(ks, prog=PROG, stack=None, regs=None, maxsteps=10 ** 9, mats=None, label='MCHESS47'):
    c = c47sim.load([prog])
    c.s = [D(v) for v in (stack or (0, 0, 0, 0))]; c.pix = []; c.keys = list(ks); c.steps = 0
    c.typed = []
    c.at_steps = []
    if regs:
        c.reg.update(regs)
    if mats:
        c.mats.update(mats)

    class F(list):
        def append(self, f): c.at_steps.append(c.steps); super().append(f)
    c.frames = F()
    S.typeahead(c)
    try:
        c.run(label, maxsteps=maxsteps)
        c.ended = True
    except StopIteration:
        c.ended = False
    shots = [{(x, S.H - 1 - y) for y, x in f if 0 <= y < S.H and 0 <= x < S.W} for f in c.frames]
    return shots, c


def board(c):
    m = c.mats['BB'][0]
    return [None] + [int(v) for v in m]


if __name__ == '__main__':
    import time
    t = time.time()
    shots, c = run([])
    print('start: %d steps (%.1f s on the C47), %.1f s here' % (c.steps, S.secs(c.steps), time.time() - t))
    S.png(os.path.join(ROOT, 'docs', 'MCHESS47_start.png'), shots[-1])
    t = time.time()
    shots, c = run([HAND])
    print('the C47 plays white (+): %d steps (%.1f s on the C47), %.1f s here; %s, LED %s'
          % (c.steps, S.secs(c.at_steps[-1] - c.at_steps[-2]), time.time() - t, c.reg.get('93'), c.reg.get('LED')))
    S.png(os.path.join(ROOT, 'docs', 'MCHESS47_play.png'), shots[-1])
