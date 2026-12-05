# Task gallery

*Snapshot of the gallery on 5 Dec 2026, before these packages moved here from `output/`. Each task links to its evidence card.*

## Accepted tasks

| Task | Repository | What it asks for | Reference | New tests | Wrong versions caught | Requirements covered | Cost |
|---|---|---|---|---|---|---|---|
| [Accept labelled voucher codes](tasks/django-oscar-accept-labelled-voucher-codes/CARD.md) | django-oscar | Shoppers sometimes copy a voucher together with its “Voucher:” label from a promotion. | 1 file(s), +15 −7 | 21 | 22 of 23 | 5 of 6 | $0.13 |
| [Preferred default shipping methods](tasks/django-oscar-preferred-default-shipping-methods/CARD.md) | django-oscar | A storefront integrating Oscar needs to nominate preferred shipping methods for a basket estimate while still falling back safely when a pr… | 1 file(s), +20 −2 | 64 | 37 of 37 | 7 of 8 | $0.16 |
| [Minimal responses for write requests](tasks/express-minimal-responses-for-write-requests/CARD.md) | express | API clients sometimes need only confirmation that a write succeeded, not the representation returned by the route. | 1 file(s), +21 −0 | 65 | 34 of 34 | 7 of 7 | $0.11 |
| [Opt-in JSON hijacking prefix](tasks/express-opt-in-json-hijacking-prefix/CARD.md) | express | Application developers serving sensitive JSON need an opt-in way to make responses unsuitable for direct execution as JavaScript while keep… | 1 file(s), +4 −0 | 23 | 23 of 23 | 6 of 7 | $0.12 |
| [Strict JSONP callback names](tasks/express-strict-jsonp-callback-names/CARD.md) | express | Applications using JSONP need a way to avoid silently rewriting malformed callback names into different JavaScript expressions. | 1 file(s), +6 −0 | 21 | 22 of 23 | 5 of 6 | $0.13 |
| [Post body character limit](tasks/flaskr-post-body-character-limit/CARD.md) | flaskr | Authors need a clear, consistent size limit for post bodies so unusually large submissions cannot overwhelm the blog page. | 1 file(s), +6 −2 | 25 | 32 of 32 | 6 of 7 | $0.06 |
| [Keep control characters out of pet names](tasks/spring-petclinic-keep-control-characters-out-of-pet-names/CARD.md) | spring-petclinic | Clinic staff need pet names to display consistently on forms and owner records. | 1 file(s), +3 −0 | 234 | 24 of 24 | 6 of 6 | $0.12 |
| [Prevent duplicate visit bookings](tasks/spring-petclinic-prevent-duplicate-visit-bookings/CARD.md) | spring-petclinic | Owners need to avoid accidentally booking the same pet twice on the same day, so the visit form should warn them before saving a conflictin… | 1 file(s), +8 −0 | 36 | 25 of 25 | 5 of 5 | $0.15 |

## Funnel

11 candidates generated, **8 accepted** (73%).

| Stopped at | Candidates |
|---|---|
| three-state check | 3 |
| accepted | 8 |

| Repository | Candidates | Accepted |
|---|---|---|
| django-oscar | 3 | 2 |
| express | 3 | 3 |
| flaskr | 3 | 1 |
| spring-petclinic | 2 | 2 |

- All model spend so far, smoke tests, rejected candidates and re-checks included: **$1.14**, or **$0.14 per accepted task**.
- Median time to generate and check one candidate: 5 minutes (range 2 to 22); a re-check with the grid adds more.

## Rejected candidates

| Candidate | Repository | Stopped at | Why |
|---|---|---|---|
| [Stable search ordering](rejected/django-oscar-stable-search-ordering/) | django-oscar | three-state check | no new test fails without the feature; 2 new test(s) do not pass with the reference solution (repair rounds changed nothing) |
| [Add a personal post archive](rejected/flaskr-add-a-personal-post-archive/) | flaskr | three-state check | 1 existing test(s) stop passing (repair rounds changed nothing) |
| [Sort posts by date or title](rejected/flaskr-sort-posts-by-date-or-title/) | flaskr | three-state check | 11 new test(s) do not pass with the reference solution (the repair round changed nothing) |
