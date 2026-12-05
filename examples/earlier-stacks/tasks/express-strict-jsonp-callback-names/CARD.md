# Strict JSONP callback names

*Evidence card for `express-strict-jsonp-callback-names`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [expressjs/express](https://github.com/expressjs/express/tree/43fca52d28a422c8be48fd489cbd4f2d6152bab6) at `43fca52d28a4` (JavaScript, Node.js, mocha) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.130** over 2 run(s), 3.0 min of model time |
| Container time | 1.7 min |

## The task

> Applications using JSONP need a way to avoid silently rewriting malformed callback names into different JavaScript expressions.

6 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 6 lines added and 0 removed ([solution.diff](solution/solution.diff)), in existing code:

- `lib/response.js`

## The tests

21 new tests in 3 new file(s) ([tests.diff](tests/tests.diff)):

- `test/res.jsonp.strict.additional.js`
- `test/res.jsonp.strict.js`
- `test/res.jsonp.strict.regression.js`

| | |
|---|---|
| Fail without the feature, pass with it | **11** (11 failed); failed in each of 3 runs |
| Stub control | not run: the reference changes no Python file; the stub is only built for Python so far |
| Pass either way (guard tests: they pin down behaviour that must not change) | 10 |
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
| When the strict setting is the string "true", an invalid callback receives ordinary JSON instead of legacy JSONP. | 1 | caught by `res.jsonp strict callback is unset by default and only boolean true e…` |
| With a custom callback name configured, strict mode examines the default callback parameter instead of the selected parameter. | 2 | caught by `res.jsonp strict callback selects the configured callback parameter a…` |
| In strict mode, an Array subclass containing a valid first callback receives ordinary JSON instead of JSONP. | 2 | caught by `res.jsonp strict callback examines only the first element of arrays i…` |
| In strict mode, the valid callback `client1` receives ordinary JSON instead of JSONP. | 3 | caught by `res.jsonp strict callback accepts only primitive dotted ASCII identif…` |
| In strict mode, the valid callback `$client.done` receives ordinary JSON instead of JSONP. | 3 | caught by `res.jsonp strict callback accepts only primitive dotted ASCII identif…` |
| In strict mode, a callback ending in a newline produces JavaScript instead of ordinary JSON. | 5 | **got past the tests** |
| In strict mode, the bracket expression `client[0]` produces JavaScript instead of ordinary JSON. | 5 | caught by `res.jsonp strict callback returns the missing-callback JSON response…` |
| In strict mode, an invalid first array element followed by a valid callback produces JSONP instead of ordinary JSON. | 5 | caught by `res.jsonp strict callback examines only the first element of arrays i…` |
| In strict mode, a valid callback with an explicit content type produces JSONP without the security header. | 4 | caught by `res.jsonp strict callback regressions preserves the JSONP security he…` |
| In strict mode, an invalid callback and a circular response value produce ordinary JSON instead of a serialization error. | 6 | caught by `res.jsonp strict callback propagates serialization errors even for in…` |
| A valid callback longer than 100 characters returns ordinary JSON instead of JSONP. | 3 | caught by `res.jsonp strict callback additional cases preserves a callback longe…` |
| A valid callback with four identifier segments returns ordinary JSON instead of JSONP. | 3 | caught by `res.jsonp strict callback additional cases preserves a callback with…` |
| A callback containing a slash returns JavaScript with the slash removed instead of ordinary JSON. | 5 | caught by `res.jsonp strict callback additional cases returns ordinary JSON for…` |
| A callback containing a colon returns JavaScript with the colon removed instead of ordinary JSON. | 5 | caught by `res.jsonp strict callback additional cases returns ordinary JSON for…` |
| A valid callback whose identifier starts with two underscores returns ordinary JSON instead of JSONP. | 3 | caught by `res.jsonp strict callback additional cases preserves an identifier st…` |
| A valid callback with a two-digit suffix returns ordinary JSON instead of JSONP. | 3 | caught by `res.jsonp strict callback additional cases preserves an identifier wi…` |
| A callback containing a plus sign returns JavaScript with the plus sign removed instead of ordinary JSON. | 5 | caught by `res.jsonp strict callback additional cases returns ordinary JSON for…` |
| A valid callback ending in a dollar sign after a letter returns ordinary JSON instead of JSONP. | 3 | caught by `res.jsonp strict callback additional cases preserves an identifier en…` |
| An array-like object with a valid first element and length two produces JSONP instead of ordinary JSON. | 2 | caught by `res.jsonp strict callback additional cases does not treat an array-li…` |
| When the strict setting is the number two, an invalid callback returns ordinary JSON instead of using existing callback handling. | 1 | caught by `res.jsonp strict callback additional cases uses legacy callback handl…` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **5 of 6** requirements covered, 1 partly covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | Strict mode applies only when the app setting `jsonp strict callback` is exactly the boolean `true`; otherwis… | 2 of 2 caught | `res.jsonp strict callback is unset by default and only bool…` and 1 more | covered |
| 2 | In strict mode, examine the value selected by the existing `jsonp callback name` setting from `req.query`, af… | 3 of 3 caught | `res.jsonp strict callback additional cases does not treat a…` and 2 more | covered |
| 3 | A valid callback is a primitive string consisting of dot-separated ASCII identifier segments. Each segment mu… | 7 of 7 caught | `res.jsonp strict callback accepts only primitive dotted ASC…` and 5 more | covered |
| 4 | For a valid callback, unchanged: return the existing JSONP representation, including its JavaScript content t… | 1 of 1 caught | `res.jsonp strict callback regressions preserves the JSONP s…` | covered |
| 5 | For a missing callback, empty string, empty array, or any invalid value, including a boxed string, object, nu… | 5 of 6 caught | `res.jsonp strict callback examines only the first element o…` and 5 more | **partly covered** |
| 6 | Unchanged: serialization and its errors retain their existing behavior, including when a callback is invalid;… | 1 of 1 caught | `res.jsonp strict callback propagates serialization errors e…` | covered |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/express.toml
task-factory validate output/tasks/express-strict-jsonp-callback-names --recipe recipes/express.toml
```

Environment: image built from `node:22-slim`, network `none`. New tests: `ln -sfn /opt/deps/node_modules node_modules && node_modules/.bin/mocha --require test/support/env --reporter mocha-junit-reporter --reporter-options mochaFile=…`. Whole suite: `ln -sfn /opt/deps/node_modules node_modules && node_modules/.bin/mocha --require test/support/env --reporter mocha-junit-reporter --reporter-options mochaFile=.tf/junit.xml --check-leaks test/ test/acceptance/`.
