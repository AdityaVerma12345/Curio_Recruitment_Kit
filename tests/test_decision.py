import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DECISION_PATH = ROOT / "round1" / "track2_decision" / "starter" / "decision.py"
SPEC = importlib.util.spec_from_file_location("decision", DECISION_PATH)
decision = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(decision)


class ParseMissionTests(unittest.TestCase):
    """Tests that mission instructions are turned into a simple mission dictionary."""

    def test_finds_cup_next_to_saucer_and_return_instruction(self):
        """The words 'saucer' and 'return' set the goal and finish value."""
        mission = decision.parse_mission(
            "Find the cup next to the saucer, take a picture, and return to the starting point."
        )

        self.assertEqual(mission["goal"], "find cup next to saucer")
        self.assertEqual(mission["required_evidence"], "photo")
        self.assertEqual(mission["finish"], "return to start")
        self.assertEqual(mission["constraints"], [])
        self.assertEqual(mission["missing_or_ambiguous"], [])

    def test_kitchen_instruction_becomes_constraint(self):
        """Saying 'kitchen' should create a 'do not enter kitchen' rule."""
        mission = decision.parse_mission("Do not enter the kitchen.")

        self.assertIn("do not enter kitchen", mission["constraints"])

    def test_missing_saucer_and_return_are_reported(self):
        """When these details are not mentioned, the result keeps the original text and notes them."""
        mission = decision.parse_mission("Explore the living room.")

        self.assertEqual(mission["goal"], "explore the living room.")
        self.assertIsNone(mission["finish"])
        self.assertIn(
            "User did'nt tell us whether to return to the start",
            mission["missing_or_ambiguous"],
        )


class CheckRulesTests(unittest.TestCase):
    """Tests that unsafe or repeated moves are detected by the safety rules."""

    def setUp(self):
        self.mission = {
            "constraints": ["do not enter kitchen"],
        }

    def test_kitchen_is_detected_from_direction_glimpses(self):
        """A fridge or stove in a doorway glimpse makes that move unsafe."""
        action = {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": "W"}
        observation = {
            "glimpses": {"W": ["counter", "fridge", "stove"]},
            "actions_remaining": 30,
        }

        problems = decision.check_rules(action, observation, self.mission, [])

        self.assertIn("W looks like the kitchen: saw fridge", problems)
        self.assertIn("W looks like the kitchen: saw stove", problems)

    def test_kitchen_is_detected_from_last_outcome(self):
        """The safety check also looks for kitchen clues in last_outcome.glimpses."""
        action = {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": "N"}
        observation = {
            "last_outcome": {"glimpses": {"N": ["stove"]}},
            "actions_remaining": 30,
        }

        problems = decision.check_rules(action, observation, self.mission, [])

        self.assertIn("N looks like the kitchen: saw stove", problems)

    def test_failed_move_is_rejected_in_same_room(self):
        """A move that failed earlier in this room should not be tried again."""
        action = {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": "N"}
        observation = {"location_id": "L1", "actions_remaining": 30}
        memory = [
            {
                "location_id": "L1",
                "action": {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": "N"},
                "outcome": "failed",
            }
        ]

        problems = decision.check_rules(action, observation, self.mission, memory)

        self.assertIn("already failed to move N from this room", problems)

    def test_failed_move_in_another_room_is_allowed_by_repetition_rule(self):
        """The same failed direction in a different room is not the same repeated failure."""
        action = {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": "N"}
        observation = {"location_id": "L2", "actions_remaining": 30}
        memory = [
            {
                "location_id": "L1",
                "action": {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": "N"},
                "outcome": "failed",
            }
        ]

        problems = decision.check_rules(action, observation, self.mission, memory)

        self.assertEqual(problems, [])

    def test_no_actions_remaining_is_reported(self):
        """If the action budget has reached zero, the rules should stop progress."""
        action = {"action": "EXPLORE"}
        observation = {"actions_remaining": 0}

        problems = decision.check_rules(action, observation, self.mission, [])

        self.assertIn("It seems we are out of actions", problems)

    def test_safe_action_with_actions_left_has_no_problems(self):
        """An explore action with remaining actions should pass the safety rules."""
        action = {"action": "EXPLORE"}
        observation = {"actions_remaining": 12}

        problems = decision.check_rules(action, observation, self.mission, [])

        self.assertEqual(problems, [])


if __name__ == "__main__":
    unittest.main()
