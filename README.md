# changepoint-segment-selection

## Difficulty

All data in this task is synthetic and hand-constructed for the purpose of
exercising specific behaviors -- there is no real captured sensor or
financial time series anywhere in the bundle, and `instruction.md` says as
much. The shipped package already has the right overall shape: it searches
every valid way of placing changepoints on a series and keeps the cheapest,
which is entirely tractable at the sizes this package is meant to handle, so
there's no algorithmic leap required to get the general approach right. This
is the kind of estimator-maintenance work a statistician or applied
scientist doing changepoint analysis would recognize on sight.

What makes it hard is that there are two separate bugs, and they don't fail
the same way. One is a minimum-segment-length boundary check that's wrong in
a way that shows up on almost any reasonably-sized test case you'd think to
try -- flat regions, obvious level shifts, anything with more than a couple
of points per segment. The other lives in how the eventual answer gets
reconstructed once the optimal cost has been found, and it is only wrong
when two or more different changepoint placements are genuinely tied for
best cost. That basically never happens on generic or randomly-generated
data (ties among continuous-valued costs are a measure-zero event), so a
test suite built only out of "normal-looking" series will pass even with
this bug fully intact. Worse, on several inputs that *would* expose the
tie-break bug, the boundary bug happens to independently rule out the
competing tied candidate anyway, so fixing the obvious bug first can make
the package look completely correct for a while, right up until you build a
test that actually forces a tie. Getting to full correctness means
recognizing that passing on ordinary data isn't sufficient evidence, and
being willing to go construct the kind of adversarial-but-legitimate input
that would actually distinguish "correct" from "coincidentally correct."

## Reference solution

The reference implementation keeps the same overall search strategy the
shipped package already uses -- it isn't a different algorithm, it's a
corrected bookkeeping around the same approach. Two changes: the
minimum-segment-length constraint is checked without an off-by-one, and the
state carried through the search at every step is the full tie-broken
record (total cost, number of changepoints so far, and the changepoint
tuple itself), not just a scalar cost with a changepoint set reconstructed
afterward. Every comparison between two candidate partial solutions during
the search applies the disclosed tie-break order -- lower cost, then fewer
changepoints, then lexicographically smaller tuple -- directly, so the final
answer is guaranteed canonical rather than merely cost-optimal.

## Verification

The verifier runs in a separate, fully offline container and never imports
or trusts anything the submitted package reports about itself. For every
scenario, the claimed cost is recomputed from scratch directly against the
raw series (a fresh sum-of-squared-deviations computation, sharing no code
with the submitted package or the reference solution), and both the
recomputed cost and the claimed changepoint set are checked against a
second, independently-written estimator that searches backward from the end
of the series instead of forward from the start, using its own data
structures and its own tie-comparison logic written from scratch against
the disclosed contract -- never derived from or copied out of
`solution/reference_engine.py`. For the smaller hand-constructed scenarios,
an exhaustive brute-force enumeration over every valid changepoint set is
run as a third, fully independent check. All three have to agree for a
scenario to pass.

The hidden suite mixes broad-coverage, everyday-shaped scenarios with a
handful of hand-constructed ones targeting each defect specifically
(exact-fit minimum-segment-length cases, and exact-cost-tie cases). Both
single-defect-only partial fixes were run through the real verifier
entrypoint (`tests/test.sh`, not just the pytest assertions in isolation) to
confirm each hand-crafted category is necessary: the partial fix that only
corrects the minimum-segment-length bug passes every broad-coverage scenario
but still fails specifically on the two tie-constructed scenarios, and the
partial fix that only corrects the tie-break reconstruction still fails
specifically on the boundary-exact scenarios (and, incidentally, on most of
the broad-coverage scenarios too, since that bug is common enough to surface
without any special construction). The submitted package is executed as an
unprivileged system account in its own process group with hard CPU, memory,
process-count, and file-size limits, and the sealed test files themselves
are unreadable to that account for the whole run.
