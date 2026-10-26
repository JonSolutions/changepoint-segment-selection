"""
Exact penalized optimal segmentation.

Given a sequence y[0..n-1], finds the set of changepoints 0 < c_1 < ... <
c_k < n minimizing

    sum over each resulting segment of (sum of squared deviations from
    that segment's own mean)  +  beta * k

subject to every resulting segment having length >= min_segment_length.
When multiple changepoint sets achieve the exact global minimum cost,
the canonical answer is: fewest changepoints first, then the
lexicographically smallest sorted tuple of changepoint indices.

This module keeps the DP itself simple (a full O(n^2) scan of every
valid predecessor at every step -- there's no pruning here, and there
doesn't need to be for the sizes this package is used at) and separates
the cost computation from the changepoint-set reconstruction, which is
done by backtracking through the recorded optimal costs after the
forward pass completes.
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


def _forward_pass(s1, s2, n, beta, min_segment_length):
    """Returns cost[t] = optimal total cost of segmenting y[0:t], for
    t = 0..n, and pred[t] = the predecessor split point chosen for that
    optimum (or None for t == 0)."""
    cost = [None] * (n + 1)
    pred = [None] * (n + 1)
    cost[0] = -beta  # so the first segment's +beta nets to 0 changepoints

    for t in range(1, n + 1):
        best_cost = None
        best_s = None
        for s in range(0, t):
            if t - s <= min_segment_length:
                # skip candidates whose resulting final segment would be
                # too short
                continue
            if cost[s] is None:
                continue
            candidate = cost[s] + _segment_cost(s1, s2, s, t) + beta
            if best_cost is None or candidate < best_cost - _EPS:
                best_cost = candidate
                best_s = s
        cost[t] = best_cost
        pred[t] = best_s
    return cost, pred


def _reconstruct(cost, pred, n):
    """Backtrack from t = n to recover the changepoint set achieving
    cost[n]."""
    changepoints = []
    t = n
    while t is not None and t > 0:
        s = pred[t]
        if s is not None and s > 0:
            changepoints.append(s)
        t = s
    changepoints.reverse()
    return changepoints


def detect(y, beta, min_segment_length):
    n = len(y)
    s1, s2 = _prefix_sums(y)
    cost, pred = _forward_pass(s1, s2, n, beta, min_segment_length)

    if cost[n] is None:
        raise ValueError("no valid segmentation exists under this min_segment_length")

    changepoints = _reconstruct(cost, pred, n)
    return {"changepoints": changepoints, "cost": cost[n]}
