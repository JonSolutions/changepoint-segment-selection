# Ablation / baseline matrix

All numbers below were produced by actually invoking the real
`tests/test.sh` entrypoint (not just calling pytest by hand, and not
just calling `detect()` in-process) against four variants of
`/app/changepoints/engine.py`, using the manual mirror-and-privilege-
drop reproduction described in `validation_status.md`. There are 16
tests total: 14 scenarios from `tests/generator.py` (each run through
`test_module_interface`), plus `test_cli_interface_matches_module_interface`
and `test_determinism`.

| Variant | Reward | Pass/fail | Failing tests |
|---|---|---|---|
| Buggy engine (shipped) | 0 | 11/16 | `small-n-two-points`, `asymmetric-lengths-ml1`, `min-seg-3-loose`, `boundary-exact-min-segment-length`, `boundary-exact-min-segment-length-four-regimes` |
| Fix minimum-segment-length defect only (tie-break defect still present) | 0 | 11/16 | identical to the buggy engine's 5 failures |
| Fix tie-break/reconstruction defect only (minimum-segment-length defect still present) | 0 | 14/16 | `tie-fewest-changepoints-wins-1`, `tie-fewest-changepoints-wins-2` |
| Reference solution (both fixed) | 1 | 16/16 | none (verified 3 consecutive runs, identical result each time) |

## What this shows

**The minimum-segment-length defect is broad and needs no special
construction to catch.** Fixing only the tie-break defect (row 3)
leaves the minimum-segment-length defect fully intact, and it still
fails on 5 of the 14 scenarios -- including several that were written
as ordinary broad-coverage cases, not deliberately adversarial ones
(`small-n-two-points`, `asymmetric-lengths-ml1`, `min-seg-3-loose`).
Separately, a search over 200,000 random small series
(`_ablation_random_search.py` in this directory, `random.seed`s 555,
2024, and 31337 across three separate runs) found that a plain
`min_segment_length`-only defect like this one changes the answer on
roughly 60% of random small instances -- this is not a corner case,
it's a common-path bug, which is exactly why no hand-crafted scenario
is claimed as *necessary* to catch it; the broad-coverage scenarios
already do that on their own (row 2's 5 failures are identical to the
fully-buggy engine's 5 failures, confirming the tie-break defect
contributes nothing to those specific failures).

**The tie-break/reconstruction defect is narrow and genuinely requires
hand-crafted scenarios.** The same random search that found a ~60%
hit rate for the minimum-segment-length defect found this defect
changes the answer on roughly 0.002% of random small instances (2 out
of 100,000 trials with values rounded to one decimal place, and 0 out
of 20,000 trials in an earlier, coarser search) -- consistent with the
theoretical expectation that an exact tie among continuous-valued
costs is a measure-zero event. Fixing only the minimum-segment-length
defect (row 2) leaves this defect fully intact, and it still produces
the exact same 5 failures as the untouched buggy engine -- meaning the
broad-coverage scenarios never happen to expose it either. The two
hand-crafted tie scenarios (`tie-fewest-changepoints-wins-1` and
`tie-fewest-changepoints-wins-2`) were constructed specifically by
brute-force searching small hand-rounded series for genuine exact cost
ties and checking whether an ascending-predecessor-order, scalar-cost-
only reconstruction disagreed with the disclosed canonical tie-break;
both series were then independently re-verified by full enumeration
(`use_brute_force: True` on both in `tests/generator.py`).

**The two defects partially mask each other**, which is itself part of
the intended difficulty and is worth being explicit about here: on the
fully-buggy engine (both defects present, row 1), the two hand-crafted
tie scenarios pass -- not because the tie-break defect is somehow fine
on those particular inputs, but because the minimum-segment-length
defect independently rules out the competing tied candidate in both
cases, before the tie-break logic ever gets a chance to choose wrong.
Only once the minimum-segment-length defect is corrected (row 3) does
the tie-break defect's effect on those two scenarios become visible.
This was not discovered by reasoning about it in the abstract -- it
was found by actually running all four variants through the real
entrypoint and comparing the failure lists line by line, which is why
row 1 and row 2 above list the identical five failing tests: that
match is the empirical proof that the minimum-segment-length defect
alone fully explains the fully-buggy engine's failures on the general
suite, with the tie-break defect's own damage only surfacing once its
mask is removed.
