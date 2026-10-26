# Data provenance

Every scenario in this task -- the fourteen hidden ones in
`tests/generator.py`, and the worked example in `instruction.md` -- is
a fixed, hand-specified payload written directly for this task. None
of it comes from a real sensor, financial, or any other captured time
series, and there is no procedural random generator anywhere in
`tests/generator.py`; every series, beta, and minimum-segment-length
value in that file is a literal fixed list/number chosen by hand.

Randomness appears only in this bundle's own authoring evidence, never
in anything shipped or graded:

- `authoring/evidence/_ablation_random_search.py` uses
  `random.seed(31337)`, `random.seed(2024)`, and `random.seed(555)` to
  measure how often each defect changes the answer on random small
  series (documented in `baseline_matrix.md`).
- Earlier, interactive exploration during authoring (not preserved as
  a standalone script, but reproduced in spirit by the above) used
  `random.seed(7)`, `random.seed(99)`, `random.seed(123)`,
  `random.seed(777)`, `random.seed(2026)`, `random.seed(4242)`, and
  `random.seed(9999)` at various points to fuzz-test
  `reference_engine.py` against `tests/independent_suffix_dp.py` and
  against brute-force enumeration, and to search for genuine exact
  cost ties later hand-selected into
  `tie-fewest-changepoints-wins-1`/`-2` and the boundary scenarios.

None of these seeds have any bearing on anything shipped or graded --
none of them appear in `environment/`, `solution/`, `tests/generator.py`,
or any graded scenario. The two hand-crafted tie scenarios and the two
boundary scenarios were found via this random exploration, then fixed
as literal, non-random values once selected.

Generative assistance: the environment/solution/tests code scaffolding
was written with AI assistance (Claude), as permitted by the project's
own guidance for tooling and test-data generation; `instruction.md`'s
prose was authored directly by the task author, not generated and then
lightly edited.
