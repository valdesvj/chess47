"""manual47.py - the screens of docs/MANUAL.md, made in the C47 simulator (python/chess47sim.py) from the keys, as you
would press them on the calculator. python3 tools/manual47.py writes docs/manual/*.png and prints what each shows."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'python'))
import chess47sim as S                                           # noqa: E402

OUT = os.path.join(ROOT, 'docs', 'manual')
DIV, TWO = 55, 74                                                # ÷ (Chess960), 3 (two players)


TEXT = os.path.join(ROOT, 'build', 'text', 'CHESS47.txt')     # the text build (the pieces as the firmware's glyphs only)


def shot(name, keys, what, prog=S.PROG):
    shots, c = S.run(keys, prog=prog)
    S.png(os.path.join(OUT, name + '.png'), shots[-1])
    hist = [x for x in (c.reg.get(str(r)) for r in range(73, 80)) if isinstance(x, str)]
    print('docs/manual/%s.png: %s (%s)' % (name, what, ' '.join(hist)))
    return c


def main():
    os.makedirs(OUT, exist_ok=True)
    U, D, L, R, P = S.UP, S.DOWN, S.LEFT, S.RIGHT, S.PICK
    shot('1_start', [], 'the start: white to move, the cursor on e2')
    shot('2_pick', [P], 'e2 picked: the piece shown inverted')
    shot('3_reply', [P, U, U, P, R, R, D, D, D, P], 'e2-e4, the C47 answers from its book; the knight g1 picked')
    shot('4_black', [S.HAND], '+ at the start: you play black, the board turned, the C47 opens')
    # two players: the fool's mate, f2-f3 e7-e5 g2-g4 Qd8-h4#
    shot('5_mate', [TWO, R, P, U, P, L, U, U, U, U, P, D, D, P, R, R, D, D, D, P, U, U, P,
                    L, L, L, U, U, U, U, P, R, R, R, R, D, D, D, D, P], 'two players: the fool\'s mate, CHECKMATE')
    shot('6_crazy', [S.LEVEL, S.LEVEL, P, U, U, P], 'level CRAZY (1 1): the face by the title')
    shot('7_ask960', [DIV, 72, 73], '÷ 1 2: the number of the Chess960 position asked')
    shot('9_letters', [65, P, U, U, P], '×: the pieces as the firmware\'s chess glyphs; e2-e4 and the C47\'s reply')
    shot('10_level5', [S.LEVEL, S.LEVEL, S.LEVEL], 'the key 1 three times: level 5 (level 3 with up to 9 minutes)')
    shot('11_text', [P, U, U, P], 'the text build (build/text/): e2-e4 and the C47\'s reply', TEXT)
    shot('12_kirk', [DIV, 72, 52, 82, 72, S.PICK, S.UP, S.UP, S.PICK], '÷ 1 7 0 1: the Kobayashi Maru (as chess47.pg5)')
    shot('8_960', [DIV, 72, 73, 74, D, R, P, R, P], '÷ 1 2 3: Chess960 No 123; 2 6 5 6 5: castling O-O, the king onto its rook')
    shot('13_clock', [S.CLOCK] * 5, '- five times: the time control 90+30 (1:30:00 each)')
    shot('14_clockoff', [P, U, U, P, S.CLOCK], 'e2-e4, the C47\'s reply, then -: CLOCK OFF? - AGAIN')


if __name__ == '__main__':
    main()
