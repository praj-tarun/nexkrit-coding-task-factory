# Opt-in JSON hijacking prefix

*Evidence card for `express-opt-in-json-hijacking-prefix`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [expressjs/express](https://github.com/expressjs/express/tree/43fca52d28a422c8be48fd489cbd4f2d6152bab6) at `43fca52d28a4` (JavaScript, Node.js, mocha) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.119** over 1 run(s), 2.4 min of model time |
| Container time | 47 s |

## The task

> Application developers serving sensitive JSON need an opt-in way to make responses unsuitable for direct execution as JavaScript while keeping their existing response handlers.

7 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 4 lines added and 0 removed ([solution.diff](solution/solution.diff)), in existing code:

- `lib/response.js`

## The tests

23 new tests in 2 new file(s) ([tests.diff](tests/tests.diff)):

- `test/res.json-hijacking-values.js`
- `test/res.json-hijacking.js`

| | |
|---|---|
| Fail without the feature, pass with it | **18** (18 failed); failed in each of 3 runs |
| Stub control | not run: the reference changes no Python file; the stub is only built for Python so far |
| Pass either way (guard tests: they pin down behaviour that must not change) | 5 |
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

The tests catch **23 of 23** wrong versions of the reference (required: 80% overall and per kind). 1 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 9 | 0 | 1 |
| Reference with one small change to an added line | 4 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| A boxed Boolean true enables protection instead of leaving existing behavior unchanged. | 1 | caught by `json hijacking protection defaults off and only primitive true enable…` |
| With protection enabled, a JSON response uses a carriage return and line feed instead of the required single line feed. | 2 | could not be run |
| With protection enabled, a JSON null response is sent without the prefix. | 2 | caught by `json hijacking protection prefixes every defined JSON value without c…` |
| With protection enabled, a JSON response with a previously set text content type is sent without the prefix. | 2 | caught by `json hijacking protection for all defined JSON bodies prefixes JSON w…` |
| With protection enabled, an array subclass is sent without the prefix. | 2 | caught by `json hijacking protection prefixes every defined JSON value without c…` |
| With protection enabled, a replacer that returns undefined for the root produces a prefixed undefined body instead of an empty response. | 3 | caught by `json hijacking protection does not prefix undefined serialization inc…` |
| With protection enabled, res.jsonp without a callback receives a prefix instead of remaining unchanged. | 4 | caught by `json hijacking protection leaves jsonp unchanged with and without a c…` |
| With protection enabled, the automatically generated ETag describes the JSON text without its prefix. | 5 | caught by `json hijacking protection computes length and automatic ETag from all…` |
| With protection enabled, a previously set text content type is replaced with application/json. | 7 | caught by `json hijacking protection for all defined JSON bodies prefixes JSON w…` |
| With protection enabled, an empty array is sent without the prefix. | 2 | caught by `json hijacking protection prefixes every defined JSON value without c…` |
| With protection enabled, a Date passed to res.json is sent without the prefix. | 2 | caught by `json hijacking protection for all defined JSON bodies prefixes a Date…` |
| With protection enabled, a negative number passed to res.json is sent without the prefix. | 2 | caught by `json hijacking protection for all defined JSON bodies prefixes a nega…` |
| With protection enabled, an array of three elements passed to res.json is sent without the prefix. | 2 | caught by `json hijacking protection for all defined JSON bodies prefixes an arr…` |
| With protection enabled, a regular expression passed to res.json is sent without the prefix. | 2 | caught by `json hijacking protection for all defined JSON bodies prefixes a regu…` |
| With protection enabled, NaN passed to res.json is sent without the prefix. | 2 | caught by `json hijacking protection for all defined JSON bodies prefixes NaN se…` |
| With protection enabled, a string longer than 100 characters passed to res.json is sent without the prefix. | 2 | caught by `json hijacking protection for all defined JSON bodies prefixes a stri…` |
| With protection enabled, res.json sends an object with a secret property without the prefix. | 2 | caught by `json hijacking protection for all defined JSON bodies prefixes an obj…` |
| With protection enabled, res.json sends a response with a previously set application/octet-stream content type without the prefix. | 2 | caught by `json hijacking protection for all defined JSON bodies prefixes JSON w…` |
| With protection enabled, res.json sends a response to a POST request without the prefix. | 2 | caught by `json hijacking protection for all defined JSON bodies prefixes JSON i…` |
| With protection enabled, res.json sends a response with status 202 without the prefix. | 2 | caught by `json hijacking protection for all defined JSON bodies prefixes JSON w…` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **6 of 7** requirements covered, 1 no evidence.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | Add an application setting `json hijacking protection`, disabled by default. Only the primitive boolean `true… | 1 of 1 caught | `json hijacking protection defaults off and only primitive t…` | covered |
| 2 | When enabled, `res.json(obj)` must prepend the exact five ASCII characters `)]}',` followed immediately by on… | 14 of 14 caught | `json hijacking protection for all defined JSON bodies prefi…` and 11 more | covered |
| 3 | Apply the prefix after the existing `json replacer`, `json spaces`, and `json escape` settings have produced… | 1 of 1 caught | `json hijacking protection does not prefix undefined seriali…` | covered |
| 4 | The setting also affects existing `res.send(body)` calls that delegate to `res.json`, including non-null obje… | 1 of 1 caught | `json hijacking protection leaves jsonp unchanged with and w…` | covered |
| 5 | Content length and any automatically generated ETag must describe the complete prefixed bytes. Existing expli… | 1 of 1 caught | `json hijacking protection computes length and automatic ETa…` | covered |
| 6 | Unchanged: HEAD sends no body but has the headers that the corresponding GET would have; status 204, 205 and… | none | - | **no evidence** |
| 7 | Unchanged: absent a previously set content type, `res.json` uses `application/json; charset=utf-8`; a previou… | 1 of 1 caught | `json hijacking protection for all defined JSON bodies prefi…` and 1 more | covered |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/express.toml
task-factory validate output/tasks/express-opt-in-json-hijacking-prefix --recipe recipes/express.toml
```

Environment: image built from `node:22-slim`, network `none`. New tests: `ln -sfn /opt/deps/node_modules node_modules && node_modules/.bin/mocha --require test/support/env --reporter mocha-junit-reporter --reporter-options mochaFile=…`. Whole suite: `ln -sfn /opt/deps/node_modules node_modules && node_modules/.bin/mocha --require test/support/env --reporter mocha-junit-reporter --reporter-options mochaFile=.tf/junit.xml --check-leaks test/ test/acceptance/`.
