"""mchess47ref.py - MCHESS47's engine in Python, step for step as programs_rem/MCHESS47.txt: Peter Jennings'
MicroChess (KIM-1, 1976; docs/microchess/Microchess6502.txt, (c) 1976-2005 Peter Jennings, www.benlo.com, BSD-style
licence) on CHESS47's board. tests/test_mchess47.py runs the original 6502 code (tests/mos6502.py) against it.

MicroChess, routine by routine (the 6502 names kept):
  GO       the opening (OPNING: the Giuoco Piano, while the opponent follows it), else STATE 12: GNMX counts the
           side's own moves (PMOB PMAXC PCC), then STATE 4: GNMZ tries each move (JANUS -> COUNTS, ON4)
  ON4      a move: MOVE, REVERSE, the replies counted (STATE 0: BMOB BMAXC BMCC BMAXP; a capture of a piece goes on
           with TREE: the best capture at each level BCAP0 WCAP1 BCAP1 WCAP2 BCAP2), REVERSE, the side's next
           moves counted (STATE 8: WMOB WMAXC WCC WMAXP), UMOVE, STRATGY (8-bit sums with the carry, as the 6502)
  CKMATE   a move that lets the king be taken is worth 0; the opponent without a move and no capture: 255 (mate)
  PUSH     the best value so far (above BESTV, which starts at 12: below 15 at the end, the C47 resigns)
  CMOVE    the target of the move MOVEN; off the board or own piece: illegal; a capture; STATE 0-7: CHKCHK (does
           the move leave the own king attacked?)
What differs, the same moves and values (the test proves it against the 6502):
  - the board is CHESS47's 10 x 12 mailbox (a1 22 ... h8 99; the border -1; a square holds the piece's number
    1-32: white 1-16, black 17-32, in MicroChess's order K Q R(h) R(a) B B N N P x 8), no 32-square scan
  - REVERSE turns nothing: the side's sign flips (B the base of its numbers, 0 or 16; the offsets x sigma)
  - CHKCHK is an attack test on the king (the same answer as generating all the replies): a king move or a side
    in check the whole test, another move only when its square lies on a line with the king
  - RESET reads the square kept in FROM (UMOVE sets it back)
  - CHKCHK of a move that is not the king's, the king not in check: only along the line from the king through
    the square left (pin: the first piece behind it the other side's queen, rook on a line, bishop on a diagonal)
The C47 program takes shortcuts here and there for speed, each giving what this step for step code gives (the
same counts in the same order of captures, the same TREE values; tests/test_mchess47.py compares the moves and
values): in TREE's levels only the captures (the other moves do nothing there), the moves counted a piece at a
time at STATE 8 and 12 and at STATE 0 for a piece not pinned (its moves all legal), the pins found once a
generation.
MicroChess 2.0 (mode 1) adds at the root (STATE 4) and for your moves (STATE 6: the list of legal moves) castling
(MOVEN 17 short, 18 long) and en passant (MOVEN 19); in MOVE a pawn on the last row becomes a queen (the set prom:
then it moves and counts as the queen); a move must be legal; mate and stalemate; the C47 plays its best move
(no resigning)."""

M = [0, -10, 1, -1, 10, 9, 11, -9, -11, -19, -21, -8, -12, 8, 12, 21, 19]     # MOVEX in the mailbox (index 1-16)
POINTS = [11, 10, 6, 6, 4, 4, 4, 4, 2, 2, 2, 2, 2, 2, 2, 2]
SETW_MC = [0x03, 0x04, 0x00, 0x07, 0x02, 0x05, 0x01, 0x06, 0x10, 0x17, 0x11, 0x16, 0x12, 0x15, 0x14, 0x13,
           0x73, 0x74, 0x70, 0x77, 0x72, 0x75, 0x71, 0x76, 0x60, 0x67, 0x61, 0x66, 0x62, 0x65, 0x64, 0x63]
