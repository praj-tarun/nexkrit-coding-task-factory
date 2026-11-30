# Accept labelled voucher codes

*Evidence card for `django-oscar-accept-labelled-voucher-codes`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [django-oscar/django-oscar](https://github.com/django-oscar/django-oscar/tree/a5ed3c9c17d4cf6ee18aa9795b493172416ab68b) at `a5ed3c9c17d4` (Python, Django, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.133** over 1 run(s), 3.0 min of model time |
| Container time | 13.0 min |

## The task

> Shoppers sometimes copy a voucher together with its “Voucher:” label from a promotion.

6 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 15 lines added and 7 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/oscar/apps/basket/views.py`

## The tests

21 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/integration/basket/test_labelled_voucher_edge_cases.py`
- `tests/integration/basket/test_labelled_vouchers.py`

| | |
|---|---|
| Fail without the feature, pass with it | **9** (9 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 0 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 12 |
| Existing tests that keep passing | **1802** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 1 unstable, 7 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 7.9 min |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 4.0 min |
| feature removed | the new tests, without the reference | fail | ✅ fail | 31 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 11 s |

Warnings recorded by the check:

- only 9 of 21 new tests depend on the feature

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **22 of 23** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 9 | 1 | 0 |
| Reference with one small change to an added line | 3 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| When both a labelled code and its unlabelled remainder exist, the remainder voucher is used instead of the entire code. | 1 | caught by `test_exact_full_code_already_present_never_falls_back` |
| A labelled code with trailing whitespace in its remainder fails to resolve to the stored voucher. | 2 | **got past the tests** |
| A labelled code with leading whitespace in its remainder fails to resolve to the stored voucher. | 2 | caught by `test_remainder_strips_nonbreaking_spaces_and_vertical_tabs` |
| A labelled code containing internal spaces can resolve to a voucher whose code omits those spaces. | 2 | caught by `test_missing_codes_report_the_complete_normalized_submission` |
| A submission with two consecutive labels can resolve to the voucher after both labels are removed. | 2 | caught by `test_second_prefix_is_not_removed` |
| Submitting a label for a voucher already in the basket does not show the required duplicate-voucher message. | 3 | caught by `test_already_added_resolved_21_character_code_is_reported` |
| Submitting a labelled voucher already in the basket reports the labelled submission rather than the resolved stored code. | 3 | caught by `test_already_added_resolved_21_character_code_is_reported` |
| An unknown labelled code is reported without its label in the no-voucher-found message. | 4 | caught by `test_long_remainder_lookup_is_case_sensitive` |
| A trimmed submission of exactly 128 characters is rejected with the invalid-input message. | 5 | caught by `test_complete_trimmed_submission_at_limit_is_valid` |
| An unknown valid code submitted to an unsaved basket shows a no-voucher-found message instead of simply redirecting. | 6 | caught by `test_unsaved_basket_does_not_lookup_21_character_code` |
| A submission matching a stored mixed-case full code only after case folding incorrectly uses that voucher. | 1 | caught by `test_full_code_lookup_is_case_sensitive` |
| A labelled code surrounded by non-breaking spaces is not resolved to its stored voucher. | 2 | caught by `test_remainder_strips_nonbreaking_spaces_and_vertical_tabs` |
| A labelled code surrounded by vertical tabs is not resolved to its stored voucher. | 2 | caught by `test_remainder_strips_nonbreaking_spaces_and_vertical_tabs` |
| A labelled code with an internal tab incorrectly resolves to a stored code without that tab. | 2 | caught by `test_remainder_preserves_internal_tabs_newlines_and_hyphens` |
| A labelled code with an internal newline incorrectly resolves to a stored code without that newline. | 2 | caught by `test_remainder_preserves_internal_tabs_newlines_and_hyphens` |
| A labelled code ending in a hyphen incorrectly resolves to the stored code without the hyphen. | 2 | caught by `test_remainder_preserves_internal_tabs_newlines_and_hyphens` |
| A labelled code with a remainder longer than ten characters incorrectly matches a mixed-case stored voucher. | 2 | caught by `test_long_remainder_lookup_is_case_sensitive` |
| An already-added resolved voucher with a 21-character code is not reported as already added. | 3 | caught by `test_already_added_resolved_21_character_code_is_reported` |
| An unknown labelled submission with a remainder longer than 20 characters reports only the remainder instead of the complete submission. | 4 | caught by `test_unknown_long_remainder_reports_complete_submission` |
| A valid submission to an unsaved basket with a 21-character code is looked up instead of redirecting without a lookup. | 6 | caught by `test_unsaved_basket_does_not_lookup_21_character_code` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **5 of 6** requirements covered, 1 partly covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | On voucher submission, first use the existing trimmed, uppercased code as an exact, case-sensitive database l… | 2 of 2 caught | `test_full_code_lookup_is_case_sensitive` and 1 more | covered |
| 2 | If no voucher exists for the entire code and it starts with the literal `VOUCHER:`, remove that prefix once a… | 9 of 10 caught | `test_long_remainder_lookup_is_case_sensitive` and 8 more | **partly covered** |
| 3 | For a resolved voucher, check whether that resolved code is already in the basket before applying it. If so,… | 3 of 3 caught | `test_already_added_resolved_21_character_code_is_reported` and 4 more | covered |
| 4 | If the prefix has an empty remainder, or its nonempty remainder has no exact match, do not add a voucher and… | 2 of 2 caught | `test_long_remainder_lookup_is_case_sensitive` and 4 more | covered |
| 5 | Unchanged: an empty or whitespace-only submission is invalid and shows `Please enter a voucher code`. The exi… | 1 of 1 caught | `test_complete_trimmed_submission_at_limit_is_valid` | covered |
| 6 | Unchanged: for a valid submission to a basket that has not been saved, do not look up or add a voucher; retai… | 2 of 2 caught | `test_unsaved_basket_does_not_lookup_21_character_code` and 1 more | covered |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/django-oscar.toml
task-factory validate output/tasks/django-oscar-accept-labelled-voucher-codes --recipe recipes/django-oscar.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest --sqlite --timeout=120 -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/integration/basket/test_labelled_voucher_edge_cases.py tests/inte…`. Whole suite: `python -m pytest --sqlite -n ${TF_CPUS:-4} --timeout=120 -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
