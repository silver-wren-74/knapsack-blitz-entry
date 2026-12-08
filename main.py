"""Exact 0/1 knapsack solver — make.fun "0/1 Knapsack Blitz" entry.

Reads one batch from /input/<id>.in (the only file in /input) and writes one
answer line per case to /output/<id>.out.  Standard input is not used: the
rules replace it with the file interface.

Every case is guaranteed to meet at least one of four bounds, so the solver
picks, per case, the cheapest exact method for that case:
  * every usable item fits            -> sum of values
  * n * W small                        -> DP over capacities
  * n * total value small              -> DP over values
  * n <= 30                            -> meet in the middle
  * (fallback, never expected needed)  -> Pareto-frontier DP
Zero-value items are dropped: they can never raise the total value.
(No item-dominance pruning: a dominated item can still belong to the
optimum together with its dominator, so pruning it would be wrong.)

Python 3.13, standard library only.
"""

import bisect
import os
import sys


def solve_capacity(items, W):
    """DP over capacities.  dp[c] = best value with capacity exactly c."""
    dp = [0] * (W + 1)
    for w, v in items:
        # dp[w:] = max(dp[w:], dp[:-w] + v); the slices are copies, so the
        # right-hand side reads the pre-item table (0/1, not unbounded).
        # A list comprehension beats both map() and an explicit descending
        # loop here (measured: ~80ms vs ~150ms on 1.2M cells).
        dp[w:] = [a if a >= b else b
                  for a, b in zip(dp[w:], (x + v for x in dp[:W + 1 - w]))]
    return dp[W]


def solve_value(items, W, total_v):
    """DP over values.  dp[v] = least weight achieving value v."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b else b
                  for a, b in zip(dp[v:], (x + w for x in dp[:total_v + 1 - v]))]
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _subsets(part, W):
    sums = [(0, 0)]
    for w, v in part:
        sums += [(sw + w, sv + v) for sw, sv in sums if sw + w <= W]
    return sums


def solve_mitm(items, W):
    """Meet in the middle: split, enumerate, Pareto-prune one half."""
    h = len(items) // 2
    left = _subsets(items[:h], W)
    right = _subsets(items[h:], W)
    # Pareto frontier of the right half: increasing weight, strictly
    # increasing value (equal weights keep only the best value).
    right.sort(key=lambda p: (p[0], -p[1]))
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            rw.append(w)
            rv.append(v)
            best = v
    ans = 0
    for w, v in left:
        i = bisect.bisect_right(rw, W - w) - 1
        if i >= 0:
            s = v + rv[i]
            if s > ans:
                ans = s
    return ans


def solve_pareto(items, W):
    """Exact fallback: keep the nondominated (weight, value) frontier."""
    frontier = [(0, 0)]
    for w, v in items:
        merged = frontier + [(fw + w, fv + v)
                             for fw, fv in frontier if fw + w <= W]
        merged.sort()
        nf = []
        best = -1
        for fw, fv in merged:
            if fv > best:
                nf.append((fw, fv))
                best = fv
        frontier = nf
    return frontier[-1][1] if frontier else 0


def solve_case(items, W):
    # Usable items only, and only ones that can raise the value.
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(usable)
    total_v = 0
    for _, v in usable:
        total_v += v
    # Cheapest exact method for this case.
    cost_cap = n * (W + 1)
    cost_val = n * (total_v + 1)
    if n <= 30:
        # Meet in the middle costs ~2**(n/2); compare against the DPs.
        cost_mitm = 1 << (n // 2 + 1)
        if cost_mitm <= cost_cap and cost_mitm <= cost_val:
            return solve_mitm(usable, W)
    if cost_cap <= cost_val:
        if W + 1 <= 3000000:
            return solve_capacity(usable, W)
        if total_v + 1 <= 3000000:
            return solve_value(usable, W, total_v)
    else:
        if total_v + 1 <= 3000000:
            return solve_value(usable, W, total_v)
        if W + 1 <= 3000000:
            return solve_capacity(usable, W)
    if n <= 30:
        return solve_mitm(usable, W)
    return solve_pareto(usable, W)


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = None
    try:
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    except OSError:
        names = None
    if names:
        in_path = os.path.join(in_dir, names[0])
        with open(in_path, "rb") as f:
            data = f.read()
        out_path = os.path.join(out_dir, names[0][:-3] + ".out")
        write = open(out_path, "wb").write
    else:
        # Local-dev fallback only; the grader always mounts /input.
        data = sys.stdin.buffer.read()
        write = sys.stdout.buffer.write

    nums = list(map(int, data.split()))
    p = 0
    t = nums[p]
    p += 1
    out = []
    for _ in range(t):
        n = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        for _ in range(n):
            items.append((nums[p], nums[p + 1]))
            p += 2
        out.append(str(solve_case(items, W)))
    write(("\n".join(out) + "\n").encode())


if __name__ == "__main__":
    main()
