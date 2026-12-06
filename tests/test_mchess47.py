#!/usr/bin/env python3
"""test_mchess47.py - MCHESS47 (MicroChess 47, experimental):

  1. the reference against the original: python/mchess47ref.py's GO (1976) against Peter Jennings' 6502 MicroChess
     (docs/microchess/Microchess6502.txt run in tests/mos6502.py): the same move and value (BESTP BESTM BESTV), or
     both resign, in positions of games (half its own moves, half random ones)
  2. 2.0's rules against python-chess: the legal moves of each position of random games (promotion to a queen only)
  3. the program against the reference: build/MCHESS47.txt's :GO: in the simulator (a test copy with LBL "TGO")
     for positions of games in both modes: the same move and value
  4. the keys: the start screen, the opening (the C47 plays white: e2-e4 from the book), your move with the keys and
     the C47's reply as the reference's; 2.0: a move into check refused, castling with the keys
      python3 tests/test_mchess47.py [n]     (n: games for 1 and 3, default 2)"""
import os, random, re, sys, tempfile
from decimal import Decimal as D
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, 'python'), os.path.join(ROOT, 'tools')]
import mc6502                                                    # noqa: E402
import mchess47ref as R                                          # noqa: E402
import mchess47sim as M                                          # noqa: E402
import build_mchess47                                            # noqa: E402
FAIL = []


def check(cond, what):
    print('  %s  %s' % ('ok  ' if cond else 'FAIL', what))
    if not cond:
        FAIL.append(what)


def games(n, mode, seed, plies=40):
    """Positions (copies of R.Game) of n games: each ply the reference's move or (half the time) a random one."""
    import copy
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        g = R.Game(mode)
        g.omove = -1
        for _ in range(plies):
            if g.over():
                break
            out.append(copy.deepcopy(g))
            mv = g.moves()
            if not mv:
                break
            m = g.go() if rnd.random() < 0.5 else None
            if m is None:
                m = rnd.choice(mv)
            g.play(*m)
    return out


def uci(s):
    return R.name(s)


def labels():
    txt = open(os.path.join(ROOT, 'listings', 'MCHESS47_labels.txt'), encoding='utf-8').read()
    return {m.group(1): m.group(2) for m in re.finditer(r':(\w+):\s+(\d\d)', txt)}


def test_copy():
    lab = labels()
    P = [ln for ln in open(M.PROG, encoding='utf-8').read().split('\n') if ln]
    assert P[-1] == 'END'
    P = P[:-1] + ['LBL "TGO"', 'XEQ %s' % lab['GO'], 'RTN', 'END']
    fn = os.path.join(tempfile.mkdtemp(), 'MCHESS47T.txt')
    open(fn, 'w', encoding='utf-8').write('\n'.join(P) + '\n')
    return fn


