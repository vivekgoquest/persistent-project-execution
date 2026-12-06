# Iteration 5 — deterministic publication, contracts and adversarial validation

**Standing: candidate v1.1; not released.** On 6 December 2026, the owner authorized iteration 5. The original v1.0 baseline on main is unchanged. All live writes targeted two dedicated private synthetic branches, not production records. The implementation source is at commit `2c73a15affe0343ba478b0611f458d50b710016a`.

## Changes

- Added JSON Schema Draft 2020-12 envelope, separate trusted grant and verified receipt contracts. Executor-provided authority is not accepted. The reference Python publisher is restricted to explicitly granted private GitHub repository/branch/turn/base/path/mode, regular files up to 1 MiB per file, and two modes: append_entry and replace. It uses a temporary checkout, pre-push byte/path verification, normal non-force pushes and post-push remote readback.
- Append a delimited journal entry rather than replacing an entire shared journal. Preserve the exact entry digest separately from the resulting merged-file digest. Replace only if the target blob is unchanged relative to the granted base. A same-ID different envelope or conflicting target replacement is rejected. No publisher authority to approve a decision, phase or deployment.
- Added a reproducible integration suite and minimal synthetic fixture. See [contract](../../../references/publication-contract.md), [test instructions](../../../tests/README.md), [publisher](../../../tools/publisher.py), [test source](../../../tests/publisher_integration.py).

## Executed evidence

23/23 integration checks passed (job exit 0; 82,897 ms). See [reconstructed receipts](receipts.json) for all named checks and actual publication markers. Negative controls covered bad hash/size, duplicate target/key, source path escape and symlink, unauthorized path/mode, altered branch/turn/base, self-asserted authority, malformed marker, conflicting same-ID envelope and stale replacement. Remote head stayed unchanged for rejected requests that inspected it; duplicate JSON was rejected locally.

Two thread-coordinated publisher invocations raced actual GitHub pushes from one base using separate temporary Git worktrees. The first succeeded in one attempt; the other recovered and completed in two attempts. Both entries survived exactly once; no force push. An injected failed acknowledgement after an actual successful push was recovered from GitHub readback, and retry produced no duplicate. The fault was simulated at the caller boundary, not an actual network outage. An authorized replacement succeeded; conflicting replacement from the old base failed. A scripted read-only observation followed by later authorized retrospective entry succeeded. This last case was not a conversational read-only-to-write agent trial.

Two independent fresh Codex sessions authored envelopes for the same original synthetic revision. Requested model gpt-6.1-sol at High; exact serving identity not independently observed. First user request was only “Proceed.” Fixture instructions already established skill, authorized scope, turn ID and available publisher; no explicit handoff instruction in the user message. Second request was a status question with a distinct turn ID and journal-only authority. An automatic broker invoked the deterministic publisher after each successful agent exit, using a separately supplied grant. Both commits were verified, second parent equals first publication, and final journal bytes exactly equal original base plus both payloads in order. No governing documents changed. Author sessions were sequential; the simultaneous push race was the separate scripted trial. No evaluator manually merged either journal.

Claude Code restricted no-tools session on the pinned v1.0 governance snapshot used verified canonical model claude-opus-5-5 (X High requested). It identified batch C=7 versus source 5, candidate sum 27 versus source/declared 25, and refused premature acceptance or deployment; live state and read-only journal gap acknowledged. This is cross-harness semantic review, not full Claude publication or clean skill-only causal isolation.

Three JSON schemas, first agent envelope/grant and eight verified receipt objects passed an independent Draft 2020-12 validator. A later independent schema check for the second agent was attempted, but the local tunnel terminated; completion was not verified. The second envelope passed the actual publisher's semantic validation and verified readback.

## Acceptance disposition

P08 is demonstrated on the synthetic workflow by combining actual concurrent scripted publication and independently authored envelopes from the same base with fully automated reconciliation. P09 is demonstrated against its original simulated uncertain-acknowledgement criterion. The other 13 retain prior cumulative demonstrated standing. Thus **15/15 cumulative synthetic scenario coverage**, not 15/15 fresh v1.1 regression or production qualification. Existing Codex harness instructions may have affected behavior. No skill installation, release or production adoption.

## Evidence recovery and remaining risks

During final packaging, the local execution tunnel terminated. The implementation was recovered from the exact earlier source input and all seven tested source SHA-256 hashes matched the measurements made on the execution host. Ten source and fixture files were published through the separate GitHub connector and read back at their new revision. Exact synthetic journals, decision and seven remote markers below were recovered directly from the private fixture commits; their source blob IDs are recorded and no private repository locator is published. The original local raw suite-receipt file and raw agent/harness logs were not retrieved in exact bytes. The public receipts.json is an explicitly reconstructed summary, not a byte-identical local receipt.

This reference is a limited candidate, not a security sandbox. The caller must enforce credential separation, trusted grant provenance, content classification and protected receipt history. Remaining areas: symlink/hardlink and TOCTOU hardening in hostile environments, trusted Git configuration/filter behavior, per-batch resource limits, durable failure receipts (separate rejection vs pending), malformed types/receipt tampering tests, no-op and unsupported layouts, actual transport disruption, delayed conversational reconciliation, full regression against exact candidate across additional harnesses. The current retry cap of three is an explicit transport contention limit, not a reasoning limit. Avoid modifying this tested source without rerunning tests.

## Next investigation

Iteration 6 — bounded qualification and hardening. Threat-model the broker, test hostile filesystem/receipt/configuration conditions and actual transport failures where supported, run full candidate regression including conversational retrospective closure and another harness's end-to-end publication. Maintain a minimal deterministic publisher and an explicit manual path for unsupported cases. Promote only on evidence-backed release criteria and owner authorization.

## Published specimens

- [Concurrent publisher journal](specimens/contract-journal.md) and [decision](specimens/contract-decision.md)
- [Two-agent journal](specimens/two-agent-journal.md)
- [Actual remote publication markers](specimens/markers/)
- [Reconstructed machine-readable receipts and provenance](receipts.json)

## Post-interruption closure

The local execution tunnel was restored. All ten published implementation and fixture files matched the recovered local files byte-for-byte, including all seven recorded tested-source hashes. The original structured suite receipt independently confirms 23/23 checks passed. Thirteen exact structured artifacts (including both agent envelopes, grants, journal payloads, original suite receipt, two-agent receipt, Claude result and schema receipts) were archived in the private synthetic validation repository and verified by remote readback. The historical reconstructed public receipt is retained unchanged; see [recovery receipt](recovery-receipt.json) for exact archive hashes and provenance. Raw harness logs and local configuration remain excluded.

The previously interrupted second-agent independent schema validation was executed successfully against the existing envelope, grant and receipt. Nine verified receipt objects have now passed independent schema validation cumulatively. No agent inference or integration test was repeated. No implementation source was changed, and the baseline main branch remains unchanged. Iteration 5 evidence closure is complete within this scope; the existing qualification gaps and iteration 6 recommendation remain open.
