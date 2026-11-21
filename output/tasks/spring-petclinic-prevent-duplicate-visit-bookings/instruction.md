# Prevent duplicate visit bookings

Owners need to avoid accidentally booking the same pet twice on the same day, so the visit form should warn them before saving a conflicting booking.

## Requirements
1. On submission of the existing new-visit form, reject a future visit date when the selected pet already has a saved visit on that same calendar date. One booking per pet per calendar day prevents accidental duplicates without restricting bookings for other pets. Compare dates as `LocalDate` values, without time or timezone conversion; descriptions do not affect the comparison.
2. A saved visit means a visit in the selected pet's `Pet.getVisits()` collection whose `getId()` is non-null. Ignore visits with null IDs, including the new visit currently being submitted; ignore saved visits whose date is null. An empty collection therefore cannot cause a conflict. Visits belonging to other pets, even of the same owner, do not cause a conflict.
3. For a conflict, add a `visit` field error on `date` with error code `duplicate.visitDate` and default message `This pet already has a visit on this date`. Return HTTP 200 and view `pets/createOrUpdateVisitForm`, display that exact message next to Date, and do not call `OwnerRepository.save` or persist the submitted visit.
4. Check for a conflict only when the submitted date bound successfully, is non-null, and is strictly after `LocalDate.now()` on the server. A malformed or empty date must not produce the duplicate error. Unchanged: existing binding and date-validation behavior applies to those inputs and to today or earlier, including the existing `typeMismatch.visitDate` error for a non-null date that is not in the future.
5. If another field is invalid as well as the date conflicting, report both the existing field error and the duplicate date error in the same response; do not save. If there is no conflict, existing validation and successful booking behavior remain unchanged, including the redirect and flash message.

## Interface
The existing form is reached by GET and submitted by POST at `/owners/{ownerId}/pets/{petId}/visits/new`; its fields are `date` in `yyyy-MM-dd` format and `description`. The response model attribute is `visit`; successful submission redirects to `/owners/{ownerId}` with flash attribute `message` set to `Your visit has been booked`.

## Out of scope
Do not change the database schema or seed data, add dependencies, change other booking entry points, or implement concurrency guarantees for simultaneous submissions.
