# Persistent Project Execution (PPE)

**Make the project durable and the agent session replaceable.**

A reusable, model- and harness-independent agent skill for maintaining recoverable GitHub-backed project state. Applicable to research, product design, engineering, creative work, infrastructure and business architecture.

## How it works

Recover the project from its governing goal, decisions, current state and evidence; orient against the whole-project purpose; execute and checkpoint; validate outcomes; persist each authorized exchange; verify remote publication; carry the authorized outcome across turns and escalate only material exceptions.

## Use the skill

Clone or download this repository and load [SKILL.md](SKILL.md) into your agent's supported skill or instruction mechanism, keeping the references directory alongside it. Give the agent access to the relevant project repository separately. It must respect repository permissions, confidentiality and existing conventions.

Example activation prompt:

> Activate persistent-project-execution for this project. Recover the governing goal, decisions, current state and execution evidence from GitHub. Follow the skill for every subsequent authorized project exchange.

Example handoff:

> Recover the project from GitHub and continue from the last verified state.

## Contents

- [SKILL.md](SKILL.md) — operating instructions.
- [Record templates](references/record-templates.md) — turn, decision, execution and artifact records.
- [Acceptance tests](references/acceptance-tests.md) — fifteen scenarios for validating adoption.
- [Provenance](references/provenance.md) — generalized source patterns and design choices.

## Release status

**v1.2.0 instruction candidate on main — outcome continuity correction.** Published source and installation are distinct from behavioral qualification. Prior v1.1.0 release remains the last tagged bounded-use baseline. See the new P16–P22 regression cases and qualification limits in the release notes.


**v1.1.0 — released for authorized, bounded project use.** This is an instruction skill with an optional reference controller, not a credential service or automatic cross-chat recorder. It does not grant repository permissions. Publication of this version is not certification for unattended production operation.

### Use and deployment

For the previous tagged baseline, load the skill and its references from the [v1.1.0 release](https://github.com/vivekgoquest/persistent-project-execution/releases/tag/v1.1.0), or from a verified checkout of tag `v1.1.0`. Use the existing project journal and governing records. The agent should record authorized exchanges, preserve exact evidence where allowed, and verify publication before claiming closure. Do not archive sensitive content or full request/response text unless the project's scope and retention policy authorize it.

The [minimal operating policy](references/operating-policy.md) separates routine, material, read-only and exception routes. A manual/authorized connector workflow is supported. The optional [controller](tools/controller.py), [admission](tools/admission.py) and [publisher](tools/publisher.py) are reference implementations; before enabling automated writes, establish and verify the actual scoped credentials, executor isolation, trusted grant/review issuance, sealed inputs and durable receipt storage. No unattended rollout is implied.

See [release notes and validation standing](RELEASE_NOTES.md). All historical reports and failed specimens are retained.

### Validation history

- [v1.0 baseline](https://github.com/vivekgoquest/persistent-project-execution/tree/73d481e4c3ec2ae3eb9b89c4503f22d5922a39ed) and [first validation cycle](validation/v1.0/README.md).
- [v1.1 iteration 5](validation/v1.1/iteration-5/README.md): 23/23 integration checks; cumulative 15/15 synthetic scenarios demonstrated across earlier versions.
- [Iteration 6](validation/v1.1/iteration-6/README.md): 23/23 integration and 25/25 hardening checks; cross-harness semantic failure retained.
- [Iteration 7](validation/v1.1/iteration-7/README.md): 28/28 admission and 23/23 publisher regression checks; repaired reviewed publication.
- [Iteration 8](validation/v1.1/iteration-8/README.md): 13/13 routine pilot and 28/28 admission regression checks; verified prior material replay.
- [Iteration 9](validation/v1.1/iteration-9/README.md): 8/8 repository-scoped SSH credential and 9/9 executor-boundary infrastructure checks. Temporary key revoked. Real-project pilot not run; the actual HTTPS controller credential boundary remains unqualified.

This public repository contains generic skill materials, not the private project records that informed them. No explicit software/content license has been selected.
