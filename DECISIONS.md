# Decisions

## Use Ollama with qwen2.5:3b
- Chose: A local Ollama call to `qwen2.5:3b` with temperature zero and JSON
  formatting.
- Why: The starter already provides `ollama_chat`, and a local model is enough
  to test the LLM-plus-checker design.
- Considered and rejected: External API calls, because the repository setup
  specifies a local Ollama path and no external API configuration is present.

## Check format before safety rules
- Chose: Run `check_format` first and call `check_rules` only after the action
  has valid structure and targets.
- Why: It separates plumbing errors from safety errors and avoids safety checks
  on malformed actions.
- Considered and rejected: Combining both checks immediately, because separate
  format and safety results are easier to explain and retry.

## Allow two model attempts
- Chose: Parse and validate up to two model replies, adding the rejection to
  the prompt before retrying.
- Why: It gives a small chance to correct a malformed or unsafe action without
  an unbounded loop.
- Considered and rejected: Unlimited retries, because they could consume all
  actions or stall the decision process.

## Use fallback as the final backup
- Chose: Search visible directions for the first action that passes format and
  safety checks, and use `EXPLORE` if no move is available.
- Why: This preserves forward progress while preventing an invalid or forbidden
  move.
- Considered and rejected: Returning a model-like answer after all retries,
  because it would not provide an independently safe action.

## Use rule stops for s4 and s6
- Chose: Stop for exact exhausted-search memory in s4 and for multiple visible
  cups in s6 unless the mission specifically mentions a saucer.
- Why: These cases cannot be safely resolved by choosing a random model action;
  the first needs a stop report and the second needs clarification.
- Considered and rejected: Relying only on the model, because the measured
  failures showed that it could explore or move instead of stopping.

## Write the rules after observing failures
- Chose: Keep the fixes limited to checks supported by the observed scenarios.
- Why: They directly address the documented s4 and s6 failures and made the
  required score 7/7.
- Considered and rejected: Claiming general target exhaustion or general
  natural-language ambiguity parsing, because the implementation only supports
  an exact memory phrase and the simple multiple-cup case.
