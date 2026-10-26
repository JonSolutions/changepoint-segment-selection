# Design gate (originality self-check)

## 1. Closest textbook/named problem families

- **Exact optimal changepoint detection via dynamic programming.** This
  is the closest match, and it's why the shipped package deliberately
  ships the *search itself* already correct and unpruned -- a full
  O(n^2) scan of every valid predecessor at every step, no pruning
  trick at all. The well-known named technique in this space is a
  pruned variant that skips provably-suboptimal candidates early
  (associated with a specific 2012 statistics paper); that pruning
  idea is exactly what this task avoids requiring or even hinting at.
  Nothing here asks the solver to derive or recall that pruning
  technique, and using it would neither be necessary nor, by itself,
  fix either shipped defect -- both bugs are in bookkeeping that
  happens after the optimal cost per prefix is already known to be
  correct.
- **Minimum-segment-length-constrained segmentation.** The constraint
  itself is a standard, disclosed parameter (also common in change-
  point libraries), not a hidden rule. The defect is not "the solver
  needs to know minimum-segment-length constraints exist" -- that's
  given outright -- it's a specific off-by-one in how the constraint
  gets checked, which has no citable name; you can only find it by
  testing boundary cases or reading the comparison operator carefully.
- **Tie-breaking / canonical-answer conventions in combinatorial
  optimization.** Choosing a canonical answer among several optimal
  solutions is common practice (lexicographic tie-breaks, fewest-
  components tie-breaks), but there is no single named algorithm for
  "how to reconstruct a tie-broken answer from a DP that only tracked
  scalar costs" -- this is a specific, self-inflicted implementation
  mistake (tracking less state than the tie-break rule requires), not
  a technique with a name you could look up and apply.

## 2. Swap test against prior work

This is the third task built for this program. The first
(`arq-multiplex-repair`, abandoned after twice failing quality review
for being a networking bug-fix task wearing applied-mathematics
metadata, with the core defects reducible to a citable named
linearization/protocol technique) is unrelated in every respect:
different domain, different failure mode, no shared code or
verification strategy. The second (a discrete-event queueing simulator
with a checkpoint/resume state-consistency requirement, graded by
diffing a continuous run against a checkpoint-then-resume run of the
same package) shares an abstract shape with this task only at the
level of "there are two independent defects, one broad and one
subtle" -- but the actual reasoning crux is structurally distinct: that
task was about whether *interrupting and resuming execution*
reproduces the same trajectory as running straight through (a
state-serialization/re-entrancy problem), checked by differential
comparison between two runs of the same package. This task has no
notion of execution being interrupted or resumed at all -- it's a
single, one-shot exact combinatorial optimization over a static input,
and the failure modes are a numeric boundary condition and an
answer-reconstruction/tie-break defect, checked by independent
recomputation from raw data rather than any kind of differential
run-vs-run comparison. A solution to either prior task does not
transfer to this one by renaming nouns and swapping a cost function --
the state being reasoned about (deterministic scheduler execution
state vs. an optimization search's answer bookkeeping), the kind of
failure (re-entrancy/serialization vs. off-by-one and lost tie-break
state), and the verification strategy (differential run comparison vs.
independent-implementation recomputation) are all different in kind,
not just in vocabulary.

## 3. Is there a citable literature name for the exact fix needed here?

No. "Use a non-off-by-one boundary comparison" and "track enough state
during a search that a tie-break policy can actually be applied,
instead of trying to reconstruct it afterward from a scalar" are
general implementation-correctness concerns, not named algorithms. The
disclosed cost function, penalty structure, and tie-break rule are all
standard and stated outright in `instruction.md` -- there is nothing
to recall by name in order to know *what* correct behavior looks like.
The only way to find either defect is to test the package against
inputs constructed to expose it (boundary-exact segment lengths for
one; genuine cost ties for the other) or to read the relevant
comparison logic carefully enough to notice it doesn't implement the
stated contract. Searching for either defect by name turns up nothing
useful to pattern-match against.