def setpos(c, g):
    c.mats['BB'][0] = [D(v) for v in g.bb[1:]] + [D(v) for v in g.pl[1:]] + [D(v) for v in R.M[1:]]
    c.reg['20'], c.reg['21'], c.reg['22'], c.reg['23'] = D(g.side), D(g.ep), D(g.rights), D(g.mode)
    c.reg['48'], c.reg['49'] = D(g.omove), D(g.dis3)
    c.reg['50'] = D(sum(2 ** (n - 1) for n in g.prom))
    c.cur = 'BB'


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    build_mchess47.build()

    print('== 1. the reference against the 6502 MicroChess (1976)')
    pos = games(n, 0, 47, plies=24)
    bad = 0
    for g in pos:
        o = mc6502.go(g)
        g2 = __import__('copy').deepcopy(g)
        m = g2.go()
        mine = None if m is None else (g2.bestp, g2.bestm, g2.bestv)
        if o != mine:
            bad += 1
            print('     DIFF', o, mine)
    check(bad == 0, '%d positions: the same move and value as the 6502 (or both resign)' % len(pos))

    print('== 2. 2.0\'s rules against python-chess')
    import chess
    rnd = random.Random(7)
    npos = bad = 0
    for _ in range(12):
        g, b = R.Game(1), chess.Board()
        for _ in range(120):
            mine = sorted(uci(g.pl[nn]) + uci(t) for nn, t in g.moves())
            want = sorted({m.uci()[:4] for m in b.legal_moves})
            npos += 1
            if mine != want:
                bad += 1
                print('     DIFF', b.fen(), set(mine) ^ set(want))
                break
            if not want:
                check((g.over() == 'CHECKMATE') == b.is_checkmate(), 'the end: %s' % g.over())
                break
            u = rnd.choice(want)
            g.play(g.bb[R.sq(u[:2])], R.sq(u[2:4]))
            mv = chess.Move.from_uci(u + ('q' if b.piece_type_at(chess.parse_square(u[:2])) == chess.PAWN
                                          and u[3] in '18' else ''))
            b.push(mv)
    check(bad == 0, '%d positions of 12 random games: the same legal moves' % npos)

    print('== 3. :GO: in the simulator against the reference')
    prog = test_copy()
    for mode in (0, 1):
        pos = games(n, mode, 11 + mode, plies=16)
        bad = 0
        steps = []
        for g in pos:
            shots, c = M.run([], prog=prog)
            setpos(c, g)
            s0 = c.steps
            c.run('TGO', maxsteps=10 ** 9)
            steps.append(c.steps - s0)
            got = (int(c.s[0]), int(c.reg['45']), int(c.reg['47']), int(c.reg['46']))
            m = g.go()
            want = (0 if m is None else 1, g.bestp, g.bestm, g.bestv)
            if got[0] == 0 and want[0] == 0:
                continue
            if got != want:
                bad += 1
                print('     DIFF', got, want)
        check(bad == 0, '%s: %d positions, the same move and value; %d steps a move at most (%.0f s on the C47), '
              '%.0f on average' % (('1976', '2.0')[mode], len(pos), max(steps), M.S.secs(max(steps)),
                                   sum(steps) / len(steps)))

    print('== 4. the keys')
    shots, c = M.run([])
    check(c.reg.get('93') in (None, D(0)) and int(c.reg['23']) == 0, 'the start: 1976, no move yet')
    shots, c = M.run([M.HAND])
    check(str(c.reg.get('93')) == '1. e2-e4' and str(c.reg.get('LED')).strip() == '0F 13 33',
          'the C47 plays white: 1. e2-e4 from the book, LED 0F 13 33')
    shots, c = M.run([M.PICK, M.UP, M.UP, M.PICK])
    g = R.Game(0)
    g.play(16, 56)
    m = g.go()
    want = '1... %s-%s' % (R.name(g.pl[m[0]]), R.name(m[1]))
    check(str(c.reg.get('93')) == want, 'you e2-e4 (5 8 8 5), the C47 %s (the reference: %s)'
          % (c.reg.get('93'), want))
    shots, c = M.run([M.MODE])
    check(int(c.reg['23']) == 1, '1: the mode 2.0')
    # two players (no replies): your moves by the keys, the cursor from e2 (it stays on the square played)
    def keys(moves, start='e2'):
        out, cur = [], R.sq(start)
        for mv in moves:
            for a in (R.sq(mv[:2]), R.sq(mv[2:])):
                d = a - cur
                df, dr = (d + 5) % 10 - 5, (d - ((d + 5) % 10 - 5)) // 10
                out += [M.UP] * dr + [M.DOWN] * -dr + [M.RIGHT] * df + [M.LEFT] * -df + [M.PICK]
                cur = a
        return out

    def bb(c, nm):
        return int(c.mats['BB'][0][R.sq(nm) - 1])
    shots, c = M.run([M.TWO] + keys(['e2e5']))
    check(bb(c, 'e5') == 16 and bb(c, 'e2') == 0, '1976: e2-e5 played (your moves are not checked)')
    shots, c = M.run([M.MODE, M.TWO] + keys(['e2e5']))
    check(bb(c, 'e2') == 16 and bb(c, 'e5') == 0 and int(c.reg['20']) == 1, '2.0: e2-e5 refused')
    shots, c = M.run([M.MODE, M.TWO] + keys(['e2e4', 'e7e5', 'f1b5', 'd7d6']))
    check(bb(c, 'd7') == 31 and bb(c, 'd6') == 0 and int(c.reg['20']) == -1,
          '2.0: d7-d6 refused (pinned by the bishop on b5)')
    shots, c = M.run([M.MODE, M.TWO] + keys(['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6', 'e1g1']))
    check(bb(c, 'g1') == 1 and bb(c, 'f1') == 3 and bb(c, 'h1') == 0, '2.0: castling e1-g1, the rook to f1')
    shots, c = M.run([M.TWO] + keys(['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6', 'e1g1']))
    check(bb(c, 'g1') == 1 and bb(c, 'f1') == 3, '1976: the king two squares, the rook along')
    print()
    print('FAILED: %d' % len(FAIL) if FAIL else 'all ok')
    return 1 if FAIL else 0


if __name__ == '__main__':
    sys.exit(main())
