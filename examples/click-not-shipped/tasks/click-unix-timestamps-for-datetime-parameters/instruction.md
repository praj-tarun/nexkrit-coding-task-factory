# Unix timestamps for DateTime parameters

CLI users sometimes receive timestamps as Unix seconds rather than formatted dates. Let them pass these to existing DateTime options and arguments without changing the command's parameter declaration, while making the syntax explicit enough not to reinterpret ordinary date strings.

## Requirements
1. `click.DateTime.convert(value, param, ctx)` must recognize a string beginning with the exact, case-sensitive prefix `@unix:` after trying the configured formats. This applies to `str` instances including subclasses, not bytes or other look-alikes. Do not trim whitespace. An existing configured format that successfully parses the entire value wins over this feature.
2. After the prefix, accept only 1 through 12 ASCII decimal digits (`0` through `9`), with leading zeroes allowed. The digit count excludes the prefix and includes leading zeroes. The lower limit requires an actual number; the upper limit matches the number of digits in the largest supported timestamp and prevents excessively long inputs. Signs, decimal points, whitespace and non-ASCII digits are invalid.
3. Interpret the digits as whole seconds since `1970-01-01 00:00:00` UTC. Accept values from 0 through 253402300799 inclusive: the lower boundary is the Unix epoch and the upper boundary is the last whole second representable by Python's `datetime` in year 9999. Return a timezone-aware `datetime.datetime` with `datetime.timezone.utc`; for example, `@unix:0` returns `1970-01-01 00:00:00+00:00` and `@unix:1` returns `1970-01-01 00:00:01+00:00`.
4. If the prefix is present but the suffix is empty, syntactically invalid, too long, or outside the inclusive range, raise `click.BadParameter` with the message `Unix timestamp must be 1 to 12 ASCII digits between 0 and 253402300799.` This single message takes precedence over the usual DateTime format mismatch when no configured format matched. Through a command option or argument, Click's normal parameter error handling applies and the command exits with code 2 without invoking its callback.
5. Unchanged: a `datetime.datetime` instance, including a subclass instance, is returned as-is. Strings without the exact prefix continue to use the existing configured-format conversion and mismatch error; custom formats retain their existing order. Existing help metavars and `to_info_dict()` output remain unchanged.
6. Document the timestamp syntax, UTC result, boundaries, and configured-format precedence in the public `click.DateTime` documentation.

## Interface
Existing callers use `click.DateTime(formats=None)` or `click.DateTime(formats=...)` as the `type` of a `click.option` or `click.argument`; command-line values can now use `@unix:` followed by the digits. The public method is `click.DateTime.convert(value, param, ctx)`, returning a `datetime.datetime` or raising `click.BadParameter`. The new error message is exactly `Unix timestamp must be 1 to 12 ASCII digits between 0 and 253402300799.`

## Out of scope
Do not add a constructor setting, change other parameter types, accept fractional or negative Unix seconds, infer timestamps from unprefixed numbers, or change help formatting or introspection metadata.
