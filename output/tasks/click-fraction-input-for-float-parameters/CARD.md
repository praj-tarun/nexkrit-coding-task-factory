# Fraction input for float parameters

*Evidence card for `click-fraction-input-for-float-parameters`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.121** over 1 run(s), 2.0 min of model time |
| Container time | 2.9 min |

## The task

> Command users often think of ratios as fractions, but currently must calculate a decimal before passing one to a float option or argument.

6 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 24 lines added and 0 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/types.py`

## The tests

149 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_fraction_input.py`
- `tests/test_fraction_input_regressions.py`

| | |
|---|---|
| Fail without the feature, pass with it | **43** (43 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 0 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 106 |
| Existing tests that keep passing | **2410** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 24 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 15 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 8 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 4 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 2 s |

Warnings recorded by the check:

- only 43 of 149 new tests depend on the feature

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **30 of 30** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 (before strengthening: 9) | 0 | 0 |
| Reference with one small change to an added line | 8 | 0 | 0 |
| Reference with one part of the change left out | 2 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| A fraction with a leading plus sign such as '+3/4' is rejected instead of converting to 0.75. | 1 | caught by `test_fraction_syntax_and_nine_digit_operands[+0003/0004-0.75-number_t…` |
| A fraction with surrounding non-ASCII whitespace is rejected instead of being stripped and converted. | 1 | caught by `test_fraction_strips_unicode_whitespace_and_converts_operands[\u2003-…` |
| A fraction supplied as a str subclass is rejected instead of being converted. | 1 | caught by `test_fraction_syntax_and_nine_digit_operands[\t1/2\n-0.5-number_type0]` |
| A fraction with a nine-digit numerator such as '123456789/1' is rejected. | 2 | caught by `test_fraction_syntax_and_nine_digit_operands[999999999/999999999-1.0-…` |
| A fraction with a ten-digit denominator such as '1/1000000000' is accepted instead of rejected. | 2 | caught by `test_invalid_fraction_original_value_and_conversion_precedence[1/0000…` |
| A zero numerator such as '0/2' is rejected instead of being accepted. | 2 | caught by `test_fraction_range_errors_report_converted_float[number_type2-0/1-0.…` |
| An invalid fraction with surrounding whitespace reports the trimmed value instead of the original untrimmed value. | 3 | caught by `test_invalid_fraction_original_value_and_conversion_precedence[ 1/000…` |
| An out-of-range fraction reports the original fraction instead of the converted float in the range error. | 4 | caught by `test_fraction_range_errors_report_converted_float[number_type0-3/2-1.…` |
| An empty string passed to click.FLOAT converts to 0.0 instead of retaining its existing conversion error. | 5 | caught by `test_non_fraction_float_conversion_unchanged[number_type0]` |
| A valid fraction obtained from an environment variable for a float option is rejected instead of converted. | 6 | caught by `test_command_parameters_accept_fractions_from_command_line_and_enviro…` |
| An eleven-digit numerator is accepted instead of rejected. | 2 | caught by `test_invalid_fraction_preserves_original_input_and_precedes_range[123…` |
| An eleven-digit denominator is accepted instead of rejected. | 2 | caught by `test_invalid_fraction_preserves_original_input_and_precedes_range[1/1…` |
| A fraction with an internal tab is accepted instead of rejected. | 2 | caught by `test_invalid_fraction_preserves_original_input_and_precedes_range[1/\…` |
| A fraction containing an Arabic-Indic digit three is accepted instead of rejected. | 2 | caught by `test_invalid_fraction_preserves_original_input_and_precedes_range[1/\…` |
| A valid fraction surrounded by non-breaking spaces is rejected instead of converted. | 1 | caught by `test_fraction_strips_unicode_whitespace_and_converts_operands[\u2003-…` |
| A valid fraction whose numerator and denominator are both negative-looking zero-padded values is rejected instead of converted. | 1 | caught by `test_fraction_strips_unicode_whitespace_and_converts_operands[-0003/0…` |
| A valid fraction with a seven-digit numerator and a two-digit denominator returns an incorrect float. | 1 | caught by `test_fraction_strips_unicode_whitespace_and_converts_operands[1234567…` |
| A fraction with a signed denominator and leading zeroes is accepted instead of rejected. | 2 | caught by `test_invalid_fraction_preserves_original_input_and_precedes_range[1/+…` |
| An invalid fraction surrounded by non-breaking spaces reports the trimmed value rather than the original value. | 3 | caught by `test_invalid_fraction_preserves_original_input_and_precedes_range[\xa…` |
| A fraction containing an internal carriage return is accepted instead of rejected. | 2 | caught by `test_invalid_fraction_preserves_original_input_and_precedes_range[1/\…` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **6 of 6** requirements covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | `click.FLOAT` and `click.FloatRange` accept a fraction string consisting of an optional ASCII `+` or `-` sign… | 6 of 6 caught | `test_fraction_syntax_and_nine_digit_operands[+0003/0004-0.7…` and 11 more | covered |
| 2 | Each operand must contain at least one and at most 9 digits, counting leading zeroes but not the sign. The 9-… | 9 of 9 caught | `test_fraction_range_errors_report_converted_float[number_ty…` and 32 more | covered |
| 3 | An invalid string containing `/`, including one exceeding the digit limit or with a zero denominator, raises… | 2 of 2 caught | `test_invalid_fraction_original_value_and_conversion_precede…` and 5 more | covered |
| 4 | For a valid fraction passed to `click.FloatRange`, apply its existing inclusive or open bounds and clamping t… | 1 of 1 caught | `test_fraction_range_errors_report_converted_float[number_ty…` and 3 more | covered |
| 5 | Unchanged: inputs without `/`, including empty strings and already-converted non-string values, retain existi… | 1 of 1 caught | `test_non_fraction_float_conversion_unchanged[number_type0]` and 1 more | covered |
| 6 | The same fraction rules apply when an existing command option or argument uses `type=float`, `type=click.FLOA… | 1 of 1 caught | `test_command_parameters_accept_fractions_from_command_line_…` and 4 more | covered |

## Statements by the model roles

Recorded as the roles wrote them; not verified.

- test writer, strengthening: NOT REQUIRED: A negative-signed denominator is invalid, including when both operands are zero-padded.

## Reviewer brief

A panel of reviewer agents looked at an earlier state of this task: [review/panel.md](review/panel.md). It predates the wrong-version grid and the strengthened tests.

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-fraction-input-for-float-parameters --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_fraction_input.py tests/test_fraction_input_regressions.py`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
