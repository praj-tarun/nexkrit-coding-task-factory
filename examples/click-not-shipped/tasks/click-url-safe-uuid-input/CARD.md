# URL-safe UUID input

*Evidence card for `click-url-safe-uuid-input`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/click](https://github.com/pallets/click/tree/57292a92a56908efe3fd1e5bfaaea4a658181aa8) at `57292a92a569` (Python, click, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 1×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.108** over 1 run(s), 2.0 min of model time |
| Container time | 3.1 min |

## The task

> CLI users who copy UUIDs into URLs or configuration often encounter their compact URL-safe Base64 representation.

5 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 19 lines added and 0 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/click/types.py`

## The tests

49 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `tests/test_uuid_base64.py`
- `tests/test_uuid_base64_regressions.py`

| | |
|---|---|
| Fail without the feature, pass with it | **42** (42 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 0 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 7 |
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

The tests catch **27 of 29** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 7 | 0 | 0 |
| Reference with one part of the change left out | 2 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 8 (before strengthening: 0) | 2 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| A valid base64 UUID with trailing whitespace is rejected instead of being stripped before decoding. | 1 | caught by `test_invalid_prefixed_payload_has_base64_error_and_takes_precedence[…` |
| A canonical payload returns a UUID with its first fields interpreted in little-endian order. | 2 | caught by `test_base64_uuid_converts_in_option_argument_and_environment[argument]` |
| A canonical payload containing an underscore is rejected. | 2 | caught by `test_canonical_url_safe_encodings_convert_all_uuid_bytes[340282366920…` |
| A canonical payload ending in Q is rejected. | 2 | caught by `test_canonical_url_safe_encodings_convert_all_uuid_bytes[1]` |
| An invalid prefixed value containing a quote is reported with literal single quotes instead of its Python repr. | 3 | caught by `test_invalid_prefixed_payload_has_base64_error_and_takes_precedence[-…` |
| An invalid prefixed value surrounded by whitespace is reported with the whitespace rather than as the stripped input. | 3 | caught by `test_invalid_prefixed_payload_has_base64_error_and_takes_precedence[…` |
| An empty prefixed payload produces the ordinary UUID error instead of the base64 UUID error. | 3 | caught by `test_invalid_prefixed_payload_has_base64_error_and_takes_precedence[]` |
| A string subclass containing a valid base64 UUID is treated as an ordinary UUID and rejected. | 4 | caught by `test_string_subclass_is_accepted_but_bytes_are_not` |
| A UUID subclass instance is returned as a new UUID rather than passing through unchanged. | 4 | caught by `test_existing_uuid_strings_and_instances_remain_compatible` |
| A valid base64 UUID selected from a non-empty environment variable is rejected instead of converted. | 5 | caught by `test_base64_uuid_converts_in_option_argument_and_environment[environm…` |
| A payload with noncanonical trailing bits ending in R is accepted as a UUID. | 2 | caught by `test_noncanonical_trailing_bits_are_rejected[R]` |
| A payload with noncanonical trailing bits ending in S is accepted as a UUID. | 2 | caught by `test_noncanonical_trailing_bits_are_rejected[S]` |
| A payload with three padding characters is accepted instead of rejected. | 2 | caught by `test_three_padding_characters_are_rejected` |
| A valid prefixed UUID surrounded by nonbreaking spaces is rejected instead of being stripped and converted. | 1 | caught by `test_nonbreaking_outer_spaces_are_stripped` |
| A value with the differently cased prefix bAse64: is accepted as a Base64 UUID instead of using ordinary UUID conversion. | 4 | caught by `test_mixed_case_prefix_uses_ordinary_uuid_error` |
| A prefixed value containing a double quote receives an error that does not render the stripped value with repr. | 3 | **got past the tests** |
| A canonical Base64 UUID whose first eight bytes are all zero and whose last eight bytes are all one is converted to the wrong UUID. | 2 | **got past the tests** |
| An invalid prefixed value containing a backslash receives an error without the required repr escaping. | 3 | caught by `test_invalid_payload_error_uses_repr_of_stripped_value[\\]` |
| A payload with noncanonical trailing bits ending in T is accepted as a UUID. | 2 | caught by `test_noncanonical_trailing_bits_are_rejected[T]` |
| A canonical Base64 UUID encoding sixteen bytes of value 42 is converted to the wrong UUID. | 2 | caught by `test_canonical_payload_preserves_all_network_order_bytes[************…` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **3 of 5** requirements covered, 2 partly covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | For string input, strip leading and trailing whitespace using Python's `str.strip()` before identifying or de… | 2 of 2 caught | `test_invalid_prefixed_payload_has_base64_error_and_takes_pr…` and 5 more | covered |
| 2 | After that prefix, accept only the canonical, unpadded URL-safe Base64 encoding of a UUID's 16 bytes in netwo… | 8 of 9 caught | `test_base64_uuid_converts_in_option_argument_and_environmen…` and 12 more | **partly covered** |
| 3 | A prefixed value with an empty payload, padding, whitespace, a wrong length, a character outside that alphabe… | 4 of 5 caught | `test_invalid_prefixed_payload_has_base64_error_and_takes_pr…` and 7 more | **partly covered** |
| 4 | Unchanged: values without the exact prefix use the existing UUID conversion and error behavior; a differently… | 3 of 3 caught | `test_existing_uuid_strings_and_instances_remain_compatible` and 2 more | covered |
| 5 | The new form works anywhere the existing `click.UUID` parameter type converts a value, including a command-li… | 1 of 1 caught | `test_base64_uuid_converts_in_option_argument_and_environmen…` and 1 more | covered |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/click.toml
task-factory validate output/tasks/click-url-safe-uuid-input --recipe recipes/click.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml tests/test_uuid_base64.py tests/test_uuid_base64_regressions.py`. Whole suite: `python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml`.
