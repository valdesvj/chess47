# MicroChess 47 (2.0) against CHESS47 (level 2)

`python3 tools/mmatch47.py --games 10 --level 2 --seed 1`: the engines' twins (the same moves as the calculator), every move refereed by python-chess. **MicroChess 47: 5.5 / 10.**

| game | white | black | result | plies | end |
|---|---|---|---|---|---|
| 1 | MicroChess | CHESS47 | 0-1 | 86 | checkmate |
| 2 | CHESS47 | MicroChess | 0-1 | 26 | checkmate |
| 3 | MicroChess | CHESS47 | 0-1 | 90 | checkmate |
| 4 | CHESS47 | MicroChess | 1/2-1/2 | 41 | threefold repetition |
| 5 | MicroChess | CHESS47 | 0-1 | 90 | checkmate |
| 6 | CHESS47 | MicroChess | 0-1 | 56 | checkmate |
| 7 | MicroChess | CHESS47 | 1-0 | 9 | checkmate |
| 8 | CHESS47 | MicroChess | 1/2-1/2 | 41 | threefold repetition |
| 9 | MicroChess | CHESS47 | 1/2-1/2 | 26 | threefold repetition |
| 10 | CHESS47 | MicroChess | 0-1 | 56 | checkmate |

## The games

```
[Event "?"]
[Site "?"]
[Date "????.??.??"]
[Round "1"]
[White "MicroChess 47 2.0"]
[Black "CHESS47 level 2"]
[Result "0-1"]

1. e4 e5 2. Nf3 Nf6 3. Nxe5 d6 4. Bb5+ Nc6 5. Bxc6+ bxc6 6. Nxc6 Qd7 7. Nd4 Nxe4 8. Qe2 f5 9. Qh5+ g6 10. Qe2 a5 11. Nc3 c5 12. Nb3 h5 13. d3 a4 14. Nd2 a3 15. b3 c4 16. Nxc4 h4 17. Nb6 Qc6 18. Nxa8 Qxc3+ 19. Bd2 Qxa1+ 20. Bc1 Qxc1+ 21. Qd1 Qxd1+ 22. Kxd1 Nxf2+ 23. Ke2 Nxh1 24. Nc7+ Kd8 25. Nb5 d5 26. d4 Be6 27. Kf3 g5 28. Nc3 Bd6 29. h3 Ng3 30. Nb5 Ne4 31. Ke3 Bb4 32. Kf3 f4 33. g4 fxg3 34. Ke3 Bxh3 35. Kf3 Bf5 36. Na7 h3 37. Nc6+ Kc8 38. Na7+ Kb8 39. Nc6+ Ka8 40. Nxb4 Be6 41. Nc6 g2 42. Ne7 g1=Q 43. Ng6 Qf2# 0-1
[Event "?"]
[Site "?"]
[Date "????.??.??"]
[Round "2"]
[White "CHESS47 level 2"]
[Black "MicroChess 47 2.0"]
[Result "0-1"]

1. e4 e5 2. Nf3 Qf6 3. d4 Bb4+ 4. Nbd2 exd4 5. a4 Qf4 6. Nxd4 Qxe4+ 7. Ne2 d5 8. c4 dxc4 9. f4 Bg4 10. h4 Qe3 11. b3 cxb3 12. Qxb3 Qxb3 13. Nd4 Qg3# 0-1
[Event "?"]
[Site "?"]
[Date "????.??.??"]
[Round "3"]
[White "MicroChess 47 2.0"]
[Black "CHESS47 level 2"]
[Result "0-1"]

1. e4 d5 2. Bb5+ Nc6 3. Qh5 dxe4 4. Bxc6+ bxc6 5. d4 Qxd4 6. c3 Qd5 7. Bg5 e5 8. a4 Nf6 9. Qe2 a5 10. g3 h5 11. h4 Be6 12. Rh2 Bd6 13. Rg2 O-O 14. Rh2 c5 15. Na3 c4 16. Nc2 c5 17. Ne3 Qd3 18. Qxd3 cxd3 19. Rd1 Nd5 20. Nc4 Bc7 21. Rd2 f5 22. Nh3 f4 23. Ng1 f3 24. b3 Nxc3 25. Be7 Bxc4 26. bxc4 Nxa4 27. Ra2 Nc3 28. Ra3 Ne2 29. Nh3 Rf7 30. Bxc5 Nd4 31. Ng5 Rf6 32. Nxe4 Rf5 33. Rxd3 g5 34. hxg5 a4 35. g6 a3 36. Nc3 a2 37. Rh4 a1=Q+ 38. Nd1 Ra2 39. Bxd4 exd4 40. Re4 Be5 41. g4 hxg4 42. Rxg4 Qc1 43. Rh4 Qxc4 44. Nb2 Rxb2 45. Ra3 Qe2# 0-1
[Event "?"]
[Site "?"]
[Date "????.??.??"]
[Round "4"]
[White "CHESS47 level 2"]
[Black "MicroChess 47 2.0"]
[Result "1/2-1/2"]

1. c4 e5 2. Nc3 Qh4 3. d4 Bb4 4. dxe5 Qxc4 5. e4 Qxe4+ 6. Qe2 Bxc3+ 7. bxc3 Qd5 8. Nf3 Nc6 9. a4 Nge7 10. g4 Ng6 11. h4 Rb8 12. Be3 a5 13. c4 Qe4 14. g5 Ra8 15. c5 Qb4+ 16. Kd1 Qb3+ 17. Kc1 Qc3+ 18. Kb1 Qb4+ 19. Kc1 Qc3+ 20. Kb1 Qb4+ 21. Kc1 1/2-1/2
[Event "?"]
[Site "?"]
[Date "????.??.??"]
[Round "5"]
[White "MicroChess 47 2.0"]
[Black "CHESS47 level 2"]
[Result "0-1"]

1. e4 d5 2. Bb5+ Nc6 3. Qh5 dxe4 4. Bxc6+ bxc6 5. d4 Qxd4 6. c3 Qd5 7. Bg5 e5 8. a4 Nf6 9. Qe2 a5 10. g3 h5 11. h4 Be6 12. Rh2 Bd6 13. Rg2 O-O 14. Rh2 c5 15. Na3 c4 16. Nc2 c5 17. Ne3 Qd3 18. Qxd3 cxd3 19. Rd1 Nd5 20. Nc4 Bc7 21. Rd2 f5 22. Nh3 f4 23. Ng1 f3 24. b3 Nxc3 25. Be7 Bxc4 26. bxc4 Nxa4 27. Ra2 Nc3 28. Ra3 Ne2 29. Nh3 Rf7 30. Bxc5 Nd4 31. Ng5 Rf6 32. Nxe4 Rf5 33. Rxd3 g5 34. hxg5 a4 35. g6 a3 36. Nc3 a2 37. Rh4 a1=Q+ 38. Nd1 Ra2 39. Bxd4 exd4 40. Re4 Be5 41. g4 hxg4 42. Rxg4 Qc1 43. Rh4 Qxc4 44. Nb2 Rxb2 45. Ra3 Qe2# 0-1
[Event "?"]
[Site "?"]
[Date "????.??.??"]
[Round "6"]
[White "CHESS47 level 2"]
[Black "MicroChess 47 2.0"]
[Result "0-1"]

1. d4 Nc6 2. e4 Nf6 3. Nc3 Nb4 4. Nge2 c6 5. a4 Qa5 6. f4 Qh5 7. h4 Qg4 8. Be3 Rb8 9. b3 d6 10. e5 dxe5 11. fxe5 Nh5 12. g3 Qf3 13. Bg2 Qxg2 14. Rg1 Qh2 15. Ne4 Bf5 16. N2c3 Nxc2+ 17. Kf1 Nxe3+ 18. Ke1 Qxg1+ 19. Kd2 Nxd1 20. Rxd1 Qxd4+ 21. Kc1 Qe3+ 22. Kb1 Qxc3 23. b4 Bxe4+ 24. Ka2 Qc2+ 25. Ka1 Qxd1+ 26. Ka2 Qxa4+ 27. Kb2 Qxb4+ 28. Ka1 Qa3# 0-1
[Event "?"]
[Site "?"]
[Date "????.??.??"]
[Round "7"]
[White "MicroChess 47 2.0"]
[Black "CHESS47 level 2"]
[Result "1-0"]

1. e4 c6 2. Qh5 d5 3. e5 Nd7 4. e6 Nc5 5. Qxf7# 1-0
[Event "?"]
[Site "?"]
[Date "????.??.??"]
[Round "8"]
[White "CHESS47 level 2"]
[Black "MicroChess 47 2.0"]
[Result "1/2-1/2"]

1. c4 e5 2. Nc3 Qh4 3. d4 Bb4 4. dxe5 Qxc4 5. e4 Qxe4+ 6. Qe2 Bxc3+ 7. bxc3 Qd5 8. Nf3 Nc6 9. a4 Nge7 10. g4 Ng6 11. h4 Rb8 12. Be3 a5 13. c4 Qe4 14. g5 Ra8 15. c5 Qb4+ 16. Kd1 Qb3+ 17. Kc1 Qc3+ 18. Kb1 Qb4+ 19. Kc1 Qc3+ 20. Kb1 Qb4+ 21. Kc1 1/2-1/2
[Event "?"]
[Site "?"]
[Date "????.??.??"]
[Round "9"]
[White "MicroChess 47 2.0"]
[Black "CHESS47 level 2"]
[Result "1/2-1/2"]

1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. c3 Nf6 5. d4 exd4 6. cxd4 Nxd4 7. Nxd4 Nxe4 8. Bxf7+ Kxf7 9. Qh5+ Kg8 10. Qd5+ Kf8 11. Qf5+ Kg8 12. Qd5+ Kf8 13. Qf5+ Kg8 1/2-1/2
[Event "?"]
[Site "?"]
[Date "????.??.??"]
[Round "10"]
[White "CHESS47 level 2"]
[Black "MicroChess 47 2.0"]
[Result "0-1"]

1. d4 Nc6 2. e4 Nf6 3. Nc3 Nb4 4. Nge2 c6 5. a4 Qa5 6. f4 Qh5 7. h4 Qg4 8. Be3 Rb8 9. b3 d6 10. e5 dxe5 11. fxe5 Nh5 12. g3 Qf3 13. Bg2 Qxg2 14. Rg1 Qh2 15. Ne4 Bf5 16. N2c3 Nxc2+ 17. Kf1 Nxe3+ 18. Ke1 Qxg1+ 19. Kd2 Nxd1 20. Rxd1 Qxd4+ 21. Kc1 Qe3+ 22. Kb1 Qxc3 23. b4 Bxe4+ 24. Ka2 Qc2+ 25. Ka1 Qxd1+ 26. Ka2 Qxa4+ 27. Kb2 Qxb4+ 28. Ka1 Qa3# 0-1
```
