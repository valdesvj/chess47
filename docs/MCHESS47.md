# MicroChess 47 (MCHESS47), experimental

Peter Jennings' **MicroChess** (KIM-1, 1976), the first chess program sold for a home computer, on the C47 / R47
(and the DM42n with the C47 firmware), on CHESS47's board and screen. The C47 plays as MicroChess played:

- its move generator;
- its counting of each move (the replies and the side's next moves, and the captures followed down to five levels:
  JANUS, COUNTS, TREE);
- its STRATGY sums (8-bit, with the 6502's carries), CKMATE and the PUSH of the best move;
- its opening, the Giuoco Piano, for as long as you follow it.

The routines keep their 6502 names in the source.

![the start](MCHESS47_start.png) ![the C47 plays white](MCHESS47_play.png)

| | |
|---|---|
| Start | `XEQ "MCHES47"` (v0.2.0: 7 characters, so rejig converts it; v0.1.0's MCHESS47 had 8). The files keep the name MCHESS47 |
| File | `build/MCHESS47.txt` (convert with rejig: `python3 tools/build_p47.py MCHESS47` writes `build/p47/MCHESS47.p47`), source: `programs_rem/MCHESS47.txt`, built by `python3 tools/build_mchess47.py` |
| Needs | the same firmware as CHESS47 (STRUCT, ATEXT, GRFNT, AGRAPH, the bitwise commands, the chess glyphs: 00.109.06.00a1.RC1 or later) |
| Size | 4 359 steps, about 12.0 KB (.p47, estimated); CHESS47 is 8 331. The start needs 6 000 bytes free (v0.1.0: 18 000, the piece glyphs stored in GL) |
| While it runs | the matrix BB (1 × 168: the board, the piece squares, the offsets), the variable LED. The pieces are the firmware's chess glyphs, as in CHESS47 |
| At the end (0) | your stack and LASTx as before; R00-R19 untouched, R20-R99 cleared; BB and LED deleted (and a GL left by v0.1.0); WSIZE 64, your integer mode back, GRMOD 0, GRFNT 20. No game is kept |

## The two modes (key 1, a new game)

**1976**, pure MicroChess (the default):
- your moves are not checked: any square that does not hold one of your own pieces;
- no en passant and no promotion; castling is the king two squares from e1 / e8, and its rook goes along (the KIM
  player moved the rook by hand);
- the C47 resigns when its best move is worth less than 15 (MicroChess's MATE path: mate, stalemate or lost);
- a king taken ends the game.

**2.0** keeps the same search and adds the rules:
- castling (not out of, through or into check), en passant, promotion to a queen (the queen then moves and counts
  as one);
- your moves must be legal;
- checkmate and stalemate end the game;
- the C47 always plays its best legal move and never resigns.

## Keys

| key | |
|---|---|
| 8 2 4 6 | the cursor |
| 5 | picks a piece, then plays it to the cursor (5 on the same square drops it) |
| + | swaps sides (the C47 plays the side to move) |
| 3 | two players (the C47 only checks the moves in 2.0) |
| 9 | the C47 against itself (a key stops it) |
| 7 | a new game |
| 1 | 1976 / 2.0 (a new game) |
| 0 | ends |

The panel shows the last three moves as from-to (e2-e4). Above them is the C47's last move as the KIM's LED display
showed it: the piece (0-F: K Q R R B B N N, then the pawns P × 8), the square it left and its target. The squares are
MicroChess's, in hex: row × 16 + column, counted from the h-file, with the C47's side at the bottom. For example,
`0F 13 33` is the e-pawn from e2 to e4.

## Speed

MicroChess looks at every move, every reply, the side's next moves and the captures that follow, with no pruning. On
the KIM-1's 1 MHz 6502 that took from a few seconds to a few minutes. Here, in the simulator's step count:

- **1976:** about 293 000 steps a move on average (about 50 s on the C47), 1 092 000 at most (about 186 s);
- **2.0:** about 300 000 on average (about 51 s), 641 000 at most (about 109 s).

These are the 32 positions of each mode in `tests/test_mchess47.py 2` (games of half its own moves and half random
ones). A position full of captures takes longest, because TREE follows every capture down to five levels.

This uses the same seconds-per-step estimate as CHESS47's (*Speed* in the README). It has not yet been timed on a
C47.

The program computes the same counts, in the same order of captures, as the step-for-step reference, with a few
shortcuts:
- in TREE's levels only the captures are generated (the other moves do nothing there);
- the moves are counted a piece at a time when nothing is checked (STATE 8 and 12, and STATE 0 for a piece that is
  not pinned);
- the pins are found once a generation.

The first version, without them, took about 990 000 steps a move on average in the same test (about 170 s).

## Tested

`python3 tests/test_mchess47.py [n]`, in the simulator:

1. **The reference against the original.** `python/mchess47ref.py` (the engine in Python) against Peter Jennings'
   6502 code itself (`docs/microchess/Microchess6502.txt`, run by `tests/mos6502.py`, a small 6502 assembler and
   emulator; `tests/mc6502.py` sets up its board): the same move and value, or both resign, in 24 positions (309
   in a longer run).
2. **2.0's rules.** The legal moves of 1 326 positions of 12 random games are python-chess's (promotion to a queen
   only), and the mates are found.
3. **The program against the reference.** `:GO:` in the simulator gives the same move and value in 16 positions of
   each mode.
4. **The keys.**
   - The start screen.
   - The C47 playing white: 1. e2-e4 from the book, LED `0F 13 33`.
   - Your e2-e4 and the C47's reply (the reference's).
   - Key 1 switches to 2.0.
   - 1976 takes e2-e5; 2.0 refuses it, and refuses d7-d6 when the bishop on b5 pins the pawn.
   - Castling e1-g1 with the keys (the rook goes to f1) in both modes.

**Against CHESS47:** `python3 tools/mmatch47.py` plays MicroChess 2.0 against CHESS47 at level 2, using the two
engines' Python twins (the same moves as the programs). python-chess referees every move and checks both boards.
MicroChess scores **5.5 / 10** ([MCHESS47_MATCH.md](MCHESS47_MATCH.md)): 5 wins, 3 draws by repetition, 2 losses.
In one game CHESS47 (two plies) walks into a mate in one (1. e4 c6 2. Qh5 d5 3. e5 Nd7 4. e6 Nc5?? 5. Qxf7#). Only
2.0 plays these games: 1976 follows the KIM's rules, which a referee of the real rules cannot follow.

**Still to be confirmed on a C47.** Every command MCHESS47 uses has already run on a C47 in CHESS47 or another 47
program (`RCL+ IND` and `RCL÷` in Almanac 47). It has the same `→REAL` at the start as CHESS47, also still to be
confirmed. New: the number literals of up to 32 digits as program steps (the offsets, the points, the opening),
read with `÷`, `IP` and `MOD`. CHESS47's longest are 25 digits.

## Files

| | |
|---|---|
| `programs_rem/MCHESS47.txt` | the commented source (STRUCT, named labels), with MicroChess's licence |
| `tools/build_mchess47.py` | writes `programs/MCHESS47.txt`, `build/MCHESS47.txt`, `listings/MCHESS47_*.txt` (CHESS47's build tools) |
| `python/mchess47ref.py` | the engine in Python, step for step as the program |
| `python/mchess47sim.py` | runs the program in the simulator and writes the two screens above |
| `tests/test_mchess47.py`, `tests/mos6502.py`, `tests/mc6502.py` | the tests; the 6502 emulator; MicroChess's board for it |
| `tools/mmatch47.py` | the match against CHESS47, written to `docs/MCHESS47_MATCH.md` |
| `docs/microchess/Microchess6502.txt` | the original source as published at benlo.com, with its licence |

## Credit and licence

MicroChess: **Kim-1 MicroChess © 1976-2005 Peter Jennings, www.benlo.com**. The 6502 source is published there
under a BSD-style licence: redistribution in source and binary forms, with or without modification, is allowed if
the copyright notice, the conditions and the disclaimer are kept. They are kept in full in
`docs/microchess/Microchess6502.txt` and at the top of `programs_rem/MCHESS47.txt`. The author's name may not be used
to endorse or promote derived products without permission: MicroChess 47 is not endorsed by Peter Jennings. The
source on benlo.com was adapted for a serial terminal by Daryl Rictor (2002) and corrected by Bill Forster (2005).
The KIM-1 manual of 1976 carries an older, stricter copyright notice; the BSD terms above are the ones the author
published with the source.

The rest (the board, the screen, the keys, the C47 code) is CHESS47's, under the GNU GPL v3 like the rest of this
repository.
