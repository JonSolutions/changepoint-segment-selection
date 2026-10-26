## Fix the segmentation service at `/app/changepoints`

There's a small Python package at `/app/changepoints` that's supposed to take a
1-D numeric time series and cut it into contiguous segments wherever the
underlying level seems to shift, choosing the exact split that minimizes a
stated penalized cost. It ships two public entry points that a couple of
downstream jobs already depend on, and both are currently returning wrong
answers on a meaningful chunk of realistic inputs. Your job is to get it
producing exactly correct results everywhere the contract below defines
"correct," without changing either entry point's shape.

The two entry points, both of which have to keep working and have to agree
with each other on every input:

- **Module**: `from changepoints import detect` — call as
  `detect(series, beta, min_segment_length)` and get back a dict
  `{"changepoints": [...], "cost": ...}`.
- **CLI**: `python -m changepoints.cli --input <path> --output <path>`, where
  `<path>` for `--input` is a JSON file `{"series": [...], "beta": ...,
  "min_segment_length": ...}` and `<path>` for `--output` is where the same
  `{"changepoints": [...], "cost": ...}` dict gets written as JSON. Use
  absolute paths for both when you invoke it — don't assume a working
  directory.

### What "correct" means here, precisely

`series` is a list of floats, `y[0]` through `y[n-1]`. A changepoint set is a
strictly increasing list of integers `c_1 < c_2 < ... < c_k`, each satisfying
`0 < c_i < n`, and it splits the series into `k+1` contiguous segments —
`y[0:c_1)`, `y[c_1:c_2)`, ..., `y[c_k:n)` — using the ordinary half-open
slicing convention (segment boundary `c` belongs to the segment that starts
at `c`, not the one that ends there).

Each segment's cost is the sum of squared deviations of its points from
*that segment's own mean* — i.e. for a segment `y[i:j)` with mean `m`, its
cost is `sum((y[t] - m)**2 for t in range(i, j))`. The total cost of a
changepoint set is the sum of all `k+1` segment costs, plus `beta * k` — so
every changepoint you add has to buy back at least `beta` in reduced segment
cost or it isn't worth it. `beta` and `min_segment_length` are both supplied
per call, not fixed constants, and every resulting segment (including the
first and last) must have length `>= min_segment_length`; a
`min_segment_length` that makes no valid split possible at all should raise
rather than silently return something.

The answer for a given `(series, beta, min_segment_length)` is whichever
valid changepoint set achieves the smallest total cost, full stop — there's
no approximation tolerance here, this is an exact minimum. Floating-point
noise close enough to call it a genuine tie (say, within `1e-6` relative to
the cost) should be resolved the same way an exact tie would be: first by
preferring fewer changepoints, and if that's still tied, by preferring the
changepoint set that is the lexicographically smallest when read as a sorted
tuple (so `(2, 5)` beats `(3, 4)`, and `(2,)` beats `(2, 5)`). This tie-break
isn't a hypothetical edge case you can skip — the series length here is
small enough in general that exact or near-exact ties come up in practice,
and whichever set you return has to be the canonical one, not just *a*
minimum-cost one.

For context, an input like

```
series = [1.0, 1.2, 0.9, 1.1, 1.0, 8.0, 8.2, 7.9, 8.1, 8.0]
beta = 2.0
min_segment_length = 1
```

is a plain two-regime shift and should come back as
`{"changepoints": [5], "cost": 2.104}` (rounding the cost to three decimals
here just for the example — don't round your actual output). That one's easy
and mostly there just so you have something to sanity-check your setup
against; it isn't representative of where the package currently goes wrong.

### Where things stand and what to watch for

The package already has the right general shape — it's set up to search
every valid way of placing changepoints and pick the cheapest, and for a
series in the tens-to-hundreds-of-points range that's completely tractable,
no cleverness required on the algorithmic side. The bugs are in the
bookkeeping around that search, not in the overall approach. A few things
worth being deliberate about while you're in there: how the
`min_segment_length` constraint gets checked at the boundary (there's more
than one off-by-one you could introduce or fail to catch), and whether
whatever mechanism reconstructs the winning changepoint set from the search
actually reproduces the tie-break rule above, or just returns "some" answer
that happens to have the right cost. Those are two genuinely separate
failure modes and fixing one won't fix the other — plenty of everyday,
non-adversarial series will already surface the first kind of bug, but the
second kind only shows up on inputs constructed so that more than one
placement of changepoints is truly optimal, which won't come up by accident
nearly as often. Don't assume passing on ordinary-looking data means you're
done.

`beta`, `series` values, and `min_segment_length` can all vary a lot between
calls — don't bake in assumptions from the worked example above about scale,
sign, or which segments are "typically" long enough to matter.

### Deliverable

Whatever changes you make should live inside `/app/changepoints` — you're
free to restructure the internals of the package however you like as long as
the module and CLI interfaces above keep behaving exactly as specified. No
other location matters for grading.

You have 10800 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.
