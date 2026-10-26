"""Sealed hidden test suite. Runs the submitted /app/changepoints
package under an unprivileged account (see _agent_runner.py) against
every scenario in generator.py, and checks every result against
independently-derived ground truth (see checker.py) -- never against
the package's own self-reported cost or a value copied from anywhere
in solution/.
"""
import pytest

from _agent_runner import run_module, run_cli
from checker import check_against_ground_truth
from generator import SCENARIOS


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[s["name"] for s in SCENARIOS])
def test_module_interface(scenario):
    result = run_module(scenario["series"], scenario["beta"], scenario["min_segment_length"])
    ok, reason = check_against_ground_truth(
        scenario["series"], scenario["beta"], scenario["min_segment_length"], result,
        use_brute_force=scenario["use_brute_force"],
    )
    assert ok, f"{scenario['name']}: {reason}"


def test_cli_interface_matches_module_interface():
    # Spot-check on one representative scenario that the two public
    # interfaces agree with each other, not just with ground truth.
    scenario = SCENARIOS[0]
    via_module = run_module(scenario["series"], scenario["beta"], scenario["min_segment_length"])
    via_cli = run_cli(scenario["series"], scenario["beta"], scenario["min_segment_length"])
    assert via_module["changepoints"] == via_cli["changepoints"]
    assert abs(via_module["cost"] - via_cli["cost"]) < 1e-6


def test_determinism():
    scenario = SCENARIOS[-1]
    first = run_module(scenario["series"], scenario["beta"], scenario["min_segment_length"])
    second = run_module(scenario["series"], scenario["beta"], scenario["min_segment_length"])
    third = run_module(scenario["series"], scenario["beta"], scenario["min_segment_length"])
    assert first == second == third
