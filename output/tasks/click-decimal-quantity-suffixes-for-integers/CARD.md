# Decimal quantity suffixes for integers

*Evidence card for `click-decimal-quantity-suffixes-for-integers`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.104** over 1 run(s), 1.7 min of model time |
| Container time | 3.1 min |

## The task

> CLI users entering large counts need a compact, unambiguous notation that also works for integer options with range checks.

5 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 18 lines added and 0 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/types.py`

## The tests

133 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_decimal_integer_suffixes.py`
- `tests/test_decimal_suffix_regressions.py`

| | |
|---|---|
| Fail without the feature, pass with it | **78** (78 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 0 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 55 |
| Existing tests that keep passing | **2410** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 24 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 15 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 8 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 5 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 1 s |

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **30 of 30** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 8 | 0 | 0 |
| Reference with one part of the change left out | 2 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 1) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| A value of 2k converts to 2048 rather than 2000. | 1 | caught by `test_command_line_integer_parameters_receive_multiplied_values[argume…` |
| A value of 2M converts to 200000 rather than 2000000. | 1 | caught by `test_decimal_suffixes_signed_ascii_digits_and_whitespace[False--004M-…` |
| A value of +2k fails integer conversion instead of converting to 2000. | 1 | caught by `test_decimal_suffixes_signed_ascii_digits_and_whitespace[False-+003k-…` |
| A value of 01k fails integer conversion instead of converting to 1000. | 1 | caught by `test_decimal_suffixes_signed_ascii_digits_and_whitespace[False-+003k-…` |
| A value of 1k followed by whitespace fails integer conversion instead of converting to 1000. | 2 | caught by `test_decimal_suffixes_signed_ascii_digits_and_whitespace[False-\u2003…` |
| A string subclass containing 1k fails integer conversion instead of converting to 1000. | 2 | caught by `test_decimal_suffixes_signed_ascii_digits_and_whitespace[False-2k-200…` |
| A value of 1kk converts to 1000 instead of following the existing integer conversion failure path. | 3 | caught by `test_nonmatching_suffixes_use_existing_integer_failure[1Mk-integer_ty…` |
| A value of 1 k converts to 1000 instead of following the existing integer conversion failure path. | 3 | caught by `test_nonmatching_suffixes_use_existing_integer_failure[1 k-integer_ty…` |
| An IntRange with an inclusive maximum of 1000 rejects 1k as out of range. | 4 | caught by `test_range_checks_and_clamps_multiplied_value[range_type1-2k-2000]` |
| An ordinary integer string of 42 converts to 43 instead of 42. | 5 | caught by `test_basic_defaults[42-type1-42-int]` |
| An integer string such as `2 K` is accepted as 2000 instead of following the existing conversion failure path. | 3 | caught by `test_suffix_requires_immediate_ascii_digits_and_exact_case[2 K-intege…` |
| An integer string such as `2kk` is accepted as 2000 instead of following the existing conversion failure path. | 3 | caught by `test_nonmatching_suffixes_use_existing_integer_failure[1Mk-integer_ty…` |
| An integer string such as `2_k` is accepted as 2000 instead of following the existing conversion failure path. | 3 | caught by `test_suffix_requires_immediate_ascii_digits_and_exact_case[2_k-intege…` |
| An integer string such as `2.0k` is accepted as 2000 instead of following the existing conversion failure path. | 3 | caught by `test_suffix_requires_immediate_ascii_digits_and_exact_case[2.0k-integ…` |
| The uppercase suffix in `2K` is accepted as 2000 despite case-sensitive matching. | 2 | caught by `test_suffix_requires_immediate_ascii_digits_and_exact_case[2K-integer…` |
| A qualifying suffix value with many leading zeroes such as `00000000000001k` fails instead of converting to 1000. | 1 | caught by `test_suffix_sign_decimal_factor_leading_zeroes_and_strip[False-000000…` |
| A suffix value surrounded by vertical tabs such as `\u000b2k\u000b` fails instead of stripping whitespace. | 2 | caught by `test_suffix_sign_decimal_factor_leading_zeroes_and_strip[False-\x0b2k…` |
| A qualifying negative value such as `-1k` converts to positive 1000 instead of negative 1000. | 1 | caught by `test_suffix_sign_decimal_factor_leading_zeroes_and_strip[False--1k--1…` |
| A qualifying value such as `1000000k` converts to 1000000001 instead of 1000000000. | 1 | caught by `test_suffix_sign_decimal_factor_leading_zeroes_and_strip[False-000000…` |
| A value such as `2\tk` is accepted as 2000 even though the suffix does not immediately follow the digits. | 3 | caught by `test_suffix_requires_immediate_ascii_digits_and_exact_case[2\tk-integ…` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **5 of 5** requirements covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | For `click.INT` and `click.IntRange`, a string consisting of an optional ASCII `+` or `-`, followed by one or… | 7 of 7 caught | `test_command_line_integer_parameters_receive_multiplied_val…` and 23 more | covered |
| 2 | Strip leading and trailing whitespace as Python `str.strip()` defines it before recognizing this notation. Ma… | 4 of 4 caught | `test_decimal_suffixes_signed_ascii_digits_and_whitespace[Fa…` and 13 more | covered |
| 3 | A suffix requires at least one digit and must immediately follow the digits. Inputs such as `k`, `+k`, `1 k`,… | 7 of 7 caught | `test_nonmatching_suffixes_use_existing_integer_failure[1 k-…` and 14 more | covered |
| 4 | For a qualifying value, perform the existing `click.IntRange` boundary and clamp rules on the multiplied inte… | 1 of 1 caught | `test_range_checks_and_clamps_multiplied_value[range_type1-2…` | covered |
| 5 | Unchanged: inputs outside this suffix notation, including already numeric Python values and ordinary integer… | 1 of 1 caught | `test_basic_defaults[42-type1-42-int]` and 1 more | covered |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-decimal-quantity-suffixes-for-integers --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_decimal_integer_suffixes.py tests/test_decimal_suffix_regressions.py`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
