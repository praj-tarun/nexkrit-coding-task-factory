# Search posts on the blog index

The blog index (`GET /`) lists every post, newest first. Readers have asked for a way to find a post
without scrolling. Add a search to the index page.

## Requirements

1. `GET /` accepts an optional query parameter `q`.
2. When `q` contains text, the page lists only the posts whose **title or body** contains that text.
   Matching ignores letter case (`GARDEN` finds "Garden notes").
3. The text is matched literally. `%` and `_` have no special meaning: `q=%` finds only posts that
   contain a percent sign.
4. Spaces before and after the text are ignored. If `q` is missing, empty or only spaces, the page
   lists every post, as it does today.
5. Results keep the existing order: newest first.
6. The page contains a search form that sends `GET` to the index, with a text input named `q`. After a
   search, the input holds the text that was searched for.
7. When a search finds nothing, the page shows the sentence `No posts match "<text>".`, where
   `<text>` is the searched text, HTML-escaped. The sentence does not appear in any other case.

## Out of scope

Searching by author, paging, and ranking of results.
