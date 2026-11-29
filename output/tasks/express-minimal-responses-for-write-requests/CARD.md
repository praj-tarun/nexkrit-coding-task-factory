# Minimal responses for write requests

*Evidence card for `express-minimal-responses-for-write-requests`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [expressjs/express](https://github.com/expressjs/express/tree/43fca52d28a422c8be48fd489cbd4f2d6152bab6) at `43fca52d28a4` (JavaScript, Node.js, mocha) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.110** over 1 run(s), 2.2 min of model time |
| Container time | 57 s |

## The task

> API clients sometimes need only confirmation that a write succeeded, not the representation returned by the route.

7 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 21 lines added and 0 removed ([solution.diff](solution/solution.diff)), in existing code:

- `lib/response.js`

## The tests

65 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `test/res.prefer-minimal-regressions.js`
- `test/res.prefer-minimal.js`

| | |
|---|---|
| Fail without the feature, pass with it | **30** (30 failed); failed in each of 3 runs |
| Stub control | not run: the reference changes no Python file; the stub is only built for Python so far |
| Pass either way (guard tests: they pin down behaviour that must not change) | 35 |
| Existing tests that keep passing | **1282** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 0 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 4 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 2 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 1 s |

Warnings recorded by the check:

- only 30 of 65 new tests depend on the feature

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **34 of 34** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 14 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| A PATCH request asking for minimal receives the supplied body on a 200 response. | 1 | caught by `Prefer minimal response regression cases suppresses a PATCH represent…` |
| A write with Prefer: RETURN=MINIMAL receives the representation instead of a minimal response. | 2 | caught by `Prefer minimal responses matches complete ASCII-case-insensitive trim…` |
| A write with Prefer: return=minimal;foo=bar incorrectly receives a minimal response. | 2 | caught by `Prefer minimal responses does not match malformed or partial member:…` |
| A write requesting both return=minimal and return=representation incorrectly receives a minimal response. | 3 | caught by `Prefer minimal response regression cases gives representation precede…` |
| A write requesting return=minimal alongside an unknown member receives the representation instead of a minimal response. | 3 | caught by `Prefer minimal response regression cases applies minimal alongside th…` |
| A minimal response removes the ETag that describes the representation. | 4 | caught by `Prefer minimal responses preserves a route-provided ETag and removes…` |
| A minimal response keeps an existing Preference-Applied value instead of replacing it with return=minimal. | 4 | caught by `Prefer minimal responses replaces Preference-Applied and preserves re…` |
| A write asking for minimal with an undefined body does not receive Preference-Applied or a zero-byte length. | 5 | caught by `Prefer minimal responses applies minimal to omitted body` |
| A write with no Prefer header loses a Preference-Applied header already set by the route. | 6 | caught by `Prefer minimal responses leaves ordinary responses and route Preferen…` |
| A write with status 202 and Prefer: return=minimal incorrectly receives an empty body. | 7 | caught by `Prefer minimal responses leaves status 202 response unchanged` |
| A member with a vertical tab next to return=minimal is incorrectly treated as a minimal preference. | 2 | caught by `Prefer minimal response regression cases does not trim a vertical tab…` |
| A member return=minimal;foo is incorrectly treated as a minimal preference. | 2 | caught by `Prefer minimal response regression cases matches only the entire mini…` |
| A member return=minimal followed by a tab and extra text is incorrectly treated as a minimal preference. | 2 | caught by `Prefer minimal response regression cases matches only the entire mini…` |
| A return=representation member preceded by two empty members fails to take precedence over return=minimal. | 3 | caught by `Prefer minimal response regression cases gives representation precede…` |
| A minimal preference accompanied by the unknown member respond-async is incorrectly left unchanged. | 3 | caught by `Prefer minimal response regression cases applies minimal alongside th…` |
| An applied minimal response removes an existing Cache-Control header instead of preserving it. | 4 | caught by `Prefer minimal response regression cases preserves Cache-Control and…` |
| An applied minimal response removes an existing Set-Cookie header instead of preserving it. | 4 | caught by `Prefer minimal response regression cases preserves Cache-Control and…` |
| A POST response with status 203 is suppressed when Prefer requests minimal. | 7 | caught by `Prefer minimal response regression cases leaves status 203 unchanged…` |
| A PATCH request with a minimal preference and a response body longer than 10000 bytes receives the representation instead of an empty body. | 1 | caught by `Prefer minimal response regression cases suppresses a PATCH represent…` |
| A return=representation member followed by a tab and extra text incorrectly takes precedence over return=minimal. | 3 | caught by `Prefer minimal response regression cases does not give a representati…` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **7 of 7** requirements covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | When an HTTP POST, PUT or PATCH request asks for a minimal response and the route sends status 200 or 201 thr… | 2 of 2 caught | `Prefer minimal response regression cases suppresses a PATCH…` and 3 more | covered |
| 2 | Interpret `Prefer` as comma-separated members. Trim only ASCII spaces and horizontal tabs from each member's… | 5 of 5 caught | `Prefer minimal responses does not match malformed or partia…` and 8 more | covered |
| 3 | If any trimmed member equals `return=representation`, ignoring ASCII letter case, it takes precedence over `r… | 5 of 5 caught | `Prefer minimal response regression cases applies minimal al…` and 8 more | covered |
| 4 | For an applied minimal response, set `Preference-Applied` to exactly `return=minimal`, replacing any value al… | 4 of 4 caught | `Prefer minimal response regression cases preserves Cache-Co…` and 4 more | covered |
| 5 | The minimal response rule applies even if the supplied body is empty, null or undefined; it still sets `Prefe… | 1 of 1 caught | `Prefer minimal responses applies minimal to omitted body` and 1 more | covered |
| 6 | Unchanged: without a matching minimal member, or with an absent or empty `Prefer` header, `res.send` retains… | 1 of 1 caught | `Prefer minimal responses leaves ordinary responses and rout…` and 1 more | covered |
| 7 | Unchanged: requests using other methods and responses with statuses other than 200 or 201 retain existing `re… | 2 of 2 caught | `Prefer minimal responses leaves status 202 response unchang…` and 1 more | covered |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/express.toml
task-factory validate output/tasks/express-minimal-responses-for-write-requests --recipe recipes/express.toml
```

Environment: image built from `node:22-slim`, network `none`. New tests: `ln -sfn /opt/deps/node_modules node_modules && node_modules/.bin/mocha --require test/support/env --reporter mocha-junit-reporter --reporter-options mochaFile=…`. Whole suite: `ln -sfn /opt/deps/node_modules node_modules && node_modules/.bin/mocha --require test/support/env --reporter mocha-junit-reporter --reporter-options mochaFile=.tf/junit.xml --check-leaks test/ test/acceptance/`.
