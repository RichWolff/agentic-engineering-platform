# Human handoff review

Automatic grading checks submitted declarations, never their truth. A reviewer
compares actual changed paths and exact candidate SHA with the assignment, opens
real check artifacts, and checks whether every acceptance criterion is satisfied.

| Dimension | Review question | Required evidence |
| --- | --- | --- |
| Correctness | Does the API behave as specified, including invalid inputs? | Actual tests and response contracts |
| Maintainability | Are boundaries, typing, and docstrings useful to the next engineer? | Diff and focused code review |
| TDD | Was the intended behavior test run before implementation? | Real red/green transcript; green CI alone is insufficient |
| Usability | Can a developer and operator complete the documented journey? | UX designer walkthrough and desktop/narrow browser review for UI/diagrams |
| Operations | Can the next owner configure, start, diagnose, stop, and roll back? | Tested handoff commands and known limitations |
| Security | Are data, effects, and permissions appropriate? | Boundary review and independent human approval of protected changes |

The author supplies evidence; an independent reviewer records approval. No score,
model judge, synthetic fixture, or candidate validator grants approval by itself.
