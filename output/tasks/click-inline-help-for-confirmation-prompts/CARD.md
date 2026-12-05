# Inline help for confirmation prompts

*Evidence card for `click-inline-help-for-confirmation-prompts`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.112** over 1 run(s), 1.9 min of model time |
| Container time | 2.1 min |

## The task

> People answering a confirmation may not know which answers are accepted or what Enter will do.

6 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 17 lines added and 1 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/termui.py`

## The tests

42 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_confirm_inline_help.py`
- `tests/test_confirm_inline_help_exact_input.py`

| | |
|---|---|
| Fail without the feature, pass with it | **42** (42 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 0 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 0 |
| Existing tests that keep passing | **2410** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 24 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 11 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 6 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 1 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 1 s |

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **25 of 25** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 4 | 2 | 0 |
| Reference with one part of the change left out | 1 | 1 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| Omitting the documentation change does not alter confirmation prompt behavior. | - | **got past the tests** (judged unobservable) |
| Changing the documentation wording does not alter confirmation prompt behavior. | - | **got past the tests** (judged unobservable) |
| Changing the documentation wording does not alter confirmation prompt behavior. | - | **got past the tests** (judged unobservable) |
| An answer of ` ? ` is treated as invalid instead of showing guidance. | 1 | caught by `test_guidance_for_each_default_and_repeated_prompt[False-False-False-…` |
| A `?` answer after an invalid answer produces an invalid-input error instead of guidance. | 1 | caught by `test_guidance_uses_prompt_and_error_stream[False]` |
| With `default=False`, `?` says Enter will confirm instead of decline. | 2 | caught by `test_answers_after_guidance_return_or_abort[False-n-False]` |
| With `default=None`, `?` says Enter will decline instead of stating that an answer is required. | 2 | caught by `test_blank_after_guidance_uses_default_or_retries[None- -True]` |
| A `?` answer prints guidance without the required trailing newline. | 2 | caught by `test_answers_after_guidance_return_or_abort[False-n-False]` |
| With `err=True`, guidance is written to standard output instead of standard error. | 3 | caught by `test_guidance_uses_prompt_and_error_stream[True]` |
| After `?`, the repeated prompt loses its configured suffix. | 3 | caught by `test_guidance_for_each_default_and_repeated_prompt[False-False-False-…` |
| After guidance, a blank answer with `default=False` returns `True` instead of `False`. | 4 | caught by `test_blank_after_guidance_uses_default_or_retries[False- -False]` |
| After guidance, a negative answer with `abort=True` returns `False` instead of raising `click.Abort`. | 4 | caught by `test_answers_after_guidance_return_or_abort[True-n-False]` |
| An answer of `??` shows guidance instead of producing an invalid-input error. | 5 | caught by `test_guidance_uses_prompt_and_error_stream[False]` |
| The answer `???` incorrectly requests guidance instead of producing an invalid-input error. | 5 | caught by `test_only_exact_question_mark_requests_guidance[???]` |
| The answer `?!` incorrectly requests guidance instead of producing an invalid-input error. | 5 | caught by `test_only_exact_question_mark_requests_guidance[?!]` |
| The answer `?yes` incorrectly requests guidance instead of producing an invalid-input error. | 5 | caught by `test_only_exact_question_mark_requests_guidance[?yes]` |
| The answer `help?` incorrectly requests guidance instead of producing an invalid-input error. | 5 | caught by `test_only_exact_question_mark_requests_guidance[help?]` |
| The answer `?1` incorrectly requests guidance instead of producing an invalid-input error. | 5 | caught by `test_only_exact_question_mark_requests_guidance[?1]` |
| The answer `？` incorrectly requests guidance instead of producing an invalid-input error. | 5 | caught by `test_only_exact_question_mark_requests_guidance[\uff1f]` |
| A question mark surrounded by non-breaking spaces produces an invalid-input error instead of guidance. | 1 | caught by `test_question_mark_surrounded_by_python_strip_whitespace_requests_gui…` |
| A question mark surrounded by em spaces produces an invalid-input error instead of guidance. | 1 | caught by `test_question_mark_surrounded_by_python_strip_whitespace_requests_gui…` |
| A question mark surrounded by vertical tabs produces an invalid-input error instead of guidance. | 1 | caught by `test_question_mark_surrounded_by_python_strip_whitespace_requests_gui…` |
| A question mark surrounded by ideographic spaces produces an invalid-input error instead of guidance. | 1 | caught by `test_question_mark_surrounded_by_python_strip_whitespace_requests_gui…` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **5 of 6** requirements covered, 1 no evidence.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | When `click.confirm` reads an answer that is exactly `?` after Python's `str.strip()` removes leading and tra… | 6 of 6 caught | `test_guidance_for_each_default_and_repeated_prompt[False-Fa…` and 13 more | covered |
| 2 | The guidance is `Enter y or yes to confirm, n or no to decline. Press Enter to confirm.` when `default=True`;… | 3 of 3 caught | `test_answers_after_guidance_return_or_abort[False-n-False]` and 9 more | covered |
| 3 | Write guidance to the same output stream as the prompt and existing invalid-input error: standard error when… | 2 of 2 caught | `test_guidance_for_each_default_and_repeated_prompt[False-Fa…` and 5 more | covered |
| 4 | Unchanged: after guidance, a blank or whitespace-only answer uses the configured default, or prints `Error: i… | 2 of 2 caught | `test_answers_after_guidance_return_or_abort[True-n-False]` and 2 more | covered |
| 5 | Unchanged: answers other than `?`, the accepted yes/no answers and a usable blank default follow the existing… | 7 of 7 caught | `test_guidance_uses_prompt_and_error_stream[False]` and 8 more | covered |
| 6 | The same guidance is available when an existing boolean option prompt reaches `click.confirm`, including the… | none | - | **no evidence** |

## Reviewer brief

A panel of reviewer agents looked at an earlier state of this task: [review/panel.md](review/panel.md). It predates the wrong-version grid and the strengthened tests.

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-inline-help-for-confirmation-prompts --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_confirm_inline_help.py tests/test_confirm_inline_help_exact_input.py`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
