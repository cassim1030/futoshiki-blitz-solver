# Futoshiki Blitz — Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/cassim1030/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/cassim1030/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun competition
[Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).
`main.py` (Python 3.13, standard library only) reads a batch of up to
32 Futoshiki puzzles (4x4 to 8x8) from `/input/<id>.in` and writes each
solved grid to `/output/<id>.out`. Method: every cell's possible values
are a bitmask; a work queue propagates each shrink — a settled value
leaves its row and column, and each inequality trims the smaller cell
below the larger one's largest remaining value and the larger cell
above the smaller one's smallest, so bounds travel through empty
cells. Search branches on the cell with the fewest values left.
Inequality chains also seed each cell's initial bounds from the
longest chain through it. All runs are deterministic and byte-identical.
