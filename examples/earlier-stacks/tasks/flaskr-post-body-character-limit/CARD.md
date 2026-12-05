# Post body character limit

*Evidence card for `flaskr-post-body-character-limit`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [pallets/flask](https://github.com/pallets/flask/tree/49943b5a94413a530761350f04e896f76e8d620e) at `49943b5a9441` (Python, Flask, pytest) |
| Verdict | **Accepted** |
| Made by | `gpt-6-luna`, `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 1×, tests strengthened after the grid 1× |
| Model cost | **$0.057** over 3 run(s), 3.9 min of model time |
| Container time | 1.1 min |

## The task

> Authors need a clear, consistent size limit for post bodies so unusually large submissions cannot overwhelm the blog page.

7 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 6 lines added and 2 removed ([solution.diff](solution/solution.diff)), in existing code:

- `examples/tutorial/flaskr/blog.py`

## The tests

25 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `examples/tutorial/tests/test_post_body_limit.py`
- `examples/tutorial/tests/test_post_body_limit_regressions.py`

| | |
|---|---|
| Fail without the feature, pass with it | **16** (16 failed); failed in each of 3 runs |
| Fail without the feature but pass against a stub that only defines the new names (not counted) | 0 |
| Pass either way (guard tests: they pin down behaviour that must not change) | 9 |
| Existing tests that keep passing | **24** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 0 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 1 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 1 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 2 s |
| stub applied | the new tests, against a stub of the reference that defines its names and does nothing | fail | ✅ fail | 1 s |

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **32 of 32** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 10 | 0 | 0 |
| Reference with one part of the change left out | 2 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| A create submission with exactly 5,000 characters is rejected. | 1 | caught by `test_create_accepts_body_of_exactly_5000_characters` |
| An update with a body of 5,001 characters is accepted. | 1 | caught by `test_update_rejection_keeps_submitted_title_and_body_visible` |
| A too-long create submission shows a message that does not match the required text. | 2 | caught by `test_create_rejects_5001_unicode_characters` |
| A too-long update renders the form with HTTP 400 instead of HTTP 200. | 2 | caught by `test_update_rejects_5001_unicode_characters` |
| A too-long create submission loses the submitted title in the form. | 3 | caught by `test_create_rejection_keeps_submitted_title_and_body_visible` |
| A too-long update loses the submitted body in the form. | 3 | caught by `test_update_rejection_keeps_submitted_title_and_body_visible` |
| A create submission with an empty body is rejected. | 4 | caught by `test_empty_body_is_valid_on_create_and_update` |
| A create submission containing 5,000 instances of é is rejected. | 5 | caught by `test_create_counts_unicode_characters_not_utf8_bytes` |
| An accepted create submission is saved but redirects to /create instead of / . | 7 | caught by `test_create_accepts_body_of_exactly_5000_characters` |
| An accepted update redirects to / but the changes are not saved. | 7 | caught by `test_empty_body_is_valid_on_create_and_update` |
| A create body of 5,002 characters is accepted instead of rejected. | 1 | caught by `test_body_over_5000_characters_is_rejected_without_saving[body0-/crea…` |
| An update body of 5,002 characters is accepted instead of rejected. | 1 | caught by `test_body_over_5000_characters_is_rejected_without_saving[body0-/1/up…` |
| A create body of 5,001 characters containing a newline is accepted instead of rejected. | 1 | caught by `test_body_over_5000_characters_is_rejected_without_saving[body2-/crea…` |
| An update body of 5,001 characters containing a space is accepted instead of rejected. | 1 | caught by `test_body_over_5000_characters_is_rejected_without_saving[body3-/1/up…` |
| A create body of 5,000 emoji characters is rejected instead of accepted. | 5 | caught by `test_5000_emoji_are_accepted_and_stored_as_characters[/create]` |
| An update body of 5,000 emoji characters is rejected instead of accepted. | 5 | caught by `test_5000_emoji_are_accepted_and_stored_as_characters[/1/update]` |
| An accepted create submission with a nonempty body saves only its first character. | 7 | caught by `test_5000_emoji_are_accepted_and_stored_as_characters[/create]` |
| A too-long create submission with an empty title shows the title error instead of the body limit message. | 2 | caught by `test_too_long_body_flashes_limit_message_even_with_empty_title[/creat…` |
| A too-long update submission with an empty title shows the title error instead of the body limit message. | 2 | caught by `test_too_long_body_flashes_limit_message_even_with_empty_title[/1/upd…` |
| An empty update body with a nonempty title consisting of spaces is rejected instead of accepted. | 4 | caught by `test_empty_update_body_with_space_only_title_retains_existing_success…` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **6 of 7** requirements covered, 1 no evidence.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | A body may contain at most 5,000 Unicode characters. A body of exactly 5,000 characters is accepted; a body o… | 6 of 6 caught | `test_create_accepts_body_of_exactly_5000_characters` and 12 more | covered |
| 2 | On POST to create or update, a body exceeding the limit must not be saved. Render the relevant form with HTTP… | 4 of 4 caught | `test_create_rejects_5001_unicode_characters` and 11 more | covered |
| 3 | When a too-long create submission is rejected, the submitted title and body remain visible in the form; when… | 2 of 2 caught | `test_create_rejection_keeps_submitted_title_and_body_visible` and 1 more | covered |
| 4 | An empty body is valid, both on create and update. | 2 of 2 caught | `test_empty_body_is_valid_on_create_and_update` and 1 more | covered |
| 5 | Character counting is based on Unicode characters, not UTF-8 bytes: 5,000 instances of `é` are accepted and 5… | 3 of 3 caught | `test_create_counts_unicode_characters_not_utf8_bytes` and 2 more | covered |
| 6 | Rejection must leave an existing post unchanged on update and must not create a post on create. | none | - | **no evidence** |
| 7 | Accepted create and update submissions retain their existing success behavior: save the post and redirect to… | 3 of 3 caught | `test_create_accepts_body_of_exactly_5000_characters` and 8 more | covered |

## Statements by the model roles

Recorded as the roles wrote them; not verified.

- implementer, repair round 1: UNFAIR: Five acceptance tests require a 302 status, which the ticket does not specify; successful requests currently redirect to `/` with 303.
- test writer, repair round 1: IMPLEMENTATION: The six remaining tests fail because over-limit create/update submissions are redirected instead of being rejected with HTTP 200 and preserving the submitted form values.

## Reviewer brief

A panel of reviewer agents looked at an earlier state of this task: [review/panel.md](review/panel.md). It predates the wrong-version grid and the strengthened tests.

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/flaskr.toml
task-factory validate output/tasks/flaskr-post-body-character-limit --recipe recipes/flaskr.toml
```

Environment: image built from `python:3.12-slim`, network `none`. New tests: `pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml examples/tutorial/tests/test_post_body_limit.py examples/tutorial/tests/test_post_body_limit_regressions…`. Whole suite: `pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml examples/tutorial/tests`.
