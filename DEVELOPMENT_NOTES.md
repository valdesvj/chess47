# Chess 47 development notes

## Oct 25, 2026 - v0.1.0: the engine (branch claude/chess47-engine)

- The skeleton of Oct 24 (programs/CHESS47.txt, written without a build) could not run: `Date→ℌ` / `Time→ℰ` are
  not C47 commands, `//` lines in the program, a WHILE with no test before it, the standby check reading R57 never
  set, the piece letters chosen by a chain of `X=n?` that push texts. It was rewritten on the pattern of
  Logic 47 / Zones 47: a commented source, tools/build_chess47.py (STRUCT checked and numbered, named labels,
  the glyph marker), python/layout.py, the simulator, tests. The standby check is not there: the hangs of Oct 24
  were a flat CR2032, and a running PAUSE / KEY? loop does not go to standby on the C47.
- Board: BD 1 x 120, the 10 x 12 mailbox, s = 10 row + col + 1 (rows 0-11, cols 0-9): a1 22, h1 29, a8 92, h8 99.
  The border is 8: for a colour c, x = piece x c is 1-6 for its own pieces (|x - 3.5| <= 2.5), -1..-6 for the
  other's (|x + 3.5| <= 2.5), and the border gives +-8: one ABS and one test for each class, with no test of
  its own for the border.
- Moves: from x 1000 + to. :GEN: scans 22-99, then per piece :GPAWN: (+ :PCAP: the captures and en passant),
  :GSTEP: (knight R80-R87, king R88-R95), :GSLIDE: (R88-R91 diagonals, R92-R95 lines), :GCAST: (the bits 1 - c and
  2 - c of the castling word with BS? IND, the squares empty and not attacked: :ATT:). The order is that of
  chess47ref.gen, so the lists are equal.
