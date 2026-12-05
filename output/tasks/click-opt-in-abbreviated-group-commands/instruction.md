# Opt-in abbreviated group commands

CLI authors need to let users shorten long subcommand names without silently running the wrong command. An opt-in group setting can accept an unambiguous prefix while preserving exact lookup and reporting ambiguity explicitly.

## Requirements
1. Add `allow_command_abbreviations` to `click.Group`, defaulting to `False`. When `False`, command resolution is unchanged. A CLI author can enable it on a group with `@click.group(allow_command_abbreviations=True)`; it applies to that group's command-line invocations, including each command position in a chained group. It is not inherited by nested groups.
2. Unchanged: exact command lookup, including the existing retry using `ctx.token_normalize_func`, takes precedence over abbreviation. This includes exact hidden commands and exact names that are prefixes of other names.
3. If exact lookup fails and abbreviation is enabled, use the command token after the existing normalization retry, if any, without trimming it. Compare it case-sensitively as a literal prefix of registered command names; do not normalize the registered names. An empty token is not an abbreviation, because accepting it would make an accidental empty argument select a command.
4. Candidates are distinct names from `Group.list_commands(ctx)` whose `Group.get_command(ctx, name)` returns a non-hidden command and whose name starts with the token. Ignore names whose lookup returns `None`. Different names count separately even if they refer to the same command, because the user must choose a name. This also applies to `click.CommandCollection` and group subclasses using those lookup methods.
5. If exactly one candidate remains, resolve to its full registered name and command, leaving the remaining arguments unchanged. The full name is used for `ctx.invoked_subcommand`, the child context's command path, and lookup of its default map, as for an invocation using the full name. One candidate is required to avoid executing an ambiguous choice.
6. If more than one candidate remains, fail with exit code 2 and a `click.UsageError` whose message is `Ambiguous command {token!r}: {names}.` Here `{token!r}` is Python's `repr` of the normalized token, and `{names}` is the candidates' Python `repr` values joined by `, ` in ascending Python string order. Show the normal usage error formatting. Ambiguity wins over the existing unknown-command suggestions; no subcommand callback runs.
7. If there are no candidates, or the token is empty, retain the existing unknown-command behavior and suggestions. If the unresolved token looks like an option, retain existing option parsing and its errors instead of attempting abbreviation, so option errors take precedence.
8. During resilient parsing, a unique abbreviation resolves normally; an ambiguous abbreviation returns `(None, None, args[1:])` rather than raising, and an unmatched token retains existing resilient behavior.

## Interface
`click.Group(name=None, ..., allow_command_abbreviations=False, **kwargs)` accepts the new boolean keyword; `click.group(..., allow_command_abbreviations=True)` and `click.CommandCollection(..., allow_command_abbreviations=True)` forward it. `Group.resolve_command(ctx, args)` continues to return `(name, command, remaining_args)`. The new user-visible error text template is `Ambiguous command {token!r}: {names}.`.

## Out of scope
Do not change option matching, command registration, help listings, shell completion suggestions, or parameter type conversion. Do not add aliases or automatically enable abbreviations for existing groups.
