"""Fix ONLY the backtrack/reconstruction defect (A), by tracking full
tie-broken state during the forward pass instead of backtracking from
scalar costs afterward. Leave the min_segment_length boundary defect
(B) in place. Used only for measuring ablation numbers -- never
shipped to the agent or the verifier."""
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


def _better(a, b):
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

    F = [None] * (n + 1)
    F[0] = (-beta, 0, ())

    for t in range(1, n + 1):
        best = None
        for s in range(0, t):
            if t - s <= min_segment_length:  # defect B still present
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
