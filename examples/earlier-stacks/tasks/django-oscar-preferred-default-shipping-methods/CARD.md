# Preferred default shipping methods

*Evidence card for `django-oscar-preferred-default-shipping-methods`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [django-oscar/django-oscar](https://github.com/django-oscar/django-oscar/tree/a5ed3c9c17d4cf6ee18aa9795b493172416ab68b) at `a5ed3c9c17d4` (Python, Django, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.161** over 5 run(s), 4.4 min of model time |
| Container time | 57.2 min |

## The task

> A storefront integrating Oscar needs to nominate preferred shipping methods for a basket estimate while still falling back safely when a preferred method is unavailable.

8 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 20 lines added and 2 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/oscar/apps/shipping/repository.py`

## The tests

64 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/integration/shipping/test_preferred_default_regressions.py`
- `tests/integration/shipping/test_preferred_defaults.py`

| | |
|---|---|
| Fail without the feature, pass with it | **51** (51 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 2 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 11 |
| Existing tests that keep passing | **1803** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 7 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 3.9 min |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 4.2 min |
| feature removed | the new tests, without the reference | fail | ✅ fail | 6 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 2 s |

Warnings recorded by the check:

- 2 new test(s) pass against a stub that only defines the new names; they are not counted as fail-to-pass

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **37 of 37** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 17 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| When two available codes are preferred in order, the later preference wins instead of the earlier one. | 1 | caught by `test_four_preferences_choose_earliest_matching_code` |
| A preference with different letter case matches a method code instead of falling back to the first available method. | 1 | caught by `test_no_matching_or_empty_preferences_fall_back_to_first[preferences4]` |
| When available methods share a preferred code, the last matching method is returned instead of the first. | 2 | caught by `test_duplicate_method_codes_choose_first_available_and_repeated_prefe…` |
| When no preference matches, the last available method is returned instead of the first. | 3 | caught by `test_five_unmatched_preferences_fall_back_to_first_available` |
| A preference list with exactly five strings raises an invalid-preferences error. | 4 | caught by `test_five_unmatched_preferences_fall_back_to_first_available` |
| A preference containing exactly 128 characters raises an invalid-preferences error. | 4 | caught by `test_valid_preference_lengths_and_containers[list-code1]` |
| A tuple of valid preferred codes raises an invalid-preferences error instead of being accepted. | 4 | caught by `test_duplicate_method_codes_choose_first_available_and_repeated_prefe…` |
| When a shipping offer applies, the selected method is returned without its discount wrapper. | 5 | caught by `test_selected_method_includes_shipping_offer_discount` |
| When no shipping methods are available, the configuration error has the wrong message. | 7 | caught by `test_no_available_methods_raises_existing_error_with_valid_preference…` |
| A supplied preference is passed to the available-method lookup instead of being consumed by default-method selection. | 8 | caught by `test_preferences_are_consumed_and_other_keywords_forwarded` |
| A preference list with seven entries is accepted instead of raising ValueError. | 4 | caught by `test_all_preferences_must_be_valid_before_selection[preferences0]` |
| A preference containing 130 characters is accepted instead of raising ValueError. | 4 | caught by `test_all_preferences_must_be_valid_before_selection[preferences1]` |
| A preference that is a prefix of an available method code matches that method instead of falling back. | 1 | caught by `test_prefix_and_suffix_do_not_match_a_method_code[express]` |
| A preference that is a suffix of an available method code matches that method instead of falling back. | 1 | caught by `test_prefix_and_suffix_do_not_match_a_method_code[delivery]` |
| A list with an invalid third preference is accepted instead of raising ValueError. | 4 | caught by `test_all_preferences_must_be_valid_before_selection[preferences2]` |
| A tuple containing an empty string is accepted instead of raising ValueError. | 4 | caught by `test_all_preferences_must_be_valid_before_selection[preferences3]` |
| A preference that is an instance of a string subclass is rejected instead of being accepted. | 4 | caught by `test_string_subclass_is_a_valid_matching_preference` |
| A valid preference list that is an instance of a list subclass is rejected instead of being accepted. | 4 | caught by `test_list_subclass_is_a_valid_preference_list` |
| A five-entry preference list with no matching codes returns the last available method instead of the first. | 3 | caught by `test_five_unmatched_preferences_fall_back_to_first_available` |
| A four-entry preference list can select the latest matching preference instead of the earliest. | 1 | caught by `test_four_preferences_choose_earliest_matching_code` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **7 of 8** requirements covered, 1 no evidence.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | When preferences are supplied, return the available method matching the earliest preference in the list. A ma… | 5 of 5 caught | `test_four_preferences_choose_earliest_matching_code` and 4 more | covered |
| 2 | If multiple available methods have the same matching code, return the first such method in the existing avail… | 1 of 1 caught | `test_duplicate_method_codes_choose_first_available_and_repe…` | covered |
| 3 | If the preference list is empty, or none of its codes matches, return the first available method in the exist… | 2 of 2 caught | `test_five_unmatched_preferences_fall_back_to_first_available` and 4 more | covered |
| 4 | Preferences must be a list or tuple of at most 5 strings, each containing 1 to 128 characters inclusive. Coun… | 9 of 9 caught | `test_all_preferences_must_be_valid_before_selection[prefere…` and 14 more | covered |
| 5 | Select from the methods returned for the basket and address, after existing shipping offers have been applied… | 1 of 1 caught | `test_selected_method_includes_shipping_offer_discount` | covered |
| 6 | Unchanged: if shipping is not required, the only candidate is the no-shipping-required method, regardless of… | none | - | **no evidence** |
| 7 | Unchanged: when the available-method list is empty and preferences are valid, raise `django.core.exceptions.I… | 1 of 1 caught | `test_no_available_methods_raises_existing_error_with_valid_…` and 2 more | covered |
| 8 | The preference argument is consumed by default-method selection and is not passed to the available-method loo… | 1 of 1 caught | `test_preferences_are_consumed_and_other_keywords_forwarded` and 1 more | covered |

## Reviewer brief

A panel of reviewer agents looked at an earlier state of this task: [review/panel.md](review/panel.md). It predates the wrong-version grid and the strengthened tests.

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/django-oscar.toml
task-factory validate output/tasks/django-oscar-preferred-default-shipping-methods --recipe recipes/django-oscar.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest --sqlite --timeout=120 -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/integration/shipping/test_preferred_default_regressions.py tests/…`. Whole suite: `python -m pytest --sqlite -n ${TF_CPUS:-4} --timeout=120 -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
