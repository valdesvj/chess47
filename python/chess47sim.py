"""chess47sim.py - run build/CHESS47.txt in the C47 simulator (c47sim.py, from Almanac 47 via Logic 47: the bitwise
commands) and turn its screens into pictures.
  run(keys)        the screens shown while CHESS47 waits for a key, and the simulator (its registers, matrices)
  board(c)         the board of the matrix BD as a list bd[0..120] (as chess47ref.Pos.bd)
  png(fn, pix)     a PNG of one screen (LCD colours, 3 pixels per C47 pixel)
  python3 python/chess47sim.py   writes the screens in docs/ and prints the step counts"""
import os, struct, sys, zlib
from decimal import Decimal as D

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import c47sim

PROG = os.environ.get('CHESS47_PROG') or os.path.join(ROOT, 'build', 'CHESS47.txt')
W, H = 400, 240
LCD_BG, LCD_ON = (199, 205, 186), (34, 38, 30)
UP, DOWN, LEFT, RIGHT, PICK, HAND, LEVEL, END, NEW, AUTO, CLOCK = 53, 73, 62, 64, 63, 85, 72, 82, 52, 54, 75
ARROWS = {'C47': (51, 61), 'R47': (61, 71)}           # ▲ ▼: the R47 has them one row lower (v0.12.2)
STEP_MS = 0.17                                   # ms a step on the C47 (Almanac 47's measure)


def typeahead(c):
    """The firmware keeps the last key pressed while a program runs (lblGtoXeq.c: the key poll every 128 ms) for the
    next KEY?; CHESS47 reads it with a KEY? that no PAUSE comes before (LBL :TIME3:: move now; after the C47's move:
    dropped, or 0 / - with a question; before CLOCK OFF?). Such a KEY? takes the next of c.typed (the keys pressed
    while the program runs; none by default), else it finds no key; the keys (c.keys, for the waits) and the frames
    stay as they are. The hook already in c.count (a test's) is called for every other step."""
    prev, held = getattr(c, 'count', None), []

    def hook(op, x):
        if held:
            c.keys, c.keyskip, c.frames = held.pop()
        if op == 'KEY?' and not c.lines[c.at - 1].startswith('PAUSE'):
            held.append((c.keys, getattr(c, 'keyskip', False), c.frames))
            typed = getattr(c, 'typed', None)
            c.keys, c.keyskip, c.frames = ([typed.pop(0)], False, []) if typed else ([], True, [])
            return
        if prev is not None:
            prev(op, x)
    c.count = hook


def run(ks, prog=PROG, stack=None, regs=None, maxsteps=10 ** 9, mats=None, mem=None, typed=None, datadir=None, model='C47'):
    """ks: the keys (None: no key at that KEY?); regs, mats: variables kept from an earlier run (the saved game);
    mem: the free RAM MEM gives (bytes; default a lot); typed: keys pressed while the program runs (typeahead);
    datadir: the calculator's DATA folder, where IMPORTr finds CHESS.d47 (None: no file); model: 'C47' or 'R47'
    (what VERS answers)"""
    c = c47sim.load([prog])
    c.model = model
    c.datadir = datadir
    if mem is not None:
        c.mem = mem
    c.s = [D(v) for v in (stack or (0, 0, 0, 0))]; c.pix = []; c.keys = list(ks); c.steps = 0
    c.typed = list(typed or [])
    c.at_steps = []
    if regs:
        c.reg.update(regs)
    if mats:
        c.mats.update(mats)

    class F(list):
        def append(self, f): c.at_steps.append(c.steps); super().append(f)
    c.frames = F()
    typeahead(c)
    try:
        c.run('CHESS47', maxsteps=maxsteps)
        c.ended = True
    except StopIteration:
        c.ended = False
    shots = [{(x, H - 1 - y) for y, x in f if 0 <= y < H and 0 <= x < W} for f in c.frames]
    return shots, c


def gh_row(m):
    """The moves of a game record GH (the matrix as lists): one row since v0.7.0, a column per ply (1-299) holding
    key x 100000 + move (column 300: the start's key); the move is the number MOD 100000 (also for the old record
    of two rows, moves in row 1, keys in row 2)."""
    return [int(v) % 100000 for v in m[0][:299]]


def gh(c):
    """The moves of the game record GH of the simulator c (gh_row)."""
    return gh_row(c.mats['GH'])


def board(c):
    m = c.mats['BB'][0]
    return [None] + [int(v) if float(v) == int(float(v)) else float(v) for v in m]


def png(fn, pix, scale=3, border=12):
    w, h = W * scale + 2 * border, H * scale + 2 * border
    buf = bytearray(bytes(LCD_BG) * (w * h))
    dot = bytes(LCD_ON) * scale
    for x, r in pix:
        for dy in range(scale):
            o = ((border + r * scale + dy) * w + border + x * scale) * 3
            buf[o:o + len(dot)] = dot
    raw = b''.join(b'\x00' + bytes(buf[y * w * 3:(y + 1) * w * 3]) for y in range(h))

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(fn, 'wb') as fh:
        fh.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                 + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def secs(steps):
    return steps * STEP_MS / 1000.0


if __name__ == '__main__':
    import time
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    # the pictures in the firmware's glyphs (firmware 00.109.06.00a1.RC1 or later): the text build, its board and figurines
    TEXT = os.path.join(ROOT, 'build', 'text', 'CHESS47.txt')
    t = time.time()
    shots, c = run([], prog=TEXT)
    print('start: %d steps (%.1f s on the C47), %.1f s here' % (c.steps, secs(c.steps), time.time() - t))
    png(os.path.join(ROOT, 'docs', 'CHESS47_start.png'), shots[-1])
    # your move e2-e4 (5 8 8 5), the C47's reply; then g1 picked (the square inverted)
    keys = [PICK, UP, UP, PICK, DOWN, DOWN, DOWN, RIGHT, RIGHT, PICK]
    shots, c = run(keys, prog=TEXT)
    png(os.path.join(ROOT, 'docs', 'CHESS47_play.png'), shots[-1])
    print('docs/CHESS47_play.png: e2-e4, the C47 %s, g1 picked; the reply %.0f s on the C47'
          % (c.reg.get('79'), secs(c.at_steps[4] - c.at_steps[3])))
    shots, c = run([HAND] * 8, prog=TEXT)
    png(os.path.join(ROOT, 'docs', 'CHESS47_game.png'), shots[-1])
    print('docs/CHESS47_game.png: the C47 against itself, 8 moves (%s)' % ' | '.join(
        x for x in (c.reg.get(str(r)) for r in range(77, 80)) if isinstance(x, str)))
    # level CRAZY (1 1), then the C47 against itself: random legal moves at once, the crazy face by the title
    shots, c = run([LEVEL, LEVEL] + [HAND] * 6, prog=TEXT)
    png(os.path.join(ROOT, 'docs', 'CHESS47_crazy.png'), shots[-1])
    print('docs/CHESS47_crazy.png: level CRAZY, the C47 against itself, 6 moves')
