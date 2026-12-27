"""Track 2 starter. Output checking and the LLM plumbing are done. The decisions are yours.

You may use rules only, a model only, or both. Keep decide()'s inputs and outputs for Round 2.
"""
import json

ACTIONS = {
    "EXPLORE": [],
    "MOVE_TO_ADJACENT_LOCATION": ["direction"],
    "INSPECT": ["target"],
    "TAKE_PICTURE": ["target"],
    "RETURN": [],
    "STOP_AND_REPORT": ["report"],
}


def parse_mission(instruction):
    """-> {"goal", "required_evidence", "constraints": [...], "finish", "missing_or_ambiguous": [...]}"""
    # raise NotImplementedError("parse_mission")
    text = instruction.lower()
    constraints = []
    missing = []
    if "kitchen" in text:
       constraints.append("do not enter kitchen")
    if "return" in text:
        finish = "return to start"
    else:
        finish = None
        missing.append("User did'nt tell us whether to return to the start")
    if "saucer" in text:
        goal = "find cup next to saucer"
    else:
        goal = text

    return {
        "goal": goal,
        "required_evidence": "photo",
        "constraints": constraints,
        "finish": finish,
        "missing_or_ambiguous": missing,
    }

# def decide(instruction, current_observation, prior_experiences, current_run_memory):
#     """-> {"action": {...}, "reason": str, "confidence": float, "unknowns": [str, ...], "source": "llm"|"rules"|"fallback"}
#     unknowns: what you still don't know that matters, e.g. "whether a saucer is next to d1"."""
#     #raise NotImplementedError("decide")
def fallback_action(observation, mission, memory):
    # Backup plan: first safe doorway we can see through, else look around
    glimpses = observation.get("glimpses") or observation.get("last_outcome", {}).get("glimpses", {})
    for direction in glimpses:
        action = {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": direction}
        if not check_format(action, observation) and not check_rules(action, observation, mission, memory):
            return action
    return {"action": "EXPLORE"}


def decide(instruction, current_observation, prior_experiences, current_run_memory):
    from llm import ollama_chat

    mission = parse_mission(instruction)
    cups = [d for d in current_observation.get("detections", []) if d["label"] == "cup"]
    summary = None

    if len(cups) > 1 and "saucer" not in mission["goal"]:
        summary = "I see more than one cup. Which one do you mean?"
    if "every doorway explored" in str(current_run_memory).lower():
        summary = "Searched every allowed room and did not find the target."

    if summary:
        return {
            "action": {"action": "STOP_AND_REPORT", "report": {"found": False, "summary": summary}},
            "reason": summary,
            "confidence": 0.8,
            "unknowns": [summary],
            "source": "rules",
        }
    lessons = [e["lesson"] for e in prior_experiences]

    # 1. Tell the model everything it needs
    prompt = f"""You control a robot. Choose ONE next action.
Mission: {mission}
Observation: {current_observation}
Past lessons (hints only): {lessons}
This run: {current_run_memory}
Allowed actions: {ACTIONS}
For STOP_AND_REPORT, report is {{"found": true or false, "summary": "..."}}.
Reply only in JSON like:
{{"action": {{"action": "EXPLORE"}}, "reason": "...", "confidence": 0.5, "unknowns": []}}"""

    for attempt in range(2):
        try:
            data = parse_json(ollama_chat(prompt)) or {}
        except Exception as error:      # e.g. Ollama isn't running
            print("Model error:", error)
            break

        # 2. Check the suggestion
        action = data.get("action")
        problems = check_format(action, current_observation)
        if not problems:
            problems = check_rules(action, current_observation, mission, current_run_memory)

        if not problems:
            return {
                "action": action,
                "reason": data.get("reason", ""),
                "confidence": data.get("confidence", 0.5),
                "unknowns": data.get("unknowns", []),
                "source": "llm",          # who made this choice?
            }

        # 3. Explain the mistake before retrying
        prompt += f"\nYour answer {action} was rejected: {problems}. Choose differently."

    # 4. Safe backup
    return {
        "action": fallback_action(current_observation, mission, current_run_memory),
        "reason": "Model gave no valid action, so a backup rule chose.",
        "confidence": 0.3,
        "unknowns": ["whether this is the best move"],
        "source": "fallback",
    }


def check_format(action, observation):
    """Plumbing check: is this a real action with valid arguments? Returns a list of problems (empty = ok).
    Constraint and safety checks (kitchen, repeated failures, budget) are yours to add in check_rules()."""
    problems = []
    if not isinstance(action, dict) or action.get("action") not in ACTIONS:
        return [f"unknown action: {action!r}"]
    for arg in ACTIONS[action["action"]]:
        if arg not in action:
            problems.append(f"missing argument '{arg}'")
    if action["action"] == "MOVE_TO_ADJACENT_LOCATION":
        exits = [e if isinstance(e, str) else e["direction"] for e in observation.get("exits", [])]
        if action.get("direction") not in exits:
            problems.append(f"no doorway to the {action.get('direction')}")
    if action["action"] in ("INSPECT", "TAKE_PICTURE"):
        ids = {d["det_id"] for d in observation.get("detections", [])}
        if action.get("target") not in ids:
            problems.append(f"target {action.get('target')} is not in the current detections")
    return problems


def check_rules(action, observation, mission, current_run_memory):
    """Your safety layer. Return a list of problems. Ideas: kitchen cues, repeated failures, low budget."""
    #raise NotImplementedError("check_rules")
    problems = []
    if action.get("action") == "MOVE_TO_ADJACENT_LOCATION":
        direction = action.get("direction")
        glimpses = observation.get("glimpses") or observation.get("last_outcome", {}).get("glimpses", {})
        seen = glimpses.get(direction, [])

        if "do not enter kitchen" in mission["constraints"]:
            for item in ["fridge", "stove"]:
                if item in seen:
                    problems.append(f"{direction} looks like the kitchen: saw {item}")

        for event in current_run_memory:
            old = event.get("action", {})
            same_room = event.get("location_id") == observation.get("location_id")
            failed = event.get("outcome") != "success"
            if same_room and failed and old.get("direction") == direction:
                problems.append(f"already failed to move {direction} from this room")
        
    if observation.get("actions_remaining", 0) <=0:
        problems.append("It seems we are out of actions")

    return problems



def parse_json(text):
    """Pull the first JSON object out of a model reply. Returns None if there isn't one."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        return None
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
