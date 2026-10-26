"""Command-line entry point for the changepoints package.

Usage:
    python -m changepoints.cli --input <path> --output <path>

Input JSON file: {"series": [<float>, ...], "beta": <float>,
"min_segment_length": <int>}

Output JSON file: {"changepoints": [<int>, ...], "cost": <float>}
"""
from __future__ import annotations

import argparse
import json
import sys

from .engine import detect


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)

    with open(args.input) as f:
        payload = json.load(f)

    result = detect(
        payload["series"],
        payload["beta"],
        payload["min_segment_length"],
    )

    with open(args.output, "w") as f:
        json.dump(result, f)

    return 0


if __name__ == "__main__":
    sys.exit(main())
