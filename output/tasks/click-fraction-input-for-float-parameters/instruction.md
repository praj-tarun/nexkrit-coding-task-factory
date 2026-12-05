# Fraction input for float parameters

Command users often think of ratios as fractions, but currently must calculate a decimal before passing one to a float option or argument. Accept a compact fraction directly wherever Click already converts a float, while preserving range validation and existing decimal input.

## Requirements
1. `click.FLOAT` and `click.FloatRange` accept a fraction string consisting of an optional ASCII `+` or `-` sign, a numerator, `/`, and a denominator. Each operand consists of ASCII digits only, with no internal whitespace. Strip leading and trailing whitespace using `str.strip()` before recognizing the fraction; accept `str` subclasses too. Divide the signed numerator by the positive denominator and return the resulting Python `float`. Leading zeroes are allowed. For example, ` -3/4 ` converts to `-0.75`.
2. Each operand must contain at least one and at most 9 digits, counting leading zeroes but not the sign. The 9-digit limit bounds parsing work and keeps each operand within a modest integer size. A denominator consisting entirely of zeroes is invalid; a zero numerator with a nonzero denominator is valid. A denominator sign, extra slash, decimal point, non-ASCII digit, missing operand, or internal whitespace makes the fraction invalid.
3. An invalid string containing `/`, including one exceeding the digit limit or with a zero denominator, raises `click.BadParameter` with message `{value!r} is not a valid {number_type}.`, substituting the original untrimmed value and the type's existing name (`float` or `float range`). No division exception escapes. This conversion error takes precedence over range validation and clamping.
4. For a valid fraction passed to `click.FloatRange`, apply its existing inclusive or open bounds and clamping to the converted float, exactly as for a decimal input. An out-of-range fraction reports the converted float in the existing range error, not the original fraction; for example `click.FloatRange(0.0, 1.0).convert('3/2', None, None)` fails with `1.5 is not in the range 0.0<=x<=1.0.`
5. Unchanged: inputs without `/`, including empty strings and already-converted non-string values, retain existing float conversion and errors. `click.INT` and `click.IntRange` do not accept fractions.
6. The same fraction rules apply when an existing command option or argument uses `type=float`, `type=click.FLOAT`, or `type=click.FloatRange(...)`, including values obtained from an environment variable. Normal Click error handling remains in effect: a conversion failure in a standalone command exits with code 2 and identifies the parameter.

## Interface
`click.FLOAT.convert(value, param, ctx)` and `click.FloatRange(min=None, max=None, min_open=False, max_open=False, clamp=False).convert(value, param, ctx)` return a `float` or raise `click.BadParameter`. Existing `click.option` and `click.argument` type declarations require no new argument. `click.BadParameter.message` uses the exact messages specified above; `{value!r}` denotes Python's `repr` of the original input.

## Out of scope
Do not add fraction support to integer types, decimal operands, mixed numbers, or new command-line switches. Do not change help text or add dependencies.
