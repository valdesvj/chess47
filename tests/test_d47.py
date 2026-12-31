#!/usr/bin/env python3
"""test_d47.py - CHESS.d47 (v0.12.0): the tables PT KN SB OB loaded at the start with IMPORTr, in the simulator
(python/c47sim.py, IMPORTr as the firmware: tested against t47 in Almanac 47's tests/test_importr.py).
  1. build/CHESS.d47 holds the tables the program (build/CHESS47.txt) makes without it, and CHD, their check number
     (the program's own: the build writes both);
  2. with the file, the same games as without it, frame for frame, the same matrices and registers after them, and
     the start shorter; CHD deleted;
  3. a file of another version (its CHD not this one's, its tables changed) and the file of the first test (no CHD,
     CR in it): the same as without a file, the tables made again;
  4. the Free42 build: no IMPORTr.
    python3 tests/test_d47.py"""
import os, re, shutil, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'python'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import chess47sim as S
import build_chess47 as B

FAILS = []


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what)
    if not ok:
        FAILS.append(what)


def read_d47(path):
    L = open(path, encoding='utf-8').read().split('\n'); d = {}; i = 4
    while i < len(L) and L[i]:
        n, t = L[i], L[i + 1]
        if t == 'Rema':
            r, c = map(int, L[i + 2].split()); d[n] = [[int(v) for v in l.split('\t')] for l in L[i + 3:i + 3 + r]]
            i += 3 + r
        else:
            d[n] = int(L[i + 2]); i += 3
    return d


def folder(text):
    """A DATA folder holding CHESS.d47 = text."""
    d = tempfile.mkdtemp(prefix='d47')
    with open(os.path.join(d, 'CHESS.d47'), 'w', encoding='utf-8') as fh:
        fh.write(text)
    return d


def state(c):
    """The matrices and registers, without TK (the clock's start: TICKS, earlier with the file) and R43 (LBL :PSTALL:'s
    last piece, left at the start; the first move sets it)."""
    mats = {k: [[int(v) if v == int(v) else v for v in r] for r in m] for k, m in c.mats.items()}
    return mats, {k: v for k, v in c.reg.items() if k not in ('TK', '43')}


D47 = os.path.join(ROOT, 'build', 'CHESS.d47')
TEXT = open(D47, encoding='utf-8').read()
f = read_d47(D47)
GAMES = [('the start', []), ('e2-e4 and the reply', [S.PICK, S.UP, S.UP, S.PICK]),
         ('C47 vs C47, 4 plies', [S.HAND] * 4), ('7 after e2-e4: a new game', [S.PICK, S.UP, S.UP, S.PICK, S.NEW]),
         ('Chess960 No 1701 (Kirk)', [S.NEW, 55, 72, 52, 82, 72])]
good = folder(TEXT)
stale = folder(TEXT.replace('CHD\nReal\n%d' % f['CHD'], 'CHD\nReal\n%d' % (f['CHD'] + 1)).replace('\t106\t', '\t999\t', 1))
old = os.path.join(ROOT, 'tests', 'data', 'CHESS_v0110.d47')

for build in ('C47 / R47',):                    # v0.13.0: one C47 program (before: the text and the drawn builds)
    prog = os.path.join(ROOT, 'build', 'CHESS47.txt')
    lines = open(prog, encoding='utf-8').read().split('\n')
    print('== the %s program' % build)
    _, c = S.run([], prog=prog)
    check(all(state(c)[0][k] == f[k] for k in B.D47), '1: CHESS.d47 holds the tables %s it makes without the file'
          % ' '.join(B.D47))
    check(str(f['CHD']) in lines and lines.count('IMPORTr') == 1, '1: its CHD %d in the program, one IMPORTr' % f['CHD'])
    for what, keys in GAMES:
        s0, c0 = S.run(keys, prog=prog)
        s1, c1 = S.run(keys, prog=prog, datadir=good)
        check(s1 == s0 and state(c1) == state(c0) and 'CHD' not in c1.reg,
              '2: %s: the same frames (%d), matrices and registers with the file; CHD deleted' % (what, len(s0)))
        if what == 'the start':
            check(c1.steps < c0.steps, '2: the start %d steps with the file, %d without (about %.1f s less)'
                  % (c1.steps, c0.steps, S.secs(c0.steps - c1.steps)))
        if what in ('the start', 'e2-e4 and the reply'):
            for name, d in (('another version', stale), ('v0.11 test file (no CHD)', os.path.dirname(old))):
                if name.startswith('v0.11'):
                    d = folder(open(old, encoding='utf-8').read())
                s2, c2 = S.run(keys, prog=prog, datadir=d)
                check(s2 == s0 and state(c2) == state(c0),
                      '3: %s, a file of %s: the same as without a file, the tables made again' % (what, name))
f42 = open(os.path.join(ROOT, 'build', 'f42', 'CHESS47.txt'), encoding='utf-8').read().split('\n')
check('IMPORTr' not in f42 and "SF 'IGN1ER'" not in f42, '4: the Free42 build: no IMPORTr, no IGN1ER')
print('ALL OK' if not FAILS else '%d FAIL' % len(FAILS))
sys.exit(1 if FAILS else 0)
