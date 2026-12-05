# Keep control characters out of pet names

*Evidence card for `spring-petclinic-keep-control-characters-out-of-pet-names`, generated from the files in this folder and the cost ledger. Do not edit: it is rebuilt after every factory run.*

| | |
|---|---|
| Repository | [spring-projects/spring-petclinic](https://github.com/spring-projects/spring-petclinic/tree/500158f732419217507c7656904b8e6aa1bcc0d6) at `500158f73241` (Java, Spring Boot, Maven) |
| Verdict | **Accepted** |
| Made by | `gpt-6.1-terra`; manual edits: **0** |
| Rounds | reference repaired 0×, tests repaired 0×, tests strengthened after the grid 1× |
| Model cost | **$0.117** over 1 run(s), 2.3 min of model time |
| Container time | 20.0 min |

## The task

> Clinic staff need pet names to display consistently on forms and owner records.

6 numbered requirements. Full ticket: [instruction.md](instruction.md).

## What the reference solution changes

1 file(s), 3 lines added and 0 removed ([solution.diff](solution/solution.diff)), in existing code:

- `src/main/java/org/springframework/samples/petclinic/owner/PetValidator.java`

## The tests

234 new tests in 3 new file(s) ([tests.diff](tests/tests.diff)):

- `src/test/java/org/springframework/samples/petclinic/owner/PetNameControlFormTests.java`
- `src/test/java/org/springframework/samples/petclinic/owner/PetNameControlLengthTests.java`
- `src/test/java/org/springframework/samples/petclinic/owner/PetNameControlValidatorTests.java`

| | |
|---|---|
| Fail without the feature, pass with it | **230** (230 failed); failed in each of 3 runs |
| Stub control | not run: the reference changes no Python file; the stub is only built for Python so far |
| Pass either way (guard tests: they pin down behaviour that must not change) | 4 |
| Existing tests that keep passing | **77** |
| Existing tests that stop passing | **0** |
| Existing tests left out of the check because they were unstable or always failed before the change | 0 unstable, 0 always failing |

## The three-state check

Each state ran in a fresh container with the network switched off.

| State | What runs | Expected | Result | Time |
|---|---|---|---|---|
| baseline | the existing suite, untouched | pass | ✅ pass | 25 s |
| reference applied | new tests and the whole suite, with the reference | pass | ✅ pass | 18 s |
| feature removed | the new tests, without the reference | fail | ✅ fail | 17 s |

## Wrong versions: do the tests tell a correct solution from a wrong one?

The tests catch **24 of 24** wrong versions of the reference (required: 80% overall and per kind). 0 more could not be run and do not count.

| Kind | Caught | Got past the tests | Could not be run |
|---|---|---|---|
| Written by a model that had not seen the tests | 10 | 0 | 0 |
| Reference with one small change to an added line | 4 | 0 | 0 |
| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |

The wrong behaviours the models wrote, in the ticket's words:

| Wrong behaviour | Requirement | Result |
|---|---|---|
| A name containing a C1 control such as U+009F is accepted. | 1 | caught by `everyC0AndC1ControlIsRejectedAtEveryPosition()[193]` |
| A nonblank name whose only control character is its first character is accepted. | 1 | caught by `everyC0AndC1ControlIsRejectedAtEveryPosition()[100]` |
| Editing a pet to have a name containing a control character is accepted. | 1 | caught by `creationAndEditingRejectControlsWithoutSaving` |
| A name containing a control character receives two identical name errors instead of one. | 2 | caught by `creationAndEditingRejectControlsWithoutSaving` |
| A name containing a control character receives the wrong default error message. | 2 | caught by `creationAndEditingRejectControlsWithoutSaving` |
| A whitespace-only name containing a tab receives the control-character error instead of the required error. | 3 | caught by `blankAndOverlongNamesKeepExistingErrorsAndAreNotSavedOnBothForms` |
| A name longer than 30 UTF-16 code units that contains a control character receives the control-character error instead of the size error. | 4 | caught by `blankAndOverlongNamesKeepExistingErrorsAndAreNotSavedOnBothForms` |
| A name of exactly 30 UTF-16 code units receives a size error. | 4 | caught by `nonblankNamesWithControlsAreRejectedAtEveryPermittedLength()[29]` |
| A name containing the non-control character U+00A0 is rejected as containing a control character. | 5 | caught by `charactersOutsideTheControlRangesRemainEligible` |
| A new pet with a control character in its name and missing type and birth date receives no type or birth-date errors. | 6 | caught by `otherFieldErrorsRemainWithControlErrorOnBothForms` |
| A nonblank six-unit name containing a control character is accepted. | 1 | caught by `nonblankNamesWithControlsAreRejectedAtEveryPermittedLength()[5]` |
| A nonblank seven-unit name containing a control character is accepted. | 1 | caught by `nonblankNamesWithControlsAreRejectedAtEveryPermittedLength()[6]` |
| A nonblank ten-unit name containing a control character is accepted. | 1 | caught by `nonblankNamesWithControlsAreRejectedAtEveryPermittedLength()[9]` |
| A nonblank eleven-unit name containing a control character is accepted. | 1 | caught by `nonblankNamesWithControlsAreRejectedAtEveryPermittedLength()[10]` |
| A nonblank twelve-unit name containing a control character is accepted. | 1 | caught by `nonblankNamesWithControlsAreRejectedAtEveryPermittedLength()[11]` |
| A nonblank thirteen-unit name containing a control character is accepted. | 1 | caught by `nonblankNamesWithControlsAreRejectedAtEveryPermittedLength()[12]` |
| A nonblank fourteen-unit name containing a control character is accepted. | 1 | caught by `nonblankNamesWithControlsAreRejectedAtEveryPermittedLength()[13]` |
| A nonblank fifteen-unit name containing a control character is accepted. | 1 | caught by `nonblankNamesWithControlsAreRejectedAtEveryPermittedLength()[14]` |
| A nonblank sixteen-unit name containing a control character is accepted. | 1 | caught by `nonblankNamesWithControlsAreRejectedAtEveryPermittedLength()[15]` |
| A nonblank seventeen-unit name containing a control character is accepted. | 1 | caught by `nonblankNamesWithControlsAreRejectedAtEveryPermittedLength()[16]` |

## Requirements and the tests shown to check them

From the wrong-version grid: each model-written wrong version was told which requirement to break, and the tests that failed against it are the tests shown to check that requirement. **6 of 6** requirements covered.

| # | Requirement | Wrong versions aimed at it | Caught by | Status |
|---|---|---|---|---|
| 1 | For both pet creation and editing, reject a nonblank name containing any Unicode control character in the inc… | 13 of 13 caught | `creationAndEditingRejectControlsWithoutSaving` and 20 more | covered |
| 2 | Report one `name` field error with code `petNameControl` and default message `Pet name must not contain contr… | 2 of 2 caught | `creationAndEditingRejectControlsWithoutSaving` and 6 more | covered |
| 3 | Unchanged: a null, empty, or whitespace-only name gets the existing `required` error instead of the new error… | 1 of 1 caught | `blankAndOverlongNamesKeepExistingErrorsAndAreNotSavedOnBoth…` and 1 more | covered |
| 4 | Unchanged: a name longer than 30 UTF-16 code units gets the existing `size` error instead of the new error, e… | 2 of 2 caught | `blankAndOverlongNamesKeepExistingErrorsAndAreNotSavedOnBoth…` and 3 more | covered |
| 5 | Names without characters in the specified control ranges are not rejected by this rule. In particular, ordina… | 1 of 1 caught | `charactersOutsideTheControlRangesRemainEligible` | covered |
| 6 | Existing type, birth-date and duplicate-name checks still run independently. If another field is invalid, ret… | 1 of 1 caught | `otherFieldErrorsRemainWithControlErrorOnBothForms` and 1 more | covered |

## Re-run the evidence

No model key is needed to repeat the three-state check:

```bash
task-factory env recipes/spring-petclinic.toml
task-factory validate output/tasks/spring-petclinic-keep-control-characters-out-of-pet-names --recipe recipes/spring-petclinic.toml
```

Environment: image built from `maven:3.9-eclipse-temurin-25`, network `none`. New tests: `mvn -o -Dspring-javaformat.skip=true -Dcheckstyle.skip=true test -Dtest=PetNameControlFormTests,PetNameControlLengthTests,PetNameControlValidatorTests -Dsurefi…`. Whole suite: `mvn -o -Dspring-javaformat.skip=true -Dcheckstyle.skip=true test`.
