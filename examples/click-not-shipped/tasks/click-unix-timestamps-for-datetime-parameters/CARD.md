# Unix timestamps for DateTime parameters

*Evidence card for `click-unix-timestamps-for-datetime-parameters`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.134** over 1 run(s), 2.4 min of model time |
| Container time | 4.0 min |

## The task

> CLI users sometimes receive timestamps as Unix seconds rather than formatted dates.

6 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 26 lines added and 1 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/types.py`

## The tests

95 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_datetime_unix.py`
- `tests/test_datetime_unix_additional.py`

| | |
|---|---|
| Fail without the feature, pass with it | **78** (78 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 3 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 14 |
| Existing tests that keep passing | **2410** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 24 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 15 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 9 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 3 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 1 s |

Warnings recorded by the check:

- 3 new test(s) pass against a stub that only defines the new names; they are not counted as fail-to-pass

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **42 of 44** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 19 (before strengthening: 15) | 2 | 0 |
| Reference with one part of the change left out | 3 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| A user consulting the DateTime documentation is incorrectly told that the Unix epoch and lower boundary are 1 rather than 0. | 6 | caught by `test_public_documentation_describes_unix_boundaries_and_suffix_length` |
| A user consulting the DateTime documentation is incorrectly told that a Unix timestamp requires at least two digits. | 6 | **got past the tests** |
| A user consulting the DateTime documentation is incorrectly told that the upper boundary is 253402300798 rather than 253402300799. | 6 | caught by `test_public_documentation_describes_unix_boundaries_and_suffix_length` |
| A user consulting the DateTime documentation is incorrectly told that the upper boundary is the last whole second of year 10000. | 6 | caught by `test_public_documentation_describes_unix_boundaries_and_suffix_length` |
| A user consulting the DateTime documentation is incorrectly told that the upper boundary is the last whole second of year 9998. | 6 | caught by `test_public_documentation_describes_unix_boundaries_and_suffix_length` |
| A user consulting the DateTime documentation is incorrectly told that the Unix timestamp suffix can contain zero digits. | 6 | **got past the tests** |
| A string subclass containing @unix:0 is not recognized as a Unix timestamp. | 1 | caught by `test_unix_seconds_are_aware_utc_datetimes[False-@unix:1-expected1]` |
| When a configured format parses @unix:1, the Unix timestamp takes precedence instead of that format. | 1 | caught by `test_configured_format_wins_even_for_invalid_unix_suffix` |
| A valid twelve-digit suffix such as @unix:000000000001 is rejected. | 2 | caught by `test_unix_seconds_are_aware_utc_datetimes[False-@unix:000000000001-ex…` |
| A thirteen-digit suffix consisting of leading zeroes is accepted instead of rejected. | 2 | caught by `test_invalid_prefixed_suffix_has_the_single_unix_error[@unix:00000000…` |
| A suffix containing non-ASCII decimal digits such as @unix:١ is accepted. | 2 | caught by `test_invalid_prefixed_suffix_has_the_single_unix_error[@unix:\u0661]` |
| @unix:1 returns a naive datetime instead of a timezone-aware UTC datetime. | 3 | caught by `test_configured_format_wins_even_for_invalid_unix_suffix` |
| @unix:1 returns the Unix epoch instead of one second after it. | 3 | caught by `test_configured_format_wins_even_for_invalid_unix_suffix` |
| An empty Unix timestamp suffix produces a different error message from the required one. | 4 | caught by `test_invalid_prefixed_suffix_has_the_single_unix_error[@unix: 1]` |
| A datetime subclass instance is returned as a new instance rather than as-is. | 5 | caught by `test_datetime_instances_and_subclasses_are_returned_unchanged` |
| DateTime help metavars include the Unix timestamp syntax instead of remaining unchanged. | 5 | caught by `test_help_metavars_and_info_dict_remain_unchanged` |
| A 14-digit timestamp consisting of zeroes is accepted instead of rejected as too long. | 2 | caught by `test_invalid_unix_suffix_in_either_parameter_does_not_invoke_callback…` |
| A timestamp with a leading plus sign and the value 2 is accepted instead of rejected. | 2 | caught by `test_invalid_unix_suffix_in_either_parameter_does_not_invoke_callback…` |
| A timestamp with a negative zero is accepted instead of rejected. | 2 | caught by `test_invalid_unix_suffix_in_either_parameter_does_not_invoke_callback…` |
| A timestamp ending in a tab is accepted instead of rejected for containing whitespace. | 2 | caught by `test_invalid_unix_suffix_in_either_parameter_does_not_invoke_callback…` |
| A timestamp containing Persian decimal digits is accepted instead of rejected as non-ASCII. | 2 | caught by `test_invalid_unix_suffix_in_either_parameter_does_not_invoke_callback…` |
| A timestamp with a decimal point followed by two zeroes is accepted instead of rejected. | 2 | caught by `test_invalid_unix_suffix_in_either_parameter_does_not_invoke_callback…` |
| The uppercase prefix @UNIX: is accepted as a Unix timestamp despite not being the exact case-sensitive prefix. | 1 | caught by `test_uppercase_unix_prefix_remains_a_format_mismatch` |
| The valid timestamp @unix:42 returns the wrong second after the Unix epoch. | 3 | caught by `test_forty_two_unix_seconds_are_forty_two_seconds_after_epoch[False]` |
| A timestamp with an underscore between digits is accepted instead of rejected. | 2 | caught by `test_invalid_unix_suffix_in_either_parameter_does_not_invoke_callback…` |
| The public DateTime documentation omits the timestamp boundaries and configured-format precedence. | 6 | caught by `test_public_documentation_describes_unix_boundaries_and_suffix_length` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **5 of 6** requirements covered, 1 partly covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | `click.DateTime.convert(value, param, ctx)` must recognize a string beginning with the exact, case-sensitive… | 3 of 3 caught | `test_configured_format_wins_even_for_invalid_unix_suffix` and 3 more | covered |
| 2 | After the prefix, accept only 1 through 12 ASCII decimal digits (`0` through `9`), with leading zeroes allowe… | 10 of 10 caught | `test_invalid_prefixed_suffix_has_the_single_unix_error[@uni…` and 32 more | covered |
| 3 | Interpret the digits as whole seconds since `1970-01-01 00:00:00` UTC. Accept values from 0 through 253402300… | 3 of 3 caught | `test_configured_format_wins_even_for_invalid_unix_suffix` and 7 more | covered |
| 4 | If the prefix is present but the suffix is empty, syntactically invalid, too long, or outside the inclusive r… | 1 of 1 caught | `test_invalid_prefixed_suffix_has_the_single_unix_error[@uni…` and 4 more | covered |
| 5 | Unchanged: a `datetime.datetime` instance, including a subclass instance, is returned as-is. Strings without… | 2 of 2 caught | `test_datetime_instances_and_subclasses_are_returned_unchang…` and 1 more | covered |
| 6 | Document the timestamp syntax, UTC result, boundaries, and configured-format precedence in the public `click.… | 5 of 7 caught | `test_public_documentation_describes_unix_boundaries_and_suf…` | **partly covered** |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-unix-timestamps-for-datetime-parameters --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_datetime_unix.py tests/test_datetime_unix_additional.py`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
