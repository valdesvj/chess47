"""layout.py - the screen of CHESS47: the board's place, the piece glyphs, the texts. The build (tools/build_chess47.py)
writes the glyph words into the marker line REM ==== GLYPHS of programs_rem/CHESS47.txt; mock() draws the board as the
program should (the reference picture of the tests).

Screen 400 x 240, row 0 = the bottom (as the C47's AGRAPH and ATEXT). The board: 8 x 8 squares of 24 x 24 pixels,
a1 at the bottom left, its corner at x 12, row 20 (BX, BY). A square's column j (1-24, left to right) is one AGRAPH
word of 24 bits (WSIZE 24), bit i = row BY + 24 r + i (i 0 the bottom row of the square).
The glyphs (18 x 20, in the columns 4-21 and the rows 0-19 of the square), from the silhouettes S below:
  S  the silhouette: a black piece
  O  the outline: S without the pixels whose four neighbours are all in S (a white piece: white inside)
  M  S grown by one pixel: cleared on a dark square, so the piece stands out of the dither
A light square: the glyph word as it is (O, S or nothing). A dark square (a1, the colour of (file + rank) even): the
dither D (a checkerboard of dots: 0x555555 in the odd columns j, 0xAAAAAA in the even ones), AND NOT M, OR the glyph:
worked out by the program with the 64-bit bitwise commands (its INIT), so only O, S and M are stored."""
BX, BY, SQ = 12, 20, 24
GW, GH, GX, GY = 18, 20, 3, 0           # glyph size; its first column (0-based) and bottom row in the square

PIECES = {
    1: """
..................
..................
..................
........##........
.......####.......
.......####.......
........##........
......######......
.......####.......
.......####.......
.......####.......
......######......
.....########.....
....##########....
....##########....
..................
..................
..................
..................
..................""",
    2: """
..................
.......#..#.......
......########....
.....##########...
....###########...
...########.####..
...#######...###..
..#######.....##..
..#############...
...###...######...
.........######...
........#######...
.......########...
......#########...
.....##########...
....############..
....############..
..................
..................
..................""",
    3: """
..................
........##........
........##........
.......####.......
......##..##......
.....###..###.....
.....##....##.....
.....###..###.....
......######......
.......####.......
.......####.......
......######......
.....########.....
....##########....
....##########....
..................
..................
..................
..................
..................""",
    4: """
..................
...###.####.###...
...###.####.###...
...############...
....##########....
.....########.....
.....########.....
.....########.....
.....########.....
.....########.....
.....########.....
....##########....
...############...
...############...
...############...
..................
..................
..................
..................
..................""",
    5: """
..#.....##.....#..
..##...####...##..
...##..####..##...
...###.####.###...
...############...
....##########....
....##########....
.....########.....
.....########.....
......######......
.....########.....
....##########....
...############...
...############...
...############...
..................
..................
..................
..................
..................""",
    6: """
........##........
......######......
........##........
..####..##..####..
.######.##.######.
.################.
.################.
..##############..
...############...
....##########....
.....########.....
.....########.....
....##########....
...############...
...############...
..................
..................
..................
..................
.................."""}


# the CRAZY level's face (20 x 20): spiral eyes, the tongue out; drawn at FACE_X, FACE_Y (its bottom row) by the
# marker REM ==== FACE (one AGRAPH word a column, bit 0 the bottom row)
FACE_X, FACE_Y = 330, 214
FACE = """
......########......
....##........##....
...#............#...
..#..............#..
.#...###....###...#.
.#..#...#..#...#..#.
#...#.#.#..#.#.#...#
#...#.###..#.###...#
#...#......#.......#
#....####...####...#
#..................#
#..................#
#...############...#
#....#........#....#
.#....#..##..#....#.
.#.....###..##....#.
..#.......##.....#..
...#............#...
....##........##....
......########......"""


def face_words():
    rows = FACE.strip('\n').split('\n')
    assert len(rows) == 20 and all(len(r) == 20 for r in rows)
    return [sum(1 << (19 - y) for y in range(20) if rows[y][x] == '#') for x in range(20)]


def face_steps():
    """The steps of the marker REM ==== FACE: each column word into R99 (SINT), AGRAPH at x R30, row R31."""
    out = []
    for w in face_words():
        out += [str(w), 'SINT', 'STO 99', 'DROP', 'RCL 31', 'RCL 30', 'AGRAPH 99', 'STO 30']
    return out


def bitmap(t):
    rows = [r for r in PIECES[t].strip('\n').split('\n')]
    assert len(rows) == GH and all(len(r) == GW for r in rows), t
    return {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '#'}   # y 0 = the top row


