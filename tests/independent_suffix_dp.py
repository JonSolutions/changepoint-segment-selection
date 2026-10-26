"""
Independent ground-truth implementation of exact penalized optimal
segmentation, structurally different from solution/reference_engine.py:
this one runs the dynamic program from the END of the sequence backward
(a suffix formulation) instead of a prefix formulation, and represents
the tie-broken state as a small immutable record class instead of
tuples, with its own from-scratch tie comparison. It is used only to
cross-check the shipped reference's answers in this test suite -- it
is never imported by, or exposed to, the agent's environment.

Cost/tie-break rules (same disclosed contract as instruction.md):
  segment cost(i, j) = RSS of y[i:j) around its own mean.
  total cost = sum of segment costs + beta * num_changepoints.
  every segment length >= min_segment_length.
  optimum: minimum total cost; ties broken by fewest changepoints, then
  lexicographically smallest sorted changepoint tuple.
"""
from __future__ import annotations
from dataclasses import dataclass

_EPS = 1e-9


@dataclass(frozen=True)
class _State:
    cost: float
    k: int
    cps: tuple


def _preferred(candidate: _State, current: "_State | None") -> bool:
    if current is None:
        return True
    if candidate.cost < current.cost - _EPS:
        return True
    if candidate.cost > current.cost + _EPS:
        return False
    if candidate.k != current.k:
        return candidate.k < current.k
    return candidate.cps < current.cps


def _suffix_sums(y):
    n = len(y)
    total = [0.0] * (n + 1)
    total_sq = [0.0] * (n + 1)
    for i in range(n - 1, -1, -1):
        total[i] = total[i + 1] + y[i]
        total_sq[i] = total_sq[i + 1] + y[i] * y[i]
    return total, total_sq


def _seg_cost(total, total_sq, i, j):
    n = j - i
    s = total[i] - total[j]
    sq = total_sq[i] - total_sq[j]
    mean = s / n
    return sq - 2 * mean * s + n * mean * mean


def detect(y, beta, min_segment_length):
    """G[i] = optimal (cost, k, changepoints-relative-to-i) for
    segmenting y[i:n]. Computed backward from i = n down to i = 0, so
    that each step considers every valid FIRST-segment-end e (instead
    of the reference's every valid last-segment-start)."""
    n = len(y)
    total, total_sq = _suffix_sums(y)

    G = [None] * (n + 1)
    G[n] = _State(cost=-beta, k=0, cps=())

    for i in range(n - 1, -1, -1):
        best = None
        for e in range(i + 1, n + 1):
            if e - i < min_segment_length:
                continue
            if G[e] is None:
                continue
            tail = G[e]
            seg = _seg_cost(total, total_sq, i, e)
            new_cost = seg + beta + tail.cost
            new_cps = ((e,) if e < n else ()) + tail.cps
            candidate = _State(cost=new_cost, k=len(new_cps), cps=new_cps)
            if _preferred(candidate, best):
                best = candidate
        G[i] = best

    if G[0] is None:
        raise ValueError("no valid segmentation exists under this min_segment_length")

    return {"changepoints": list(G[0].cps), "cost": G[0].cost}
