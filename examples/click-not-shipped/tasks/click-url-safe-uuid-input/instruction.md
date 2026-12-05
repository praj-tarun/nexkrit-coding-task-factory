# URL-safe UUID input

CLI users who copy UUIDs into URLs or configuration often encounter their compact URL-safe Base64 representation. Allow commands that already use Click's UUID type to accept that representation without changing their parameter declarations, while keeping ordinary UUID input compatible.

## Requirements
1. For string input, strip leading and trailing whitespace using Python's `str.strip()` before identifying or decoding the new form. Recognize the exact, case-sensitive prefix `base64:`; do not trim whitespace inside the remaining payload.
2. After that prefix, accept only the canonical, unpadded URL-safe Base64 encoding of a UUID's 16 bytes in network byte order. The payload must contain exactly 22 ASCII characters from `A-Z`, `a-z`, `0-9`, `-`, and `_`, and decoding then re-encoding without padding must reproduce it exactly. Sixteen bytes are the UUID size; 22 characters are the unpadded encoding of those bytes, and canonical encoding prevents multiple spellings of the same value. Return the corresponding `uuid.UUID` object.
3. A prefixed value with an empty payload, padding, whitespace, a wrong length, a character outside that alphabet, or noncanonical trailing bits must raise `click.BadParameter` with the message `'<value>' is not a valid base64 UUID.` Here `<value>` is the stripped input rendered with Python `repr`, including its quotes; use `repr` directly rather than adding literal quotes. This error takes precedence over ordinary UUID parsing for every value with the exact prefix.
4. Unchanged: values without the exact prefix use the existing UUID conversion and error behavior; a differently cased prefix is not recognized as the new form. Existing `uuid.UUID` instances, including subclasses, continue to pass through unchanged. String subclasses count as strings; do not extend the accepted input types to other look-alikes.
5. The new form works anywhere the existing `click.UUID` parameter type converts a value, including a command-line option, an argument, and a non-empty environment variable selected for a parameter. Existing parameter source precedence and missing-value handling remain unchanged.

## Interface
`click.UUID` and its public `convert(value, param, ctx)` method return `uuid.UUID` on successful conversion. Commands continue to declare `type=click.UUID`; users supply `base64:<payload>` as the existing option, argument, or environment-variable value. Invalid prefixed input raises `click.BadParameter`; its message is specified above.

## Out of scope
Do not add UUID output formatting, padded or standard Base64 variants, a new parameter type or configuration option, or changes to UUID version validation.
