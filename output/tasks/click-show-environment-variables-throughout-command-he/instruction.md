# Show environment variables throughout command help

CLI authors with many options need a way to expose their environment variable names consistently in help without configuring every option separately. A context-wide default lets them enable this for a command tree while retaining per-option control.

## Requirements
1. A command author's `context_settings={"show_envvar": True}` makes options on that command show their environment variable names in `--help` when the option's `show_envvar` is omitted or `None`. The same applies to a group and its descendant commands through context inheritance.
2. A child context with `show_envvar=True` or `False` overrides its parent; `None` or omission inherits the parent. With no parent setting, the effective default is `False`.
3. An option's explicit `show_envvar=True` or `False` overrides the effective context setting for that option's help. `None` has the same effect as omission. Unchanged: without the new context setting, omitted `show_envvar` does not display environment names.
4. Unchanged: when display is enabled, a nonempty explicit `envvar` takes precedence over an automatically generated name; a sequence of names is displayed in its supplied order, separated by `, `. An empty string, empty sequence, or `None` is treated as no explicit name and falls back to the automatic name when available.
5. Unchanged: an automatic name is shown only when `allow_from_autoenv` is true, the context has an `auto_envvar_prefix` that is not `None`, and the option has a name. If neither an explicit nor an eligible automatic name exists, no environment annotation is shown, even when display is enabled.
6. Unchanged: the help annotation uses `env var: ` followed by the names inside the existing square-bracketed extra information; it precedes default, range, and required information, separated from other entries by `; `. Hidden options remain absent from help regardless of this setting.
7. The context setting changes help display only: it does not change environment variable lookup, value precedence, error hints, or command execution. Explicit option-level `show_envvar` retains its existing effect on error hints; inheriting the context setting must not add an environment name to an error hint.

## Interface
`click.Context` accepts `show_envvar: bool | None = None` and exposes `show_envvar` with the effective inherited value. Authors can pass it via `context_settings` to `click.command` or `click.group`, or when creating a context. `click.Option` and `click.option` accept `show_envvar: bool | None`, defaulting to `None`. Users see the result through the existing `--help` option. The existing help label is exactly `env var: `.

## Out of scope
Do not add environment variable lookup rules, new command-line flags, or configuration files. Do not change help formatting outside environment-name visibility.
