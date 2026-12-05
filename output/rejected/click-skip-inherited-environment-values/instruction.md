# Skip inherited environment values

Users launching a Click application from a shared environment sometimes cannot remove an inherited variable but can override its value. Give them a reserved value that makes Click treat that variable as absent, so the application's other configured value sources can still be used.

## Requirements
1. When an option or argument reads an environment variable whose entire raw value is exactly `__CLICK_IGNORE__`, treat that variable as absent. This distinctive marker is reserved to make accidental matches unlikely. Compare case-sensitively, without trimming or splitting; whitespace around it, different capitalization, and the marker embedded in a longer value are ordinary values.
2. For an `envvar` sequence, skip each absent, empty, or marker-valued variable and use the first remaining value in the configured sequence order. If none remains, an option may still use its automatic environment variable, subject to the existing `allow_from_autoenv` and `auto_envvar_prefix` rules. An argument has no automatic environment variable fallback.
3. If an option's automatic environment variable has the marker value, treat it as absent too. If no environment value remains, use the existing default-map, default, prompt, and required-value behavior as if the skipped variables were absent. In particular, a required `--name` string option with no default or prompt fails with exit code 2 and `Error: Missing option '--name'.` in its error output.
4. Apply the marker rule before environment value splitting, type conversion, and flag interpretation, including for `multiple`, `nargs`, boolean flags, and non-boolean flags. The marker itself must not cause a conversion error or activate a flag.
5. Unchanged: command-line values take precedence over environment values. The marker has no special meaning in command-line values, default-map values, or parameter defaults; those values continue through their normal processing.
6. When an environment value is skipped and a later source supplies the value, `Context.get_parameter_source` reports the actual winning source, not `ParameterSource.ENVIRONMENT`. When a later eligible environment variable supplies it, the source remains `ParameterSource.ENVIRONMENT`.

## Interface
Users set the environment variable already configured by `click.option(..., envvar=...)`, `click.argument(..., envvar=...)`, or `Context(auto_envvar_prefix=...)` to the exact string `__CLICK_IGNORE__`. Applications can inspect the source with `Context.get_parameter_source(name)`, which returns a `ParameterSource` member. The required-option error text is `Error: Missing option '--name'.`.

## Out of scope
Do not add a new parameter setting, change environment variable names, alter help output, or interpret the marker within a multi-value environment string. Do not change how custom parameter subclasses that override environment resolution behave.
