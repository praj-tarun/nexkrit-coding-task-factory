# Opt-in JSON hijacking prefix

Application developers serving sensitive JSON need an opt-in way to make responses unsuitable for direct execution as JavaScript while keeping their existing response handlers. Clients of applications that enable this protection can remove a fixed prefix before parsing the JSON.

## Requirements
1. Add an application setting `json hijacking protection`, disabled by default. Only the primitive boolean `true` enables it; every other value, including a boxed Boolean, leaves existing behavior unchanged. An application developer enables it for existing route handlers with `app.enable('json hijacking protection')`.
2. When enabled, `res.json(obj)` must prepend the exact five ASCII characters `)]}',` followed immediately by one line feed (U+000A) to every defined serialized JSON body. This fixed non-JSON prefix prevents direct JavaScript execution and gives clients an unambiguous delimiter. Do not trim or otherwise modify the serialized body. This applies to all JSON values, including `null`, primitives, arrays and objects, regardless of the response's content type. Array subclasses are treated as JSON.stringify treats them; boxed primitives and other objects likewise use JSON.stringify semantics.
3. Apply the prefix after the existing `json replacer`, `json spaces`, and `json escape` settings have produced the JSON text. If serialization returns `undefined`, including because a replacer returns `undefined` for the root, send the existing empty response without a prefix. Existing serialization errors still propagate without sending a prefixed response.
4. The setting also affects existing `res.send(body)` calls that delegate to `res.json`, including non-null objects, booleans and numbers. It does not affect strings, `null`, binary views, or calls to `res.jsonp`, whether or not a callback is supplied.
5. Content length and any automatically generated ETag must describe the complete prefixed bytes. Existing explicitly supplied ETags remain unchanged. Conditional freshness is evaluated against the resulting ETag as usual: a matching `If-None-Match` on GET or HEAD produces a 304 response with no body.
6. Unchanged: HEAD sends no body but has the headers that the corresponding GET would have; status 204, 205 and 304 suppress the body according to existing `res.send` rules even when protection is enabled. Those status rules take precedence over emitting the prefix.
7. Unchanged: absent a previously set content type, `res.json` uses `application/json; charset=utf-8`; a previously set content type continues to be respected. The setting does not change status codes or add response headers.

## Interface
`app.enable('json hijacking protection')` and `app.disable('json hijacking protection')` control `res.json(obj)` and the existing delegating cases of `res.send(body)`; both response methods return the response object for chaining. The wire prefix is `)]}',\n`, where `\n` denotes a single LF byte, not two literal characters. Clients must strip it before applying a JSON parser.

## Out of scope
Do not change JSONP callback handling, request parsing, or introduce a client-side parser, new dependencies, or build configuration changes.
