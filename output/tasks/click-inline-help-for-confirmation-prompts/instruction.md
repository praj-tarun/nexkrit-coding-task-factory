# Inline help for confirmation prompts

People answering a confirmation may not know which answers are accepted or what Enter will do. Let them ask for guidance without accidentally accepting or declining the action, including in existing confirmation options.

## Requirements
1. When `click.confirm` reads an answer that is exactly `?` after Python's `str.strip()` removes leading and trailing whitespace, print guidance and repeat the same prompt. Do not return a value, abort, or print the invalid-input error for this answer. This applies to every occurrence, including after an invalid answer.
2. The guidance is `Enter y or yes to confirm, n or no to decline. Press Enter to confirm.` when `default=True`; `Enter y or yes to confirm, n or no to decline. Press Enter to decline.` when `default=False`; and `Enter y or yes to confirm, n or no to decline. An answer is required.` when `default=None`. Each message is followed by a newline. Show the applicable message even when `show_default=False`.
3. Write guidance to the same output stream as the prompt and existing invalid-input error: standard error when `err=True`, otherwise standard output. Preserve the configured prompt text, suffix and default display on the repeated prompt.
4. Unchanged: after guidance, a blank or whitespace-only answer uses the configured default, or prints `Error: invalid input` and repeats if `default=None`. An affirmative answer returns `True`; a negative answer returns `False`, unless `abort=True`, in which case it raises `click.Abort`.
5. Unchanged: answers other than `?`, the accepted yes/no answers and a usable blank default follow the existing invalid-input behavior. In particular, `??` is invalid, not a help request. End of input or interruption still raises `click.Abort`, including immediately after guidance.
6. The same guidance is available when an existing boolean option prompt reaches `click.confirm`, including the prompt created by `click.confirmation_option()`. Passing `--yes` to that default confirmation option still bypasses the prompt entirely.

## Interface
`click.confirm(text, default=False, abort=False, prompt_suffix=": ", show_default=True, err=False)` returns a boolean or raises `click.Abort`. The interactive help input is `?`. Guidance and error wording are specified above. `click.confirmation_option()` exposes the existing `--yes` option.

## Out of scope
Do not add configurable help text, new confirmation answer synonyms, or guidance for non-boolean prompts. Do not change option parsing, confirmation defaults, or prompt retry limits.
