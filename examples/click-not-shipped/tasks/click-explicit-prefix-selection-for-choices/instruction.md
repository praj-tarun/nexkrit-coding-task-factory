# Explicit prefix selection for choices

Users of commands with `click.Choice` sometimes remember the beginning of a long choice but not its full spelling. Let them explicitly request a unique prefix match with a trailing `*`, without changing the meaning of ordinary choice values or requiring command authors to update their commands.

## Requirements
1. Unchanged: `click.Choice.convert` first attempts its existing normalized exact match against the whole input. An exact match wins even when the input ends in `*` and could otherwise be interpreted as a prefix request.
2. If exact matching fails, a string input ending in the literal ASCII `*` requests a prefix match. The marker is one final character so the request is distinguishable from an ordinary value; remove only that final character. String subclasses count as strings. Do not interpret non-string inputs as prefix requests, even if their string representation ends in `*`.
3. Normalize the remaining prefix with the same `click.Choice.normalize_choice(choice, ctx)` method used for exact matching, including any context token normalizer, `case_sensitive` behavior, and subclass override. Compare it as a case-sensitive string prefix of each normalized choice from the existing choice mapping; the normalization determines effective case sensitivity. Do not trim whitespace or interpret any other `*` as a wildcard.
4. If the normalized prefix is nonempty and matches exactly one entry in the existing normalized choice mapping, return that entry's original choice object, just as for an exact match. A single match is required to avoid silently selecting an arbitrary choice. This applies wherever existing code converts a `Choice`, including option and argument values, environment values, defaults and prompts.
5. If the normalized prefix is empty, or matches no entries or more than one mapping entry, use the existing invalid-choice failure for the complete original input; do not select a choice or introduce a new error message. An empty prefix is ineligible because it would request every choice. Count mapping entries, not distinct normalized strings; normalized collisions therefore remain ambiguous for prefix matching.
6. Unchanged: inputs without a trailing `*`, exact-match precedence, choice help and shell completion retain their existing behavior. For example, with `click.Choice(["alpha", "alpine", "beta"])` on an option named `--method`, `alpha*` selects `alpha`, while `al*` fails with exit code 2 and the error text `Invalid value for '--method': 'al*' is not one of 'alpha', 'alpine', 'beta'.` The exit code is Click's existing usage-error code.

## Interface
The existing public constructor is `click.Choice(choices, case_sensitive=True)` and the conversion entry point is `Choice.convert(value, param, ctx)`, returning the original choice or raising `click.BadParameter`. Command-line users enter the prefix syntax as the value of an existing option or argument using that type, for example `--method=alpha*` (shell users may need to quote the value). No new constructor argument, setting, or user-visible message is introduced.

## Out of scope
Do not add fuzzy matching, implicit abbreviations, wildcard expansion elsewhere in Click, new dependencies, or changes to build or test configuration.
