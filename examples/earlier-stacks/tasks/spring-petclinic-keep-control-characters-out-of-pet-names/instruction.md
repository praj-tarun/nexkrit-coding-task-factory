# Keep control characters out of pet names

Clinic staff need pet names to display consistently on forms and owner records. Reject invisible control characters in names rather than saving names that can break the layout or be hard to recognize.

## Requirements
1. For both pet creation and editing, reject a nonblank name containing any Unicode control character in the inclusive ranges U+0000–U+001F or U+007F–U+009F. These ranges cover the standard C0 and C1 controls, including tabs and line breaks. Examine the submitted name without trimming or normalizing it, regardless of where the control occurs.
2. Report one `name` field error with code `petNameControl` and default message `Pet name must not contain control characters`, even if the name contains several control characters. An invalid submission returns HTTP 200 and the pet form; it must not be saved.
3. Unchanged: a null, empty, or whitespace-only name gets the existing `required` error instead of the new error, including when its whitespace contains a control character. Use the existing `StringUtils.hasText` definition of blank.
4. Unchanged: a name longer than 30 UTF-16 code units gets the existing `size` error instead of the new error, even if it also contains a control character. The existing limit of 30 is retained for compatibility; exactly 30 is within the limit.
5. Names without characters in the specified control ranges are not rejected by this rule. In particular, ordinary spaces, punctuation, accented letters and supplementary Unicode characters remain eligible; preserve the original name rather than trimming or changing it.
6. Existing type, birth-date and duplicate-name checks still run independently. If another field is invalid, retain its existing errors alongside the new name error. If the submitted name also matches another pet under the existing duplicate-name check, retain both the new error and the existing `duplicate` name error, in that order.

## Interface
The existing pet forms submit `name`, `birthDate` and `type` to `POST /owners/{ownerId}/pets/new` and `POST /owners/{ownerId}/pets/{petId}/edit`. Errors are attached to model attribute `pet`; the form view is `pets/createOrUpdatePetForm`. `PetValidator.validate(Object obj, Errors errors)` also exposes the name validation through Spring `Errors` for `Pet` instances, including subclasses. The new field error code is `petNameControl`; its user-visible text is `Pet name must not contain control characters`.

## Out of scope
Do not clean up existing records, change owner names, change the database schema or data files, or add dependencies. Do not change the existing length, duplicate, type or birth-date rules.
