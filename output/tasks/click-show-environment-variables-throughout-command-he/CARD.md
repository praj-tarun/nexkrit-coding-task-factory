# Show environment variables throughout command help

*Evidence card for `click-show-environment-variables-throughout-command-he`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 1×, tests strengthened after the grid 1× |
| Model cost | **$0.220** over 1 run(s), 2.8 min of model time |
| Container time | 3.5 min |

## The task

> CLI authors with many options need a way to expose their environment variable names consistently in help without configuring every option separately.

7 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 18 lines added and 5 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/core.py`

## The tests

41 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_context_envvar_help.py`
- `tests/test_context_envvar_help_additional.py`

| | |
|---|---|
| Fail without the feature, pass with it | **27** (27 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 13 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 1 |
| Existing tests that keep passing | **2410** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 24 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 11 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 5 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 1 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 0 s |

Warnings recorded by the check:

- 13 new test(s) pass against a stub that only defines the new names; they are not counted as fail-to-pass

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **27 of 27** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 (before strengthening: 9) | 0 | 0 |
| Reference with one small change to an added line | 5 | 5 | 0 |
| Reference with one part of the change left out | 2 | 4 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| Leaving out the context documentation does not change context inheritance or help display. | - | **got past the tests** (judged unobservable) |
| Leaving out the class-level type annotation does not change the effective context value or help display. | - | **got past the tests** (judged unobservable) |
| Leaving out the option documentation change does not change option behavior or help display. | - | **got past the tests** (judged unobservable) |
| Leaving out the class-level type annotation does not change option behavior or help display. | - | **got past the tests** (judged unobservable) |
| The changed documentation does not alter the effective default or help display. | - | **got past the tests** (judged unobservable) |
| The changed documentation does not alter context inheritance or help display. | - | **got past the tests** (judged unobservable) |
| The changed documentation does not alter help display or error hints. | - | **got past the tests** (judged unobservable) |
| The changed documentation does not alter option overrides or help display. | - | **got past the tests** (judged unobservable) |
| The changed documentation does not alter context inheritance or help display. | - | **got past the tests** (judged unobservable) |
| A child context set to False inherits True from its parent instead of overriding it. | 2 | caught by `test_context_child_overrides_or_inherits[True-False-False]` |
| A child context set to True inherits False from its parent instead of overriding it. | 2 | caught by `test_context_child_overrides_or_inherits[False-True-True]` |
| An option explicitly set to show_envvar=False still displays its environment name when the context setting is True. | 3 | caught by `test_option_override_and_none_inherits[True-False-False]` |
| A sequence of explicit environment names is displayed in reverse order. | 4 | caught by `test_explicit_names_precede_auto_and_empty_falls_back[envvar1-SECOND,…` |
| An empty explicit environment name does not fall back to an available automatic name. | 4 | caught by `test_explicit_names_precede_auto_and_empty_falls_back[-AUTO_VALUE]` |
| A nonempty explicit environment name is replaced by the automatic name when one is available. | 4 | caught by `test_explicit_names_precede_auto_and_empty_falls_back[EXPLICIT-EXPLIC…` |
| An automatic name is shown even when allow_from_autoenv is False. | 5 | caught by `test_automatic_name_requires_prefix_and_permission[AUTO-False-False]` |
| An empty auto_envvar_prefix does not produce an automatic name in help. | 5 | caught by `test_empty_auto_prefix_still_shows_automatic_name` |
| An environment annotation uses the label env vars instead of env var. | 6 | caught by `test_annotation_precedes_other_information_and_hidden_options_stay_hi…` |
| An option inheriting show_envvar=True adds its explicit environment name to an error hint. | 7 | caught by `test_inherited_display_does_not_add_error_hint_but_explicit_true_does…` |
| A sequence of three environment variable names is displayed in reverse order. | 4 | caught by `test_explicit_names_preserve_order_separator_and_characters[envvar0-F…` |
| An explicit environment variable name containing a comma is displayed with the comma removed. | 4 | caught by `test_explicit_names_preserve_order_separator_and_characters[NAME,WITH…` |
| An empty automatic environment prefix does not produce an environment annotation. | 5 | caught by `test_empty_auto_prefix_still_shows_automatic_name` |
| An option accepting multiple values does not show its environment name when display is enabled by the context. | 1 | caught by `test_context_display_applies_to_option_kinds[settings0]` |
| A prompted option does not show its environment name when display is enabled by the context. | 1 | caught by `test_context_display_applies_to_option_kinds[settings1]` |
| An option taking two values does not show its environment name when display is enabled by the context. | 1 | caught by `test_context_display_applies_to_option_kinds[settings2]` |
| A count option does not show its environment name when display is enabled by the context. | 1 | caught by `test_context_display_applies_to_option_kinds[settings3]` |
| An explicit environment variable name containing a space is displayed with underscores instead of spaces. | 4 | caught by `test_explicit_names_preserve_order_separator_and_characters[NAME WITH…` |
| An option with a sequence of three environment names displays them separated by semicolons rather than commas. | 6 | caught by `test_explicit_names_preserve_order_separator_and_characters[envvar0-F…` |
| An explicit option-level display setting omits environment names from error hints when three names are supplied. | 7 | caught by `test_explicit_display_keeps_three_names_in_error_hint` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **7 of 7** requirements covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | A command author's `context_settings={"show_envvar": True}` makes options on that command show their environm… | 4 of 4 caught | `test_context_display_applies_to_option_kinds[settings0]` and 3 more | covered |
| 2 | A child context with `show_envvar=True` or `False` overrides its parent; `None` or omission inherits the pare… | 2 of 2 caught | `test_context_child_overrides_or_inherits[False-True-True]` and 2 more | covered |
| 3 | An option's explicit `show_envvar=True` or `False` overrides the effective context setting for that option's… | 1 of 1 caught | `test_option_override_and_none_inherits[True-False-False]` | covered |
| 4 | Unchanged: when display is enabled, a nonempty explicit `envvar` takes precedence over an automatically gener… | 6 of 6 caught | `test_explicit_names_precede_auto_and_empty_falls_back[-AUTO…` and 9 more | covered |
| 5 | Unchanged: an automatic name is shown only when `allow_from_autoenv` is true, the context has an `auto_envvar… | 3 of 3 caught | `test_automatic_name_requires_prefix_and_permission[AUTO-Fal…` and 1 more | covered |
| 6 | Unchanged: the help annotation uses `env var: ` followed by the names inside the existing square-bracketed ex… | 2 of 2 caught | `test_annotation_precedes_other_information_and_hidden_optio…` and 6 more | covered |
| 7 | The context setting changes help display only: it does not change environment variable lookup, value preceden… | 2 of 2 caught | `test_inherited_display_does_not_add_error_hint_but_explicit…` and 1 more | covered |

## Statements by the model roles

Recorded as the roles wrote them; not verified.

- implementer, repair round 1: UNFAIR: The failing test forbids the automatic help option's eligible environment annotation, contrary to the ticket's option-wide rules.

## Reviewer brief

A panel of reviewer agents looked at an earlier state of this task: [review/panel.md](review/panel.md). It predates the wrong-version grid and the strengthened tests.

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-show-environment-variables-throughout-command-he --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_context_envvar_help.py tests/test_context_envvar_help_additional.py`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
