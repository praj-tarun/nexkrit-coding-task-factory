# Hexadecimal input for integer parameters

CLI users often copy numeric masks and identifiers written in hexadecimal. Allow those values wherever Click already accepts integer parameters, without requiring command authors to change their commands.

## Requirements
1. For `click.INT` and `click.IntRange`, accept a string consisting of optional surrounding Python whitespace, an optional ASCII `+` or `-` sign, the prefix `0x` or `0X`, and one or more ASCII hexadecimal digits (`0`–`9`, `a`–`f`, or `A`–`F`). Interpret the digits in base 16 and apply the sign, returning a Python `int`. Base 16 and the prefix follow conventional hexadecimal notation. String subclasses count as strings; bytes and other look-alikes do not receive this new interpretation.
2. This interpretation applies to values supplied through existing integer options, arguments, environment variables, string defaults, and `click.prompt`, as well as direct conversion. For example, an option declared with `type=int` receives `255` for `--value=0xFF`.
3. A string with a hexadecimal prefix after optional whitespace and sign but without a digit, with an invalid digit, with an underscore, or with internal whitespace is invalid. Reject the entire value rather than accepting a prefix of it. In particular, `0x`, `0x1g`, `0x_1`, and `0x 1` are invalid.
4. Invalid hexadecimal input follows the existing conversion failure path: `click.INT.convert('0x', None, None)` raises `click.BadParameter` with message `'0x' is not a valid integer.`; `click.IntRange().convert('0x', None, None)` raises `click.BadParameter` with message `'0x' is not a valid integer range.` The message represents the original input, including any surrounding whitespace, using Python `repr`.
5. For `click.IntRange`, convert valid hexadecimal input before applying its existing bounds, open-boundary and clamp rules. For example, `click.IntRange(0, 10).convert('0xA', None, None)` returns `10`, while conversion of `0xB` fails with message `11 is not in the range 0<=x<=10.`; with `clamp=True`, `0xB` returns `10`. These example bounds demonstrate the inclusive boundary and the first value beyond it, not a new limit. Conversion failure takes precedence over range checking.
6. Unchanged: non-hexadecimal input retains existing integer conversion and error behavior, including decimal strings and non-string Python values. Float types are unaffected.

## Interface
The existing public entry points are `click.INT.convert(value, param, ctx)`, `click.IntRange(min=None, max=None, min_open=False, max_open=False, clamp=False).convert(value, param, ctx)`, and integer parameters used with `click.option`, `click.argument`, and `click.prompt`. Successful conversion returns an `int`; invalid conversion raises `click.BadParameter`, whose `message` contains the conversion error. Command-line errors continue to use Click's existing parameter error formatting and exit behavior. No new argument or setting is introduced.

## Out of scope
Binary or octal prefixes, hexadecimal fractions, changes to help output, new numeric types, and changes to float conversion are not part of this feature.
