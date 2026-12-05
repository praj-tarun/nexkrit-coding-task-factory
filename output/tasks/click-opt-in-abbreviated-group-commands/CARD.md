# Opt-in abbreviated group commands

*Evidence card for `click-opt-in-abbreviated-group-commands`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.198** over 1 run(s), 2.1 min of model time |
| Container time | 2.3 min |

## The task

> CLI authors need to let users shorten long subcommand names without silently running the wrong command.

8 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 25 lines added and 0 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/core.py`

## The tests

31 new tests in 3 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_command_abbreviations.py`
- `tests/test_command_abbreviations_additional.py`
- `tests/test_command_abbreviations_regressions.py`

| | |
|---|---|
| Fail without the feature, pass with it | **17** (17 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 2 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 12 |
| Existing tests that keep passing | **2410** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 24 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 11 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 6 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 2 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 1 s |

Warnings recorded by the check:

- 2 new test(s) pass against a stub that only defines the new names; they are not counted as fail-to-pass

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **41 of 42** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 20 | 1 | 0 |
| Reference with one part of the change left out | 2 | 1 | 0 |
| Written by a model that had read the tests (gap hunter) | 9 (before strengthening: 1) | 1 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| Omitting the parameter documentation does not change command resolution or the specified interface. | - | **got past the tests** (judged unobservable) |
| The preceding branch handles exactly one candidate, so the changed ambiguity condition has the same effect for every candidate count. | - | **got past the tests** (judged unobservable) |
| A group that does not opt in accepts a unique command prefix by default. | 1 | caught by `test_abbreviations_are_not_inherited_by_nested_groups` |
| An opted-in chained group rejects unique prefixes at every command position. | 1 | caught by `test_abbreviations_apply_at_each_chain_position` |
| An exact hidden command that is a prefix of a visible command resolves to the visible command instead. | 2 | caught by `test_exact_and_normalized_exact_including_hidden_take_precedence` |
| A token with surrounding spaces can resolve to a command even though the spaces are part of the token. | 3 | caught by `test_prefix_is_literal_case_sensitive_untrimmed_and_nonempty[dep ]` |
| A prefix with different letter case can resolve to a registered command. | 3 | caught by `test_normalize_token_but_not_registered_names` |
| A hidden command is included among abbreviation candidates and can be selected by a prefix. | 4 | caught by `test_ambiguous_distinct_names_sorted_and_no_callback_runs` |
| Two matching names for the same command are treated as one candidate instead of an ambiguity. | 4 | caught by `test_ambiguous_distinct_names_sorted_and_no_callback_runs` |
| A unique abbreviation resolves the command but retains the shortened name for the command path and default map. | 5 | caught by `test_resolve_command_resilient_unique_ambiguous_and_unmatched[False]` |
| An ambiguous prefix reports candidate names in descending rather than ascending string order. | 6 | caught by `test_ambiguous_distinct_names_sorted_and_no_callback_runs` |
| During resilient parsing an ambiguous abbreviation returns the original arguments instead of the remaining arguments. | 8 | caught by `test_resolve_command_resilient_unique_ambiguous_and_unmatched[False]` |
| A token surrounded by tabs incorrectly resolves as an abbreviation instead of remaining untrimmed. | 3 | **got past the tests** |
| A non-ASCII uppercase token can incorrectly match a lowercase registered command name. | 3 | caught by `test_abbreviation_is_an_untrimmed_case_sensitive_literal_prefix[unico…` |
| A token of four or more characters can incorrectly match inside a command name rather than at its beginning. | 3 | caught by `test_abbreviation_is_an_untrimmed_case_sensitive_literal_prefix[not-a…` |
| An ambiguity involving three or more candidates reports only two of their names. | 6 | caught by `test_ambiguity_reports_all_candidate_names_in_python_order[all-candid…` |
| Ambiguous candidates with mixed-case names are reported in case-insensitive rather than Python string order. | 6 | caught by `test_ambiguity_reports_all_candidate_names_in_python_order[python-str…` |
| An ambiguity involving non-ASCII names reports escaped characters rather than their Python repr values. | 6 | caught by `test_ambiguity_reports_all_candidate_names_in_python_order[unicode-re…` |
| A visible deprecated command is incorrectly excluded from abbreviation candidates. | 4 | caught by `test_visible_deprecated_command_is_an_abbreviation_candidate` |
| An unambiguous prefix of ten or more characters is incorrectly rejected as an unknown command. | 3 | caught by `test_long_unique_prefix_resolves` |
| During resilient parsing an ambiguous abbreviation followed by multiple arguments loses all but the first remaining argument. | 8 | caught by `test_resilient_ambiguity_preserves_all_remaining_arguments[False]` |
| A unique abbreviation followed by multiple remaining arguments incorrectly reverses those arguments. | 5 | caught by `test_abbreviations_apply_at_each_chain_position` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **6 of 8** requirements covered, 1 partly covered, 1 no evidence.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | Add `allow_command_abbreviations` to `click.Group`, defaulting to `False`. When `False`, command resolution i… | 2 of 2 caught | `test_abbreviations_apply_at_each_chain_position` and 2 more | covered |
| 2 | Unchanged: exact command lookup, including the existing retry using `ctx.token_normalize_func`, takes precede… | 1 of 1 caught | `test_exact_and_normalized_exact_including_hidden_take_prece…` and 1 more | covered |
| 3 | If exact lookup fails and abbreviation is enabled, use the command token after the existing normalization ret… | 5 of 6 caught | `test_normalize_token_but_not_registered_names` and 5 more | **partly covered** |
| 4 | Candidates are distinct names from `Group.list_commands(ctx)` whose `Group.get_command(ctx, name)` returns a… | 3 of 3 caught | `test_ambiguous_distinct_names_sorted_and_no_callback_runs` and 2 more | covered |
| 5 | If exactly one candidate remains, resolve to its full registered name and command, leaving the remaining argu… | 2 of 2 caught | `test_abbreviations_apply_at_each_chain_position` and 4 more | covered |
| 6 | If more than one candidate remains, fail with exit code 2 and a `click.UsageError` whose message is `Ambiguou… | 4 of 4 caught | `test_ambiguous_distinct_names_sorted_and_no_callback_runs` and 3 more | covered |
| 7 | If there are no candidates, or the token is empty, retain the existing unknown-command behavior and suggestio… | none | - | **no evidence** |
| 8 | During resilient parsing, a unique abbreviation resolves normally; an ambiguous abbreviation returns `(None,… | 2 of 2 caught | `test_resolve_command_resilient_unique_ambiguous_and_unmatch…` and 4 more | covered |

## Reviewer brief

A panel of reviewer agents looked at an earlier state of this task: [review/panel.md](review/panel.md). It predates the wrong-version grid and the strengthened tests.

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-opt-in-abbreviated-group-commands --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_command_abbreviations.py tests/test_command_abbreviations_additional.py tests/test_…`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
