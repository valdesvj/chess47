#!/usr/bin/env python3
"""mmatch47.py - MicroChess 47 against CHESS47: MCHESS47's engine in its 2.0 mode (python/mchess47ref.py, the same
moves as the calculator: tests/test_mchess47.py) against CHESS47's (python/chess47ref.py with its opening book, as
tools/elo47.py plays it), every move refereed by python-chess. The colours alternate; CHESS47 picks its book lines at
random (the seed), MicroChess plays its own book (the Giuoco Piano) while the game follows it. A game ends as the
rules say (mate, stalemate, threefold repetition, 50 moves, no mating material) or after --maxply plies (a draw).

Only 2.0: MicroChess 1976 plays by the KIM's rules (no en passant, no promotion, it resigns), which a referee of the
real rules cannot follow.

    python3 tools/mmatch47.py                       10 games, CHESS47 at level 2 -> docs/MCHESS47_MATCH.md
    python3 tools/mmatch47.py --games 10 --level 1 --seed 1 --out -"""
import argparse, os, random, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'python'), os.path.join(ROOT, 'tools')]
import chess                                                     # noqa: E402
import chess.pgn                                                 # noqa: E402
import mchess47ref as MC                                         # noqa: E402
import elo47                                                     # noqa: E402


def micro_move(g, b):
    """MicroChess's move (2.0) as a python-chess move, or None (it has no legal move)."""
    m = g.go()
    if m is None:
        return None, None
    n, to = m
    mv = elo47.to_move(b, g.pl[n] * 1000 + to)
    return mv, m


KINDS = [chess.KING, chess.QUEEN, chess.ROOK, chess.ROOK, chess.BISHOP, chess.BISHOP, chess.KNIGHT, chess.KNIGHT] + \
    [chess.PAWN] * 8


def same(g, b):
    """MicroChess's board (pieces, a promoted pawn a queen) is python-chess's."""
    for q in chess.SQUARES:
        n, p = g.bb[elo47.mb(q)], b.piece_at(q)
        if n == 0 or p is None:
            if n != 0 or p is not None:
                return False
            continue
        k = chess.QUEEN if n in g.prom else KINDS[(n - 1) % 16]
        if (n <= 16) != p.color or k != p.piece_type:
            return False
    return True


def game(i, level, maxply, rnd):
    micro_white = i % 2 == 0
    b, g, history = chess.Board(), MC.Game(1), []
    t = {True: 0.0, False: 0.0}
    while not b.is_game_over(claim_draw=True) and len(history) < maxply:
        micro = (b.turn == chess.WHITE) == micro_white
        t0 = time.time()
        if micro:
            mv, m = micro_move(g, b)
            if mv is None or mv not in b.legal_moves:
                raise RuntimeError('game %d: MicroChess %s is not legal in %s' % (i + 1, m, b.fen()))
            g.play(*m)
        else:
            m = elo47.chess47_move(b, history, level, rnd)
            mv = elo47.to_move(b, m)
            if mv not in b.legal_moves:
                raise RuntimeError('game %d: CHESS47 %s is not legal in %s' % (i + 1, m, b.fen()))
            g.play(g.bb[elo47.mb(mv.from_square)], elo47.mb(mv.to_square))
        t[micro] += time.time() - t0
        history.append(elo47.mb(mv.from_square) * 1000 + elo47.mb(mv.to_square))
        b.push(mv)
        if not same(g, b):
            raise RuntimeError('game %d: the boards differ after %s: %s' % (i + 1, mv, b.fen()))
    if b.is_game_over(claim_draw=True):
        res = b.result(claim_draw=True)
        why = b.outcome(claim_draw=True).termination.name.lower().replace('_', ' ')
    else:
        res, why = '1/2-1/2', '%d plies' % maxply
    micro_score = {'1-0': 1.0, '0-1': 0.0}.get(res, 0.5)
    if not micro_white:
        micro_score = 1.0 - micro_score
    pg = chess.pgn.Game.from_board(b)
    pg.headers['White'] = 'MicroChess 47 2.0' if micro_white else 'CHESS47 level %d' % level
    pg.headers['Black'] = 'CHESS47 level %d' % level if micro_white else 'MicroChess 47 2.0'
    pg.headers['Result'] = res
    pg.headers['Round'] = str(i + 1)
    return micro_white, res, why, len(history), micro_score, pg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--games', type=int, default=10)
    ap.add_argument('--level', type=int, default=2)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--maxply', type=int, default=200)
    ap.add_argument('--out', default=os.path.join(ROOT, 'docs', 'MCHESS47_MATCH.md'))
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    rows, pgns, total = [], [], 0.0
    for i in range(a.games):
        mw, res, why, plies, sc, pg = game(i, a.level, a.maxply, rnd)
        total += sc
        rows.append('| %d | %s | %s | %s | %d | %s |' % (i + 1, 'MicroChess' if mw else 'CHESS47',
                                                       'CHESS47' if mw else 'MicroChess', res, plies, why))
        pgns.append(str(pg))
        print(rows[-1], flush=True)
    out = ['# MicroChess 47 (2.0) against CHESS47 (level %d)' % a.level, '',
           '`python3 tools/mmatch47.py --games %d --level %d --seed %d`: the engines\' twins (the same moves as the '
           'calculator), every move refereed by python-chess. **MicroChess 47: %s / %d.**'
           % (a.games, a.level, a.seed, ('%g' % total), a.games), '',
           '| game | white | black | result | plies | end |', '|---|---|---|---|---|---|'] + rows + \
          ['', '## The games', '', '```'] + pgns + ['```', '']
    if a.out == '-':
        print('\n'.join(out))
    else:
        open(a.out, 'w', encoding='utf-8').write('\n'.join(out))
        print('MicroChess %g / %d -> %s' % (total, a.games, a.out))


if __name__ == '__main__':
    main()
