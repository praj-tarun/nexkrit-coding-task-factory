# Post body character limit

Authors need a clear, consistent size limit for post bodies so unusually large submissions cannot overwhelm the blog page. Enforce the same rule when creating and editing posts, while retaining the existing behavior for ordinary posts.

## Requirements
1. A body may contain at most 5,000 Unicode characters. A body of exactly 5,000 characters is accepted; a body of 5,001 or more is rejected.
2. On POST to create or update, a body exceeding the limit must not be saved. Render the relevant form with HTTP 200 and show the flashed message `Body must be 5000 characters or fewer.`
3. When a too-long create submission is rejected, the submitted title and body remain visible in the form; when a too-long update is rejected, the submitted title and body remain visible in the form.
4. An empty body is valid, both on create and update.
5. Character counting is based on Unicode characters, not UTF-8 bytes: 5,000 instances of `é` are accepted and 5,001 are rejected.
6. Rejection must leave an existing post unchanged on update and must not create a post on create.
7. Accepted create and update submissions retain their existing success behavior: save the post and redirect to `/`.

## Interface
- `GET /create` and `POST /create` are the authenticated post creation form. POST fields are `title` and `body`.
- `GET /<int:id>/update` and `POST /<int:id>/update` are the authenticated update form for the post identified by `id`. POST fields are `title` and `body`.
- Too-long submissions return HTTP 200 and display the exact text `Body must be 5000 characters or fewer.` as a flashed message.
- Successful POST submissions redirect to `/`.

## Out of scope
- Do not add a database column, configuration setting, or third-party dependency.
- Do not impose limits on titles, registration fields, or existing stored bodies.
- Do not add client-side-only validation or change post ordering, search, or archive behavior.
