# Separate deprecated commands in group help

CLI authors need a way to make current commands easier to find without concealing older commands that users may still rely on. An opt-in grouping in the existing group help page lets users distinguish those commands while retaining access to them.

## Requirements
1. `click.Group` accepts `separate_deprecated_commands`, defaulting to `False`. When `True`, its existing help output separates visible subcommands into `Commands:` for non-deprecated commands and `Deprecated commands:` for deprecated commands, in that section order. This applies when a user invokes the group's existing help option, including on a nested group.
2. A command is deprecated for this purpose exactly when its existing `Command.deprecated` value is truthy; in particular, `True` and a non-empty string qualify, while `False` and an empty string do not. Do not trim the string. Each listed name appears in exactly one section, using its registered name rather than `Command.name`.
3. Within each section preserve the relative order returned by `Group.list_commands(ctx)`; do not sort or normalize names again. Resolve each listed name through `Group.get_command(ctx, name)`. Names resolving to `None` are omitted.
4. Hidden commands are omitted from both sections even if deprecated. If a section would have no entries, omit its heading as well. Thus a group with no visible commands has neither heading, and a group with only visible deprecated commands has only `Deprecated commands:`.
5. Retain the existing command-row formatting and short help, including the existing deprecation label and reason, and retain the existing width calculation across all visible command names before separation. Existing options and other help sections remain in their existing order.
6. Unchanged: with `separate_deprecated_commands=False`, group help uses the existing single `Commands:` section and existing ordering. The setting belongs to each group independently; enabling it on a parent does not enable it on a child.
7. Unchanged: this setting affects help presentation only, not command lookup, invocation, deprecation messages, shell completion, or exit codes. A successful help request exits with code 0.

## Interface

`click.Group(..., separate_deprecated_commands: bool = False, **kwargs)` and `click.group(..., separate_deprecated_commands=True)` configure the group. Users access the result through the group's configured help option, normally `--help`. The English section headings are exactly `Commands:` and `Deprecated commands:`. Existing `Group.list_commands(ctx)` and `Group.get_command(ctx, cmd_name)` remain the extension points for command listing and lookup.

## Out of scope

Do not add a new help flag, change command registration or deprecation semantics, or reorganize options and arguments in help.
