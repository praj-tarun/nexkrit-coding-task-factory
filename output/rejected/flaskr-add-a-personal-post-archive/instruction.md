# Add a personal post archive

Readers need a way to view only posts written by a particular blog author, while authors need the same focused view to find their own work; the archive must use the existing post data and preserve the blog’s newest-first presentation.

## Requirements
1. Add a public GET endpoint at `/author/<int:author_id>` that displays only posts whose `author_id` equals the path value.
2. Return HTTP 200 for an existing author even when that author has no posts; show the exact heading `Posts by <username>` and no post articles in that case.
3. Order matching posts by `created` descending, with `id` descending as a tie-breaker when timestamps are equal.
4. Return HTTP 404 with response text `Author id <author_id> doesn't exist.` when the author ID has no matching user; never return another author's posts in this response.
5. On the existing `/` index, make each displayed author's username a link to that author's archive. Do not change the index's post ordering or its visibility to logged-out users.
6. The archive must be readable without logging in, and its post content and author/date details must use the same presentation as posts on `/`.

## Interface
- `GET /author/<author_id>`: `<author_id>` is a positive integer user ID. Returns the rendered archive with HTTP 200 for an existing user, or HTTP 404 and the exact text `Author id <author_id> doesn't exist.` for a missing user.
- Author archive heading: `Posts by <username>`, with `<username>` replaced by the author's stored username.
- On `/`, each author username is a link whose destination is `/author/<author_id>` for the post's author.

## Out of scope
- Adding post sorting, search, pagination, author profile editing, or new database fields.
- Changing post creation, editing, deletion, authentication, or the default index ordering.
