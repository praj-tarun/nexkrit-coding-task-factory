# Fractional seconds in default DateTime input

CLI users often paste timestamps with subsecond precision from logs. The default `click.DateTime` type should accept those timestamps without requiring each command author to configure custom formats.

## Requirements
1. For `click.DateTime()` and `click.DateTime(formats=None)`, after trying the existing formats in their existing order, accept a string consisting of `YYYY-MM-DD`, either uppercase `T` or one ASCII space, `HH:MM:SS`, a period, and 1 through 6 ASCII digits. All other digit positions shown contain exactly the indicated number of ASCII digits. Do not trim input. The six-digit maximum matches Python datetime's microsecond precision; shorter fractions are decimal fractions of a second, padded on the right with zeros.
2. Return a naive `datetime.datetime` with the specified calendar date, time and microseconds. For example, `2025-04-03T12:30:45.12` returns `datetime.datetime(2025, 4, 3, 12, 30, 45, 120000)`; the space separator behaves identically.
3. Reject fractional timestamps with zero or more than 6 fraction digits, invalid calendar dates or times, leading or trailing whitespace, a lowercase `t`, or a timezone suffix. If no existing format accepts the input, use the existing `click.BadParameter` failure and existing format-list message; for an option, the command exits with code 2. Existing formats take precedence even if they have been modified on the instance to accept an input that also matches the new syntax.
4. Unchanged: a `datetime.datetime` value, including a subclass instance, is returned as-is; calling the type with `None` returns `None`. Strings include `str` subclasses; non-string inputs retain their existing behavior.
5. Unchanged: a non-empty explicit `formats` sequence uses only its supplied formats, in order, including for fractional input. An empty explicit sequence retains the existing default-format behavior and receives the new fallback. The new fallback is not added to the exposed `formats` sequence, help metavar, `to_info_dict()` output, or existing invalid-value format list, preserving existing command output.

## Interface
The feature applies to `click.DateTime(formats=None)` and its inherited `__call__(value, param=None, ctx=None)`, which returns a `datetime.datetime` or `None`, or raises `click.BadParameter` on invalid string input. It is available wherever an existing command uses this type for an option or argument, including values supplied on the command line. For example, a command option named `--when` using `click.DateTime()` accepts `--when=2025-04-03T12:30:45.12`. The existing default invalid-value text for `2015-09` remains `'2015-09' does not match the formats '%Y-%m-%d', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M:%S'.`

## Out of scope
Timezone-aware input, fractional precision beyond microseconds, Unix timestamps, changing custom format parsing, and new dependencies are out of scope.
