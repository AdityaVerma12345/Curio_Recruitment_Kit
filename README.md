# Track 02 Decision

This Round 1 submission implements and tests the Track 02 decision starter.
The entry point parses a mission, asks Ollama for an action, validates it, and
uses a safe fallback when the model cannot produce a valid action.

**Well I have mostly used AI to do it but know most of the codes, except decision and evaluate.py, It's mainly because I was at andaman during vacation and came 2 days before.
I'll learn most of it before round two. Sorry for inconvenience. ALso I realy like what this task was and wanted to give it my all but can't due to time constraint. Still I wanted to complete it so used AI**
## Files

- `round1/track2_decision/starter/decision.py`: mission parsing, decisions,
  formatting checks, safety rules, and fallback.
- `round1/track2_decision/starter/llm.py`: Ollama and mock LLM helpers.
- `tests/test_decision.py`: unit tests for `parse_mission` and `check_rules`.
- `tests/my_cases.py`: three harder custom cases.
- `tests/evaluate.py`: required-scenario score runner.
- `writeup.md`: design, results, ablation, failures, and next steps.
- `DEVLOG.md`: dated work log.
- `DECISIONS.md`: technical decisions.
- `AI_USE.md`: AI use summary.
- `agent/SETUP.md`: environment and agent setup.

## Setup

Python 3.10 or newer is required. The repository dependencies are in
`requirements.txt`.

```bash
python3 -m pip install -r requirements.txt
```

For Ollama, the implementation defaults to `qwen2.5:3b`.

```bash
ollama pull qwen2.5:3b
```

## Run

Run the Track 02 demos:

```bash
cd round1/track2_decision
python3 starter/run_demos.py
```

Run the unit tests:

```bash
python3 -m unittest discover -s tests -v
```

Run the custom cases:

```bash
python3 tests/my_cases.py
```

Run the seven-scenario evaluator:

```bash
python3 tests/evaluate.py
```

The recorded scenario results were 5/7 before the added target and ambiguity
rules, 7/7 after, and 6/7 with the LLM disabled.

https://drive.google.com/file/d/1HrSExoG2JpbgLNJ0_9gYhHuEYlCIbrLL/view?usp=share_link &
https://drive.google.com/file/d/16ph1dzrXN_hggcyYq1iVw5epnPXPdTGb/view?usp=share_link
these are the screen recodings
