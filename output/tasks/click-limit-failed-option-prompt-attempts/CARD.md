# Limit failed option prompt attempts

*Evidence card for `click-limit-failed-option-prompt-attempts`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 1×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.248** over 1 run(s), 3.1 min of model time |
| Container time | 3.3 min |

## The task

> CLI authors need to limit repeated invalid interactive answers so that a command can stop rather than prompt indefinitely, while retaining Click's existing behavior for commands that do not opt in.

7 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

2 file(s), 49 lines added and 1 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/core.py`
- `src/click/termui.py`

## The tests

78 new tests in 3 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_prompt_failure_additional.py`
- `tests/test_prompt_failure_entry.py`
- `tests/test_prompt_failure_limit.py`

| | |
|---|---|
| Fail without the feature, pass with it | **68** (68 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 9 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 1 |
| Existing tests that keep passing | **2410** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 24 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 11 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 6 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 6 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 1 s |

Warnings recorded by the check:

- 9 new test(s) pass against a stub that only defines the new names; they are not counted as fail-to-pass

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **42 of 42** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 17 (before strengthening: 15) | 1 | 0 |
| Reference with one part of the change left out | 5 | 1 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| Removing the parameter documentation does not change option construction or prompt behavior. | - | **got past the tests** (judged unobservable) |
| Option prompts explicitly supply whether to show choices, and standalone prompts also pass their own setting. | - | **got past the tests** (judged unobservable) |
| A limited option prompt writes its prompt and error messages to standard error instead of standard output. | 4 | caught by `test_each_failure_counts_through_large_inclusive_limit[100-False]` |
| A limited option prompt with a default and no explicit display setting omits the default from the prompt. | 4 | caught by `test_limited_prompt_preserves_stdout_and_default_display` |
| A prompted option constructed with a limit of 1 raises ValueError instead of accepting it. | 1 | caught by `test_confirmation_requires_exact_case_and_surrounding_spaces[hello-HE…` |
| A prompted option constructed with a positive integer subclass as its limit is accepted instead of raising ValueError. | 1 | caught by `test_invalid_limits_precede_configuration_errors[config0-2]` |
| An option without a prompt accepts a positive failure limit instead of raising the configuration error. | 2 | caught by `test_limit_requires_non_boolean_option_prompt[config0]` |
| A boolean flag with a prompt accepts a positive failure limit instead of raising the configuration error. | 2 | caught by `test_limit_requires_non_boolean_option_prompt[config2]` |
| With a limit of 2, a conversion failure followed by a confirmation mismatch does not exhaust the failure budget. | 3 | caught by `test_each_failure_counts_through_large_inclusive_limit[99-True]` |
| With a limit of 1, a confirmation mismatch prompts again instead of exhausting the failure budget. | 3 | caught by `test_confirmation_requires_exact_case_and_surrounding_spaces[hello-HE…` |
| With a limit of 1, the first failed answer is followed by another prompt instead of an abort. | 4 | caught by `test_confirmation_requires_exact_case_and_surrounding_spaces[hello-HE…` |
| When a conversion failure reaches the limit, the prompt aborts without first showing the existing error message. | 4 | caught by `test_each_failure_counts_through_large_inclusive_limit[100-False]` |
| With a limit of 1, an empty confirmation for a nonempty answer aborts instead of requesting confirmation again. | 5 | caught by `test_confirmed_success_after_failure_and_empty_inputs` |
| With a failure limit enabled, an answer and confirmation that differ only in letter case are accepted instead of reported as a mismatch. | 6 | caught by `test_confirmation_requires_exact_case_and_surrounding_spaces[hello-HE…` |
| A positive built-in integer limit of 1000 is rejected instead of being accepted. | 1 | caught by `test_large_positive_builtin_integer_is_a_valid_limit` |
| A limit of 2.0 is accepted instead of raising the required construction error. | 1 | caught by `test_invalid_limits_precede_configuration_errors[config0-2.0]` |
| An integer subclass with value 2 is accepted as a limit instead of being rejected. | 1 | caught by `test_invalid_limits_precede_configuration_errors[config0-2]` |
| A negative limit of -2 is accepted instead of raising the required construction error. | 1 | caught by `test_invalid_limits_precede_configuration_errors[config0--2]` |
| A limit of 100 allows another answer after the hundredth failure instead of aborting. | 4 | caught by `test_each_failure_counts_through_large_inclusive_limit[100-False]` |
| For a limit of 99, a confirmation mismatch does not count as a failure. | 3 | caught by `test_each_failure_counts_through_large_inclusive_limit[99-True]` |
| The original answer 'hello' and confirmation 'HELLO' are accepted as matching instead of being rejected. | 6 | caught by `test_confirmation_requires_exact_case_and_surrounding_spaces[hello-HE…` |
| The original answer 'secret' and confirmation 'secret ' are accepted as matching instead of being rejected. | 6 | caught by `test_confirmation_requires_exact_case_and_surrounding_spaces[secret-s…` |
| A whitespace-only answer consisting of a tab is requested again instead of being converted. | 5 | caught by `test_tab_answer_is_converted_not_treated_as_empty` |
| For a limit of 98, a conversion or validation error does not count as a failure. | 3 | caught by `test_each_failure_counts_through_large_inclusive_limit[98-False]` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **6 of 7** requirements covered, 1 no evidence.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | `click.Option` accepts `prompt_max_failures`, defaulting to `None`. `None` leaves prompt behavior unchanged.… | 6 of 6 caught | `test_confirmation_requires_exact_case_and_surrounding_space…` and 16 more | covered |
| 2 | A non-`None` limit is supported only for a non-boolean-flag option with prompting enabled. For an option with… | 2 of 2 caught | `test_limit_requires_non_boolean_option_prompt[config0]` and 2 more | covered |
| 3 | For each invocation of `Option.prompt_for_value`, count failures independently. A failure is either a `click.… | 4 of 4 caught | `test_confirmation_requires_exact_case_and_surrounding_space…` and 6 more | covered |
| 4 | On a failure below the limit, show the existing error message and prompt again as today. On the failure that… | 5 of 5 caught | `test_confirmation_requires_exact_case_and_surrounding_space…` and 8 more | covered |
| 5 | Unchanged: an empty answer without a default is requested again without conversion; an empty confirmation is… | 2 of 2 caught | `test_tab_answer_is_converted_not_treated_as_empty` and 1 more | covered |
| 6 | Unchanged: successful answers return their processed value; confirmation compares the original and confirmati… | 3 of 3 caught | `test_confirmation_requires_exact_case_and_surrounding_space…` and 2 more | covered |
| 7 | Unchanged: EOF or keyboard interruption raises `click.Abort` immediately, regardless of the remaining failure… | none | - | **no evidence** |

## Reviewer brief

A panel of reviewer agents looked at an earlier state of this task: [review/panel.md](review/panel.md). It predates the wrong-version grid and the strengthened tests.

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-limit-failed-option-prompt-attempts --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_prompt_failure_additional.py tests/test_prompt_failure_entry.py tests/test_prompt_f…`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