- :MAKE: / :UNMK: at a ply (1 the search root, 2 unused now, 3 a played move): UN row (move, piece, taken, ep, SC,
  flag), R56 + ply the castling word (a short integer: kept in a register, not in the real matrix). SC by the
  values of PT (13 x 99, row piece + 7). Promotion to a queen; en passant; castling with the rook (:ROOKS:);
  the castling rights by AND with 1100 1101 1110 0011 0111 1011 (#2) when e1 a1 h1 e8 a8 h8 is touched (:CRSQ:).
- :THINK: the root moves in ML row 1, captures first (a pass for the captures, one for the others, each in the
  order generated); level 1 (:LEGAL1:: the king attacked -> -30000) or level 2 (:REPLY:: the replies in ML row 2,
  not played: :DELTA: gives S x (SC + their change), the least, a cut as soon as it is <= the best). No legal
  move: best < -10000 (the king is lost in every line).
- The start: the PT table by square (:PSQ: the geometry once, the six kinds, the black value on the mirror square
  s + 10 (11 - 2 row)), the glyphs (:GLYPHS:: dither AND NOT mask OR glyph, WSIZE 24), the 64 squares (:DRAWSQ:
  GRMOD 1, 24 AGRAPH columns), the letters, the panel: 58 000 steps, about 10 s on the C47.
- Times (0.17 ms a step): a move of the C47 at level 2 20-45 s in the middle game, level 1 1-10 s.
  Profile of a move: the generator about 60 % (the scan of 78 squares a ply, the probes), make / unmake 20 %.
- Tests: tests/test_chess47.py (see its header). chess47ref: perft 20 / 400 / 8 902 / 197 281 (start), Kiwipete
  48 / 2 039 / 97 862, position 3 14 / 191 / 2 812 / 43 238, positions 4 and 5 with the under-promotions left out
  (as python-chess's counts without them).

## Oct 25, 2026 - v0.2.0: stronger, the book, the clock, draws, CRAZY (branch claude/chess47-v02)

- The search (chess47ref.ENGINE = mate, recap, mvv; in both twins):
  - MVV: :ADD: puts a capture (code = value taken x 100000 + move) among the captures at the front of its ML row by
    insertion (queen first, the generated order among equals), a quiet move at the back (column 121 - R72): the
    loops read the k-th with :MLK: and no longer need a pass for the captures and one for the others.
  - mate: level 2, a root move that checks (:KATT:), is legal and leaves no legal move (:ANYMV:): 29000.
  - recap: a capture reply is played (:RECAP:) and, when the root side attacks the square, + the value of the piece
    that took it; the quiet replies stay unplayed (:DELTA:).
  Python twins, 20 games from random openings: v0.2 18.5, v0.1 1.5. The back-rank mate and the scholar's mate now
  found. Level 2 is slower: 35-55 s in the middle game (the recaptures' make / unmake and attack tests).
- The book: python/book.py, 14 lines of 10 plies, into the matrix OB (marker REM ==== BOOK); :BOOK: the lines that
  fit the game record (GH row 1), one at random (RAN#).
- The game record GH (2 x 300): the moves (row 1, ply p) and the keys (row 2, p + 1; the start at 1). :HASH:: WSIZE 32,
  the key of a piece ((p + 7) 97 + s) 2654435761 MOD 2^32 (a real, then SINT), XOR, black to move XOR 3141592653,
  →REAL (new command) to store it in the real matrix; the threefold repetition: the key twice before, two plies apart
  (castling and en passant rights not in the key: python-chess counts them, so it can differ in a rare case).
  DRAW: MATERIAL: no pawn, rook or queen and at most one bishop or knight on the board.
- The clock: TICKS, the named variables TK TW TB (tenths of a second); :CLOCK: in the wait (PAUSE 10 now, so it moves
  every second) and before each move; W m:ss B m:ss at the top left. The C47's thinking is counted after its move.
- CRAZY: level 0 (key 1: 2 -> 1 -> 0 -> 2), :CRAZY: a random legal move (from a random place in the list, the first
  that does not leave the king attacked); the face of python/layout.py (marker REM ==== FACE) by the title.
- tools/match47.py: matches in the simulator against a python-chess player (2 plies, material, random among equals),
  keyed with the cursor as a person would; every C47 move checked legal, the board compared after every move, the end
  of every game checked against the rules. docs/MATCHES.md.
- New commands to try on the C47: XOR, →REAL (and AND OR NOT BS?, as Logic 47).

## Oct 25, 2026 - v0.3.0: about 3 times faster, the same moves (branch claude/chess47-speed)

The twin (chess47ref.py) is unchanged: every step below keeps the moves and the values; tests/test_chess47.py all OK
after each one. Steps of :THINK: at level 2 over the three positions of the profile (Kiwipete, an Italian, a closed
Giuoco), 0.17 ms a step: v0.2 872 000 (46-55 s a move), v0.3 about 263 000 (13-19 s). The README has the table.

- Lazy replies (mode 3 of :GEN:, R39 = 3): :ADD: values each reply as it is generated (:QEVAL: quiet, :CEVAL: capture)
  and sets the cut R70 when it refutes the root move; the scan starts on the replying side's own back rank (R99 the
  step +1 / -1), where the pieces that can reply are. The order of the replies does not change the value of the cut.
- :RECAP: values a capture reply without playing it (:DELTA: for SC, the attack test with the from-square emptied for
  the time of the test); :ATT: a tighter ray loop.
- One matrix BD 22 x 120: row 1 the board, 2-4 the move lists (root 2, replies 3, played / ANYMV / TRYMV / CRAZY 4),
  5-17 PT (row piece + 11), 18-20 UN (row ply + 17), 21 the knight masks, 22 the square bits. INDEX "BD" once.
- Knight bitboards: NW NB (named variables, reals: →REAL to store, SINT to recall), bit 8 (row - 2) + col - 1 of the
  square s = 10 row + col + 1. :NUPD: (in :MAKE: after the capture is read, in :UNMK: after the board is restored)
  XORs the bits of a knight that moves or is taken; :NINIT: builds row 22 (the bits, :BIT:) and the words from the
  board (INIT, and the tests' TGEN / TTHK). :ATT: the knight part is mask (row 21) AND the word: 12 steps instead of
  the 8 probes R80-R87. ATT went from 17 % of the time to 12 %. Bit 63 (h8) is negative (2COMPL): the masks are
  written signed by layout.knight_steps(), :BIT: gives -2^63 for h8, so SINT never gets 2^63 or more; c47sim's →REAL
  gives the signed value (marked chess47).
- The scan of :GEN: counted with DSE 31 (as Zones 47): up 78 -> 1 (the square 100 - R31), down 99.021 (IP R31); the
  end test is DSE (one step instead of nine); the cut sets R31 = 0. The piece's kind is in R34 for :GENSQ: and
  :GSLIDE: (R34 is its direction after that). GEN went from 32 900 steps to 24 500.
- Tried and left out: the root moves sorted by a static value (QSORT) before the search: it saved as many steps in the
  replies as it cost. A piece list or occupancy bitboards for the scan: the knight words showed that keeping words up
  to date in every MAKE and UNMK costs about what they save (NUPD 5 400 steps against 15 000 saved in ATT); for the
  occupancy, en passant and castling add updates, and the scan is already 9 % of the time.
- The profile now: GSLIDE 14 %, ATT 12 %, GEN 9 %, ADD 9 %, DELTA 8 %, MAKE 7 %, GSTEP 7 %.
- New commands to try on the C47: →REAL (with a negative word: bit 63). DSE ran in Zones 47; AND OR NOT XOR BS? in
  Logic 47.

## Oct 26, 2026 - v0.3.1: the cursor on dark squares, black, C47 vs C47, the game kept (branch claude/chess47-play)

Victor on the C47: the cursor and the piece picked did not show on a dark square (a XOR frame and an inversion of the
dither look like the dither); + was not seen as playing black (the board stayed white's); 0 lost the game; a C47 vs
C47 mode until mate.
- :DRAWSQ: draws the cursor (R28: a frame OR'd, 2 pixels) and the piece picked (R29: the light square's row, NOT)
  itself; :CURS: is one DRAWSQ; :SELX: gone. A plain square keeps the old loop (the tests cost only the 2 squares).
- The board seen from your side: :SQXY: mirrors file and rank when R27 = -1; :BOARD: (the squares, a-h and 1-8 the
  other way round); :SETME: X = your new side: the board drawn again only when black's / white's view changes, the
  cursor to e2 / e7.
- 9: R27 = 0, the C47 plays both sides; after each of its moves 0 PAUSE 1 KEY? 98: a key: you take the side to move
  (0 ends). At the game's end the usual wait (0, 7).
- The game kept: at 0, CHN = plies x 100 + level x 10 + side + 2 with GH TW TB (the plies 2 (R96 - 1) + (1 - R20) / 2,
  at most 299; a finished game keeps only level and side). The start: 0 STO+ "CHN" (MOON47's way), the plies played
  again with MAKE, GHADD, HTEXT (HIST without drawing), then the board drawn once. 7: CHN without plies, INIT again.
- c47sim: a key None = no key at that KEY? (the C47 vs C47 tests); chess47sim.run(mats=) for the kept game.

## Oct 26, 2026 - the forum file for new users (branch claude/chess47-forum)

- The forum (the C47's PROGRAMS folder): each contributed program should say in plain words what it does and how to
  use it, in '@' lines (not "#": rejig makes a '#' line a REM step), and use local labels. build_forum.py: after the
  '@' metadata, tools/forum/CHESS47.txt (What it is, How to use it, What it changes on your calculator, Programs and
  labels), then the source's header as technical notes; the source's comment blocks as whole '@' lines before their
  steps (before: cut into pieces after ';' on the following steps), the label names after ';'.
- tools/build_p47.py (Victor runs it with rejig): build/p47/CHESS47.p47 from the forum file, --validate=r47, the same
  bytes as from the plain listing. tests/test_forum.py.

## Oct 26, 2026 - v0.3.2: pieces drawn off the board, the 5-minute clock (branch claude/chess47-clock)

- Victor's C47 after a 239-move CRAZY game: black rooks drawn right of the board, over the move list. :PLAYED: called
  :GHADD: first, and its :HASH: counts the pieces other than the kings in R47; :PLAYED: then read R47 as MAKE's flag
  (1 en passant, 2 castling): with one or two pieces left an ordinary move redrew a captured pawn's or a rook's
  squares, h-file moves the border (8, drawn as row 15 of GL: a black rook on a dark square). Since v0.2. Now the
  squares are drawn first, GHADD after. Test: h2-h3 with a rook and a pawn (the old build: 91 pixels off the board).
- The clock (Victor): 5 minutes each, 10 s more a move (Fischer); TW TB are the time left (3000 tenths at the start),
  :CLOCK: takes the time off the side to move and at 0 or less: WHITE / BLACK LOST ON TIME (R97); :PLAYED: adds 100
  to the side that moved; :C47MV: plays no move when its time ran out while it thought. TK is set at the end of INIT
  (the setting up was white's time). A game saved by v0.3.1 has its used time in TW TB: read as the time left.
- The time-out as FIDE 6.9 (Victor): a draw when the opponent cannot mate by any series of legal moves. :TMAT: is
  python-chess's has_insufficient_material(w) (a knight: w's only piece and the other side only king and queens;
  bishops: all on one colour, no pawn or knight; a bare king), checked on 300 random positions of few pieces.
  DRAW: TIME, NO MATE. TRYMV too plays no move when the time ran out.
- Victor: the clock only for people (the C47 at level 2 thinks 10-25 s, more than the 10 s a move: it lost on time in
  long games). :HUMQ: X = a colour: a person plays it (R27, or R27 = 2 both); :CLOCK: charges nothing to the C47's
  side, :PLAYED: gives the 10 s only to a person. Two players (key 3, R27 = 2): :HUMAN: for both sides, WHITE /
  BLACK TO MOVE, the board white's; + from there gives the side to move to the C47. The status line is cleared over
  184 pixels (23 spaces; was 128: DRAW: TIME, NO MATE is 179). The keys on four lines.
- tools/selfplay47.py (run by Victor with python-chess): the C47 against itself, 5 games a level; python-chess
  checks every move, the board, every end and the clock. docs/SELFPLAY.md.

## Plans (v0.4)

- A capture search at the leaves, then 3 plies at level 3 when the speed allows.
- Chess960 (Fischer Random): a start position from its number 0-959, castling from any squares (a branch of its own).

## Plans (v0.2): strength (written for v0.1)


The limit on a calculator is speed: work the firmware does in one command beats hundreds of RPN steps.

1. Mate in the search: the back-rank mate `6k1/5ppp/8/8/8/8/5PPP/3R2K1 w` is missed at level 2 (the replies
   that leave the king in check are not filtered: depth 3). A check at the root: a move after which the other
   side has no legal move (:ANYMV:) and is in check scores a mate.
2. A capture search at the leaves (quiescence), MVV-LVA ordering (more cuts): the horizon blunders, then 3 plies.
3. 64-bit bitboards next to the matrix: attack tests with AND / OR, pawn structure (doubled, isolated, passed)
   with masks; Zobrist keys (XOR) for repetitions and a small transposition table.
4. The board as a 64-vector: the evaluation as one DOT with a piece-square vector (native speed).
5. An opening book in a matrix.
6. The generator: a list of the pieces' squares instead of the scan of 78 squares.
EIGEN and the 34-digit precision do not help a chess engine: not planned.

## Oct 26, 2026 - Out of range on the C47: UNSIGN (branch claude/chess47-unsign)

- The first run on Victor's C47 stopped with Out of range: SINT of 11184810 (the dither, 1010... over 24 bits) at
  WSIZE 24; the C47's default 2COMPL refuses the top bit (also the keys at WSIZE 32, 3141592653). c47sim did not check
  the range: now SINT checks it (UNSIGN 0 .. 2^w - 1, 2COMPL -2^(w-1) .. 2^(w-1) - 1) and →REAL reads the word in the
  mode (marked chess47; to be taken to Almanac 47). Zones 47 and MH-10M 47 stay at WSIZE 64 with small words, so never
  met it.
- Victor's C47: UNSIGN, WSIZE 32, 4294967295 SINT runs (2COMPL after it shows -1: the same 32 bits).
- CHESS47 runs in UNSIGN (INIT) and restores the user's mode: at WSIZE 8, 1 SINT NOT →REAL = 254 / -2 / -1 / -126 for
  UNSIGN / 2COMPL / 1COMPL / SIGNMT, kept in R.09 (LocR 10). The knight masks and :BIT: plain positive again (h8 = 2^63).
- Tests: all OK with the range check; the mode back from 2COMPL and from UNSIGN; 2 matches whole.

## Oct 26, 2026 - Invalid input data type: STOEL of a short integer (branch claude/chess47-stoel)

- With UNSIGN the C47 (Victor's simulator) went past the SINTs and stopped in :GLYPHS: at STOEL: the glyph word
  (5 592 405, a short integer) into the real matrix GL: "Invalid input data type for this operation". Now →REAL
  before the STOEL (UNSIGN: the word's value, positive); :DRAWSQ: reads it with RCLEL SINT as before.
- c47sim keeps the type: SINT and AND OR XOR NOT give a short integer (class SI), →REAL a real; STOEL refuses a short
  integer as the C47 (marked chess47; to be taken to Almanac 47). Scanned over the whole test run: no other command
  gets a short integer except SINT, →REAL, the bitwise ones, AGRAPH and the stores.

## Nov 1, 2026 - v0.3.3: the move list in standard algebraic notation (branch claude/chess47-san)

- Victor: the list showed e5d4 (no capture, no piece). Now SAN as FIDE's Appendix C: e4, Nf3, exd5, Nbd2, R1e2, Qh1e4,
  O-O, O-O-O, e8=Q, Qh7+, Ra8#. :HTEXT: reads the move from the undo row of ply 3 (row 20 of BD: the piece, the piece
  taken, the flag; R47 is HASH's by then): a pawn its file and x on a capture (en passant too), =Q on the last row; a
  piece its letter, then :SANDIS: when another piece of its kind could go there legally: from the target along the
  piece's directions (R80-R95, a knight one step), the first piece on each, the square left counted as taken (the
  piece stood there before the move); :SANC: tests the other one's king with the mover back on its square and the
  other's square empty (a pinned piece is left out); then the file, the rank or both. :SQNAME: split into :SQF: and
  :SQR:.
- + and #: :PLAYED: runs :ANYMV: once (R63) before showing the list, :SUFFIX: appends + in check, # with no legal move.
  ANYMV changes R65, so the draw flag is kept in R64; mate and stalemate now come before the draws by repetition and
  material (FIDE; as tools/selfplay47.py's expected_end). A saved game's list (INIT) runs ANYMV only in check, R69 (the
  loop's ply) kept in R62.
- python/chess47ref.py san(p, m), the same rules (also Chess960's castling), checked against python-chess's
  Board.san on 47,199 moves of random games (normal and 960): no difference. tests/test_chess47.py runs the program's
  MAKE + HTEXT + ANYMV + SUFFIX (LBL "TSAN") on every move of 12 positions (disambiguation by file, rank and both, a
  pinned knight, castling, en passant, promotion, check, mate) and the interesting moves of 12 random games, against
  san(); the game's and a saved game's lists too.

## Nov 1, 2026 - v0.3.4: the killer move (branch claude/chess47-killer)

- Tried first: a futility bound on the quiet replies (a reply by x from f gives at least S SC - S value(x, f) -
  max value(x)). In the twin 40 % fewer replies valued, the same answers; in the program 4-5 % slower (the bound once a
  reply, or once a piece kept in BD cells: no register is free): the lazy replies reach the cut early, so only 80 of
  544 DELTA calls were saved. Reverted (branch claude/chess47-speed3, no change).
- The killer move: the reply that cut a root move (:KSET:, from the cut in :QEVAL: / :CEVAL:: the move, its piece and
  what stood on its target, in BD (11, 1-3), cleared by :THINK:) is valued first in the next :REPLY: by :KILLER: when
  it is still a move of the position: its piece on its square, its target as it was, the squares between empty for a
  bishop, rook, queen or a pawn's two steps, never en passant (then it is a pseudo-legal reply, as GEN would make it).
  When it cuts, nothing is generated; else GEN runs as before (the killer valued twice: the least is the same). The
  answer cannot change (the value of a root move is the least over its replies, or below the best when cut).
- The twin: opts 'killer' (in ENGINE), Pos.killer_ok(); with it 13 % fewer replies valued over 44 positions, the same
  moves and values, every killer it took was in GEN's list. The program over 15 positions: 1 407 376 steps -> 914 965
  (65 %), the same move and value each; the three of the profile 253 160 -> 202 617.

## Nov 1, 2026 - v0.4.0: Chess960 (branch claude/chess47-960)

- ÷ (KEY? 55, next to 7 8 9 = 52 53 54: not yet checked on the C47) asks the position's number, three digits (:ASK960:)
  or ÷ again for RAN#; CHN = (n + 1) x 100000 + plies x 100 + level x 10 + side + 2 (an old CHN reads as normal chess);
  BD (11, 7) = n + 1 for the game. INIT: :BACK9: the back ranks by Scharnagl's numbering (python/chess960.py start()),
  :NTH: the k-th free square; :CSQ: the king and the castling rooks from white's back rank into BD (11, 4-6), R24 R25.
- The castling rights: :CRSQ: is now a table (row 23 of BD, 23 x 120: each square's mask, 15 but the kings' and rooks'
  first squares), one lookup and AND for both games (normal chess 1.5 % faster: 914 965 -> 901 370 steps on the 15
  positions of v0.3.4, the same moves).
- Castling: :GCAST: from the king's first square, :CSHRT: / :CLONG: the rook (BD (11, 5 / 6)) and the targets (g f /
  c d), :CAST: the FIDE rule (every square between the king, the rook and their targets empty but those two; the
  king's way and target not attacked, the rook lifted for the test). The move: normal chess the king two squares as
  before (the same lists: the tests), Chess960 the king onto its rook, added as a quiet move (:ADDC:).
- MAKE: a king onto its own rook is Chess960's castling (:C960M:, :KT960: the targets; flag 3); normal castling now
  needs |t - f| + 10 |y| = 2: Chess960's e1-c1 (the rook on c1) moves the king two squares too, and MAKE took it for
  normal castling and moved a1's piece to d1 (the twin's search disagreed in 2 of 24 positions: found and fixed).
  UNMK takes the king and the rook off their targets first (they can stand on each other's squares: king f1, rook
  g1). PLAYED redraws the targets, HTEXT writes O-O / O-O-O for flag 3, BOOK plays nothing in Chess960.
- The twin: chess960.Pos960 makes its castling where GEN does (after the king's own moves, short first) and orders it
  as a quiet move. tests/test_chess47.py: 8 start positions, GEN and THINK in 14 positions with 19 castlings, ÷ 1 2 3
  and castling by the keys, C47 vs C47 (16 plies as the twin), 0 and back, ÷ 9 9 9 refused, ÷ ÷, 7.
  tools/selfplay47.py ... 960: games from random positions checked by python-chess (chess960=True).

## Nov 1, 2026 - v0.5.0: level 3 (60 s), speed-ups, refactoring (branch claude/chess47-level3)

- Level 3 (key 1: 2 -> 1 -> CRAZY -> 3): level 2 first, then :THINK3: the root moves again (level 2's move first),
  each (:ROOT3:) rejected when not legal (:INCHK2:), else a mate (:MATEQ:) or the replies listed (GEN mode 4, ML row
  3) and played (:REPLY3:, the killer first, skipped in the list when it was valued: flag BD (11, 17)); after each reply
  (:R3ONE:, ply 2) S's answers valued as level 2 values the replies (GEN mode 5: :AQEVAL: / :ACEVAL:, RECAP with the
  recapture by the side that did not move: its value with the sign that hurts the mover), the best legal one in R29
  (legality tested only when it is the best so far: MAKE ply 3, INCHK2), the answer killer first (BD (11, 8-10),
  :AKILL:, :KOK: shared with the level-2 killer, :KSET0: with R48 the first column); a reply that takes the king ends
  the line (lost); no legal answer: -29500 in check (mate), 0 (stalemate). The cuts: answers at R29 >= R65, replies at
  R65 <= R61. The time: BD (11, 15) TICKS at the start, (11, 18) the budget (600 tenths, INIT; the tests raise it),
  :TIME3: after each reply and each root move; over: the reply's root move not counted (R65 -30000), then the best of
  the root moves done, or level 2's move. R29 (0 while the C47 thinks) is kept in (11, 14).
- The twin: search(3) = search(2), then search3(first) and answers(); Pos.budget (answers allowed) stands for the
  C47's 60 s in tools/elo47.py (about 0.08 s an answer on the C47: 750). tests/test_chess47.py level3_tests: three
  positions to the end as search(3) (the start 58 s, e5 en passant 118 s, a mate in one either way 37 s), the 60 s
  budget (a legal move within 60 s + level 2), the key.
- Found by tools/elo47.py on the way: level 3 played Nf4xg2 in check (Qxe8 took the king, then Nxe1 took White's:
  even). Now the root move's legality first, the king's capture ends a line, mate below everything legal.
- A bug of the level-3 port, found by the tests (the move lists): the mode-5 test in ADD's capture branch pushed two
  values and the piece taken fell off the 4-level stack (every capture coded 3): DROP DROP after each mode test.
- Speed-ups (15 positions at level 2, the same move in each): ADD reads the target through the index its callers set
  (they all have just read it) and checks the room of the list only where it stores; GEN tests an own piece with X>0?
  (GENSQ rejects the border); DELTA takes from and to from R30 R33 (all its callers have them; R40 is built only in
  ALEGAL and KSET0); VAL inlined in DELTA and MAKE; ATT's diagonals and lines in two loops with the kind as a
  constant. 913 577 -> 839 425 steps (level 3's build; v0.4.0: 901 370).
- Refactoring: GPAWN, GSLIDE, ATTC, ADDC, PSQ, CSQ, FACE, SQXY, C960M and ALEGAL inlined where they were called (one
  caller each; a call after a test became test / IF / ... / ENDIF): 99 -> 89 local labels, 26 steps fewer.
- Tried and not done: the board in local registers (RCL IND: one step a square instead of four). LocR is run already,
  but how local registers behave indirectly and inside subroutines is not checked on the C47: a test for Victor first.

## Nov 3, 2026 - v0.5.1: 7 right after the start, "Not enough memory" (branch claude/chess47-newgame)

- Reported on the forum: 7 (a new game) stopped CHESS47 with "Not enough memory for such a matrix" (on Victor's C47
  "Out of range" at the STOIJ after it), and it would not start again until CLVall. INIT made BD (23 x 120) and GL
  with NEWMAT while the old ones still existed: twice the memory for a moment. A stop (an error, EXIT) left them all,
  so every start failed the same way. The simulator has no memory limit, so the tests never saw it.
- Now: INIT frees an old matrix first (0 STO "BD", "GL", and "GH" for a new game) before NEWMAT. 7 and ÷ set R99 = 1
  (R57 in INIT: R99 survives R-CLR 20.79; the start sets R99 = 0): BD and GL are kept, PSTALL and GLYPHS are not run
  again, and the rows written while playing (2-4, 11, 18-20) are cleared. BD, GL, GH, the registers and the screen
  are as a fresh start's (simulator); a game after 7 plays the same moves as v0.5.0. 7: 69 000 -> 41 000 steps
  (about 12 s -> 7 s).
- "CHESS 47 - SETTING UP ..." at x 106 (was 212): the last dot went to the next row.

## Nov 17, 2026 - v0.6.0: the pieces as letters of the firmware's font (branch claude/chess47-letters)

- Asked by Victor, in view of the merge request that adds chess pieces to the C47's fonts: a mode that draws the
  pieces with ATEXT, so that the program is ready for them. The key × (65): the variable CHF 1 - CHF, the board again.
- LBL :DRAWSQ: with CHF 1 takes the empty square's row of GL (piece x (1 - CHF)), draws it as before (the frame, the
  inversion), then the letter: GRFNT 20, its 20-row box at x + 7, row + 2 (inside the cursor's frame). The character
  from 75818266788000 divided by 100 |piece| times (IP, 100 MOD: 80 78 66 82 81 75, P N B R Q K), + 32 for a black
  piece (16 - 16 piece / |piece|). The piece picked GRMOD 3 (the letter flipped: white on the black square).
- On the calculator GRMOD 1 (the letter's box cleared) left a light rectangle off the centre of each dark square, "not
  looking good" (Victor). Now a halo of 1 pixel: GRMOD 2 clears the letter's pixels moved by 1 in the 8 directions
  (8 ATEXT, R33 8-1, m = k + IP(k/4) skips the centre), then GRMOD 0 draws it; on the picked square the halo is drawn
  with GRMOD 0 (no change) and the letter with GRMOD 3, so no IF is needed (253 of 255 used).
- The start checks the memory first (Victor: avoid "RAM is full" when the game sets up). Old BD GL OB freed (0 STO),
  then MEM# against 62 000 bytes (BD, GL, OB at 16 bytes a number, 3 000 to spare) + 9 600 for GH when there is no
  saved game. Too little: "CHESS 47: NOT ENOUGH MEMORY", the free and the needed KB, a key, the end with nothing
  changed. The 16 bytes a number and the margin are estimates: to be checked with MEM on the calculator. IF 254.
- The panel in the big font (Victor: bigger fonts for the menu, the moves and the mode): everything at x 212 in
  GRFNT 21, 20 rows a line. Your side and level at row 196 ("YOU: WHITE  LEVEL 2", "  CRAZY" without LEVEL so the
  longest fits 188 columns), Chess960's number at 176, the status at 156 as before, the last three moves (R77-R79)
  at 128 108 88, the keys in four lines at 64 44 24 4: "8 2 4 6 MOVE 5 PLAY", "+ SIDES  3 2 PLAYERS",
  "9 C47-C47 7 NEW 0 END", "1 LEVEL ÷ 960 × ABC". HTEXT still keeps seven moves (R73-R79). No new register: after the columns R34 is the piece x CHF (read again from BD), R36 the text, R33 the counter
  (R48 R49 are not free: the Chess960 castling by the keys keeps values in them across DRAWSQ).
- CHF is made by INIT (0 STO+), kept over 7 and ÷ and at the end when it is 1 (deleted when 0).
- The panel's last line: "1 LEVEL  ÷ 960  × ABC  0 END". IF 253 of 255, DO 56.
- INIT frees the opening book OB (0 STO) before it is made again, as BD and GL since v0.5.1: OB was made over the
  old one at each start, 7 and ÷, and over the one a stopped run left (BD GL GH OB TK NW NB stay after an error or
  EXIT). A memory error at the start was reported on the calculator (Victor, Nov 17).
- python/layout.py mock_letters, tests/test_chess47.py letters_tests (pixel for pixel, picked, a move, 7, × ×, 0).
- With the firmware's chess font: the same branch of DRAWSQ with the pieces' characters (one code a piece and
  colour), then GL's glyph rows and LBL :GLYPHS: can go (smaller, a faster start). Not tested on the calculator yet:
  ATEXT's GRMOD 1 and 3 are as the simulator has them from screen.c.

## Nov 8, 2026 - v0.5.2: ÷ in a Chess960 game goes back to normal chess (branch claude/chess47-960toggle)

- In a Chess960 game (BD (11, 7) not 0) ÷ starts a new game of normal chess, as 7 (LBL :NEWG:), as the DM42n
  version's 960 key. In a normal game ÷ asks for the number as before (÷ again: a random one). Simulator: after a
  Chess960 game, ÷ gives the fresh start's board, BD and screen; ÷ ÷ then a random Chess960 game again.
- 7 after a Chess960 game was already normal chess (CHN without the number; BD as a fresh start's).
- Easter egg: ÷ 1701 (NCC-1701, the Kobayashi Maru) starts a new game of normal chess with "KIRK RULES!" in the
  status line, for the forum's "beat the machine under the James T Kirk rules".
- The number's entry takes a fourth digit after 170 only (1701; 1704 and the like: "960: 000 TO 959").

## Nov 18, 2026 - v0.7.0: a third less memory, the build's macros (branch claude/chess47-opt)

Victor asked about a suggestion (Gemini) to pack CHESS47's piece-square tables bit by bit (8 bits a square at WSIZE 64)
or as 2 decimal digits a square. It was written for another engine: PT holds material + piece-square values (up to
±20 044, not 8 bits or 2 digits), it is computed at the start (packing saves no program bytes), and the search reads it
about once every 105 steps (2 720 reads in 286 508 steps over 5 positions at level 2): a decode of 8-12 steps a read
would cost about 10 %. Packing pays where reads are rare (GH, OB), not in PT. What was done instead:

1. **The build** (tools/build_chess47.py): macros, `DEF :NAME:` ... `ENDDEF`, written out (with a REM line) where
   `USE :NAME:` stands, and constants `@NAME` (python/layout.py BD: the rows of BD; MEM and GHM, the memory the start
   checks, computed from the sizes). The listing shows `@ST    (5)`, the forum file the row's name. Four IFs of the end
   (a test and one step) became the test alone: IF 254 -> 250. The same program (7 766 steps).
2. **The memory** (the start: 62 000 + 9 600 -> 43 000 + 4 800 bytes):
   - PT white's only. The piece-square values of python/chess47ref.py are the same on both wings (checked for the six
     kinds on every square), so black's table is white's turned round: value(-t, s) = -value(t, 121 - s) (a1 22 <->
     h8 99). The macros :PTW: (a piece of the colour c = R45) and :PTX: (the other colour's) read W = c x the value,
     row |p| + PT, column 60.5 + c (s - 60.5) (60.5 - c (s - 60.5) for the other colour); LBL :VAL: is :PTW: x c.
     PSTALL writes white's rows only. The twin is unchanged (the same values).
   - The undo data (6 numbers a ply) in the columns 1-6 of PT's rows 6-8: those columns are never a square. Row 5 is
     the state row and the empty piece's row (as row 11 was). BD 23 x 120 -> 14 x 120 (1 080 numbers, about 17 KB).
     INIT's clearing of a kept BD: rows 2-5 whole, the undo columns of rows 6-8.
   - GH 2 x 300 -> 1 x 300: key x 100 000 + move a ply (key < 2^32: up to 4.3E14, exact), the start's key in column 300
     (the ply q at column (q + 299) MOD 300 + 1). The moves read with 100000 MOD, so a record of v0.6.0 (moves in row 1)
     is read the same way, and the replay at the start writes it again as one row (tests: a saved game of v0.6.0).
     chess47sim.gh / gh_row give the moves (tests, match47, selfplay47).
   - OB 14 x 11 -> 14 x 2: five book moves to a number (25 digits), read in turn by LBL :OBNX: (R48 the rest).
     To be confirmed on the C47: a 25-digit number as a program step.
   - Found by the tests' Chess960 search: in Chess960's castling the king lands on its own rook, so MAKE's "piece
     taken" can be one's own; it is read as 0 there ((x - |x|) / 2 of x = c x piece) and the castling takes the rook's
     value off with VAL (40 random Chess960 positions, then the full tests).
   - A 13 x 64 PT of its own (Victor's idea, Nov 18) would save 728 numbers; the mirrored PT saves 840 (with the undo
     data, 1 080) and keeps one INDEX. A 6 x 64 matrix on top of it would save 336 more numbers (about 5 KB) for an
     INDEX switch and a mailbox -> 64 index on every read (about +10 % steps): not done.
3. **The speed:** DELTA keeps T, the column of to for its colour, in R44 (the piece taken's is 121 - T) and adds the
   values to c SC (one multiplication at the end); MAKE keeps T in R49; :CRSQ: is a macro (inlined twice). 22 positions
   at level 2 (the 12 of the tests and 10 of random games, seed 47): v0.6.0 1 443 347 steps, v0.7.0 1 505 142 (+4.3 %).
   NUPD and ALIGN were not inlined: NUPD would cost 2 IFs for 0.3 %, ALIGN returns from inside.
4. **The board in local registers** (the plan of Nov 1: RCL IND, one step a square instead of four) **cannot work**:
   in the firmware (src/c47/programming/lblGtoXeq.c fnExecute) every XEQ starts a new subroutine level with no local
   registers (currentNumberOfLocalRegisters = 0), and RCL IND of 112 + n reaches R.nn of the running level only
   (registers.c isValidIndirectRegisterParam). The engine's board is read in XEQ'd routines (GEN, ATT, MAKE, DELTA),
   so they would not see CHESS47's local registers; LocR also stops at 99 (registers.c allocateLocalRegisters), and
   the mailbox has 120 squares. c47sim already models it (locals per level). A test program for Victor (it shows the
   error on the calculator and times a matrix read, a register read and an XEQ / RTN) is on the branch
   claude/chess47-dev-opt (build/dev-opt/).

## Nov 18, 2026 - dev-opt: LOCT47, the test for the board in local registers (branch claude/chess47-dev-opt)

- Step 4 of the plan of Nov 18 (the board in local registers, `RCL IND`) cannot work in CHESS47: the firmware gives
  each `XEQ` level its own local registers (none until its own `LocR`), see v0.7.0 above and docs/DEVOPT.md.
- Instead: programs_rem/LOCT47.txt, built by tools/build_devopt.py into build/dev-opt/ (LOCT47.txt for rejig,
  LOCT47_doc.txt the listing): it times a matrix read, `RCL IND` global and local, `RCL R.nn`, `XEQ`/`RTN` on the
  calculator, then shows the error of a subroutine reading the caller's R.05. tests/test_devopt.py runs it in the
  simulator (213 steps; the timings, then "no local register R.05 at level 1").
- Waiting for Victor's numbers: they decide the next speed work (inlining, registers instead of matrix reads).

## Nov 18, 2026 - v0.7.1: a king never moves next to the other king (branch claude/chess47-kingrecap)

- Found by the influence test (claude/chess47-influence): the recapture rule added the taking king's 20 000 when
  the reply took S's king, so a king move next to the other king, onto a square S defends, looked legal (the twin
  and the C47 program: Ka5-b6 next to Kc6 in 2n5/3B4/2K5/k1N5/8/8/8/Q7 b, and two more).
- LBL :RECAP: (levels 2 and 3: CEVAL, ACEVAL) returns when the target is a king (7 steps); the twin's search and
  answers the same. The tests: the three positions (legal, as the twin); 1 500 random positions with the kings two
  squares apart at most: no illegal move at levels 2 and 3 (before: 3 in about 1 350 at level 2).

## Nov 18, 2026 - influence maps, a Python test (branch claude/chess47-influence)

- Victor: an 8 x 8 "influence matrix" engine, stronger? Measured first in Python: python/influence.py (the twin plus
  the maps at level 2, the twin unchanged), tools/influence47.py (710 games against the plain twin), docs/INFLUENCE.md.
- Best: the maps once after each root move, square control only (weight 2): +79 (+57 to +101) against level 2, about
  1060 on docs/ELO.md's scale; plain level 3 beats it by 170. On the C47 it would cost 5-6 times the time of a level-2
  move (about 30 maps of about 10 000 steps each): about what level 3 costs, for less than half its gain. Not ported.
- Found: the recapture rule adds the taking king's 20 000 when the reply took S's king, so the engine can play a king
  move next to the other king (three positions in docs/INFLUENCE.md, the C47 program in the simulator too). Fixed in
  v0.7.1 (claude/chess47-kingrecap, merged into this branch).

## Nov 18, 2026 - LOCT47 v0.2: the matrix commands against the matrix's size (branch claude/chess47-loct2)

- LOCT47 v0.1 on Victor's C47: the empty loop 360 us, a matrix read (1 RCL STOIJ RCLEL, 1 x 120) 1 630, RCL IND global
  120, local 130, RCL R.05 110, XEQ + RTN 670; the subroutine reading the caller's R.05: "Out of range" (docs/DEVOPT.md).
- The firmware copies the whole indexed matrix at every STOIJ / RCLEL / STOEL / RCLSEQ / STOSEQ (and back for a
  write): matrix.c callByIndexedMatrix. LOCT47 v0.2 times them on 1 x 120, 14 x 120 and 23 x 120 matrices, RCLSEQ, J+
  and INDEX, to know whether one big BD is the slow choice.

## Nov 18, 2026 - v0.8.0: BD split into small matrices (branch claude/chess47-split)

- LOCT47 v0.2 on Victor's DM42n (docs/DEVOPT.md): every element command copies the whole indexed matrix (and back
  for a write; STOIJ counts as one: store.c storeIjReal returns true): RCLEL 550 us on 1 x 120, 5 000 on 14 x 120,
  6 100 on 23 x 120; STOEL / STOIJ 800 / 7 950 / 12 900; J+ 6 200 on 23 x 120; INDEX 175. One matrix BD (v0.4: fewer
  steps, no INDEX switching) was the slow choice on the calculator.
- BD (14 x 120) -> BB the board (1 x 120, indexed by default), ML (3 x 120, rows 1-3: R38 and MLK's callers 1-3),
  ST (1 x 18), PT (7 x 78: row |p| + 1, column s - 21; the constants PM 39.5 and PX 79 for the mirrored columns), UN
  (3 x 6), KN SB CR (1 x 120). Every STOIJ on them has the INDEX of its matrix right before it (inserted by a script
  that read the row from the steps before it; :PTX: fixed by hand; INDEX sets I = J = 1, so the only element command
  that uses its caller's I, J, ADD's first RCLEL, always follows its caller's STOIJ on BB). INIT makes ML ST UN again
  for a kept game; the start frees and the end deletes the eight. The KNIGHTS marker indexes KN.
- python/time47.py: the time of a run with LOCT47's costs. 5 positions at level 2: v0.7.1 267.5 s (53.5 a move:
  STOIJ 119 s, RCLEL 63, other steps 31), v0.8.0 68.5 s (13.7 a move: STOIJ 17, RCLEL 10, INDEX 2.6). The seconds
  are an estimate (the README's 6-11 s came from 0.17 ms a step); Victor times a move on the C47.
- The start's memory: 39 000 + 4 800 bytes (v0.7.0 43 000 + 4 800).

## Nov 18, 2026 - v0.8.1: levels 4 and 5, STO J instead of STOIJ, two builds (branch claude/chess47-v081)

- Victor: two more levels, the size down (the tables), the firmware's functions for speed, a text build and a drawn
  build. The influence term (v0.9.0) was not kept: plain level 3 beats it by about 170 (docs/INFLUENCE.md).
- Levels 4 and 5: level 3 with 600 x 3^(level - 3) tenths (3 min, 9 min; the macro :BUDG: at the start and the key 1,
  whose cycle is (level + 5) MOD 6: 2 1 0 5 4 3). On v0.8.0 the 3 plies need about 70-265 s in the test positions
  (python/time47.py), so 60 s often cuts them short.
- The firmware's STOIJ (store.c storeIjReal) copies Y into the register I and X into J and returns "changed", so
  callByIndexedMatrix copies the whole matrix back (800 us on 1 x 120). RCLEL and the others read I and J (matrix.c
  getI/JRegisterAsInt). Now STO J (one-row matrices: I = 1 from the INDEX before, as every STOIJ had one) or
  STO J X<>Y STO I X<>Y (ML PT UN OB GL): the same stack. c47sim: STO / RCL I and J; the element commands check
  the index (the firmware: Out of range). 136 + 24 places; estimated 13.7 -> 11.0 s a level-2 move.
- The knights' masks (the KNIGHTS marker) and the book: STOSEQ in turn (512 -> 158 steps; the book's row STOIJs).
- INDEX "BB" out of the 8 innermost board-only loops (BB has one row: I stays 1).
- Two builds (REM ==== IF DRAW / ELSE / ENDIF; tools/build_chess47.py VARIANTS): build/draw/ (and build/CHESS47.txt,
  programs/, listings/: the drawn one) and build/text/ (no GL, no GLYPHS, no key ×; the macro :SQW: computes an
  empty square's column: 0 light, 5592405 x (1 + col MOD 2) dark). Text 6 271 steps, the start 31.8 KB; drawn 7 424,
  43.8 KB. tests: the same game in both, GL only in the drawn one.
- Where the time goes now (5 positions, estimated): MAKE 17 %, DELTA 14 %, ATT 11 %, GENSQ 8 %: PT (7 x 78)'s reads
  in MAKE and DELTA. #B was not needed (no bit count here; v0.9.0's influence has POPC).
- Release v0.8.1 (Nov 19): ÷ 1701 as chess47.pg5's Easter egg (Victor): CHN keeps the position 1701 as 1702 x 100000;
  INIT reads it as normal chess (1702 MOD) and then takes the C47's back rank but the king (R45 c = -R27 / |R27|:
  black, white when you play black; SC by LBL :VAL:, castling 7.5 + 4.5 c); BOOK skips when CHN's position is not 0
  (Chess960 and Kirk); the end keeps CHN's position (was BD (ST, 7), lost for Kirk); NOMOVE says KIRK WINS. IF 251 of
  255 (draw), 248 (text). No sound (no tone command run on a C47 yet). tests: kirk_tests (pg5's FENs, the twin's
  replies, the saved game, a mate). tools/speed47.py: level 3's 12.7 answers a second, the budgets of tools/elo47.py's
  levels 3, 4, 5 (Victor runs the ladder).
- v0.9.0 (Nov 19): the Free42 version (DM42 / DM42n stock firmware). tools/build_chess47.py builds a third variant,
  f42 (build/f42/: the drawn build with the source's REM ==== IF F42 sections: DRAWSQ calls zSQ); tools/build_free42.py
  converts it (STRUCT -> opposite test + GTO, each routine a global label in its own program, STOIJ, helpers z* for
  ATEXT / AGRAPH / keys / pauses / R-CLR / strings, the fonts and glyphs as AGRAPH strings in R100-R1299). tools/f42:
  the DM42's Free42 core with Intel's decimal library, headless (f42run; a stop command, a GETKEYA hook so polling
  hands back to the script). tests/test_free42.py: every step pasted, level 2 and 3 = chess47ref, the screens = the C47
  simulator (but the clock, a few pixels). C47: 1 in Y before the four one-row STO J that had none (STOIJ in Free42).
  Not on a DM42 yet: memory (about 110-120 KB estimated) and speed unknown; the pg5 rules (promotion choice, 50 moves,
  draw offers) not yet.
- v0.10.1 (Nov 20): the arrows did nothing on the C47 in v0.10.0 (Victor: only 5 worked). LBL :KEYIS: was
  1 - SIGN |R98 - X|: KEY? stores a long integer, the digits are long integers, and the firmware's ABS of a long
  integer only sets its sign tag to positive (magnitude.c magnitudeLonI), also for 0; SIGN reads the tag (sign.c
  signLonI): |53 - 53| SIGN is 1, so KEYIS was 0 for every key. Measured in the firmware's own simulator (c43's c47
  --headless, the program made by rejig): SIGN of 53 - 53 is 0, of |53 - 53| 1; X=0?, X≠0?, X>0?, X<0? are right on
  |0|. Now 1 - SIGN(R98 - X)^2 (SIGN ENTER ×): R49 10, -10, -1, 1, 0 for 8, 2, 4, 6, 5 there. c47sim does not keep
  long integers apart from reals, so tests/test_chess47.py refuses ABS right before SIGN in the build.
- v0.10.1, also (Nov 20): the clocks start after move 1 (Victor: before the first move White's clock ran). LBL :CLOCK1:
  multiplies the time since the last call by 1 - IP(1 / R96): 0 during move 1 (R96 = 1: White's and Black's first
  moves, a person's or the C47's, LIFE's signs of life too), 1 after (the C47's simulator: 0, 7, 7, 7 for R96 1, 2, 3,
  40). No SIGN (v0.10.1's long-integer 0) and no IF (250 of 255). TK still moves at each call, so the time starts at
  White's second move. In the simulator: 20 idle waits at the start leave 3000 / 3000 (v0.10.1: 2996).
- v0.12.2 (Dec 31): ▲ ▼ move the cursor up and down (Victor), on the C47 (keys 51 61) and the R47 (61 71: its ▲ ▼
  one row lower; the digits and the operators have the same codes on both, firmware assign.c kbd_std_C47 /
  kbd_std_R47*). The arrow block of the key loop asks VERS, αPOS of "R47" in it (0 R47, -1 C47): ▲ = 61 + 10 x that,
  as Almanac 47 v2.6.0 does; no register is free (R20-R99 used, a subroutine cannot read the caller's locals), so
  VERS runs at each key that reaches the arrows. Free42: 51 (zKM gives the DM42's ▲ ▼ as 51 61). No IF (draw 255,
  text 251), +14 steps. c47sim: VERS copied from Almanac 47's (self.model); chess47sim.run(model=). test_chess47: ▲ ▲ ▼
  4 on both models, the other model's code does nothing. VERS in a program needs a firmware from 20 Dec 2026 on;
  VERS and αPOS still to be run on a C47 / R47 by Victor.
- v0.13.0 (Dec 31): one C47 / R47 program (Victor), the pieces as the firmware's chess glyphs: what was the text
  build. The drawn build (GL, LBL :GLYPHS:, the key ×) is gone from the C47; its code stays for the Free42 build only
  (the DM42 firmware has no chess glyphs). The source has one kind of marker: REM ==== IF DRAW / ELSE / ENDIF became
  IF F42 / ELSE F42 / ENDIF F42, and the drawn code inside the C47-only parts (81 lines: the C47's drawn DRAWSQ
  loops, GL's INDEX, the help line's "× ♞") went. tools/build_chess47.py: VARIANTS c47 (build/CHESS47.txt,
  programs/, listings/, the forum file) and f42 (build/f42/); build/draw/ and build/text/ removed. The C47 program
  is the old text build step for step but CHF: deleted at the end every time (the text build left CHF 1 on the
  calculator). 7 289 steps (drawn 8 345: -1 056), the start 31 800 bytes free (43 800), IF 251 (4 free); the f42
  source unchanged step for step. tools/build_free42.py: GL from python/layout.py (it ran the drawn build in the
  simulator for it; the same 32 x 24 words). build/free42/ regenerated: it had missed v0.12.2's ▲ ▼ (only
  build_chess47.py was run then). Tests: the boards against layout.mock_glyphs; test_free42 compares Free42's board
  with layout.mock / mock_letters and the rest with the C47 program's screen. MANUAL: the C47 / R47 only (no
  "Two versions", no Free42 section; 9_letters.png and 11_text.png removed).
- v0.13.0, also: two bugs of the glyph program, found once test_chess47 ran on it (it ran on the drawn build only):
  1. Chess960 castling stopped the program (RCLEL out of range): LBL :PLAYED: drew the rook's squares as RCL 48
     XEQ :DRAWSQ: RCL 49 XEQ :DRAWSQ:, and DRAWSQ uses R48 R49 when it draws a glyph (the twin; v0.11.0) or the
     cursor (v0.12.1's words). In Chess960 R48 is the king's target (a piece: R49 overwritten); in normal chess R48
     is the rook's empty first square (untouched), so normal castling was fine. Also in the drawn build with ×
     (v0.11.0-v0.12.2). Now :ROOKS: / :KT960: again before the second square (they read R41 R42 R45 only;
     DRAWSQ writes R30-R36 R48 R49 R99 only). +2 steps.
  2. LBL :BOARD: (v0.11.1, the glyph build only): 1 - SIGN |s - R28| (the cursor's empty light square drawn at
     the start) was ABS then SIGN of a long integer: 1 for 0 on the C47 (v0.10.1's trap; test_chess47 refuses it),
     so a game resumed with the cursor on an empty light square had no cursor frame. Now SIGN ENTER ×. +1 step.

## Dec 31, 2026 - v0.13.1: comments to c43's AGENTS.md (branch claude/chess47-comments)

- c43 draft MR !2193 (CHESS47 0.13.0) was checked against c43's AGENTS.md: section 8.3 refuses some words in merge
  request text, commit notes and code comments (stand, rest, carry, pin, canon ...), the machine verbs with the
  calculator or a register as subject (reads, knows, thinks, sees, holds ...) and filler (just, simply ...); 8.1
  refuses history in comments. The .p47u's comments had 31 such words (5 in the help) and about 30 version notes.
- The words rewritten in place in programs_rem/CHESS47.txt, tools/forum/CHESS47.txt and tools/build_forum.py
  ("the C47 thinks" -> "searches", "what stands on" -> "what sits on", "the rest of the game" -> "until the game
  ends", "reads it" -> "uses it" / "takes it" ...); my own v0.12.2 / v0.13.0 labels taken out of the source.
- build_forum.py: no_history() takes the version notes out of the forum file only (HISTORY_EDITS for the sentences
  that tell what changed, HISTORY_RULES for the labels "v0.x.y:", "(v0.x.y)", "since v0.x.y"); they stay in
  programs_rem/ and the listings. HISTORY_KEPT: the version line, @ Tested, LOCT47 v0.2, the old saved games read.
- test_forum: no refused word in any '@' line, no version label outside HISTORY_KEPT (both fail on the 0.13.0 file).
- The steps are unchanged: build/CHESS47.txt, the .p47 and the CHD check number are the same as v0.13.0's.

## Dec 31, 2026 - v0.13.2: where CHESS.d47 is (branch claude/chess47-d47help)

- c43's maintainer asked for CHESS.d47 in res/PROGRAMS (the packages' PROGRAMS folder, known to every user), not
  res/DATA (MR !2193, d2f636fed). The forum help, the MANUAL, the README and the source comment now say: in the
  PROGRAMS folder next to CHESS47 (or the release zip, build/CHESS.d47), to copy into the calculator's DATA
  folder; the program still loads DATA/CHESS.d47. Comments and documents only: the steps are v0.13.0's.

## Dec 31, 2026 - v0.13.3: the matrices CST, CML, CKN (branch chess47-names)

- Found on a DM42n with Almanac 47 2.6.1 installed: CHESS47 stores and deletes the matrices ST and ML at its start and
  end, and Almanac 47 keeps its star catalogue (NAVINIT's ST) and its Moon series (ML) there, so a game left the almanac
  without them; KN is also a work variable of ALMA47. Renamed in the C47 source, python/layout.py (MATS, BD, the
  constants @CST @CSTR ...), tools/build_chess47.py (D47) and the tests: CST, CML, CKN, which no program of c43's
  res/PROGRAMS uses (checked with every .p47u there and ALMA47 / NAVINIT / MOON47).
- CHESS.d47 is written again (CKN; CHD 4188435876): an old file is refused by the check number and the tables are
  worked out. IMPORTr of an old file (v0.12.0 - v0.13.2) still brings its table as KN: deleted right after IMPORTr
  (SF IGN1ER, DELITM "KN", CF IGN1ER; tests/test_d47.py case 3 found it). 7 292 steps (3 more).
- C47 / R47 only: the Free42 build (tools/build_free42.py, tests/test_free42.py) is not rebuilt in this version.
