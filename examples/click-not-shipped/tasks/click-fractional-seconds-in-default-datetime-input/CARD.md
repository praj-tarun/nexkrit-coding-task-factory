# Fractional seconds in default DateTime input

*Evidence card for `click-fractional-seconds-in-default-datetime-input`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.123** over 1 run(s), 2.2 min of model time |
| Container time | 3.9 min |

## The task

> CLI users often paste timestamps with subsecond precision from logs.

5 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 17 lines added and 1 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/types.py`

## The tests

176 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_datetime_fractional.py`
- `tests/test_datetime_fractional_boundaries.py`

| | |
|---|---|
| Fail without the feature, pass with it | **48** (48 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 0 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 128 |
| Existing tests that keep passing | **2410** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 24 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 15 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 9 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 5 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 2 s |

Warnings recorded by the check:

- only 48 of 176 new tests depend on the feature

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **29 of 29** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 6 | 2 | 0 |
| Reference with one part of the change left out | 3 | 1 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| Leaving out the documentation change does not alter parsing or any of the specified command outputs. | - | **got past the tests** (judged unobservable) |
| The change only alters the documentation and does not change accepted inputs or the specified command outputs. | - | **got past the tests** (judged unobservable) |
| The change only alters the documentation and does not change accepted inputs or the specified command outputs. | - | **got past the tests** (judged unobservable) |
| A default timestamp with six fractional digits is rejected. | 1 | caught by `test_default_formats_accept_one_to_six_fraction_digits[123456- -None]` |
| A default fractional timestamp with a space separator is rejected. | 1 | caught by `test_default_formats_accept_one_to_six_fraction_digits[1- -None]` |
| The timestamp 2025-04-03T12:30:45.12 returns a datetime with 12 microseconds instead of 120000. | 2 | caught by `test_default_formats_accept_one_to_six_fraction_digits[1- -None]` |
| A fractional timestamp with a lowercase t is accepted instead of rejected. | 3 | caught by `test_fractional_syntax_rejects_lowercase_t_and_non_ascii_space` |
| A fractional timestamp with a trailing Z timezone suffix is accepted instead of rejected. | 3 | caught by `test_fractional_syntax_rejects_invalid_values[None-2025-04-03{sep}12:…` |
| A fractional timestamp with trailing whitespace is accepted instead of rejected. | 3 | caught by `test_fractional_syntax_rejects_invalid_values[None-2025-04-03{sep}12:…` |
| A modified existing format that accepts a fractional timestamp loses precedence to the default fractional syntax. | 3 | caught by `test_existing_instance_formats_take_precedence_over_fractional_fallba…` |
| A fractional timestamp supplied as a str subclass is rejected. | 4 | caught by `test_implicit_default_accepts_fractional_string_subclass` |
| An empty explicit formats sequence rejects a fractional timestamp that the default formats accept. | 5 | caught by `test_default_formats_accept_one_to_six_fraction_digits[1- -formats1]` |
| The default DateTime info dictionary includes a fractional format in its formats sequence. | 5 | caught by `test_default_formats_and_invalid_message_remain_unchanged` |
| A fractional timestamp with eight digits is accepted instead of rejected. | 3 | caught by `test_fractional_timestamp_rejects_excess_precision_suffixes_and_white…` |
| A fractional timestamp with a UTC offset of +01:00 is accepted instead of rejected. | 3 | caught by `test_fractional_timestamp_rejects_excess_precision_suffixes_and_white…` |
| A fractional timestamp followed by a tab is accepted instead of rejected. | 3 | caught by `test_fractional_timestamp_rejects_excess_precision_suffixes_and_white…` |
| A fractional timestamp with lowercase t and two fraction digits is accepted instead of rejected. | 3 | caught by `test_fractional_timestamp_rejects_lowercase_t_with_two_fraction_digits` |
| A valid fractional timestamp in December is rejected. | 1 | caught by `test_fractional_timestamp_preserves_valid_date_time_and_microseconds[…` |
| A fractional timestamp with an all-zero fraction returns one microsecond instead of zero. | 2 | caught by `test_fractional_timestamp_preserves_valid_date_time_and_microseconds[…` |
| A fractional timestamp on a leap day returns the preceding day. | 2 | caught by `test_fractional_timestamp_preserves_valid_date_time_and_microseconds[…` |
| A valid fractional timestamp at midnight is rejected. | 1 | caught by `test_fractional_timestamp_preserves_valid_date_time_and_microseconds[…` |
| An empty explicit range of formats rejects a valid fractional timestamp instead of using the default formats. | 5 | caught by `test_empty_range_of_formats_uses_default_fractional_fallback` |
| A fractional timestamp with a trailing UTC suffix in lowercase is accepted instead of rejected. | 3 | caught by `test_fractional_timestamp_rejects_excess_precision_suffixes_and_white…` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **5 of 5** requirements covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | For `click.DateTime()` and `click.DateTime(formats=None)`, after trying the existing formats in their existin… | 4 of 4 caught | `test_default_formats_accept_one_to_six_fraction_digits[1- -…` and 13 more | covered |
| 2 | Return a naive `datetime.datetime` with the specified calendar date, time and microseconds. For example, `202… | 3 of 3 caught | `test_default_formats_accept_one_to_six_fraction_digits[1- -…` and 8 more | covered |
| 3 | Reject fractional timestamps with zero or more than 6 fraction digits, invalid calendar dates or times, leadi… | 9 of 9 caught | `test_existing_instance_formats_take_precedence_over_fractio…` and 20 more | covered |
| 4 | Unchanged: a `datetime.datetime` value, including a subclass instance, is returned as-is; calling the type wi… | 1 of 1 caught | `test_implicit_default_accepts_fractional_string_subclass` | covered |
| 5 | Unchanged: a non-empty explicit `formats` sequence uses only its supplied formats, in order, including for fr… | 3 of 3 caught | `test_default_formats_accept_one_to_six_fraction_digits[1- -…` and 6 more | covered |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-fractional-seconds-in-default-datetime-input --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_datetime_fractional.py tests/test_datetime_fractional_boundaries.py`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
