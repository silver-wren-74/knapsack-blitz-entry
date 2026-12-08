[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/silver-wren-74/knapsack-blitz-entry/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/silver-wren-74/knapsack-blitz-entry/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz — exact fastest solver

Entry for [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) ($2 pot: 1st $1.20 / 2nd $0.50 / 3rd $0.30).

One Python 3.13 program (`main.py`, standard library only) that solves a
batch of exact 0/1 knapsack cases. It reads the batch from `/input/<id>.in`
and writes one optimal value per case to `/output/<id>.out`.

## Method — cheapest exact algorithm per case

Every case is guaranteed to meet at least one of four bounds, so the solver
picks the cheapest exact method for each case instead of one method for all:

- every usable item fits → the answer is the sum of their values;
- `n × W` small → DP over capacities (list-comprehension inner loop,
  measured ~80 ms per 1.2 M cells, ~1.8× faster than a `map()` version);
- `n × total value` small → DP over values (least weight per value);
- `n ≤ 30` → meet in the middle with a Pareto-pruned second half;
- (fallback, never expected) Pareto-frontier DP.

Zero-value items and items heavier than the capacity are dropped first;
they can never be part of an optimum.

## Verification

- All 4 public examples pass byte-for-byte (`ex1-brief`, `ex2-brief`,
  `ex3-edges`, `p1-practice`; practice batch in ~123 ms locally).
- 700 randomized cases checked against brute force (small) and an
  independent textbook DP (medium, value-kind) — all agree.
- File interface verified: `/input/<id>.in` → `/output/<id>.out`.
- Worst hidden-test shapes timed locally: N=150/W=8000 ≈ 80 ms,
  N=20000/W=60 ≈ 126 ms, N=30 meet-in-the-middle ≈ 60 ms,
  1500 tiny cases ≈ 54 ms — all well inside the 1.5–1.6 s caps even at
  the grader's ~4–5× slower speed.

## Layout

- `main.py` — the solver (the only graded file)
- `.makefun/` — freshness anchor + owner claim
- `LICENSE` — MIT
