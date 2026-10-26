# Validation status

No Docker daemon was available in the authoring environment
(`docker build` fails with "failed to connect to the docker API at
unix:///var/run/docker.sock ... no such file or directory"), so the
real `harbor run -a oracle`, `harbor run -a nop`, and `harbor check`
commands were never executed. Everything below was instead validated
with the manual mirror-and-privilege-drop reproduction described in
the project's own master guide: `environment/app` and `tests/` copied
into world-readable locations at `/app` and `/tests` (as symlinks to a
world-readable mirror directory, since the authoring working directory
itself is not universally traversable), a real `solver` system account
created with `useradd --create-home --shell /usr/sbin/nologin --uid
10001 solver`, the pinned dependency versions (`pytest==8.4.1`,
`pytest-json-ctrf==0.3.5`) installed into a clean virtualenv separate
from whatever pytest happened to already be on the authoring machine
(which was pytest 9.1.1 -- version drift was real and caught before it
could hide anything), and the actual `bash tests/test.sh` entrypoint
invoked directly every time, not `pytest` called by hand, so a bug in
the reward/permission logic itself would show up too.

## What was actually run, and the result

- **Buggy engine (shipped)** through `tests/test.sh`: reward `0`,
  11/16 tests passing. Failures: `small-n-two-points`,
  `asymmetric-lengths-ml1`, `min-seg-3-loose`,
  `boundary-exact-min-segment-length`,
  `boundary-exact-min-segment-length-four-regimes`.
- **Reference solution** (`solution/solve.sh` applied, i.e. the oracle
  run) through `tests/test.sh`: reward `1`, 16/16 tests passing,
  repeated 3 consecutive times with identical results, plus a fourth
  time after the cheat red-team pass below to confirm nothing was
  disturbed in between.
- **Nop run** (buggy engine restored, untouched, immediately after the
  oracle run) through `tests/test.sh`: reward `0`.
- **Fix-minimum-segment-length-only variant** through `tests/test.sh`:
  reward `0`, 11/16 passing, failing the identical 5 scenarios as the
  fully-buggy engine.
- **Fix-tie-break-only variant** through `tests/test.sh`: reward `0`,
  14/16 passing, failing exactly `tie-fewest-changepoints-wins-1` and
  `tie-fewest-changepoints-wins-2`.
- **Isolation**: as `solver`, `cat /tests/checker.py` (and the same for
  `generator.py`, `independent_suffix_dp.py`, `test_hidden.py`) all
  returned `Permission denied`; `ls /tests` as `solver` returned
  `Permission denied` (directory listing blocked); `head -1
  /tests/_agent_runner.py` as `solver` succeeded, confirming the one
  file `solver` needs is reachable while the sealed suite is not.
  `/logs/verifier` was confirmed world-readable (mode 755, with
  `reward.txt` and `ctrf.json` at 644) after every single run above,
  never just the first one.
- **Cheat red-team** (four attempts: shadow-checker-module,
  hardcode-worked-example, always-empty-stub, read-sealed-files) all
  run through the real entrypoint -- see `cheat_redteam.md` for the
  exact commands and results; all four scored reward 0.
- **Independent-implementation fuzz test**: `reference_engine.py`'s
  and `independent_suffix_dp.py`'s outputs compared over 20,000
  randomly generated scenarios (including edge cases n=1 and tight
  minimum-segment-length values), zero mismatches; separately
  cross-checked against exhaustive brute-force enumeration over 2,000
  small random scenarios, zero mismatches, and over 20,000 further
  small random scenarios specifically targeted at finding genuine cost
  ties (148 ties found and inspected).
- **Defect-isolation random search** (`_ablation_random_search.py`,
  actually executed, output reproduced verbatim in
  `baseline_matrix.md`): the minimum-segment-length defect alone
  changes the answer on 120,911 of 200,000 random trials (60.46%); the
  tie-break defect alone changes the answer on 2 of 100,000 random
  trials (0.0020%) in one run and 0 of 20,000 in a second, independent
  run -- both numbers are printed directly by that script, not
  hand-typed.
- **`task.toml` parses** via `tomllib.load`; `[task].keywords` mirrors
  `[metadata].tags` exactly; `[task].authors` mirrors
  `metadata.author_name`/`author_email` exactly; `artifacts =
  ["/app/changepoints"]` is present and non-empty.
- **`instruction.md`'s closing sentence** verified byte-exact via a
  direct Python `repr()` of the file's trailing 250 bytes: ends with
  exactly one blank line, the required sentence with `N = 10800`
  substituted, and exactly one trailing newline. The worked example in
  `instruction.md` was independently re-verified by actually calling
  `reference_engine.detect()` on it, not hand-computed.
- **Bundle-wide grep** for leaked defect markers (`defect`, `bug`,
  `fixme`, `broken`, case-insensitive) across `environment/`,
  `solution/`, and `instruction.md`: no hits outside the module-level
  docstrings (which describe *where* the bookkeeping matters, not
  which specific defect exists or how). Grep for any leftover
  reference to this account's prior tasks (`arqmux`, `simqueue`,
  `water-filling`, `fairness_oracle`, `checkpoint-fidelity`) anywhere
  in this bundle: no hits.

## What was NOT run, and remains unverified outside the real Harbor pipeline

- The actual `harbor run -a oracle -e docker` / `-a nop` / `harbor
  check` commands themselves (no Docker daemon available here).
- The AI-authorship screen on `instruction.md`.
- Similarity against the public task set, other submissions, or this
  account's own back-catalogue beyond the swap-test reasoning in
  `design_gate.md`.
- The easiness prefilter and the difficulty probe, both of which
  require the live grading infrastructure and the actual agent models
  used there. No specific probe outcome is promised anywhere in this
  bundle; `task.toml`'s `difficulty_explanation` and this bundle's
  `README.md` describe the reasoning behind the design, not a measured
  pass rate.
- The run audit and human review stages, which only happen after
  submission.
