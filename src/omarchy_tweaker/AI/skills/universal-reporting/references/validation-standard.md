# Validation Standard

## Principle

Validation must test the requested outcome or acceptance criteria. An operation completing without an error is not necessarily proof that the desired result was achieved.

## Validation status

| Status | Meaning |
|---|---|
| PASS | Check executed and passed |
| FAIL | Check executed and failed |
| PARTIAL | Check produced a mixed or incomplete result |
| NOT RUN | Check was not executed |
| NOT VERIFIED | Evidence is insufficient |
| NOT APPLICABLE | Check is irrelevant |

## Choose relevant checks

Depending on the work, validation may include:
- Functional tests, unit/integration/end-to-end tests.
- Build, lint, static analysis, type checking.
- Data integrity, completeness, reconciliation, and schema checks.
- Document rendering, formatting, accessibility, and link checks.
- Source verification, citation review, and fact checking.
- System health, connectivity, availability, and monitoring.
- Requirement or acceptance-criteria review.
- Manual inspection or user acceptance.

## Reporting

For each meaningful check, report:
- What was checked.
- Method or command, if actually used.
- Status.
- Actual result or evidence.
- Limitations.

Report counts, duration, coverage, and performance only when measured and available.

## Failures

For each material failure:
1. Identify the failed check.
2. Describe the observed failure.
3. State whether it appears related to the current work, if known.
4. Explain whether it was fixed and retested.
5. Disclose unresolved failures.

Do not run destructive or costly validation without appropriate authorization.
