"""Authoring-only script (never shipped/mounted anywhere) used to
measure how often each defect changes the answer on random small
series, to justify why one defect needs hand-crafted scenarios and the
other doesn't. Run from the task directory:

    python3 authoring/evidence/_ablation_random_search.py
"""
import random
import sys

sys.path.insert(0, "solution")
sys.path.insert(0, "authoring/evidence")

from reference_engine import detect as ref_detect
import _variant_fix_defectA_only as fixA  # min-seg defect present, tie-break defect fixed
import _variant_fix_defectB_only as fixB  # min-seg defect fixed, tie-break defect present


def rate(variant_detect, seed, trials, ml_choices, n_range=(5, 10)):
    random.seed(seed)
    diffs = 0
    total = 0
    for _ in range(trials):
        n = random.randint(*n_range)
        y = [round(random.uniform(-2, 2), 1) for _ in range(n)]
        beta = round(random.uniform(0.1, 2.0), 2)
        ml = random.choice(ml_choices)
        try:
            r = ref_detect(y, beta, ml)
            v = variant_detect(y, beta, ml)
        except ValueError:
            continue
        total += 1
        if v["changepoints"] != r["changepoints"]:
            diffs += 1
    return diffs, total


if __name__ == "__main__":
    # min-segment-length defect alone (fixA has it fixed via the OTHER
    # defect fix... wait: fixA fixes the tie-break defect and LEAVES
    # min-seg-length defect in place, so this measures the min-seg
    # defect's own hit rate)
    diffs, total = rate(fixA.detect, seed=31337, trials=200000, ml_choices=[1, 2, 3])
    print(f"min-segment-length defect alone: {diffs}/{total} = {100*diffs/total:.2f}% of random trials differ from ground truth")

    # tie-break/reconstruction defect alone (fixB has min-seg fixed,
    # tie-break defect present)
    diffs, total = rate(fixB.detect, seed=2024, trials=100000, ml_choices=[1, 2], n_range=(4, 8))
    print(f"tie-break defect alone: {diffs}/{total} = {100*diffs/total:.4f}% of random trials differ from ground truth")

    diffs, total = rate(fixB.detect, seed=555, trials=20000, ml_choices=[1, 2], n_range=(4, 8))
    print(f"tie-break defect alone (independent smaller run): {diffs}/{total} = {100*diffs/total:.4f}%")
