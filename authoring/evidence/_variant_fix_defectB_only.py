"""Fix ONLY the min_segment_length boundary defect; leave the
backtrack-reconstruction defect (A) in place. Used only for measuring
ablation numbers -- never shipped to the agent or the verifier."""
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
    n = j - i
    total = s1[j] - s1[i]
    total_sq = s2[j] - s2[i]
    mean = total / n
    return total_sq - 2 * mean * total + n * mean * mean


def _forward_pass(s1, s2, n, beta, min_segment_length):
    cost = [None] * (n + 1)
    pred = [None] * (n + 1)
    cost[0] = -beta

    for t in range(1, n + 1):
        best_cost = None
        best_s = None
        for s in range(0, t):
            if t - s < min_segment_length:  # FIXED: was <=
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
