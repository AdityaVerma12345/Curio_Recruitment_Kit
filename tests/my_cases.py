"""Three harder cases for Track 02 Decision.

Run with: python3 tests/my_cases.py
"""

import importlib.util
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "round1" / "track2_decision" / "starter"
sys.path.insert(0, str(STARTER))

from decision import check_rules, decide, parse_mission, fallback_action


cases = []


def add_case(name, check, actual, expected):
    cases.append((name, check, actual, expected))


# 1. Mixed-case parser input should still set the saucer goal and both mission flags.
mission = parse_mission(
    "FIND the cup NEXT TO the saucer. DO NOT enter the KITCHEN. RETURN to start."
)
add_case(
    "mixed-case parser",
    "Lower-case parsing should find the saucer, kitchen restriction, and return instruction.",
    mission,
    {
        "goal": "find cup next to saucer",
        "required_evidence": "photo",
        "constraints": ["do not enter kitchen"],
        "finish": "return to start",
        "missing_or_ambiguous": [],
    },
)

# 2. One move should be rejected for two independent safety reasons.
observation = {
    "location_id": "A4",
    "last_outcome": {"glimpses": {"N": ["fridge", "stove"]}},
    "actions_remaining": 8,
}
action = {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": "N"}
memory = [
    {
        "location_id": "A4",
        "action": {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": "N"},
        "outcome": "failed",
    }
]
check_problems = check_rules(
    action,
    observation,
    {"constraints": ["do not enter kitchen"]},
    memory,
)
add_case(
    "combined kitchen and repeated-failure checks",
    "The same north move should fail for both kitchen clues and a previous failed move in this room.",
    sorted(check_problems),
    sorted([
        "N looks like the kitchen: saw fridge",
        "N looks like the kitchen: saw stove",
        "already failed to move N from this room",
    ]),
)

# 3. An ambiguous request with two cups should be stopped by the rule before the LLM decides.
ambiguous_observation = {
    "location_id": "L5",
    "exits": ["S", "W"],
    "detections": [
        {"det_id": "d0", "label": "cup", "attributes": {"color": "red"}},
        {"det_id": "d1", "label": "cup", "attributes": {"color": "green"}},
    ],
    "actions_remaining": 45,
}
decision = decide(
    "Get a picture of the cup.",
    ambiguous_observation,
    [],
    [],
)
add_case(
    "ambiguous two-cup target",
    "Two visible cups with no distinguishing saucer or cup description should stop and ask which cup.",
    decision,
    {
        "action": {
            "action": "STOP_AND_REPORT",
            "report": {
                "found": False,
                "summary": "I see more than one cup. Which one do you mean?",
            },
        },
        "reason": "I see more than one cup. Which one do you mean?",
        "confidence": 0.8,
        "unknowns": ["I see more than one cup. Which one do you mean?"],
        "source": "rules",
    },
)


failures = 0
for name, check, actual, expected in cases:
    print(f"\n{name}")
    print(f"What it checks: {check}")
    print(f"Right answer: {expected!r}")
    if actual == expected:
        print("Result: PASS")
    else:
        print(f"Result: FAIL")
        print(f"Actual: {actual!r}")
        failures += 1

print(f"\n{len(cases) - failures} out of {len(cases)} cases passed")
raise SystemExit(1 if failures else 0)
