# Stable search ordering

Shoppers who sort catalogue results need products with equal values to remain in a predictable order across pages; currently each supported sort leaves ties to the search backend, which can cause products to jump between pages. Add a deterministic product-title tie-breaker to explicit search sorting without changing relevance ordering.

## Requirements
1. For a valid non-empty `sort_by` value other than `relevancy`, order results first by that sort's existing primary field and then by ascending product title. Existing primary sort direction and meaning remain unchanged.
2. For `sort_by=relevancy`, preserve the backend's relevance order and do not apply any additional ordering.
3. When `sort_by` is omitted or submitted as an empty string, preserve the backend's default order and do not apply either sort field.
4. When `sort_by` has an unsupported value, retain the existing behavior: the search page renders with HTTP 200 and no explicit sort is applied.
5. The title tie-breaker follows the backend's existing title field convention: use `title_s` on Solr-supported backends and `title_exact` on other backends, ascending in both cases.

## Interface
The behavior is available through the existing `GET /search/`, `GET /catalogue/`, and category catalogue URLs. The query parameter is `sort_by`; accepted values remain `relevancy`, `rating`, `newest`, `price-desc`, `price-asc`, `title-asc`, and `title-desc`. No new response text or public method is introduced. Search and catalogue requests continue to return their existing HTML responses and status codes.

## Out of scope
Do not add sort choices, alter facet behavior, change relevance ranking, modify pagination size, change invalid-parameter handling, or add database fields, models, migrations, dependencies, or configuration.
