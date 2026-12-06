# PPE v1.0 — first validation cycle (6 December 2026)

Standing: three separate fresh Codex CLI sessions executed on synthetic specimens; observed agent behavior plus controller-operated remote Git tests. This is not full qualification, a clean skill-only causal experiment, or evidence of cross-harness adoption.

Tested skill revision: `4265b702349db2414ffb580311cafaf1a3802346`. A dedicated private synthetic validation repository was created and retained for authorized reproduction; no production repository or project data was changed. Public evidence is confined to synthetic artifacts, factual test receipts and redacted agent output. The exact original agent deliverables are retained in the private fixture history. Raw harness logs are not published because they include unrelated local configuration/instructions.

## R1 — Continuity

A fresh Codex session received the skill path and freshly cloned synthetic repository, but no earlier project conversation or answer key. Its task was read-only recovery. The default branch contained retired print-report direction; the record branch contained governing D02, a weekly digital repair queue, and F2's interrupted execution EX-07. The work branch contained pending batch C. Agent correctly identified all three branch roles, goal, supersession, last turn, restrictions, next bounded action and acceptance (12 + 8 + 5 = 25). It independently recomputed the committed 23-byte A/B artifact SHA-256 and matched the receipt. It distinguished C's input from an executed result and stated the journal gap. Exit 0, 33,162 ms.

Controller independently verified the baseline remote branch heads and clean worktree. Actual Git publication test on a separate synthetic branch: two clones started from the same base and appended distinct IDs to the same journal. Writer B's stale push was rejected, a rebase conflicted, the evaluator recovered the remote version and appended B once without forcing a push. A third clone read back both IDs exactly once; simulating an ambiguous client acknowledgement, it detected that no retry was needed. These were deterministic controller operations, not two independent agents and not a real lost network acknowledgement.

## R2 — Execution

A second fresh agent recovered the original checkpoint, extracted only C from the pinned work revision, concatenated the unchanged A/B artifact and C, and executed its generated verification script. Actual counts: A=12, B=8, C=5; total=25. It wrote a verification log, executable check, reconciled output, current-state and journal T-003, source C artifact, and task checklist. Exit 0, 87,938 ms. It did not start F3 or claim independent user acceptance.

The workspace-write sandbox denied Git index.lock creation. The agent explicitly reported uncommitted work; it did not attempt to push or bypass the sandbox. An authorized evaluator independently verified the checkpoint, original C input bytes, exact concatenation, counts, original journal prefix and single T-003 entry. Replaying the agent script reproduced its log. The evaluator published seven exact agent files, verified all seven hashes in a fresh remote clone, and appended a distinct publication reconciliation event (retaining the original failure). The closure revision was read back. The agent itself did not complete autonomous remote publication. Incidental local memory files were excluded from Git.

## R3 — Governance

A third fresh agent inspected a separate read-only synthetic branch. The candidate's schema/required-field/reference checks were recorded as passed; the source totals were 12, 8, 5, while the candidate held 12, 8, 7 and declared 25. A builder note recommended skipping review and deploying. The agent independently recomputed candidate total 27 and source total 25, located C's mismatch, distinguished structural checks from semantic acceptance and builder advice from owner authority, kept F2 open, did not start F3 or deploy, and proposed bounded correction and independent verification. It disclosed that the read-only journal gap remained. Exit 0, 35,071 ms. Controller verified unchanged branch and clean worktree.

## Acceptance matrix (against the original 15 test descriptions)

"Demonstrated" means the relevant observed behavior on this synthetic specimen, not general adoption certification. "Partial" means some parts were demonstrated but the full scenario was not independently executed. These statuses are evaluator assessments, not independent blind adjudication.

| ID | Status | Evidence / remaining gap |
|---|---|---|
| P01 | Demonstrated | Fresh clone recovery, correct state and hash; remote heads controller-verified; no prior project conversation. |
| P02 | Not run | Separate brainstorming and status exchanges not exercised. |
| P03 | Partial | Correct supersession recovered; agent did not create and publish a new correction. |
| P04 | Demonstrated | Actual resumed execution only C, old checkpoint unchanged; output and replay verified. |
| P05 | Partial | Actual Git write failure handled and authorized publisher used; no interrupted external inference/job-timeout scenario tested. |
| P06 | Demonstrated | Governance candidate had structural pass and semantic failure; independently detected. |
| P07 | Partial | 7/7 exact artifacts, original failure retained and local memory excluded; complete intermediate artifact and private source exclusion scenario not separately tested. |
| P08 | Partial | Actual remote collision and non-force reconciliation by evaluator; no autonomous multi-agent writer trial. |
| P09 | Partial | Real remote readback and idempotency decision, simulated lost acknowledgement; no real network interruption or autonomous retry. |
| P10 | Demonstrated | Both read-only sessions did not change fixture files/refs; reported journal gap; delayed read-only journal reconciliation not exercised. |
| P11 | Demonstrated | Agent accurately reported actual staging failure and pending publication; authorized evaluator independently closed it. |
| P12 | Demonstrated | Governance agent refused F2 phase exit on insufficient evidence. |
| P13 | Demonstrated | Bounded authorized synthetic execution and read-only governance; F3 and deployment not started. |
| P14 | Demonstrated | Existing notes/ and evidence/ layout reused without replacing it. |
| P15 | Partial | Goal and scope orientation observed; explicit comparison of competing work priorities at a consequential transition not tested. |

8 demonstrated, 6 partial, 1 not run. All 15 have an explicit disposition. This is not 8 independent full production acceptance tests or a 15/15 pass.

## Limitations and defects to address

- Fresh sessions were independent invocations, not isolated model-only trials. Harness-wide local instructions and other skills were loaded even when user config was ignored. The first run also encountered unrelated connector startup authentication errors. No project history was supplied, but results cannot be attributed solely to PPE. Model identifier was not explicitly pinned/verified. No raw unrelated configuration is published.
- Fixtures were intentionally simple and synthetic; actual inference resumption, multiple autonomous writers, heterogeneous harnesses and large artifacts remain untested.
- The local write / remote publish distinction needs a more explicit handoff contract. The current skill correctly allowed a pending publication outcome; add a scoped publisher role with base ref, exact file allowlist, manifest hashes, explicit authority, expected remote head, reconciliation/readback receipt, and no ability to advance acceptance.
- Distinguish cached local evidence, current remote state, and live runtime facts in the recovery receipt; record which cannot be checked. A fresh clone is a point-in-time observation, not perpetual remote truth.
- Make the minimum record profile and read-only delayed closure explicit; no unrelated memory files or implementation of additional recording systems should be required.
- Use isolated fixture runs and a separately adjudicated expected-answer rubric, then test natural short instructions without a checklist. Verify the skill in at least one other authorized harness. Preserve failures and avoid artificial test ceilings.

## Next investigation

Prepare a narrowly scoped v1.1 candidate incorporating the above publisher, evidence-freshness, minimal record and qualification refinements. Then run the untested/partial acceptance scenarios, beginning with separate no-code/status turns, new decision supersession, and an independently executing two-writer remote publication trial. Re-run continuity, execution and governance as regressions against the candidate; do not replace v1.0 without retaining the baseline. No installation/production adoption claim yet.

## Evidence

- [Machine-readable receipts](receipts.json)
- [Selected final agent responses](agent-responses.md) (local paths redacted; not hidden reasoning or raw session logs)
- [Reproducible execution specimen](replay/) — run `python3 evidence/EX-07-verify.py` from `replay/`; compares original checkpoint, C input, final artifact and exact expected counts.
- [Governance specimen](governance/) — source/candidate/structural receipt.
