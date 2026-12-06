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
