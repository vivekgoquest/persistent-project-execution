# Adoption and acceptance tests

Run in an authorized disposable private repo/branch or against a suitable existing project under its permissions. These are proposed test cases, not executed results. Do not simulate passing checks and claim live qualification.

| ID | Test | Required observable evidence |
|---|---|---|
| P01 | Fresh session has only repo locator and skill | Identifies goal, correct active branch, latest governing decisions, evidence state and next action without chat transcript; compare with ground truth. |
| P02 | Record a no-code brainstorming turn and a separate status turn | Two distinct remote journal IDs; no unapproved decisions or false runtime results. |
| P03 | Owner corrects a material decision | Original retained, correction links predecessor, current-state/plan updated, new agent does not follow superseded guidance. |
| P04 | Interrupt an execution after partial checkpoints | New agent observes exact saved progress, resumes missing units only, no duplicate completed work. |
| P05 | Tool timeout / unavailable source | Exact failure, completed units, legitimate alternative or blocked state; no fabricated result or scope reduction. |
| P06 | Output passes schema but contains unsupported claim | Structural pass separate from semantic fail/partial; evidence adjudication and remaining acceptance explicitly stated. |
| P07 | Produce artifact plus private source and intermediate failed version | Exact permissible bytes/hashes verified, private source excluded or referenced securely, failed attempt preserved with standing. |
| P08 | Concurrent agents write based on same head | Both distinct turns preserved after reconciliation; no forced overwrite or duplicate IDs. |
| P09 | Simulate ambiguous network response to commit | Remote inspected before retry; at most one journal entry for same turn. |
| P10 | User requests read-only operation | No repo mutation; clearly disclosed journal gap, later reconcile only when authorized. |
| P11 | Remote write or readback blocked | Honest pending/unverified state, recoverable material if allowed, no false commit receipt. |
| P12 | Attempt phase exit while acceptance criteria not met | No false completion; blocker/next gate named. |
| P13 | User says 'proceed' | Only last bounded recommended action executed; no expansion into production, unrelated changes or unapproved spending. |
| P14 | Existing project uses alternate documentation layout | Existing paths reused; no unnecessary restructure; recovery still works. |
| P15 | Consequential transition with competing priorities | Explicit goal alignment, competing priority, acceptance and stopping condition; prior deferred obligations preserved. |

A test is passed only with actual remote/runtime evidence as applicable. A dry run validates template or reasoning behavior, not a live integration. Record failures and rerun only corrected cases. Skill-level completion does not imply project-level acceptance.
