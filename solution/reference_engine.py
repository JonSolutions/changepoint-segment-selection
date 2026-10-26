"""
Reference implementation of exact penalized optimal segmentation.

Disclosed rules (see instruction.md):
  - segment cost(i, j) = sum of squared deviations from the segment's
    own mean over y[i:j) (i inclusive, j exclusive).
  - total cost of a changepoint set {c_1 < ... < c_k}, 0 < c_i < n,
    splitting y into k+1 segments, is the sum of each segment's cost
    plus beta * k.
  - every resulting segment must have length >= min_segment_length.
  - the answer is the changepoint set achieving the global minimum
    total cost; when more than one achieves the exact minimum, the
    tie-break is: fewest changepoints first, then the lexicographically
    smallest sorted tuple of changepoint indices.

This is a full O(n^2) dynamic program with no pruning -- correct by
exhaustive consideration of every valid predecessor at every step, and
straightforward enough that reproducing it isn't the point of this
task. The bookkeeping that actually matters (and is where the shipped
package's defects live) is: (a) keeping the canonical tie-broken
changepoint set consistent with the numeric cost computed for it, and
(b) getting the minimum-segment-length boundary condition exactly
right.
"""
from __future__ import annotations

_EPS = 1e-9


def _prefix_sums(y):
    n = len(y)
    s1 = [0.0] * (n + 1)
    s2 = [0.0] * (n + 1)
    for i, v in enumerate(y):
        s1[i + 1] = s1[i] + v
        s2[i + 1] = s2[i] + v * v
    return s1, s2


def _segment_cost(s1, s2, i, j):
    """RSS of y[i:j) around its own mean, using prefix sums."""
    n = j - i
    total = s1[j] - s1[i]
    total_sq = s2[j] - s2[i]
    mean = total / n
    return total_sq - 2 * mean * total + n * mean * mean


def _better(a, b):
    """True if candidate `a` = (cost, num_cps, cps_tuple) is preferred
    over `b` under the disclosed tie-break: lower cost; on a near-tie
    (within _EPS), fewer changepoints; on a further tie, the
    lexicographically smaller changepoint tuple."""
    if b is None:
        return True
    cost_a, k_a, cps_a = a
    cost_b, k_b, cps_b = b
    if cost_a < cost_b - _EPS:
        return True
    if cost_a > cost_b + _EPS:
        return False
    if k_a != k_b:
        return k_a < k_b
    return cps_a < cps_b


def detect(y, beta, min_segment_length):
    n = len(y)
    s1, s2 = _prefix_sums(y)

    # F[t] = (best_cost, best_num_changepoints, best_changepoints_tuple)
    # for the optimal segmentation of y[0:t]. F[0] starts at -beta so
    # that accumulating +beta once per segment leaves exactly
    # (num_segments - 1) * beta = num_changepoints * beta in the total.
    F = [None] * (n + 1)
    F[0] = (-beta, 0, ())

    for t in range(1, n + 1):
        best = None
        for s in range(0, t):
            if t - s < min_segment_length:
                continue
            if F[s] is None:
                continue
            prev_cost, prev_k, prev_cps = F[s]
            seg_cost = _segment_cost(s1, s2, s, t)
            candidate_cost = prev_cost + seg_cost + beta
            candidate_cps = prev_cps + ((s,) if s > 0 else ())
            candidate = (candidate_cost, len(candidate_cps), candidate_cps)
            if _better(candidate, best):
                best = candidate
        F[t] = best

    if F[n] is None:
        raise ValueError("no valid segmentation exists under this min_segment_length")

    total_cost, _, changepoints = F[n]
    return {"changepoints": list(changepoints), "cost": total_cost}