def shapes(t):
    S = bitmap(t)
    O = {(x, y) for x, y in S if not all(n in S for n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))}
    M = {(x + dx, y + dy) for x, y in S for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    return O, S, M


def words(cells):
    """The 24 column words of a square for a set of glyph cells (x 0-17, y 0-19 from the top)."""
    out = [0] * SQ
    for x, y in cells:
        out[GX + x] |= 1 << (GY + GH - 1 - y)
    return out


DITHER = (0x555555, 0xAAAAAA)          # the columns j = 1, 3, ... and j = 2, 4, ...
FULL, EDGE = (1 << SQ) - 1, 3 | 3 << (SQ - 2)


def square_words(p, dark):
    """The 24 words drawn for piece p (-6 .. 6) on a light or dark square."""
    if p == 0:
        g, m = [0] * SQ, [0] * SQ
    else:
        O, S, M = (words(c) for c in shapes(abs(p)))
        g, m = (O if p > 0 else S), M
    if not dark:
        return g
    return [(DITHER[j % 2] & ~m[j] & FULL) | g[j] for j in range(SQ)]


def glyph_steps():
    """The steps of the marker REM ==== GLYPHS: the words O, S, M of each piece into the matrix GL (INDEX "GL" set):
    row 7 + t the outline O (a white piece), row 7 - t the silhouette S (a black piece), row 26 + t the mask M; only the
    columns 4-21 (STOIJ to column 4, then 18 STOSEQ)."""
    out = []
    for t in range(1, 7):
        for row, w in zip((7 + t, 7 - t, 26 + t), (words(c) for c in shapes(t))):
            out += [str(row), '4', 'STOIJ', 'DROP', 'DROP']
            for v in w[GX:GX + GW]:
                out += [str(v), 'STOSEQ', 'DROP']
    return out


def mock(board):
    """The pixels of the board for a position (board[s] as chess47ref.Pos.bd), as the program draws it."""
    pix = set()
    for r in range(8):
        for f in range(8):
            s = 10 * (r + 2) + f + 2
            ws = square_words(board[s], (f + r) % 2 == 0)
            for j, w in enumerate(ws):
                for i in range(SQ):
                    if w >> i & 1:
                        pix.add((BX + SQ * f + j, BY + SQ * r + i))
    return pix


LETTERS = ' PNBRQK'                     # the Free42 build's pieces as letters (the key ×, CHF 1): white capitals, black lower case
LX, LY = 7, 2                           # the letter's 20-row box in the square: its first column and bottom row


def mock_letters(board, picked=0):
    """The pixels of the board with the pieces as letters of the firmware's standard font (stdfont.py), as the Free42
    build's LBL :DRAWSQ: draws them with CHF 1 (the C47's: mock_glyphs): the empty square, the letter's pixels moved 1 pixel in the 8 directions cleared (GRMOD 2: a
    halo on a dark square), then the letter (GRMOD 0). The square picked: all black, the letter flipped onto it
    (GRMOD 3: white on black)."""
    from stdfont import STD
    pix = mock([0 if 22 <= s <= 99 and v != 8 else v for s, v in enumerate(board)])
    for r in range(8):
        for f in range(8):
            s = 10 * (r + 2) + f + 2
            p = board[s]
            x0, y0 = BX + SQ * f, BY + SQ * r
            if s == picked:
                pix |= {(x0 + j, y0 + i) for j in range(SQ) for i in range(SQ)}
            if not p:
                continue
            ch = LETTERS[abs(p)] if p > 0 else LETTERS[abs(p)].lower()
            cb, cg, ca, ra, rg, rb, rows = STD[ord(ch)]
            on = {(x0 + LX + cb + c, y0 + LY + rb + rg - 1 - i) for i, v in enumerate(rows) for c in range(cg)
                  if v >> (cg - 1 - c) & 1}
            if s == picked:
                pix ^= on
            else:
                pix -= {(x + dx, y + dy) for x, y in on for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
                pix |= on
    return pix


PX, PY = 3, 1                           # the piece glyph (GRFNT 31, the key ×, CHF 1) in the square: its column and row


def _glyph(u, x0, y0, dx=0, dy=0):
    """The pixels of the character u (GRFNT 31, numfont.py) drawn in the square whose corner is x0, y0."""
    from numfont import NUM
    adv, gx, gy, w, rows = NUM[31][0xA000 + u - 0x2000]
    return {(x0 + PX + gx + c + dx, y0 + PY + gy + len(rows) - 1 - i + dy) for i, v in enumerate(rows)
            for c in range(w) if v >> (w - 1 - c) & 1}


def glyph_at(p, f, r):
    """The pixels of the glyph of the piece p (+ white, - black) on the square of file f, rank r (0-7)."""
    return _glyph(0x2654 + 6 - abs(p) + (6 if p < 0 else 0), BX + SQ * f, BY + SQ * r)


def mock_glyphs(board, picked=0, cursor=0):
    """The pixels of the board with the pieces as the firmware's glyphs (GRFNT 31, numfont.py: U+2654-U+265F), as
    LBL :DRAWSQ: draws them with CHF 1: the empty square; on a dark square the black twin moved 1 pixel in the 4
    directions cleared (GRMOD 2: a halo, a white piece emptied), under the cursor the twin in place only; then the
    glyph (GRMOD 0). The square picked: all black, the glyph flipped onto it (GRMOD 3: white on black)."""
    pix = mock([0 if 22 <= s <= 99 and v != 8 else v for s, v in enumerate(board)])
    at = _glyph
    for r in range(8):
        for f in range(8):
            s = 10 * (r + 2) + f + 2
            p = board[s]
            x0, y0 = BX + SQ * f, BY + SQ * r
            if s == picked:
                pix |= {(x0 + j, y0 + i) for j in range(SQ) for i in range(SQ)}
            if not p:
                continue
            on = glyph_at(p, f, r)
            twin = 0x265A + 6 - abs(p)
            if s == picked:
                pix ^= on
                continue
            if (f + r) % 2 == 0:
                for dx, dy in (((0, 0),) if s == cursor else ((0, -1), (-1, 0), (1, 0), (0, 1))):
                    pix -= at(twin, x0, y0, dx, dy)
            pix |= on
    return pix


if __name__ == '__main__':
    for t in range(1, 7):
        O, S, M = shapes(t)
        print(t, len(O), len(S), len(M))
    print(len(glyph_steps()), 'steps')


# The game's matrices (v0.8.0: BD split; the firmware copies the whole indexed matrix at every element command, so
# small matrices are fast: LOCT47 v0.2, docs/DEVOPT.md). MATS: name -> (rows, columns). BB the board (the 10 x 12
# mailbox, indexed by default), CML the move lists (rows 1-3: the root, the replies, the moves played), CST the state
# (columns 1-20; v0.10.2: 19 20 level 2's mate test), PT white's values (row |p| + PT, the empty piece row 1 of zeros; column s - PC for the squares 22-99;
# black's: white's turned round, CHESS47's macros :PTW: :PTX:), UN the undo data (row: the ply), CKN the knights' masks,
# SB the square bits, CR the masks of the castling rights (column: the square). The constants @NAME (BD, the rows and
# offsets) and @XR @XC (the sizes) are filled in by tools/build_chess47.py.
MATS = {'BB': (1, 120), 'CML': (3, 120), 'CST': (1, 20), 'PT': (7, 78), 'UN': (3, 6), 'CKN': (1, 120), 'SB': (1, 120),
        'CR': (1, 120)}
# v0.7.0: one matrix BD 14 x 120 (row 1 the board, 2-4 CML, 5 CST, 6-11 PT and UN, 12-14 CKN SB CR).
BD = {'CST': 1, 'PT': 1, 'UN': 0, 'CKN': 1, 'SB': 1, 'CR': 1, 'PC': 21, 'PM': 39.5, 'PX': 79}
BD['UNP'] = BD['UN'] + 3                # the undo row of the played move (ply 3)
# PM = 60.5 - PC: the column of PT for the square s and the colour c is PM + c (s - 60.5); PX = 121 - 2 PC: the other
# colour's column for the same square is PX - (PM + c (s - 60.5))
GL_SIZE = 32 * 24                         # the glyph matrix GL (numbers)
GH_SIZE = 300                             # the game record GH (numbers: one row since v0.7.0)


def knight_steps():
    """The steps of the marker REM ==== KNIGHTS: the matrix CKN, columns 22-99 in turn (STOSEQ, v0.8.1: 2 steps a
    square, the border squares 0): the 64-bit mask of the squares a knight on s attacks (bit 8 (row - 2) + col - 1), as
    a real (INDEX "CKN" set here, "BB" again at the end); the program runs in UNSIGN, so bit 63 (h8) is a plain positive
    value. (v0.8.0: 1 s STOIJ DROP DROP m STOEL DROP, 8 steps a square.)"""
    out = ['INDEX "CKN"', '1', '22', 'STO J']             # 1 in Y: STOIJ in the Free42 build
    for s in range(22, 100):
        r, f = (s - 1) // 10 - 2, (s - 1) % 10 - 1
        m = 0
        if 0 <= f < 8:
            for dr, df in ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)):
                if 0 <= r + dr < 8 and 0 <= f + df < 8:
                    m |= 1 << (8 * (r + dr) + f + df)
        out += [str(m), 'STOSEQ']
    return out + ['INDEX "BB"']
