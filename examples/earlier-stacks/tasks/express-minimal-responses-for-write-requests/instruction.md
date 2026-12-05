# Minimal responses for write requests

API clients sometimes need only confirmation that a write succeeded, not the representation returned by the route. Let them request a minimal response using the existing Prefer request header, without requiring each Express application to change its routes.

## Requirements
1. When an HTTP POST, PUT or PATCH request asks for a minimal response and the route sends status 200 or 201 through `res.send`, return the same status with an empty body instead of the supplied body. These methods represent writes; the two eligible statuses are the usual successful response and creation response. This also applies when `res.json`, `res.jsonp` or `res.sendStatus` reaches `res.send`.
2. Interpret `Prefer` as comma-separated members. Trim only ASCII spaces and horizontal tabs from each member's ends; a member asks for minimal only if the entire trimmed member equals `return=minimal`, ignoring ASCII letter case. Empty members, parameters, quoted values, internal whitespace and other malformed or unknown members do not match. Multiple matching members have the same effect as one.
3. If any trimmed member equals `return=representation`, ignoring ASCII letter case, it takes precedence over `return=minimal`: leave the response unchanged. Otherwise an unknown member alongside a matching minimal member does not prevent the minimal response.
4. For an applied minimal response, set `Preference-Applied` to exactly `return=minimal`, replacing any value already set by the route. Remove `Content-Type` and `Transfer-Encoding`, and set `Content-Length` to `0` (zero bytes). Preserve all other response headers, including an existing or normally generated `ETag` and `Location`; the ETag describes the representation the route would otherwise have sent.
5. The minimal response rule applies even if the supplied body is empty, null or undefined; it still sets `Preference-Applied` and the zero-byte length. Normal body serialization and its errors occur before suppression, so a serialization error is not converted into a successful minimal response.
6. Unchanged: without a matching minimal member, or with an absent or empty `Prefer` header, `res.send` retains its existing behavior and does not add `Preference-Applied`. A header already set by the route is not removed.
7. Unchanged: requests using other methods and responses with statuses other than 200 or 201 retain existing `res.send` behavior, including existing freshness and bodyless-status handling, even when `Prefer` requests minimal. In particular, errors and redirects are not suppressed by this feature.

## Interface
The HTTP client sends the `Prefer` request header to any existing application route. The response uses the `Preference-Applied`, `Content-Type`, `Content-Length`, `Transfer-Encoding`, `ETag` and `Location` headers. The existing server-side entry points are `res.send(body)`, `res.json(obj)`, `res.jsonp(obj)` and `res.sendStatus(statusCode)`; their return values remain the response object for chaining. No application setting or new route is required.

## Out of scope
Do not implement other Prefer directives, change file or stream responses that bypass `res.send`, or add dependencies or configuration changes.
