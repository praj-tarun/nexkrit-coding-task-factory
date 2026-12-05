# Strict JSONP callback names

Applications using JSONP need a way to avoid silently rewriting malformed callback names into different JavaScript expressions. An opt-in strict mode lets existing `res.jsonp` routes return ordinary JSON instead when the caller's callback is not a simple dotted name.

## Requirements
1. Strict mode applies only when the app setting `jsonp strict callback` is exactly the boolean `true`; otherwise, unchanged: `res.jsonp` uses its existing callback handling. The setting is unset by default.
2. In strict mode, examine the value selected by the existing `jsonp callback name` setting from `req.query`, after the configured query parser has run. For an actual array, including an Array subclass, examine only its first element, as in existing JSONP handling; an empty array has no callback. Array-like objects are not arrays.
3. A valid callback is a primitive string consisting of dot-separated ASCII identifier segments. Each segment must start with an ASCII letter, `_`, or `$`, and subsequent characters may also include ASCII digits. Dots separate nonempty segments. Compare characters case-sensitively and do not trim or sanitize the value. This deliberately allows property paths but excludes bracket expressions and arbitrary JavaScript.
4. For a valid callback, unchanged: return the existing JSONP representation, including its JavaScript content type, security header, serialization settings and escaping; preserve the callback exactly.
5. For a missing callback, empty string, empty array, or any invalid value, including a boxed string, object, number, whitespace-containing string, leading or trailing dot, consecutive dots, digit-leading segment, or bracket expression, return the same ordinary JSON response that `res.jsonp` would return for a missing callback. Do not generate JavaScript or silently remove characters. In particular, an invalid first array element does not fall through to a later valid element.
6. Unchanged: serialization and its errors retain their existing behavior, including when a callback is invalid; strict callback handling does not replace a serialization error with a JSON response. Existing response status, explicit content type, HEAD handling, and conditional response behavior continue to follow the ordinary `res.jsonp`/`res.send` rules.

## Interface
- `app.set('jsonp strict callback', true)` opts in; `app.get('jsonp strict callback')` reads the setting. Applications configure it on the app serving the existing route.
- `app.set('jsonp callback name', name)` selects the query parameter; its default is `callback`.
- `res.jsonp(obj)` remains the route handler's public method and returns the response object when it sends successfully. For example, `GET /?callback=client.done` can invoke it with a valid callback, while `GET /?callback=client%3Bdone` receives the JSON fallback.

## Out of scope
Changing `res.json`, query parsing, legacy JSONP behavior outside strict mode, or adding callback allowlists, new response errors, or third-party packages.
