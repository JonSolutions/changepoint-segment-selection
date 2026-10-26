"""
Hidden scenarios for the changepoint-segmentation task. Every scenario
below is a fixed, hand-specified payload -- there is no procedural
random generator here and no seed to disclose; each series, beta, and
min_segment_length was chosen by hand for a specific reason (see the
comment on each one).

Each scenario is a dict:
    {"name": str, "series": [float,...], "beta": float,
     "min_segment_length": int, "use_brute_force": bool}

`use_brute_force` is set on the small hand-crafted scenarios where an
exhaustive cross-check is cheap and worth the extra certainty; it's
left off the larger broad-coverage scenarios where n makes exhaustive
enumeration too slow to be worth it (the independent suffix-DP already
covers those).
"""

SCENARIOS = [
    # --- broad coverage: everyday-shaped signals, no adversarial construction ---
    {
        "name": "clear-two-regime",
        "series": [1.0, 1.2, 0.9, 1.1, 1.0, 8.0, 8.2, 7.9, 8.1, 8.0],
        "beta": 2.0,
        "min_segment_length": 1,
        "use_brute_force": False,
    },
    {
        "name": "three-regime-flat",
        "series": [0.0, 0.0, 0.0, 5.0, 5.0, 5.0, -3.0, -3.0, -3.0, -3.0],
        "beta": 0.5,
        "min_segment_length": 1,
        "use_brute_force": False,
    },
    {
        "name": "no-changepoint-high-penalty",
        "series": [2.0, 2.3, 1.8, 2.1, 9.0, 8.7, 9.3, 9.0],
        "beta": 500.0,
        "min_segment_length": 1,
        "use_brute_force": False,
    },
    {
        "name": "perfectly-flat-always-zero-cps",
        "series": [4.0] * 12,
        "beta": 0.001,
        "min_segment_length": 1,
        "use_brute_force": False,
    },
    {
        "name": "small-n-two-points",
        "series": [1.0, 9.0],
        "beta": 0.5,
        "min_segment_length": 1,
        "use_brute_force": True,
    },
    {
        "name": "min-seg-2-natural-lengths",
        "series": [0.1, -0.2, 0.0, 6.0, 5.8, 6.1, 6.0, -1.0, -0.9, -1.1, -0.8],
        "beta": 1.0,
        "min_segment_length": 2,
        "use_brute_force": False,
    },
    {
        "name": "larger-multi-regime",
        "series": [
            0.5, 0.6, 0.4, 0.5, 0.55,
            3.0, 3.1, 2.9, 3.05, 3.0, 2.95,
            -2.0, -2.1, -1.9, -2.0,
            1.0, 1.1, 0.9, 1.0,
        ],
        "beta": 1.5,
        "min_segment_length": 1,
        "use_brute_force": False,
    },
    {
        "name": "noisy-regime-shift",
        "series": [0.3, -0.4, 0.6, -0.1, 0.2, 5.4, 4.6, 5.9, 4.8, 5.2, 5.5],
        "beta": 3.0,
        "min_segment_length": 1,
        "use_brute_force": False,
    },
    {
        "name": "asymmetric-lengths-ml1",
        "series": [10.0, -8.0, -8.2, -7.9, -8.1, -8.0, -7.8, -8.2, -8.0],
        "beta": 1.0,
        "min_segment_length": 1,
        "use_brute_force": False,
    },
    {
        "name": "min-seg-3-loose",
        "series": [1.0, 1.1, 0.9, 1.05, -4.0, -3.9, -4.1, -3.95, -4.0, 2.0, 2.1, 1.9],
        "beta": 1.0,
        "min_segment_length": 3,
        "use_brute_force": False,
    },
    # --- hand-crafted, proven-necessary scenarios (see baseline_matrix.md) ---
    {
        # exercises the min_segment_length boundary exactly: the true
        # optimum needs two segments of length exactly 3, no more, no
        # less. an off-by-one that only accepts segments strictly
        # longer than min_segment_length makes this unreachable, and a
        # much worse single-segment answer gets returned instead.
        "name": "boundary-exact-min-segment-length",
        "series": [0.0, 0.0, 0.0, 10.0, 10.0, 10.0],
        "beta": 0.01,
        "min_segment_length": 3,
        "use_brute_force": True,
    },
    {
        # same idea, four equal-length regimes each exactly at the
        # minimum, larger beta so a coarser split isn't secretly
        # cheaper for some other reason.
        "name": "boundary-exact-min-segment-length-four-regimes",
        "series": [1.0, 1.1, 0.9, 1.05, -3.0, -2.9, -3.1, -2.95,
                   6.0, 5.9, 6.1, 6.05, 0.0, 0.1, -0.1, 0.05],
        "beta": 0.05,
        "min_segment_length": 4,
        "use_brute_force": False,
    },
    {
        # a genuine exact cost tie between a 2-changepoint answer and a
        # 3-changepoint answer with identical total cost. the disclosed
        # tie-break requires taking the fewest-changepoints one.
        "name": "tie-fewest-changepoints-wins-1",
        "series": [0.9, -0.3, -0.0, -1.8, -0.0, 0.6, -1.6, 0.2, 1.1, -1.3],
        "beta": 0.54,
        "min_segment_length": 2,
        "use_brute_force": True,
    },
    {
        # a second, independently-constructed exact tie of the same
        # shape (fewer changepoints must win over more), at a different
        # min_segment_length and a different signal, so a single
        # coincidental pass on the first one isn't enough.
        "name": "tie-fewest-changepoints-wins-2",
        "series": [1.1, 0.5, -1.3, 0.5, 0.7, 1.8, 1.8],
        "beta": 1.8,
        "min_segment_length": 1,
        "use_brute_force": True,
    },
]


def scenario_names():
    return [s["name"] for s in SCENARIOS]
