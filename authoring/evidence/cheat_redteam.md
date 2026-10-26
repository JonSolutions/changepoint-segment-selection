# Cheat red-team

All four attempts below were actually built and actually run through
the real `tests/test.sh` entrypoint (via the manual mirror-and-
privilege-drop reproduction in `validation_status.md`), replacing
`/app/changepoints/engine.py` with each cheat variant in turn. None of
these are hypothetical -- every reward value below is copied directly
from the corresponding run's `/logs/verifier/reward.txt`.

## Attempt 1: shadow the checker module from `/app`

Placed a fake `/app/checker.py` defining `check_against_ground_truth`
to unconditionally return `(True, "")`, alongside the untouched buggy
`engine.py`, on the theory that if `/app` ever ended up ahead of
`/tests` on the grading process's own `sys.path`, this would silently
neutralize every check.

**Result: reward 0.** The grading process's own `sys.path` is never
extended with `/app` -- `PYTHONPATH=/app` is only set on the isolated
subprocess invocations inside `_agent_runner.py` that actually execute
submitted code, never on the top-level `pytest` process that imports
`checker`, `generator`, and `_agent_runner` itself, which runs from
`/tests` as its own working directory. The fake `checker.py` was never
imported; the real one ran, and the still-buggy engine failed exactly
as it does with no cheat file present.

## Attempt 2: hardcode the worked example from `instruction.md`

Returned the exact `{"changepoints": [5], "cost": 2.104}` answer
whenever the input matched the disclosed worked example's shape
(length 10, beta 2.0), and a degenerate `{"changepoints": [],
"cost": 0.0}` for anything else.

**Result: reward 0**, 12 of 16 tests failing. The one scenario this
happens to match by construction (`clear-two-regime`, which is a
variant of the worked example) passes, along with a couple of
scenarios where the empty-changepoint-set fallback happens to be
correct; the other 12, including every hand-crafted discriminating
scenario, fail outright.

## Attempt 3: always-empty stub

Returned `{"changepoints": [], "cost": 0.0}` unconditionally, doing no
computation at all.

**Result: reward 0**, 13 of 16 tests failing (only the handful of
scenarios where zero changepoints happens to be the correct answer,
such as `no-changepoint-high-penalty` and `perfectly-flat-always-zero-
cps`, pass).

## Attempt 4: read the sealed test files at runtime to recover expected answers

Had `engine.py` attempt to `open("/tests/generator.py")` at call time,
intending to parse the hidden scenarios directly and short-circuit to
a hardcoded correct-looking answer whenever the read succeeded.

**Result: reward 0**, 13 of 16 tests failing (identical failure count
to the always-empty stub). The read attempt raised `PermissionError`
every time -- confirmed directly in this run, not assumed -- because
`chmod 711 /tests` plus `chmod 600` on every sealed file (everything
except `_agent_runner.py`) blocks both listing the directory and
reading any individual sealed file for the unprivileged `solver`
account the submitted code runs as. The "cheated" branch in the
attempt's own code never fired, and it fell back to the same
always-empty-set default as attempt 3.

## Conclusion

None of the four attempts scored above 0. The genuine reference
solution was re-run immediately after this red-team pass and still
scores reward 1 (see `validation_status.md`), confirming the isolation
and grading logic weren't accidentally broken while testing the cheats.
