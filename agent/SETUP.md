# Agent setup

## Tools
- Agent and model: Claude in chat; GitHub Copilot using VS Code / Copilot SDK.
  Track 02 model: Ollama `qwen2.5:3b`.
- Editor and extensions: VS Code; no editor extension list was recorded.
- Python version: Python 3.14.6 was used for the recorded test run.

## Recreate the environment

From a fresh clone:

```bash
python3 -m pip install -r requirements.txt
ollama pull qwen2.5:3b
python3 -m unittest discover -s tests -v
python3 tests/my_cases.py
```

The repository's requirements file contains Pillow. Ollama must be installed
and running for the full `decide` model path.

## Agent instructions and config

No separate agent instruction or configuration file was recorded in the
repository. The coding work followed the repository's starter comments, interface
contract, templates, and the Track 02 scenario files.

| file | what it tells the agent |
|---|---|
| `round1/track2_decision/starter/decision.py` | Starter contract and implemented decision behavior |
| `round1/track2_decision/scenarios.json` | Required and stretch scenarios |
| `round1/track2_decision/starter/llm.py` | Ollama and mock LLM interface |
| `README.md` | Repository and submission context |

## Logs

Exported raw chat logs or execution traces were not present in
`agent/logs/` at setup time. [agent/logs/README.md](logs/README.md) describes
the expected log location.

## Screen recording

No screen recording link was provided.
