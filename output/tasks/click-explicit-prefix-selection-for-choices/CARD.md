# Explicit prefix selection for choices

*Evidence card for `click-explicit-prefix-selection-for-choices`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.103** over 1 run(s), 2.0 min of model time |
| Container time | 2.5 min |

## The task

> Users of commands with `click.Choice` sometimes remember the beginning of a long choice but not its full spelling.

6 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 20 lines added and 5 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/types.py`

## The tests

33 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_choice_prefix.py`
- `tests/test_choice_prefix_edge_cases.py`

| | |
|---|---|
| Fail without the feature, pass with it | **21** (21 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 0 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 12 |
| Existing tests that keep passing | **2410** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 24 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 15 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 8 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 3 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 1 s |

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **30 of 30** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 (before strengthening: 9) | 0 | 0 |
| Reference with one small change to an added line | 10 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| With choices 'alpha*' and 'alphabet', input 'alpha*' selects 'alphabet' instead of the exact choice 'alpha*'. | 1 | caught by `test_exact_match_precedes_prefix_even_with_marker` |
| A string subclass containing 'alph*' fails to select the unique choice 'alpha'. | 2 | caught by `test_string_subclass_is_a_prefix_request` |
| With choice 'alpha*beta', input 'alpha**' fails instead of selecting it using the prefix 'alpha*'. | 2 | caught by `test_only_final_star_is_removed_and_whitespace_is_preserved` |
| With case-sensitive choice 'Alpha', input 'a*' incorrectly selects 'Alpha'. | 3 | caught by `test_only_final_star_is_removed_and_whitespace_is_preserved` |
| With choice 'alpha', input ' alpha*' incorrectly selects 'alpha' despite the leading space. | 3 | caught by `test_only_final_star_is_removed_and_whitespace_is_preserved` |
| With a context token normalizer that maps underscores to hyphens, input 'foo_b*' fails to select 'foo-bar'. | 3 | caught by `test_prefix_uses_case_sensitivity_and_context_normalizer` |
| A unique one-character prefix request such as 'a*' for choice 'alpha' is rejected. | 4 | caught by `test_unique_nonempty_prefix_returns_original_choice[one-character]` |
| A unique prefix request for an enum choice returns its normalized name instead of the original choice object. | 4 | caught by `test_prefix_uses_case_sensitivity_and_context_normalizer` |
| With choices 'alpha' and 'alpine', input 'al*' incorrectly selects 'alpha' instead of failing as ambiguous. | 5 | caught by `test_ambiguous_option_reports_existing_usage_error` |
| With the single choice 'alpha', input '*' incorrectly selects 'alpha' instead of failing for an empty prefix. | 5 | caught by `test_normalized_empty_prefix_is_ineligible` |
| A unique prefix longer than 100 characters is rejected instead of selecting its choice. | 4 | caught by `test_unique_nonempty_prefix_returns_original_choice[long-prefix]` |
| A unique prefix containing a newline is rejected instead of matching the normalized choice. | 3 | caught by `test_unique_nonempty_prefix_returns_original_choice[newline]` |
| A unique non-ASCII prefix is rejected instead of matching the normalized choice. | 3 | caught by `test_prefix_preserves_trailing_nonbreaking_space` |
| A unique prefix is rejected when the choice mapping contains more than 100 entries. | 4 | caught by `test_unique_prefix_in_mapping_with_more_than_100_entries` |
| A prefix matching three or more mapping entries selects the first choice instead of failing as ambiguous. | 5 | caught by `test_three_matching_mapping_entries_are_ambiguous` |
| A unique prefix containing a tab is rejected instead of preserving and matching the whitespace. | 3 | caught by `test_unique_nonempty_prefix_returns_original_choice[tab]` |
| A unique prefix for a choice beginning with a digit is rejected instead of returning that choice. | 4 | caught by `test_unique_nonempty_prefix_returns_original_choice[digit]` |
| A prefix request ending in three stars removes all the final stars instead of only the marker. | 2 | caught by `test_only_one_of_three_final_stars_is_removed` |
| A unique prefix for a choice containing a slash is rejected instead of returning the choice. | 4 | caught by `test_unique_nonempty_prefix_returns_original_choice[slash]` |
| A prefix with trailing non-breaking space has that whitespace removed and can select a choice that does not begin with it. | 3 | caught by `test_prefix_preserves_trailing_nonbreaking_space` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **5 of 6** requirements covered, 1 no evidence.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | Unchanged: `click.Choice.convert` first attempts its existing normalized exact match against the whole input.… | 1 of 1 caught | `test_exact_match_precedes_prefix_even_with_marker` | covered |
| 2 | If exact matching fails, a string input ending in the literal ASCII `*` requests a prefix match. The marker i… | 3 of 3 caught | `test_only_final_star_is_removed_and_whitespace_is_preserved` and 2 more | covered |
| 3 | Normalize the remaining prefix with the same `click.Choice.normalize_choice(choice, ctx)` method used for exa… | 7 of 7 caught | `test_only_final_star_is_removed_and_whitespace_is_preserved` and 5 more | covered |
| 4 | If the normalized prefix is nonempty and matches exactly one entry in the existing normalized choice mapping,… | 6 of 6 caught | `test_prefix_uses_case_sensitivity_and_context_normalizer` and 7 more | covered |
| 5 | If the normalized prefix is empty, or matches no entries or more than one mapping entry, use the existing inv… | 3 of 3 caught | `test_ambiguous_option_reports_existing_usage_error` and 4 more | covered |
| 6 | Unchanged: inputs without a trailing `*`, exact-match precedence, choice help and shell completion retain the… | none | - | **no evidence** |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-explicit-prefix-selection-for-choices --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_choice_prefix.py tests/test_choice_prefix_edge_cases.py`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
