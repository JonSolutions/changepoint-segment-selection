"""
Verification logic for the changepoint-segmentation task. Everything
here recomputes ground truth from the raw input series -- it never
trusts a cost or segmentation reported by the submitted package, and
it never imports anything from the submitted package's own cost
function. Two independent sources of ground truth are used:

  1. `independent_suffix_dp.detect` -- a structurally different DP
     (runs backward, uses a dataclass-based state record and its own
     tie comparison) living in this same tests/ directory.
  2. `_brute_force` below -- exhaustive enumeration over all valid
     changepoint sets, only tractable for small n, used as a second,
     even-more-independent check on the hand-crafted discriminating
     scenarios (which are deliberately kept small).

Both are written from scratch against the disclosed contract in
instruction.md, not derived from or copied out of
solution/reference_engine.py.
"""
from __future__ import annotations

import itertools

from independent_suffix_dp import detect as independent_detect

_EPS = 1e-6  # grading tolerance: looser than the 1e-9 used internally by
             # either DP, to absorb ordinary floating-point accumulation
             # differences between two independently-written implementations


def _raw_segment_rss(y, i, j):
    """Recompute RSS of y[i:j) around its own mean directly from the
    raw series -- no prefix sums, no reuse of any DP internals."""
    seg = y[i:j]
    mean = sum(seg) / len(seg)
    return sum((v - mean) ** 2 for v in seg)


def recompute_cost(y, beta, changepoints):
    """Given a claimed changepoint list, recompute its total cost from
    scratch against the raw series."""
    bounds = [0] + list(changepoints) + [len(y)]
    total = 0.0
    for i in range(len(bounds) - 1):
        total += _raw_segment_rss(y, bounds[i], bounds[i + 1])
    total += beta * len(changepoints)
    return total


def check_structural_validity(y, min_segment_length, changepoints):
    """Returns (ok, reason)."""
    n = len(y)
    if not isinstance(changepoints, list):
        return False, "changepoints must be a list"
    if any(not isinstance(c, int) for c in changepoints):
        return False, "changepoints must all be integers"
    if list(changepoints) != sorted(set(changepoints)):
        return False, "changepoints must be strictly increasing with no duplicates"
    if any(c <= 0 or c >= n for c in changepoints):
        return False, "changepoints must satisfy 0 < c < n"
    bounds = [0] + list(changepoints) + [n]
    lens = [bounds[i + 1] - bounds[i] for i in range(len(bounds) - 1)]
    if any(l < min_segment_length for l in lens):
        return False, f"segment lengths {lens} violate min_segment_length={min_segment_length}"
    return True, ""


def _brute_force_optimum(y, beta, min_segment_length):
    """Exhaustive search over every valid changepoint set. Only used
    for small n (see generator.py -- the hand-crafted discriminating
    scenarios are all n <= 10)."""
    n = len(y)
    points = list(range(1, n))
    best_cost = None
    best_k = None
    best_cps = None
    for k in range(0, len(points) + 1):
        for combo in itertools.combinations(points, k):
            bounds = [0] + list(combo) + [n]
            lens = [bounds[i + 1] - bounds[i] for i in range(len(bounds) - 1)]
            if any(l < min_segment_length for l in lens):
                continue
            cost = sum(
                _raw_segment_rss(y, bounds[i], bounds[i + 1])
                for i in range(len(bounds) - 1)
            ) + beta * k
            cand = (cost, k, combo)
            if best_cost is None or cost < best_cost - 1e-9:
                best_cost, best_k, best_cps = cand
            elif abs(cost - best_cost) < 1e-9 and (k, combo) < (best_k, best_cps):
                best_cost, best_k, best_cps = cand
    if best_cost is None:
        return None
    return {"changepoints": list(best_cps), "cost": best_cost}


def check_against_ground_truth(y, beta, min_segment_length, submitted, use_brute_force=False):
    """Returns (ok, reason). `submitted` is the {"changepoints":...,
    "cost":...} dict reported by the package under test."""
    ok, reason = check_structural_validity(y, min_segment_length, submitted.get("changepoints"))
    if not ok:
        return False, f"structural: {reason}"

    recomputed = recompute_cost(y, beta, submitted["changepoints"])
    if abs(recomputed - submitted["cost"]) > 1e-4:
        return False, (
            f"reported cost {submitted['cost']} does not match cost recomputed "
            f"from the raw series for the reported changepoints ({recomputed})"
        )

    truth = independent_detect(list(y), beta, min_segment_length)
    if abs(truth["cost"] - recomputed) > _EPS * max(1.0, abs(truth["cost"])):
        return False, (
            f"submitted changepoint set achieves cost {recomputed}, but the "
            f"independently-derived optimum is {truth['cost']}"
        )
    if truth["changepoints"] != list(submitted["changepoints"]):
        return False, (
            f"submitted changepoints {submitted['changepoints']} achieve the optimal "
            f"cost but do not match the canonical tie-broken set "
            f"{truth['changepoints']} (fewest changepoints, then lexicographically "
            f"smallest)"
        )

    if use_brute_force:
        bf = _brute_force_optimum(y, beta, min_segment_length)
        if bf is None:
            return False, "brute force found no valid segmentation, but a result was reported"
        if abs(bf["cost"] - recomputed) > _EPS * max(1.0, abs(bf["cost"])):
            return False, f"brute-force optimum {bf['cost']} disagrees with reported cost {recomputed}"
        if bf["changepoints"] != list(submitted["changepoints"]):
            return False, (
                f"submitted changepoints {submitted['changepoints']} do not match the "
                f"brute-force canonical optimum {bf['changepoints']}"
            )

    return True, ""
