# Limit failed option prompt attempts

CLI authors need to limit repeated invalid interactive answers so that a command can stop rather than prompt indefinitely, while retaining Click's existing behavior for commands that do not opt in.

## Requirements
1. `click.Option` accepts `prompt_max_failures`, defaulting to `None`. `None` leaves prompt behavior unchanged. Otherwise it must be a positive built-in `int`, including 1 but excluding `bool`, integer subclasses, and other numeric objects. The minimum of 1 allows a command to stop after its first failed answer; there is no upper limit. Any other value raises `ValueError` with the text `prompt_max_failures must be a positive integer or None` when the option is constructed.
2. A non-`None` limit is supported only for a non-boolean-flag option with prompting enabled. For an option without a prompt or with `is_bool_flag` true, construction raises `ValueError` with the text `prompt_max_failures requires a non-boolean option prompt`. Invalid limit values take precedence over this configuration error.
3. For each invocation of `Option.prompt_for_value`, count failures independently. A failure is either a `click.UsageError` raised while converting or validating an answer, including a default selected by an empty answer, or a mismatch between an answer and its confirmation. Each occurrence counts once; successful conversion before a confirmation mismatch does not reset the count.
4. On a failure below the limit, show the existing error message and prompt again as today. On the failure that reaches the limit, show that same error message first, then raise `click.Abort` without reading another answer or invoking the command callback. In a normal standalone command invocation this produces the existing `Aborted!` message and exit code 1. The boundary is inclusive: a limit of 1 stops on the first failure, so the limit cannot be bypassed by one extra answer.
5. Unchanged: an empty answer without a default is requested again without conversion; an empty confirmation is requested again unless the original answer is also empty. Neither repeated empty input counts as a failure. Whitespace-only answers are not empty and are handled by the existing conversion and confirmation rules; do not trim them for this feature.
6. Unchanged: successful answers return their processed value; confirmation compares the original and confirmation answers exactly, case-sensitively, as today. A successful confirmed answer is accepted even if earlier failures occurred, provided the limit has not already been reached.
7. Unchanged: EOF or keyboard interruption raises `click.Abort` immediately, regardless of the remaining failure budget. Values obtained without prompting, including command-line and environment values, retain their existing validation and error behavior and do not consume a prompt failure budget.

## Interface

The public configuration is `click.Option(..., prompt_max_failures=None)` and the equivalent `click.option(..., prompt_max_failures=None)` decorator keyword. It controls interactive input reached through `Option.prompt_for_value(ctx)`; that method returns the processed value on success or raises `click.Abort` on exhaustion. The construction error texts are exactly `prompt_max_failures must be a positive integer or None` and `prompt_max_failures requires a non-boolean option prompt`.

## Out of scope

Do not limit boolean confirmation prompts, standalone `click.prompt` or `click.confirm` calls, or non-interactive validation. Do not add dependencies or change configuration for building or running the project.
