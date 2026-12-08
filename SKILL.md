---
name: persistent-project-execution
description: Use when running, triaging, or resuming a multi-session project across agents—aligns Git history with a live GitHub Issues work queue, proportionate records, and honest handoffs. Not for one-off chats or casual Q&A.
---

# Persistent Project Execution

Separate immutable history (Git) from the live queue (GitHub Issues)—same split in non-GitHub workspaces. Never mirror status or add databases:

- **Goal (`GOAL.md`) & Roadmap (`ROADMAP.md`):** objective/milestones.
- **Live queue (Issues + Milestones; Projects = view):** Work Package (WP) status, priority, owner, blockers (~10–20/milestone linking contracts; subtasks as checklists).
- **Evidence (commits, PRs, artifacts, `decisions.md`):** immutable proof/decisions.

**Proportionality:** Never spend more effort recording ordinary work than doing it.

## 1. Authority and Turn Types

**Work by authorized WP outcome, not chat turns or suggestions.** Lead owns milestones/dependencies; outcome owners run subtasks; only owner or independent verifier moves `review` → `accepted`.

- **New direction:** update `ROADMAP.md`, append superseded links in `decisions.md`, update issues.
- **Correction** (*"drifting"*): change actual work/priorities—never restate goals and keep grinding.
- **Continuation** (`proceed`, `continue`): advance top `ready` WP (or bounded action without mandate). Assent to suggestions ≠ strategic mandate; never expand spend, scope, permissions, or deploys.
- **Status:** inspect backlog/live work; report state only.
- **Questions / brainstorming:** answer/explore—never auto-create issues or work.
- **Decision / stop:** apply exact approval, rejection, or pause; never self-approve gates.

## 2. Recover Active Context

1. Resolve repo, active branch, remote head—never assume `main`; ask if uncertain.
2. Read `AGENTS.md`, `GOAL.md`, `ROADMAP.md`, `decisions.md`, and open Issues/Milestones (**Issues/Labels = truth**, **Projects = view**). Archive old plans/logs; pull history selectively.
3. **Reconcile conflicts:** surface stale summaries or conflicting `AGENTS.md` rules (e.g., per-turn next-step prompts); check branches/PRs/jobs behind `in-progress` WPs to recover or skip done work.
4. Tag freshness (`pinned commit`, `remote readback`, `live check`, `not checked`); never infer live state from clones.

## 3. Execute, Challenge, and Verify

- **Claim `ready` WPs only** (`planned` = unauthorized). Single agent: set `in-progress` and work; concurrent agents: post claim comment + re-read (earliest wins).
- **Sustained tools:** use harness-native sustained, parallel, or scheduling tools over chat polling; verify activation, never claim chat continues after exit.
- **Stagnation:** separate `running` ≠ `candidate` ≠ `verified` ≠ `accepted` ≠ `user capability`. If checkpoints/time add zero accepted capability (or verification outweighs product work), pause; use a **fresh-context challenger** to separate **intrinsic constraints** from **changeable sequencing**. Never kill live jobs over chat turns.
- **Proof before review:** commit permissible files (externalize large/sensitive artifacts with location/hash/exclusion; hold sensitive uploads if visibility uncertain), verify remote readback (`git fetch`/`gh`, no force-push), post concise evidence, move to `review`.

## 4. Loop and Close

Finish a WP → **return to backlog** within authority; omit "reply proceed" prompts. Close with delta, proof standing (structural vs. acceptance), links, blockers, and standing (**No action needed**, **Resume needed**, **Owner decision needed**, **Blocked**); if read-only/blocked, emit **Pending Handoff** (never backdate).

## Gotchas

- **Non-viral:** never auto-load governance skills or let workstation skills import this.
- **Uncertain push / conflict:** fetch remote first; never overwrite concurrent work.
- **No unsolicited bootstrap:** scaffold only if authorized; append to `AGENTS.md`.
- **Written ≠ effective:** qualify on live work, not text.

## Load Only When Needed

- Templates, labels, session-start prompt, `AGENTS.md`, Pending Handoff: [record-templates.md](references/record-templates.md)
- Adoption tests: [acceptance-tests.md](references/acceptance-tests.md)
