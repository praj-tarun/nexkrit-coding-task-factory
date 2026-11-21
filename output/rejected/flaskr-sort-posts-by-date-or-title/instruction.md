# Sort posts by date or title

Readers need a simple way to change the order of posts on the blog index so they can browse older entries or find a title alphabetically; the existing newest-first view remains the default for readers who do not choose an order.

## Requirements
1. `GET /` without a `sort` parameter must continue to list all posts newest first, with equal creation timestamps ordered by post ID descending.
2. `GET /?sort=oldest` must list all posts oldest first, with equal creation timestamps ordered by post ID ascending.
3. `GET /?sort=title` must list all posts by title in ascending, case-insensitive alphabetical order; titles that compare equally must be ordered by post ID ascending.
4. The index must provide links labelled `Newest`, `Oldest`, and `Title A–Z`, targeting `/`, `/?sort=oldest`, and `/?sort=title` respectively.
5. For each valid sort selection, the matching link must have the CSS class `active`; the other two links must not have that class. With no sort parameter or an invalid sort value, `Newest` must be active.
6. An empty `sort` value and any unrecognized value (including different capitalization such as `Oldest`) must use the default newest-first ordering and active link, and must not produce an error response.
7. Each ordering must include every post exactly once, regardless of which user is logged in; sorting changes ordering only, not post visibility.
8. If there are no posts, `GET /` and all three valid sort URLs must return status 200 and render the three sort links with the appropriate active link.

## Interface
- `GET /` accepts the optional query parameter `sort`.
- Supported exact values for `sort` are `oldest` and `title`. Omitted, empty, or unsupported values select newest-first ordering.
- The blog index displays links with exact visible text `Newest`, `Oldest`, and `Title A–Z`; their destinations are `/`, `/?sort=oldest`, and `/?sort=title`. The selected link uses the exact CSS class `active`.

## Out of scope
- Searching posts, filtering by author, pagination, and changing post creation or editing behavior.
- Persisting a reader's sort selection between requests or adding a database setting.
