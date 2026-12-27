# AI use

AI use is part of this Track 02 submission. AI tools helped draft code and
tests, but the implementation and results were checked locally.

| agent and model | what you used it for | which files / parts |
|---|---|---|
| Claude in chat | Helped write much of the Track 02 code and the checker | `round1/track2_decision/starter/decision.py` |
| GitHub Copilot using VS Code / Copilot SDK | Wrote tests and drafts; inspected and ran local commands | `tests/test_decision.py`, `tests/my_cases.py`, submission documents |

## How work was split

The human work set the Track 02 goal, identified the s4 and s6 failures,
requested rule and test changes, and recorded the measured scenario outcomes.
AI assistance was used to draft implementation sections, tests, and
documentation.

The final code is in `round1/track2_decision/starter/decision.py`. The existing
work in that file was not changed while writing the tests or submission
documents.

## One thing an agent got wrong

During testing, the model results could be rejected and fall back to exploring
instead of stopping when s4 indicated exhausted search. The check was corrected
by adding a rule for the exact run-memory phrase "every doorway explored."

The s6 model could also move instead of asking about two cups. It was caught
by the scenario result and fixed by adding a rule-based ambiguous-cup stop.

## What was written or rewrote fully

The safety rules and repeated-failure check were added directly to
`decision.py`. The unit test suite and custom cases were written to verify
parser and rule behavior. The submission documents summarize the implemented
code and recorded local results.

## Mock use

The mock LLM helper in `round1/track2_decision/starter/llm.py` provides scripted
replies and is not a real model. The three custom cases can run without Ollama:
the multiple-cup case returns through a rule before calling the model. The
recorded Ollama 5/7, 7/7, and 6/7 results are real-model or ablation outcomes
from this project, not mock-LLM results.
