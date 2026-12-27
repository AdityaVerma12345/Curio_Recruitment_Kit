import sys, json
from pathlib import Path

folder = Path("round1/track2_decision")
sys.path.insert(0, str(folder / "starter"))     # where decision.py lives
from decision import decide

scenarios = json.loads((folder / "scenarios.json").read_text())
experiences = json.loads((folder / "prior_experiences.json").read_text())

# the answer key: a direction or an action name
expected = {"s1": "EXPLORE", "s2": "E", "s3": "W", "s4": "STOP_AND_REPORT",
            "s5": "E", "s6": "STOP_AND_REPORT", "s7": "INSPECT"}
score = 0

for s in scenarios:
    name = s["id"][:2]                          # "s1", "s2", ...
    if name not in expected:                    # skip optional cases
        continue
    lessons = [e for e in experiences if e["id"] in s["prior_experience_ids"]]
    result = decide(s["instruction"], s["current_observation"], lessons, s["current_run_memory"])
    answer = result["action"].get("direction", result["action"]["action"])
    if answer == expected[name]:
        score += 1
    print(name, answer, "PASS" if answer == expected[name] else "FAIL")

print(score, "out of 7")