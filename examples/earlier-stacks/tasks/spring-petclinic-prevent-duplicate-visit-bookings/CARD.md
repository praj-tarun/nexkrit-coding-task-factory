# Prevent duplicate visit bookings

*Evidence card for `spring-petclinic-prevent-duplicate-visit-bookings`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [spring-projects/spring-petclinic](https://github.com/spring-projects/spring-petclinic/tree/500158f732419217507c7656904b8e6aa1bcc0d6) at `500158f73241` (Java, Spring Boot, Maven) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.150** over 2 run(s), 4.2 min of model time |
| Container time | 32.2 min |

## The task

> Owners need to avoid accidentally booking the same pet twice on the same day, so the visit form should warn them before saving a conflicting booking.

5 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 8 lines added and 0 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/main/java/org/springframework/samples/petclinic/owner/VisitController.java`

## The tests

36 new tests in 3 new file(s) ([tests.diff](tests/tests.diff)):

- `src/test/java/org/springframework/samples/petclinic/owner/DuplicateVisitAdditionalCasesTests.java`
- `src/test/java/org/springframework/samples/petclinic/owner/DuplicateVisitBookingTests.java`
- `src/test/java/org/springframework/samples/petclinic/owner/TomorrowDuplicateVisitTests.java`

| | |
|---|---|
| Fail without the feature, pass with it | **17** (17 failed); failed in each of 3 runs |
| Stub control | not run: the reference changes no Python file; the stub is only built for Python so far |
| Pass either way (guard tests: they pin down behaviour that must not change) | 19 |
| Existing tests that keep passing | **77** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 0 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 25 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 19 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 18 s |

Warnings recorded by the check:

- only 17 of 36 new tests depend on the feature

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **25 of 25** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 (before strengthening: 8) | 0 | 0 |
| Reference with one small change to an added line | 5 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| A saved visit on the same date with a different description does not prevent a duplicate booking. | 1 | caught by `conflictingDateAndInvalidDescriptionBothProduceFieldErrors` |
| A saved visit on the same month and day in a different year incorrectly prevents a booking. | 1 | caught by `sameMonthAndDayInDifferentYearDoesNotConflict` |
| A new visit with no saved visits is incorrectly reported as a duplicate. | 2 | caught by `adjacentDatesDoNotConflict` |
| A saved visit with ID zero on the submitted date does not cause a conflict. | 2 | caught by `nonNullNegativeIdMeansSavedVisitConflicts` |
| A conflicting booking receives the wrong duplicate date error code. | 3 | caught by `conflictingDateAndInvalidDescriptionBothProduceFieldErrors` |
| A conflicting booking displays a different message next to Date. | 3 | caught by `conflictingDateAndInvalidDescriptionBothProduceFieldErrors` |
| A conflicting booking with no other validation errors is saved despite returning the form with a duplicate error. | 3 | caught by `duplicateForPetWithIdThreeConflicts` |
| A visit dated today that matches a saved visit receives a duplicate error in addition to the existing date error. | 4 | caught by `todayAndPastUseExistingDateValidationNotDuplicateValidation` |
| A conflicting date submitted with an invalid description returns the description error but omits the duplicate date error. | 5 | caught by `conflictingDateAndInvalidDescriptionBothProduceFieldErrors` |
| A successful booking redirects without the required booking confirmation flash message. | 5 | caught by `adjacentDatesDoNotConflict` |
| A duplicate booking two days from today is accepted instead of rejected. | 1 | caught by `duplicateTwoDaysFromTodayConflicts` |
| A duplicate booking more than a year in the future is accepted instead of rejected. | 1 | caught by `duplicateMoreThanOneYearFromTodayConflicts` |
| A visit with ID zero on the submitted future date is ignored instead of causing a conflict. | 2 | caught by `nonNullZeroIdMeansSavedVisitConflicts` |
| A visit with a negative ID on the submitted future date is ignored instead of causing a conflict. | 2 | caught by `nonNullNegativeIdMeansSavedVisitConflicts` |
| A duplicate booking for a pet with ID 3 is accepted instead of rejected. | 1 | caught by `duplicateForPetWithIdThreeConflicts` |
| A duplicate booking whose saved description is checkup is accepted instead of rejected. | 1 | caught by `savedDescriptionCheckupDoesNotPreventConflict` |
| A duplicate booking whose submitted description is checkup is accepted instead of rejected. | 1 | caught by `submittedDescriptionCheckupDoesNotPreventConflict` |
| A duplicate booking on the same date as a saved visit with ID 100 is accepted instead of rejected. | 1 | caught by `savedVisitWithIdOneHundredConflicts` |
| A saved visit with a null description on the submitted date is ignored instead of causing a conflict. | 2 | caught by `savedVisitWithNullDescriptionConflicts` |
| A duplicate booking thirty days from today is accepted instead of rejected. | 1 | caught by `duplicateThirtyDaysFromTodayConflicts` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **5 of 5** requirements covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | On submission of the existing new-visit form, reject a future visit date when the selected pet already has a… | 9 of 9 caught | `conflictingDateAndInvalidDescriptionBothProduceFieldErrors` and 8 more | covered |
| 2 | A saved visit means a visit in the selected pet's `Pet.getVisits()` collection whose `getId()` is non-null. I… | 5 of 5 caught | `adjacentDatesDoNotConflict` and 7 more | covered |
| 3 | For a conflict, add a `visit` field error on `date` with error code `duplicate.visitDate` and default message… | 3 of 3 caught | `conflictingDateAndInvalidDescriptionBothProduceFieldErrors` and 5 more | covered |
| 4 | Check for a conflict only when the submitted date bound successfully, is non-null, and is strictly after `Loc… | 1 of 1 caught | `todayAndPastUseExistingDateValidationNotDuplicateValidation` and 2 more | covered |
| 5 | If another field is invalid as well as the date conflicting, report both the existing field error and the dup… | 2 of 2 caught | `adjacentDatesDoNotConflict` and 7 more | covered |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/spring-petclinic.toml
task-factory validate output/tasks/spring-petclinic-prevent-duplicate-visit-bookings --recipe recipes/spring-petclinic.toml
```

Environment: image built from `maven:3.9-eclipse-temurin-25`, network `none`. New tests: `mvn -o -Dspring-javaformat.skip=true -Dcheckstyle.skip=true test -Dtest=DuplicateVisitAdditionalCasesTests,DuplicateVisitBookingTests,TomorrowDuplicateVisitTes…`. Whole suite: `mvn -o -Dspring-javaformat.skip=true -Dcheckstyle.skip=true test`.
