# Hexadecimal input for integer parameters

*Evidence card for `click-hexadecimal-input-for-integer-parameters`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.113** over 1 run(s), 2.1 min of model time |
| Container time | 2.8 min |

## The task

> CLI users often copy numeric masks and identifiers written in hexadecimal.

6 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 14 lines added and 0 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/types.py`

## The tests

109 new tests in 3 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_hex_integer.py`
- `tests/test_hex_integer_additional_cases.py`
- `tests/test_hex_integer_sources.py`

| | |
|---|---|
| Fail without the feature, pass with it | **58** (58 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 0 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 51 |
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
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 2 s |

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **27 of 27** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 (before strengthening: 9) | 0 | 0 |
| Reference with one small change to an added line | 5 | 0 | 0 |
| Reference with one part of the change left out | 2 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| The valid hexadecimal string `0XFF` is rejected instead of returning 255. | 1 | caught by `test_hex_options_arguments_environment_and_defaults` |
| The valid hexadecimal string `+0xA` is rejected instead of returning 10. | 1 | caught by `test_hex_strings_convert_to_signed_integers[False- \t+0xAb9\n-2745-ty…` |
| The valid hexadecimal string surrounded by a tab, `\t0xA\t`, is rejected instead of returning 10. | 1 | caught by `test_hex_strings_convert_to_signed_integers[False- \t+0xAb9\n-2745-ty…` |
| A string subclass containing `0xA` is rejected instead of returning 10. | 1 | caught by `test_hex_strings_convert_to_signed_integers[False-0x2A-42-type_0]` |
| The invalid hexadecimal input `0x_1` is accepted as 1 instead of being rejected. | 3 | caught by `test_hex_prompt_and_retry_after_invalid_input` |
| The invalid hexadecimal input `0x1g` is accepted as 1 instead of being rejected in full. | 3 | caught by `test_invalid_hex_conversion_precedes_range_and_clamp` |
| The invalid input ` 0x ` reports `'0x'` rather than representing the original surrounding whitespace in its error message. | 4 | caught by `test_invalid_hex_conversion_precedes_range_and_clamp` |
| For `IntRange(0, 10)`, the valid hexadecimal boundary `0xA` is rejected instead of returning 10. | 5 | caught by `test_hex_range_inclusive_bounds[0xA-10]` |
| An integer option supplied as `--value=0xFF` rejects the value instead of receiving 255. | 2 | caught by `test_hex_options_arguments_environment_and_defaults` |
| The non-hexadecimal decimal string `010` returns 8 instead of retaining its existing value of 10. | 6 | caught by `test_non_hex_leading_zero_decimal_remains_decimal[type_0]` |
| A hexadecimal value with leading zero digits such as 0x00FF is rejected instead of converted. | 1 | caught by `test_hex_accepts_leading_zeros_signs_whitespace_and_unlimited_digits[…` |
| A negative hexadecimal zero such as -0x0 is rejected instead of converted to zero. | 1 | caught by `test_hex_accepts_leading_zeros_signs_whitespace_and_unlimited_digits[…` |
| A hexadecimal value surrounded by non-breaking spaces is rejected instead of converted. | 1 | caught by `test_hex_accepts_leading_zeros_signs_whitespace_and_unlimited_digits[…` |
| A hexadecimal value with more than twenty digits is rejected instead of converted. | 1 | caught by `test_hex_accepts_leading_zeros_signs_whitespace_and_unlimited_digits[…` |
| A hexadecimal value with an explicit plus sign and uppercase prefix such as +0XFF is rejected instead of converted. | 1 | caught by `test_hex_accepts_leading_zeros_signs_whitespace_and_unlimited_digits[…` |
| A hexadecimal value with surrounding carriage returns is rejected instead of converted. | 1 | caught by `test_hex_accepts_leading_zeros_signs_whitespace_and_unlimited_digits[…` |
| A hexadecimal value with an underscore between alphabetic digits such as 0xa_b is accepted instead of rejected. | 3 | caught by `test_hex_rejects_entire_invalid_value_with_original_repr[0xa_b-type_0…` |
| A hexadecimal value containing an internal tab such as 0x1\t2 is accepted instead of rejected. | 3 | caught by `test_hex_rejects_entire_invalid_value_with_original_repr[0x1\t2-type_…` |
| A hexadecimal value ending with an invalid z such as 0x12z is accepted instead of rejected. | 3 | caught by `test_hex_rejects_entire_invalid_value_with_original_repr[0x12z-type_0…` |
| A hexadecimal prefix with a plus sign but no digits such as +0x is accepted as zero instead of rejected. | 3 | caught by `test_hex_rejects_entire_invalid_value_with_original_repr[+0x-type_0-i…` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **6 of 6** requirements covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | For `click.INT` and `click.IntRange`, accept a string consisting of optional surrounding Python whitespace, a… | 10 of 10 caught | `test_hex_options_arguments_environment_and_defaults` and 24 more | covered |
| 2 | This interpretation applies to values supplied through existing integer options, arguments, environment varia… | 1 of 1 caught | `test_hex_options_arguments_environment_and_defaults` and 3 more | covered |
| 3 | A string with a hexadecimal prefix after optional whitespace and sign but without a digit, with an invalid di… | 6 of 6 caught | `test_hex_prompt_and_retry_after_invalid_input` and 15 more | covered |
| 4 | Invalid hexadecimal input follows the existing conversion failure path: `click.INT.convert('0x', None, None)`… | 1 of 1 caught | `test_invalid_hex_conversion_precedes_range_and_clamp` and 2 more | covered |
| 5 | For `click.IntRange`, convert valid hexadecimal input before applying its existing bounds, open-boundary and… | 1 of 1 caught | `test_hex_range_inclusive_bounds[0xA-10]` | covered |
| 6 | Unchanged: non-hexadecimal input retains existing integer conversion and error behavior, including decimal st… | 1 of 1 caught | `test_non_hex_leading_zero_decimal_remains_decimal[type_0]` and 1 more | covered |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-hexadecimal-input-for-integer-parameters --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_hex_integer.py tests/test_hex_integer_additional_cases.py tests/test_hex_integer_so…`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
