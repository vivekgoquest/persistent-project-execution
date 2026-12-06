# Publisher integration test
This suite creates real commits and receipt markers on a private GitHub fixture branch. Use only an explicitly authorized disposable repository/branch. Do not run against a production record branch. Existing Git/gh authentication is required; no credentials are bundled. The publisher is not a credential or process sandbox.

1. Create a private disposable repository (or a new disposable branch in an existing private synthetic repository).
2. Copy the two files from `tests/fixture/contract/` to `contract/` on the fixture branch and commit/push. The journal must initially have exactly the supplied contents and the branch must contain no I5-* turn markers.
3. Capture the exact remote base commit.
4. Run from the skill root:

```sh
python3 -B tests/publisher_integration.py --repo OWNER/PRIVATE_FIXTURE --branch TEST_BRANCH --base BASE_SHA --output /path/to/new/test-output
```

The integration suite deliberately races two publisher invocations, injects a lost acknowledgement after an actual successful push, rejects invalid requests, rejects conflicting replacement of a changed target, and appends a later-authorized retrospective journal entry. It verifies the final remote bytes. The fault injection is not an actual network outage. The two concurrent invocations are threads in one harness, using separate temporary Git worktrees and independent Git operations. A nonzero exit is a failure or unresolved interruption: inspect preserved remote state before rerunning. Never reset a shared branch to make the suite pass; use a new synthetic branch for each run. The suite is not a general security certification.


## Hardening suite

Use a **separate** disposable private branch (not the regression branch). In addition to the fixture files, commit a .gitattributes file containing `contract/*.md filter=ppe-adversarial text eol=crlf`. Run:

```sh
python3 -B tests/publisher_hardening.py --repo OWNER/PRIVATE_FIXTURE --branch HARDENING_BRANCH --base BASE_SHA --output /path/to/new/test-output
```

The suite injects malformed payloads, a directory substitution and concurrent mutation, hostile Git environment settings, an actual failed Git connection using a loopback non-listening proxy, an injected post-push readback interruption, and deliberately tampered receipts and symlink objects. The latter intentionally corrupt the disposable test branch; do not use this branch as a governing record or reuse it for normal publication. The suite records each completed check in a structured receipt. No real network outage, host-wide proxy changes or production mutations are required.


## Evidence admission regression (iteration 7)

`tests/admission_integration.py` replays the exact prior synthetic semantic failure from the private iteration 6 validation archive. It requires an authorized local clone containing `iteration-6-evidence/claude/` (original response, exact faulty entry and original controller receipt), the pinned fixture commit referenced by the script, and a new disposable private branch at that commit. Do not run on an active project branch. This is a targeted regression specimen, not a generic test of every project's semantics. The private fixture locator is deliberately not embedded in the public instructions.

```sh
python3 -B tests/admission_integration.py --fixture /path/to/authorized-fixture-clone --repo OWNER/PRIVATE_FIXTURE --branch DISPOSABLE_BRANCH --output /path/to/new-output
```

The suite rejects the exact old defective entry, tests evidence-type and review binding, rejects legacy handoffs on the machine route, checks exact pinned history prefix (including checkout-normalized CRLF), and publishes a deterministic retrospective entry plus exact original response evidence. Its synthetic reviewer receipts test binding only, not independent semantic adjudication. Actual independent reviewer trials are recorded separately. A production controller must retain combined admission/publication receipts in trusted storage and enforce access to the admitted route. The reference is not a semantic oracle or permission sandbox.


## Routine pilot and controller receipt recovery

`tests/routine_pilot.py` runs three fresh restricted Claude Code sessions (Opus 5.5 X High requested), with short user prompts and the synthetic goal/current/decision/journal files. It requires an authorized disposable private GitHub branch at an exact baseline containing those four files, a working Claude Code subscription or authorized provider access, and separate controller authorization for the fixture. No real project or production data.

```sh
python3 -B tests/routine_pilot.py --repo OWNER/PRIVATE_FIXTURE --branch DISPOSABLE_BRANCH --base BASE_SHA --output /path/to/new-output
```

The controller retrieves exact pinned Git blobs, captures each request and response separately as reported evidence, uses a deterministic journal projection, and verifies every remote byte. The first publication deliberately injects an exception after successful remote readback but before the final local attempt receipt; retry the saved exact intent, never reauthor the exchange. The suite also exercises unauthorized route/branch/repository expansion, material route without reviewer, and a routine attempt to write a governing decision. It is a synthetic workflow test, not a credential-scope test. The executor is tool-disabled; the host's existing authenticated controller credential is not independently proven repo-scoped.

The local ledger is a trusted controller receipt store: preserve its intents and attempts together with exact sealed source/payload artifacts in approved durable storage. Do not run a pilot before the owner authorizes the target and retention policy.
