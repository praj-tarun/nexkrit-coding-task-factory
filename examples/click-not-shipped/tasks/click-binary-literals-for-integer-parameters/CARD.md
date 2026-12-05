# Binary literals for integer parameters

*Evidence card for `click-binary-literals-for-integer-parameters`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.116** over 1 run(s), 1.8 min of model time |
| Container time | 3.0 min |

## The task

> CLI users working with bit masks need to enter binary values directly instead of converting them to decimal first.

6 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 25 lines added and 0 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/types.py`

## The tests

135 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_binary_literal_edge_cases.py`
- `tests/test_binary_literals.py`

| | |
|---|---|
| Fail without the feature, pass with it | **67** (67 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 0 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 68 |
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

Warnings recorded by the check:

- only 67 of 135 new tests depend on the feature

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **33 of 33** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 11 | 0 | 0 |
| Reference with one part of the change left out | 2 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| The valid binary literal `0B10` is rejected instead of returning 2. | 1 | caught by `test_signed_binary_strings_and_single_digit_separators[ +0B1_01\t-5-k…` |
| The valid binary literal `-0b10` returns 2 instead of -2. | 1 | caught by `test_binary_sign_whitespace_length_and_separators[-0b00000101--5-kind…` |
| A string subclass containing `0b101` is rejected instead of returning 5. | 1 | caught by `test_signed_binary_strings_and_single_digit_separators[ -0b11 --3-kin…` |
| The invalid literal `0b_1` is accepted as 1. | 2 | caught by `test_invalid_binary_syntax_precedes_range_and_preserves_original[0b_1…` |
| The invalid literal `0b1__0` is accepted as 2. | 2 | caught by `test_invalid_binary_syntax_preserves_untrimmed_value[0b11111111111111…` |
| Invalid input ` 0b2 ` reports the trimmed value instead of the original untrimmed value. | 3 | caught by `test_invalid_binary_syntax_preserves_untrimmed_value[ 0b1\n0 -kind0-i…` |
| An inclusive maximum of 3 rejects the valid binary value `0b11` as out of range. | 4 | caught by `test_binary_range_inclusive_boundaries[0b11-3]` |
| A clamped range from 0 to 3 returns 2 for `0b100` instead of 3. | 4 | caught by `test_binary_range_clamps_both_bounds[0b100-3]` |
| A binary value supplied to an integer argument is rejected instead of reaching the command callback as an int. | 5 | caught by `test_binary_values_reach_options_and_arguments_from_existing_sources[…` |
| The non-string input `b'0b10'` returns 2 instead of retaining its existing conversion error. | 6 | caught by `test_nonbinary_inputs_keep_existing_integer_errors[0b10-kind0-integer]` |
| A binary literal with 128 digits returns zero instead of its signed integer value. | 1 | caught by `test_binary_sign_whitespace_length_and_separators[value0-340282366920…` |
| A negative binary literal with leading zero digits returns a positive value. | 1 | caught by `test_binary_sign_whitespace_length_and_separators[-0b00000101--5-kind…` |
| A binary literal surrounded by newlines fails conversion instead of returning its integer value. | 1 | caught by `test_binary_sign_whitespace_length_and_separators[\n0b101\n-5-kind0]` |
| A binary literal containing six underscore separators fails conversion even when every underscore separates adjacent digits. | 2 | caught by `test_binary_sign_whitespace_length_and_separators[0b1_0_1_0_1_0_1-85-…` |
| An invalid prefixed string ending in three underscores is accepted instead of failing conversion. | 3 | caught by `test_invalid_binary_syntax_preserves_untrimmed_value[0b1___-kind0-int…` |
| An invalid prefixed string containing an internal newline reports the trimmed value instead of the original untrimmed value. | 3 | caught by `test_invalid_binary_syntax_preserves_untrimmed_value[ 0b1\n0 -kind0-i…` |
| A binary value below an open minimum of 17 with clamping returns the excluded boundary instead of the interior value. | 4 | caught by `test_binary_below_open_minimum_clamps_to_interior[0b0]` |
| A valid binary literal with a plus sign and at least 64 digits returns a negative integer. | 1 | caught by `test_binary_sign_whitespace_length_and_separators[+0b1111111111111111…` |
| A binary literal with adjacent underscores in a sequence of 32 digits is accepted instead of failing conversion. | 2 | caught by `test_invalid_binary_syntax_preserves_untrimmed_value[0b11111111111111…` |
| A valid binary literal with a non-breaking space at its outer edge fails conversion instead of returning its integer value. | 1 | caught by `test_binary_sign_whitespace_length_and_separators[\xa00b101\xa0-5-kin…` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **6 of 6** requirements covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | For `click.INT` and `click.IntRange`, accept a string (including a `str` subclass) consisting, after strippin… | 8 of 8 caught | `test_binary_sign_whitespace_length_and_separators[+0b111111…` and 20 more | covered |
| 2 | The digit sequence must contain at least one ASCII digit, each digit must be `0` or `1`, and a single ASCII u… | 4 of 4 caught | `test_binary_sign_whitespace_length_and_separators[0b1_0_1_0…` and 9 more | covered |
| 3 | Invalid prefixed strings, including `0b`, `0b_1`, `0b1__0`, `0b2`, and `0b1 ` followed by an internal space a… | 3 of 3 caught | `test_invalid_binary_syntax_preserves_untrimmed_value[ 0b1\n…` and 7 more | covered |
| 4 | For valid binary input, `click.IntRange` applies its existing minimum, maximum, open-boundary and clamping ru… | 3 of 3 caught | `test_binary_below_open_minimum_clamps_to_interior[0b0]` and 4 more | covered |
| 5 | These conversions apply to existing integer options and arguments, including `type=int`, `type=click.INT` and… | 1 of 1 caught | `test_binary_values_reach_options_and_arguments_from_existin…` and 4 more | covered |
| 6 | Unchanged: strings without the binary prefix after optional sign and outer whitespace, including the empty st… | 1 of 1 caught | `test_nonbinary_inputs_keep_existing_integer_errors[0b10-kin…` and 1 more | covered |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-binary-literals-for-integer-parameters --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_binary_literal_edge_cases.py tests/test_binary_literals.py`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
