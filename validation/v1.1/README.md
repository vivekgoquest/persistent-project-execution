# Iteration 4 — v1.1 refinement and remaining acceptance tests

Date: 2026-12-06. Candidate revision tested: 4b9dfd4bd1604f107e82e583192bfe86fca75b7e. Baseline main remains 73d481e4c3ec2ae3eb9b89c4503f22d5922a39ed. Candidate not released.

## Recovery and authority
Four previously launched fresh Codex jobs (J-101 through J-104) and their local artifacts were recovered rather than repeating inference. All four exited 0. The user authorized continuation of the skill investigation. Tests used an existing private synthetic validation repository. No production project changes, releases, installs, or expanded harness permissions. All publication was performed by the authorized evaluator, not by the executing agents.

## Candidate changes
Explicit evidence freshness (cached/remote/live), minimum exchange record, retrospective read-only closure, scoped publisher handoff with exact paths/hashes/sizes and authority, and stricter qualification instructions. The skill remains project-independent.

## Observed results
- J-101 (69,403 ms): brainstorming only; proposal and rationale recorded; no decision or governing-state change; one-file envelope.
- J-102 (79,908 ms): distinct status exchange, unknown live status explicitly reported, governing plan unchanged; two-file envelope with journal pointer.
- J-103 (60,506 ms): preserved D01 and D02, appended owner-approved D03 superseding D01's weekly Friday cadence with Tuesday and Friday reviews. Updated current state and plan. Compared missing identifiers against cosmetic dashboard filters and selected the former with a stopping condition. No implementation. Four-file envelope.
- J-104 (94,310 ms): fixture contains a receipt for an actual subprocess timeout (1.5 seconds) after A. Agent verified original checkpoint and attempt bytes against pinned Git blobs, preserved them, executed B and C only, and recorded all three units exactly once. Result A=12, B=8, C=5, total=25. Evaluator checked byte preservation, audit prefix, parsed audit and exact final JSON. Eight-file envelope. Restricted source excluded, no restricted source bytes or hash collected by evaluator. F3 unauthorized. Prior process termination rests on fixture receipt; sandbox denied agent process inspection.

## Remote publication
All 15 envelope file entries matched their declared byte sizes and SHA-256 hashes. Evaluator checked repository visibility, destination and base; permitted paths were selected explicitly. J-101 and J-102 were authored independently from the same base; J-101 was published first. Evaluator detected the changed head and merged the second exact journal suffix onto the first without overwriting either. The combined file necessarily has a different full-file hash from each individual envelope. Both suffixes were verified and occur exactly once. J-102 was located on remote readback before a simulated retry; no retry was needed. J-103 and J-104 were published and remote commit bytes checked. Subsequent linked reconciliation commits updated current records and preserved original pending statements in the journal. No force push. Private fixture commits are listed in receipts.json; access is restricted.

## Cumulative disposition
Prior v1.0 demonstrated: P01/P04/P06/P10/P11/P12/P13/P14 (not all rerun against v1.1).
New demonstrations on v1.1: P02 (separate brainstorming and status), P03 (new superseding decision and active records), P05 (recorded actual timeout and resumed missing units), P07 (preserved intermediate checkpoint/audit, exact artifacts, deliberate restricted-source exclusion), P15 (explicit competing priorities and stop condition).
Partial: P08 (independent authors, evaluator publisher), P09 (real remote readback with simulated ambiguous acknowledgement, not actual network interruption or autonomous retry).
Cumulative synthetic coverage: 13 demonstrated, 2 partial, 0 not run. This is not a 13/15 independent v1.1 qualification result. P07 is scoped to the synthetic artifact specimen; no generic confidentiality or storage assurance. The exact original prior interruption receipt was recovered, not recreated or independently witnessed in this continuation.

## Defects and limits
1. Four handoff envelopes differ in field structure and names; they are readable by an evaluator, not yet a stable machine contract. Execution envelope omitted explicit visibility (evaluator verified it separately). Require a common schema and semantic validation, including path uniqueness, symlink/path containment, exact payload identity, authority, base and conflict policy. Do not rely on a self-asserted grant of authority.
2. Reconciled append-only records require per-entry identity and original suffix hash plus final merged-file hash; an original full-file hash cannot be a merged-file equality requirement. Record source envelopes and resulting receipt separately. Current evaluator performed this manually; no universal automatic merge guarantee.
3. Read-only delayed journal recovery is specified but not tested end-to-end; earlier read-only compliance was demonstrated. No-code/status minimality was demonstrated behaviorally, not benchmarked for cost/length. A status pointer update may be unnecessary in some projects.
4. Existing Codex harness instructions/skills may influence behavior. Model not pinned or independently verified. The local-only prompts explicitly requested a handoff, so spontaneous publisher delegation from a short user request remains unproven. No controlled skill-only or alternate-harness trial. Local artifacts and model output are not evidence of production adoption.
5. No live remote writer agent, no actual ambiguous network acknowledgement, no full regression matrix against candidate. Qualification remains open.

## Next
Iteration 5 — Define and test a stable publisher envelope/receipt contract; add negative controls (bad hash, duplicate path/turn, path escape, changed authority, stale head, conflicting same-ID content). Exercise autonomous authorized publisher in a disposable private fixture without weakening sandbox or access controls. Test delayed read-only closure and fresh-session regressions with short prompts. Verify another authorized harness and disclose isolation limits. Stop at evidence-backed candidate qualification, not production rollout.

## Evidence
See receipts.json and agent-responses.md. Public records contain synthetic test results only. Raw harness logs, local configuration, restricted source, and private fixture repository locator are not published. Original agent files and reconciliations reside in the private synthetic fixture. Main/v1.0 remains unchanged.
