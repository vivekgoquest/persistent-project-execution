# Record Templates, Labels, and Session Prompts

## Contents
- [Compact Session-Start Prompt (~10 Lines)](#compact-session-start-prompt-10-lines)
- [Universal `AGENTS.md` Snippet](#universal-agentsmd-snippet)
- [Bootstrap Layout (Only When Authorized)](#bootstrap-layout-only-when-authorized)
- [Status and Priority Labels (Issues as Truth)](#status-and-priority-labels-issues-as-truth)
- [Work Package Issue Template](#work-package-issue-template)
- [Proportional Issue Updates (Single-Agent vs. Concurrent)](#proportional-issue-updates-single-agent-vs-concurrent)
- [Decision Register (`docs/decisions.md`)](#decision-register-docsdecisionsmd)
- [Pending Handoff Block (Read-Only or Blocked Writes)](#pending-handoff-block-read-only-or-blocked-writes)

Adapt existing repo paths and conventions first. For non-GitHub projects (creative, research, business), apply the same split—immutable decisions/deliverables vs. one live prioritized work queue—in that project's authoritative workspace. Never commit credentials, signed URLs, or private source media to an unapproved or public repo.

## Compact Session-Start Prompt (~10 Lines)

Use this short universal prompt to start a fresh session on any project (replaces bloated multi-page session mandates):

```markdown
Take over **[Project Name]** (`<repo URL or workspace>`) as accountable project lead.
1. Recover actual state from `GOAL.md`, `ROADMAP.md`, `docs/decisions.md`, active branches/jobs, and the live GitHub Issues backlog (ignore outdated summaries and past chat suggestions; pull archived history only when needed).
2. Work by authorized **Work Package (WP)** outcomes—not chat turns. Pick the highest-priority `status:ready` WP, execute using native sustained/parallel harness tools where available, attach concise proof, move to `status:review` (never self-accept), and return to the backlog within standing authority.
3. Keep bookkeeping strictly proportionate to the work; never spend more effort documenting than delivering.
4. Distinguish owner direction, continuation (never expands spend/scope/prod deploys), status checks (read-only), brainstorming/questions (never auto-create tasks), and corrections (change actual work, not prose).
5. Measure real user-visible / accepted capability, not activity. If accepted progress stagnates, challenge architectural sequencing vs. intrinsic product/safety constraints (use a fresh-context challenger when consequential).
6. Close plainly with outcome delta, proof standing, links, blockers, and whether owner action is needed—no routine "reply proceed" prompts.
```

## Universal `AGENTS.md` Snippet

Append this short pointer to a project's `AGENTS.md` without replacing existing rules (remove any conflicting legacy rule that forces per-turn next-step prompts):

```markdown
## Project Continuity & Live Backlog
Use `persistent-project-execution` when running multi-session work here. Immutable truth lives in Git (`GOAL.md`, `ROADMAP.md`, `docs/decisions.md`, commits/PRs); the live work queue lives in GitHub Issues + Milestones (Projects as visual view). Triage open issues before starting `status:ready` Work Packages, keep updates proportionate, verify remote commits before moving to `status:review` (never self-accept), and return to the backlog within standing authority rather than following past chat suggestions.
```

## Bootstrap Layout (Only When Authorized)

Map the repo first and create only what is missing (default new repos to private):

```text
AGENTS.md          # Append the continuity pointer above; reconcile conflicting rules
GOAL.md            # Governing project objective and scope boundaries
ROADMAP.md         # Milestones and Work Package hierarchy (links to GitHub Milestones/Issues)
docs/decisions.md  # Append-only governing decision register
docs/archive/      # Optional: old plans, superseded designs, detailed historical logs
```

Keep mutable task state in **GitHub Issues + Milestones** (optionally layered into a **GitHub Project** view). Never maintain a second manual Markdown backlog; generate snapshots from Issues only if needed.

## Status and Priority Labels (Issues as Truth)

Store live standing directly on each Work Package issue so any harness with `repo` scope works even without GitHub Projects (`project`) scope:

| Label | Meaning | Who May Set |
|---|---|---|
| `status:planned` | Defined in roadmap, **not** yet authorized to start | Project lead / owner |
| `status:ready` | Unblocked and inside standing owner authorization | Project lead / owner |
| `status:in-progress` | Claimed with active branch/PR/deliverable work | Claiming owner / agent |
| `status:blocked` | Waiting on named upstream issue or owner gate | Any agent (must name blocker) |
| `status:review` | Implemented with linked deliverable + proof | Implementing lead / agent |
| `status:accepted` | Independently verified against acceptance criteria | **Owner or independent verifier only** |

Pair with priority labels (`P0`, `P1`, `P2`) and GitHub Milestones.

## Work Package Issue Template

Keep issues at outcome-sized Work Package granularity (~10–20 active WPs per milestone):

```markdown
## WP-<num> — <outcome-focused title>

### Outcome
<1–2 sentences describing the user-visible or system capability delivered.>

### Acceptance Criteria
- [ ] <Observable criterion 1>
- [ ] <Observable criterion 2>
- [ ] <Applicable user journey or verification proof>

| Field | Value |
|---|---|
| Priority | `P0` / `P1` / `P2` |
| Milestone | `<Milestone name>` |
| Standing | `planned` / `ready` (authorized under `<D-ID or owner mandate>`) |
| Owner | `<Lead or unassigned>` |
| Dependencies | `<Blocked by #issue or none>` |
| Contract / Spec | `<Repo path to detailed spec or none>` |
| Owner Gates | `<e.g., no prod deploy or spend without explicit approval, or none>` |
| Deliverable | `<Branch / PR / artifact link>` |
| Evidence | `<Exact test commands, receipts, or verification links>` |

### Internal Tasks (Managed by Outcome Owner)
- [ ] <Subtask 1>
- [ ] <Subtask 2>
```

## Proportional Issue Updates (Single-Agent vs. Concurrent)

- **Single-agent turn (low contention):** One `gh issue edit` to set `status:in-progress` → execute → one concise Review Handoff comment + `status:review` label update. Skip claim-and-re-read churn.
- **Concurrent multi-agent backlog:** Post a 1-line **Atomic Claim** comment when setting `status:in-progress`, then immediately re-read comments once (earliest claim wins):

```markdown
**Claiming WP** — Session: `<id>` | Branch/workspace: `<ref>` | Active job: `<job/PID or local>` | Time: `<ISO-8601>` | Base SHA: `<sha>`
```

### Review Handoff Comment (Before Moving to `status:review`)

```markdown
**Ready for Review** — Deliverable/PR: `<link>` | Verified remote SHA: `<sha>` (`remote readback` `<ISO-8601>`)
- **Outcome delta:** <what changed against acceptance criteria>
- **Proof:** `<exact command or check>` → `<pass/fail/not-run>` (`live check`; structural vs. product scope)
- **Not checked / gates:** <untested downstream steps or pending owner gates>
```

## Decision Register (`docs/decisions.md`)

Append corrections as a new row linking the superseded ID; never rewrite historical approvals.

| ID | Status & authority | Decision | Rationale & alternatives | Supersedes | Issue / PR |
|---|---|---|---|---|---|
| D-001 | `owner-approved` (Owner, 2026-12-08) | Exact rule or choice | Why chosen over option B | — | #12 / PR #18 |

## Pending Handoff Block (Read-Only or Blocked Writes)

Emit this block in chat when the session is read-only or cannot update GitHub Issues / Git remote:

```markdown
### Pending Handoff (Not Remotely Logged)
- **Target:** `<owner/repo>` | Branch: `<branch>` (expected base `<sha>`) | Issue: `#<num or none>`
- **Reason pending:** <read-only session | missing push/issue permission | remote unreachable>
- **Observed at:** `<ISO-8601>` (record as retrospective note with both original and recovery times when writes resume; never backdate)
- **Pending updates:** <exact issue comment/label change, diff, or verified local path>
- **Exclusions:** <omitted private/large files and reason, or none>
```
