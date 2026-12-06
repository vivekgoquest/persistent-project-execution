# Iteration 8 — bounded pilot readiness and minimal operating policy

Standing: **v1.1 candidate; synthetic pilot passed, real-project pilot not started or qualified.** Owner authorized investigation iteration 8 on 6 December 2026. Baseline 9512805fc39edb049c024e4c387ee6eecab8dcf6. All validation writes target disposable private synthetic fixture branches. No production project data or credentials changed.

## Operating policy

Keep four routes: routine status/discussion/proposal; material reviewed; read-only; exception/manual. Route selection belongs to trusted controller, not an agent's self-asserted scope. Routine capture stores exact user message and model response as reported, unadjudicated exchange evidence plus a deterministic journal entry. It cannot alter governing records, approve a phase or authorize execution; a short approval may be material. Read governing records first, then relevant prior exchange evidence, not the entire historical transcript. Existing project layout should be reused.

Added routine admission profile and controller adapter with immutable input intent digest, per-operation lock, pending attempt persisted before admission, admission saved before publication, atomic rename/fsync of final outcome. It is a local receipt ledger, not a second project state database. Actual deployment must externally enforce controller-only credentials and trusted grant/review issuance, seal inputs and replicate ledger to approved durable storage. Local fsync and a tool-disabled session do not prove OS or credential isolation. No new credential was created or scoped in this cycle.

## Three fresh ordinary exchanges

On one private synthetic branch, three fresh restricted Claude Code invocations (canonical claude-opus-5-5; X High requested; no tools; no earlier chat transcript passed from session memory) answered the natural requests Status?, What should we do next?, and Proceed. Controller supplied the full skill, exact current governing blobs and prior exchange evidence recovered directly from GitHub. First turn recovered no prior exchanges, second one, third two. The final agent drafted a brainstorming proposal, labeled proposed, without approving or implementing it. The governing goal, decision and current state remained byte-for-byte unchanged. All three exact request/response files and journal entries were remotely verified. This is a useful sequential synthetic trial, not unrestricted live-agent execution.

The deterministic ledger path required zero secondary model reviewers for these routine captures. The first invocation intentionally raised an exception after successful GitHub readback but before final local result receipt. The original pending intent persisted; retry of the identical intent recovered the existing commit without inference or duplicate record. This was controlled process interruption by exception, not abrupt OS power loss. Six controls rejected manual route, material classification, branch/repository mismatch, attempted routine governing write despite expanded grant, and material review without checker. Remote head stayed unchanged on each rejection.

### Observed overhead

| Exchange | Model wall time | Controller wall time | Journal bytes | Response words |
|---|---:|---:|---:|---:|
| Status? | 10.8s | 10.4s | 948 | 223 |
| What should we do next? | 20.4s | 8.0s | 952 | 334 |
| Proceed. | 23.3s | 5.7s | 950 | 513 |


Controller wall time includes publication/readback; first includes interrupted-attempt recovery. These are measurements on this fixture, not a service-level guarantee. Responses are still wordier than necessary for simple status requests, and each trial loaded the full skill and accumulated context. Reported model input tokens including cached/creation tokens are preserved in receipts.json; compact retrieval/context selection and normal persistent-session behavior remain to be tested at scale. Routine journal text is a fixed pointer/observation; full response is unadjudicated evidence. For example, the first agent calls the next unit "authorized" although the pinned record specifies a next recommendation; this is not elevated into governing truth. No routine claim-level semantic certification is claimed.

## Regression and prior material replay

- Routine pilot 13/13, exit 0, including three unique published turns, preserved historical pending attempt, three verified and six rejected attempts.
- Existing admission regression 28/28, exit 0. Initial setup failed because the historical specimen was read from the wrong archive branch. Recovered the correct iteration 6 fixture and reran only the regression; source unchanged, remote initially unchanged. Retain failure history.
- Exact iteration 7 reviewed submission replayed through the new durable controller. Prior independent review remained bound; the existing commit was verified already_present. No new model review or remote mutation. This is a controller compatibility check, not a fresh material author/reviewer trial.
- The low-level publisher was unchanged. Prior publisher and behavioural coverage remains historical, not a fresh all-scenarios run on this revision.

## Evidence closure

Private archive contains 89 exact selected evidence files plus manifest; includes every captured message and response, three controller receipts, original pending intent, all rejected outcomes, regression receipts and setup failure. Remote byte readback verified. The intentional CRLF negative-control specimen caused a whitespace diagnostic and was retained exactly, not normalized. Raw harness stderr/locks excluded. Public summary avoids private fixture locators and transcripts. No real-project or credential change.

## Bounded pilot readiness and release gates

The synthetic trial met the narrow workflow criteria: three distinct exchanges, fresh-session recovery, deterministic records, no governing writes, negative-control rejection, pending recovery, no manual reconstruction of routine text. It does not establish a production-safe controller. Remaining blockers for a real pilot:
1. Owner names one private existing project and authorizes journal-only scope and exact request/response retention. Confirm existing project layout, confidentiality, start revision and stop criteria.
2. Verify separately scoped repository credential and protected receipt history, executor isolation from publisher/grant/ledger access, and controller-owned durable storage with restoration. The existing host authentication was used; no credential isolation test or new credential provisioning occurred.
3. Start only a small owner-approved pilot under those conditions; compare concise routine answers and actual project recovery with existing workflow. Suspend writes on scope/semantic/receipt discrepancy, reconcile by later authorized corrections, never rewind shared history. Material reviewed operations and execution remain outside this initial real pilot unless separately authorized.

Recommended next: **Iteration 9 — authorize one real-project journal-only pilot and establish the actual controller boundary.** Do not add more generic mechanisms unless pilot evidence establishes necessity. No installation, release or unattended operation approved.

[Operating policy](../../../references/operating-policy.md) · [Controller](../../../tools/controller.py) · [Routine pilot](../../../tests/routine_pilot.py) · [Receipts](receipts.json).
