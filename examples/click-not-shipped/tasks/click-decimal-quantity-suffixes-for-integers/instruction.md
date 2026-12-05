# Decimal quantity suffixes for integers

CLI users entering large counts need a compact, unambiguous notation that also works for integer options with range checks. Accept decimal magnitude suffixes wherever Click already converts integer parameters, without requiring command authors to change their commands.

## Requirements
1. For `click.INT` and `click.IntRange`, a string consisting of an optional ASCII `+` or `-`, followed by one or more ASCII digits and then lowercase `k` or uppercase `M`, converts to the signed integer represented by the digits multiplied by the suffix's factor. `k` means 1,000 and `M` means 1,000,000, the conventional decimal thousand and million; these are decimal counts, not binary units. Leading zeroes are allowed.
2. Strip leading and trailing whitespace as Python `str.strip()` defines it before recognizing this notation. Match suffixes case-sensitively. String subclasses count as strings; bytes and other look-alikes do not receive suffix handling.
3. A suffix requires at least one digit and must immediately follow the digits. Inputs such as `k`, `+k`, `1 k`, `1K`, `1m`, `1.5k`, `1kk`, and the empty string do not qualify; unchanged: they follow the existing integer conversion failure path, including its `click.BadParameter` message. No new suffix-specific error takes precedence.
4. For a qualifying value, perform the existing `click.IntRange` boundary and clamp rules on the multiplied integer, not on the digits before multiplication. Inclusive and open endpoints retain their existing meaning; an out-of-range error reports the multiplied integer using the existing range error text. Conversion precedes range validation.
5. Unchanged: inputs outside this suffix notation, including already numeric Python values and ordinary integer strings, use the existing conversion and validation behavior. The new notation applies regardless of whether an integer parameter value comes from a command line, an environment variable, a default, or a prompt, whenever that value reaches integer conversion as a string.

## Interface
The existing public entry points are `click.INT.convert(value, param, ctx)` and `click.IntRange(min=None, max=None, min_open=False, max_open=False, clamp=False).convert(value, param, ctx)`; conversion returns an `int` or raises `click.BadParameter`. Commands using `click.option` or `click.argument` with `type=int`, `type=click.INT`, or `type=click.IntRange(...)` receive the converted integer in their callback. No new setting or user-visible error text is introduced.

## Out of scope
Do not add fractional quantities, binary units, additional suffixes, float conversion, or changes to help and completion output.
