# Minimal records and examples

Adapt existing structures. Use Markdown for human-readable decisions and JSON for machine-generated receipts only when useful. IDs must be stable and unique; a timestamp plus random suffix is acceptable, or allocate IDs using an existing collision-safe convention. Do not reuse a turn ID for a different exchange. Use real values; omit inapplicable fields or explicitly record unknown/not-run. Never commit literal placeholder credentials or private data.

## Current state

- Goal and scope: links to authoritative goal and plan.
- Active phase/unit and state: proposed / authorized / executing / submitted / verified / accepted / blocked / superseded (specify acceptance authority).
- Governing decision IDs; superseded guidance links.
- Last verified turn and immutable base/evidence refs.
- Open jobs, blockers, incomplete obligations, artifact gaps.
- Next recommendation: purpose, scope, evidence, acceptance/stopping condition, authorization needed.

Avoid self-referential commit hashes: the record may reference its base commit and earlier verified commits; report its own commit SHA after publication.

## Turn journal

```markdown
## T-<unique-id> — <short title>
- Time: <ISO 8601 with timezone>
- User intent: <factual summary>
- Scope/authority: <approved action, exclusions, applicable D-IDs>
- Base: <repo, branch, SHA>
- Orientation: <goal → current phase → task; alternatives if material>
- Actions: <actual actions, execution IDs; distinguish proposed from performed>
- Findings/outcome: <evidence-linked results>
- Validation: <criterion, actual result, standing, not-run>
- Decisions: <new D-IDs, proposed/approved and by whom>
- Artifact closure: <published paths, external immutable refs, exclusions, pending>
- Blockers/limitations: <actual error, uncertainty, coverage gaps>
- Current-state change: <what changed or none>
- Next: <action, why, acceptance and stop/return condition>
```

For a status-only turn, record intent, observed status/source/time, no project changes, next check/action and publication status. A project exchange may yield several checkpoints, but retain one turn identity.

## Decision register

| ID | Status / authority | Decision | Alternatives and stated rationale | Implications / supersedes | Evidence / turn |
|---|---|---|---|---|---|
| D-... | proposed or approved; actor/date | precise proposition | meaningful alternatives | affected plans and artifacts | links |

Record explicit approval separately from a recommendation. Preserve a correction as a new decision referencing the prior one. If there is no material decision, no decision entry is required.

## Execution/attempt receipt

- Execution ID, turn ID, attempt ID; preceding checkpoint and retry reason.
- Inputs: immutable refs, sizes, versions, hashes where available.
- Runtime/provider/model/harness/instruction/config version; commands with secrets redacted.
- Start/end times and actual status: planned / launched / running / completed / failed / interrupted / unknown.
- Progress, completed units, outstanding units, checkpoint location.
- Outputs, storage identity/version/hash, exit status, actual logs, observed cost if available.
- Tests and evidence standing; acceptance remains separate.

## Artifact manifest

One row per actual deliverable: ID, title/type, Git path or authorized immutable external reference, hash algorithm/value when measured, provenance and source revision, access requirements, status (exactly archived / reference only / excluded / pending / lost), reason and verification method. For exclusion, describe the object without disclosing its contents. Never include signed access tokens.

## User-facing closure

Outcome; evidence and test standing; limitations and open items; repository/branch/commit URL with readback result; next action and completion criterion. If work is still running, report exact last observed runtime state and persisted recovery information, not completion or a promise of later reporting.

## Suggested AGENTS.md addition

For authorized project work, use Persistent Project Execution. Begin with the governing goal, active plan and current-state record at the repository's established paths. Preserve every authorized project exchange in the turn journal, maintain a decision register and archive actual artifacts and execution receipts, including failures. Reconcile concurrent changes and verify remote publication before reporting a turn as logged. Respect read-only scope and confidentiality. Finish with one next action and its acceptance/stopping condition. Keep current guidance distinct from historical evidence.


## Minimum record, evidence freshness and delayed closure (v1.1)

For simple no-code or status exchanges: ID; time; user intent; factual outcome and evidence standing; decision or none; changed state or none; next action; publication status. A subsequent authorized journal reconciliation is a separate linked event, not a second execution or invented historical entry.

Freshness: record pinned/cached revision and observed time if known; current remote head and readback time if actually retrieved; live runtime source and observation time if actually queried. Use unknown/not checked for unavailable checks.

## Scoped publisher envelope (v1.1)

- Turn ID, execution/attempt IDs, authorization and scope; destination repository, visibility, record branch, expected base/head.
- Exact reviewed relative paths, byte counts and SHA-256 for each file; exclusions and why; external restricted references only where authorized.
- Pending/failed publication standing, error and last known ref; relevant current state and journal anchors.
- Publisher response: actual remote base and observed time, reconciliation and commit/ref, exact changed-path and content readback, ID counts/conflicts, outstanding items. Retain the original failure. Publisher does not approve substantive changes or acceptance.