BORDER = -1
# MicroChess's counters, page zero $DD-$F2 (COUNT = $DE)
WCAP0, BCAP2, WCAP2, BCAP1, WCAP1, BCAP0 = 0xDD, 0xDE, 0xDF, 0xE0, 0xE1, 0xE2
MOB, MAXC, CC, PCAP = 0xE3, 0xE4, 0xE5, 0xE6
BMOB, BMAXC, BMCC, BMAXP, XMAXC = 0xE3, 0xE4, 0xE5, 0xE6, 0xE8
WMOB, WMAXC, WCC, WMAXP, PMOB, PMAXC, PCC = 0xEB, 0xEC, 0xED, 0xEE, 0xEF, 0xF0, 0xF1
COUNT = 0xDE
# OPNING (read from the top down: the opponent's last target, then the piece and its target), squares in white's
# view of the mailbox; 0 for $CC (no move yet: the C47 begins), -1 for $99 (never)
OPNING_MC = [0x99, 0x25, 0x0B, 0x25, 0x01, 0x00, 0x33, 0x25, 0x07, 0x36, 0x34, 0x0D, 0x34, 0x34, 0x0E, 0x52,
             0x25, 0x0D, 0x45, 0x35, 0x04, 0x55, 0x22, 0x06, 0x43, 0x33, 0x0F, 0xCC]


def mc2s(q):
    """A MicroChess square (row x 16 + column, column 0 the h-file in white's view) as a mailbox square."""
    return 10 * (q >> 4) + 7 - (q & 7) + 22


