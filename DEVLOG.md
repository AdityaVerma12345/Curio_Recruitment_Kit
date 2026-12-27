# Development log

## 2026-12-26
- Did: Added Track 02 checks for kitchen glimpses, repeated failed moves from
  the same room, and an empty action budget. Added unit tests for
  `parse_mission` and `check_rules`.
- Broke / got stuck: The default `python` command was unavailable in the local
  environment, so Python commands used `python3`.
- Next: Verify the required Track 02 scenarios and improve model fallback behavior.

## 2026-12-27
- Did: Implemented `decide` with Ollama `qwen2.5:3b`, JSON parsing, two model
  retries, format and safety checks, and a safe fallback. Added rules for
  exhausted target searches and ambiguous multiple-cup observations. Ran the
  required scenario evaluator and wrote the submission documents and custom
  test cases.
- Broke / got stuck: s4 required a stop rule for an exact exhausted-search
  phrase. s6 required a rule before the model to prevent moving to a cup when
  the instruction was ambiguous.
- Next: Continue with independent tests and address remaining prompt-injection
  limitations noted in the write-up.
