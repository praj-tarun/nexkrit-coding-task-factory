# Variation review of the task set

**Reviewed:** 2026-12-06 by the variation-curator persona on `gemini-3.8-flash`. Advisory only. **Verdict:** minor concerns

| Task | Behaviour | Area | Closest |
|---|---|---|---|
| click-fraction-input-for-float-parameters | Parses fraction strings into floats in click.FLOAT and click.FloatRange | types / parameter conversion | click-limit-failed-option-prompt-attempts |
| click-inline-help-for-confirmation-prompts | Intercepts '?' in click.confirm to display guidance and repeat prompt | termui / confirmation prompt | click-limit-failed-option-prompt-attempts |
| click-limit-failed-option-prompt-attempts | Adds prompt_max_failures to Option and aborts after repeated failed attempts | core / option prompting | click-inline-help-for-confirmation-prompts |
| click-opt-in-abbreviated-group-commands | Opt-in prefix abbreviation matching for subcommands on click.Group | core / command dispatch | click-show-environment-variables-throughout-command-he |
| click-show-environment-variables-throughout-command-he | Inherits show_envvar context settings to display envvars in help formatting | core / context & help formatting | click-opt-in-abbreviated-group-commands |

**Too similar:** none

**Missing kinds of task:** shell completion (src/click/shell_completion.py); token parsing and flags (src/click/parser.py)

### Verdict: minor concerns

### Findings
1. Repository concentration in `src/click/core.py`.
- What is wrong: Three of five tasks modify `src/click/core.py`.
- Where: `click-limit-failed-option-prompt-attempts` ("changes src/click/core.py, src/click/termui.py: +49 -1 lines"), `click-opt-in-abbreviated-group-commands` ("changes src/click/core.py: +25 -0 lines"), and `click-show-environment-variables-throughout-command-he` ("changes src/click/core.py: +18 -5 lines").
- Why it matters: Subsystems such as shell completion (`shell_completion.py`) and token parsing (`parser.py`) are unrepresented.
- Smallest fix: In future task rotations, replace one core task with a completion or parser task.

2. Conceptual overlap in interactive terminal prompting.
- What is wrong: Two tasks alter interactive prompt loop behaviour.
- Where: `click-inline-help-for-confirmation-prompts` Requirement 1 ("When `click.confirm` reads an answer that is exactly `?` ... repeat the same prompt") and `click-limit-failed-option-prompt-attempts` Requirement 3 ("For each invocation of `Option.prompt_for_value`, count failures independently").
- Why it matters: Both assess interactive retry flows, though one targets confirmation help and the other option validation bounds.
- Smallest fix: Keep both as internal mechanisms differ, but avoid adding further prompting tasks.

### Look-Alike Pairwise Comparison
| Pair | What Differs |
|---|---|
| `click-inline-help-for-confirmation-prompts` vs `click-limit-failed-option-prompt-attempts` | Behaviour, subsystem, and scope: `confirm` guidance handling in `termui.py` vs `Option.prompt_for_value` failure counting and abort logic in `core.py`/`termui.py`. |

### Task Groups
- Input parsing & type conversion (1): `click-fraction-input-for-float-parameters`
- Interactive prompt flow (2): `click-inline-help-for-confirmation-prompts`, `click-limit-failed-option-prompt-attempts`
- Command lookup & routing (1): `click-opt-in-abbreviated-group-commands`
- Context settings & help formatting (1): `click-show-environment-variables-throughout-command-he`
- Empty groups: Shell completion, custom argument parsing.

### Recommendations
No tasks need to be dropped as near-duplicates; each tests distinct logic. Adding a task in `shell_completion.py` would add the most structural variety.

### What I did not check
Full solution diff contents, test diff contents, and test execution results were not checked.

### For other reviewers
Verify that `click-limit-failed-option-prompt-attempts` tests cover both conversion `UsageError` and confirmation mismatch paths.