def s2mc(s):
    return 16 * ((s - 22) // 10) + 7 - (s - 22) % 10


def _opning():
    """OPNING read from the top (entry 27): (27 - i) % 3 == 0 the opponent's expected target, 1 a piece, 2 its target."""
    out = []
    for i, v in enumerate(OPNING_MC):
        if (27 - i) % 3 == 1:
            out.append(v)
        else:
            out.append(0 if v == 0xCC else -1 if v == 0x99 else mc2s(v))
    return out


OPNING = _opning()


class Game:
    def __init__(self, mode=0):
        self.mode = mode                                    # 0 pure MicroChess, 1 MicroChess 2.0
        self.bb = [BORDER] * 121
        for r in range(8):
            for f in range(8):
                self.bb[10 * r + f + 22] = 0
        self.pl = [0] * 33
        for i, q in enumerate(SETW_MC):
            self.put(i + 1, mc2s(q))
        self.prom = set()
        self.side = 1                                       # the side to move (game): +1 white, -1 black
        self.ep = 0                                         # 2.0: the en passant square
        self.rights = 15                                    # 2.0: 1 white short, 2 white long, 4 black short, 8 black long
        self.omove = 27                                     # OMOVE ($1B)
        self.dis3 = 0                                       # DIS3: the last move's target (0: $CC, none yet)
        self.cnt = {a: 0 for a in range(0xDD, 0xF3)}
        self.stack = []
        self.icr = self.kr = 0
        self.state = self.piece = self.square = self.moven = self.frm = 0
        self.base = 0
        self.capn = 0
        self.bestv = self.bestp = self.bestm = 0
        self.nlist, self.want, self.found = 0, None, 0
        self.collect = None
        self.steps = 0

    def put(self, n, s):
        self.pl[n] = s
        self.bb[s] = n

    # ---- the pieces ----
    def et(self, n):
        """The kind of the piece number n (1-32): its MicroChess index 0-15, 1 (the queen) for a promoted pawn."""
        return 1 if n in self.prom else (n - 1) % 16

    def sigma(self):
        return 1 - self.base // 8

    def view(self, s):
        """The square s in the view of the side moving (sigma): MicroChess's board turned for black."""
        return s if self.sigma() > 0 else 121 - s

    def own(self, v):
        return (v - 16.5) * self.sigma() < 0

    # ---- the attack test (CHKCHK) ----
    def attacked(self, k):
        """Is the square k attacked by the side not moving (base)? As its MicroChess moves would take there."""
        sg = self.sigma()
        for d in range(1, 9):
            t = k + M[d]
            first = True
            while True:
                v = self.bb[t]
                if v == 0:
                    t += M[d]
                    first = False
                    continue
                if v > 0 and not self.own(v):
                    e = self.et(v)
                    if e == 0 and first:
                        return True
                    if e == 1:
                        return True
                    if d <= 4 and e in (2, 3):
                        return True
                    if d > 4 and e in (4, 5):
                        return True
                break
        for d in range(9, 17):
            v = self.bb[k + M[d]]
            if v > 0 and not self.own(v) and self.et(v) in (6, 7):
                return True
        for d in (5, 6):
            v = self.bb[k + sg * M[d]]
            if v > 0 and not self.own(v) and self.et(v) >= 8:
                return True
        return False

    def chk(self):
        """After the move PIECE FROM -> SQUARE (CAPN taken; MOVEN 19 en passant): is the own king attacked?"""
        n = self.base + self.piece + 1
        if self.piece != 0 and self.kr == 0:
            return False
        if self.piece != 0 and self.icr == 0 and self.moven != 19:
            return self.pin()
        to, frm = self.square, self.frm
        keep = self.bb[to]
        self.bb[frm] = 0
        self.bb[to] = n
        cs = 0
        if self.moven == 19:
            cs = to - 10 * self.sigma()
            self.bb[cs] = 0
        k = to if self.piece == 0 else self.kr
        a = self.attacked(k)
        self.bb[to] = keep
        self.bb[frm] = n
        if cs:
            self.bb[cs] = self.capn
        return a

    def pin(self):
        """CHKCHK of a move that is not the king's, the king not in check: only the line from the king through the
        square left can open; along it (the square left empty, the target taken) to the first piece: the other
        side's queen, its rook on a line, its bishop on a diagonal."""
        k, frm, to = self.kr, self.frm, self.square
        dr = (frm - 1) // 10 - (k - 1) // 10
        dc = (frm - 1) % 10 - (k - 1) % 10
        if dc == 0:
            off, need = 10 * (1 if dr > 0 else -1), 1
        elif dr == 0:
            off, need = (1 if dc > 0 else -1), 1
        elif abs(dr) == abs(dc):
            off, need = 10 * (1 if dr > 0 else -1) + (1 if dc > 0 else -1), 2
        else:
            return False
        t = k
        while True:
            t += off
            if t == to:
                return False
            v = 0 if t == frm else self.bb[t]
            if v:
                break
        if v < 0 or self.own(v):
            return False
        e = self.et(v)
        return e == 1 or e // 2 == need

    # ---- CMOVE: N illegal (or check), V a capture, C check ----
    def cmove(self):
        self.steps += 1
        self.square += self.sigma() * M[self.moven]
        v = self.bb[self.square]
        if v < 0 or (v > 0 and self.own(v)):
            return 1, 0, 0
        self.capn = v
        cap = 1 if v > 0 else 0
        if 0 <= self.state < 8 and self.chk():
            return 1, cap, 1
        return 0, cap, 0

    def reset(self):
        self.square = self.frm

    # ---- GNM: the moves of the side (base), JANUS after each ----
    def gnmx(self, x):
        for a in range(COUNT, COUNT + x + 1):
            self.cnt[a] = 0
        self.gnm()

    def gnmz(self):
        self.gnmx(0x10)

    def gnm(self):
        if 0 <= self.state < 8:
            k = self.pl[self.base + 1]
            self.kr = k
            self.icr = 1 if k and self.attacked(k) else 0
            self.saveic()
        self.piece = 16
        while True:
            self.piece -= 1
            if self.piece < 0:
                break
            n = self.base + self.piece + 1
            self.frm = self.pl[n]
            if self.frm == 0:
                continue
            self.reset()
            e = self.et(n)
            if e >= 8:
                self.pawn()
            elif e >= 6:
                self.moven = 16
                while True:
                    self.sngmv()
                    if self.moven == 8:
                        break
            elif e >= 4:
                self.moven = 8
                while True:
                    self.line()
                    if self.moven == 4:
                        break
            elif e >= 2:
                self.moven = 4
                while True:
                    self.line()
                    if self.moven == 0:
                        break
            else:
                self.moven = 8
                while True:
                    if e == 1:
                        self.line()
                    else:
                        self.sngmv()
                    if self.moven == 0:
                        break
        if self.mode == 1 and self.state in (4, 6) and not self.stack:
            self.special()

    def saveic(self):
        self.ics = getattr(self, 'ics', {})
        self.ics[len(self.stack)] = (self.icr, self.kr)

    def pawn(self):
        self.moven = 6
        while True:
            n, v, c = self.cmove()
            if v and not n:
                self.janus(v)
            self.reset()
            self.moven -= 1
            if self.moven != 5:
                break
        while True:
            n, v, c = self.cmove()
            if v or n:
                return
            self.janus(0)
            if (self.view(self.square) - 1) // 10 != 4:          # its view row 2 (mailbox rows 42-49): again
                return

    def sngmv(self):
        n, v, c = self.cmove()
        if not n:
            self.janus(v)
        self.reset()
        self.moven -= 1

    def line(self):
        while True:
            n, v, c = self.cmove()
            if c and not v:
                continue
            if n:
                break
            self.janus(v)
            if v:
                break
        self.reset()
        self.moven -= 1

    # ---- 2.0: castling and en passant (the root and the list of your moves) ----
    def special(self):
        sg = self.sigma()
        home = 26 if sg > 0 else 96
        rb = 1 if sg > 0 else 4
        if self.pl[self.base + 1] == home and self.icr == 0:
            for mv, rbit, kto, path, rook in ((17, rb, home + 2, (home + 1,), 3),
                                              (18, 2 * rb, home - 2, (home - 1, home - 3), 4)):
                if not self.rights & rbit:
                    continue
                if self.bb[kto] != 0 or any(self.bb[p] != 0 for p in path):
                    continue
                if self.bb[home + (3 if mv == 17 else -4)] != self.base + rook:
                    continue
                # the square the king crosses not attacked (the king there for the test)
                cross = home + (1 if mv == 17 else -1)
                self.bb[home] = 0
                self.bb[cross] = self.base + 1
                a = self.attacked(cross)
                self.bb[cross] = 0
                self.bb[home] = self.base + 1
                if a:
                    continue
                self.piece, self.frm, self.square, self.moven = 0, home, kto, mv
                self.capn = 0
                if not self.chk():
                    self.janus(0)
        if self.ep:
            for d in (6, 5):
                p = self.ep - sg * M[d]
                v = self.bb[p]
                if v > 0 and self.own(v) and self.et(v) >= 8:
                    self.piece, self.frm, self.square, self.moven = v - 1 - self.base, p, self.ep, 19
                    self.capn = self.bb[self.ep - 10 * sg]
                    if not self.chk():
                        self.janus(1)

    # ---- JANUS ----
    def janus(self, v):
        x = self.state
        if x == 6:
            self.nlist += 1
            if self.collect is not None:
                self.collect.append((self.base + self.piece + 1, self.square))
            if self.want == (self.piece, self.square):
                self.found = self.moven
            return
        if x < 0:
            self.tree(v)
            return
        self.counts(x, v)

    def counts(self, x, v):
        c = self.cnt
        if self.piece != 0 and x == 8 and self.piece == c[BMAXP]:
            return
        c[MOB + x] = (c[MOB + x] + 1) & 255
        if self.et(self.base + self.piece + 1) == 1:
            c[MOB + x] = (c[MOB + x] + 1) & 255
        if v:
            y = (self.capn - 1) % 16
            a = POINTS[self.et(self.capn)]
            if a >= c[MAXC + x]:
                c[PCAP + x] = y
                c[MAXC + x] = a
            c[CC + x] = (a + c[CC + x]) & 255
        if x == 4:
            self.on4()
        elif x < 4:
            self.tree(v)

    def tree(self, v):
        if not v:
            return
        e = self.et(self.capn)
        if not 1 <= e <= 7:
            return
        a = POINTS[e]
        adr = (BCAP0 + self.state) & 0xFF
        if a >= self.cnt[adr]:
            self.cnt[adr] = a
        self.state -= 1
        if self.state != -5:
            self.move()
            self.reverse()
            self.gnm()
            self.reverse()
            self.umove()
        self.state += 1

    def on4(self):
        self.cnt[WCAP0] = self.cnt[XMAXC]
        self.state = 0
        self.move()
        self.reverse()
        self.gnmz()
        self.reverse()
        self.state = 8
        self.gnm()
        self.umove()
        self.strategy()

    def reverse(self):
        self.base = 16 - self.base

    # ---- MOVE / UMOVE (the second stack) ----
    def move(self):
        n = self.base + self.piece + 1
        to, frm = self.square, self.frm
        cs = to
        if self.moven == 19:
            cs = to - 10 * self.sigma()
        cap = self.bb[cs]
        pr = 0
        if cap:
            self.pl[cap] = 0
            self.bb[cs] = 0
        self.bb[frm] = 0
        self.bb[to] = n
        self.pl[n] = to
        if self.moven in (17, 18):
            r, rf, rt = (n + 2, to + 1, to - 1) if self.moven == 17 else (n + 3, to - 2, to + 1)
            self.bb[rf] = 0
            self.bb[rt] = r
            self.pl[r] = rt
        if self.mode == 1 and self.et(n) >= 8 and (self.view(to) - 1) // 10 == 9:
            self.prom.add(n)
            pr = 1
        self.stack.append((to, cap, cs, frm, self.piece, self.moven, n, pr))

    def umove(self):
        to, cap, cs, frm, piece, moven, n, pr = self.stack.pop()
        if pr:
            self.prom.discard(n)
        if moven in (17, 18):
            r, rf, rt = (n + 2, to + 1, to - 1) if moven == 17 else (n + 3, to - 2, to + 1)
            self.bb[rt] = 0
            self.bb[rf] = r
            self.pl[r] = rf
        self.bb[to] = 0
        self.bb[frm] = n
        self.pl[n] = frm
        if cap:
            self.bb[cs] = cap
            self.pl[cap] = cs
        self.piece, self.moven, self.square, self.frm = piece, moven, to, frm
        if len(self.stack) in getattr(self, 'ics', {}):
            self.icr, self.kr = self.ics[len(self.stack)]

    # ---- STRATGY, CKMATE, PUSH ----
    def strategy(self):
        c = self.cnt
        a, cy = 0x80, 0                                     # CLC, LDA #$80

        def adc(m):
            nonlocal a, cy
            r = a + m + cy
            cy = 1 if r > 255 else 0
            a = r & 255

        def sbc(m):
            nonlocal a, cy
            r = a - m - (1 - cy)
            cy = 1 if r >= 0 else 0
            a = r & 255
        for k in (WMOB, WMAXC, WCC, WCAP1, WCAP2):
            adc(c[k])
        cy = 1
        for k in (PMAXC, PCC, BCAP0, BCAP1, BCAP2, PMOB, BMOB):
            sbc(c[k])
        if not cy:
            a = 0
        a >>= 1                                             # LSR
        cy = 0
        adc(0x40)
        adc(c[WMAXC])
        adc(c[WCC])
        cy = 1
        sbc(c[BMAXC])
        a >>= 1
        cy = 0
        adc(0x90)
        for k in (WCAP0, WCAP0, WCAP0, WCAP0, WCAP1):
            adc(c[k])
        cy = 1
        for k in (BMAXC, BMAXC, BMCC, BMCC, BCAP1):
            sbc(c[k])
        vs = self.view(self.square)
        if vs in (56, 55, 47, 44) or (self.piece != 0 and self.view(self.frm) < 30):
            a = (a + 2) & 255
        # CKMATE
        if c[BMAXC] == POINTS[0]:
            a = 0
        elif c[BMOB] == 0 and c[WMAXP] == 0:
            a = 0xFF
        self.state = 4
        self.push(a)

    def push(self, a):
        if a > self.bestv:
            self.bestv = a
            self.bestp = self.piece
            self.bestm = self.square

    # ---- GO: the C47's move for the side to move ----
    def go(self):
        """The C47's move: (piece number, target) or None (pure: it resigns; 2.0: no legal move)."""
        self.base = 0 if self.side > 0 else 16
        if self.omove >= 0:
            x = self.omove
            d3 = self.view(self.dis3) if self.dis3 > 0 else self.dis3
            if d3 == OPNING[x]:
                p, to = OPNING[x - 1], OPNING[x - 2]
                to = self.view(to)
                self.omove = x - 3
                if self.mode == 0 or self.is_legal(p, to):
                    self.bestp, self.bestm, self.bestv = p, to, -2
                    return self.base + p + 1, to
            self.omove = -1
        self.state = 12
        self.bestv = 12 if self.mode == 0 else -1
        self.gnmx(0x14)
        self.state = 4
        self.gnmz()
        if self.mode == 0 and self.bestv < 15:
            return None
        if self.bestv < 0:
            return None
        return self.base + self.bestp + 1, self.bestm

    # ---- 2.0: the legal moves (STATE 6) ----
    def legal_count(self, want=None):
        self.base = 0 if self.side > 0 else 16
        self.state, self.nlist, self.want, self.found = 6, 0, want, 0
        self.gnm()
        self.want = None
        return self.nlist

    def moves(self):
        """The moves of the side to move as (piece number, target): STATE 6's list (legal ones: not into check)."""
        self.collect = []
        self.legal_count()
        out, self.collect = self.collect, None
        return out

    def is_legal(self, piece, to):
        self.legal_count((piece, to))
        return self.found

    def in_check(self):
        self.base = 0 if self.side > 0 else 16
        k = self.pl[self.base + 1]
        return bool(k) and self.attacked(k)

    # ---- the game ----
    def play(self, n, to):
        """Plays the piece n to the square to (a move of the game): MOVE at the root, the undo dropped; pure: a king
        two squares along its first row from e1 / e8 takes its rook along (as the player did for the KIM); 2.0: the
        castling rights, the en passant square."""
        self.base = 0 if n <= 16 else 16
        sg = self.sigma()
        frm = self.pl[n]
        self.piece, self.frm, self.square, self.moven = n - 1 - self.base, frm, to, 0
        home = 26 if sg > 0 else 96
        if self.piece == 0 and frm == home and abs(to - frm) == 2:
            rook = home + 3 if to > frm else home - 4
            if self.bb[rook] == self.base + (3 if to > frm else 4):
                self.moven = 17 if to > frm else 18
        if self.mode == 1 and self.et(n) >= 8 and to == self.ep:
            self.moven = 19
        if self.mode == 0 and self.moven == 0 and self.bb[to] > 0 and self.own(self.bb[to]):
            raise ValueError('own piece')
        self.move()
        self.stack.clear()
        if self.mode == 1:
            self.ep = 0
            if self.et(n) >= 8 and abs(to - frm) == 20:
                self.ep = (to + frm) // 2
            for s in (frm, to):
                for sq, bit in ((26, 3), (29, 1), (22, 2), (96, 12), (99, 4), (92, 8)):
                    if s == sq:
                        self.rights &= 15 - bit
        self.dis3 = to
        self.side = -self.side

    def over(self):
        """The end: 'KING TAKEN' (pure), 'CHECKMATE' / 'STALEMATE' (2.0), or None."""
        if not self.pl[1] or not self.pl[17]:
            return 'KING TAKEN'
        if self.mode == 1 and self.legal_count() == 0:
            return 'CHECKMATE' if self.in_check() else 'STALEMATE'
        return None


def sq(nm):
    """The square of a name (e2 -> 36)."""
    return 22 + 'abcdefgh'.index(nm[0]) + 10 * (int(nm[1]) - 1)


def name(s):
    return 'abcdefgh'[(s - 22) % 10] + str((s - 22) // 10 + 1)
