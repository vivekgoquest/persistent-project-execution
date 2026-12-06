# Persistent Project Execution (PPE)

**Make the project durable and the agent session replaceable.**

A reusable, model- and harness-independent agent skill for maintaining recoverable GitHub-backed project state. Applicable to research, product design, engineering, creative work, infrastructure and business architecture.

## How it works

Recover the project from its governing goal, decisions, current state and evidence; orient against the whole-project purpose; execute and checkpoint; validate outcomes; persist each authorized exchange; verify remote publication; recommend the next bounded action.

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

## Status

**v1.1 candidate branch — not released.** [Iteration 5 validation](validation/v1.1/iteration-5/README.md): 23/23 executable integration checks; two-agent automated publication; cumulative 15/15 synthetic scenario coverage. Full regression, security hardening and release qualification remain open. The v1.0 main branch remains the baseline.

Version 1.0. [First validation cycle](validation/v1.0/README.md): three fresh-agent synthetic trials and real evaluator-operated Git publication checks; 8 scenarios demonstrated, 6 partial, 1 not run. Not fully qualified or independently validated across harnesses. This is an instruction skill, not a background recorder or an execution service. It does not grant repository access or automatically capture other chats.

This public repository contains the generic skill, not the private project records that informed it. No explicit software/content license has been selected.


### Iteration 6 qualification

[Hardening and bounded qualification](validation/v1.1/iteration-6/README.md): 23/23 integration and 25/25 additional hardening checks passed. Cross-harness mechanical publication succeeded, but semantic source attribution failed; unattended production qualification remains open.


### Iteration 7 qualification

[Semantic integrity and admission](validation/v1.1/iteration-7/README.md): 28/28 final admission checks and 23/23 publisher regression checks; deterministic retrospective replay and repaired independent-reviewed publication verified. Unattended production qualification remains open.


### Iteration 8 readiness

[Minimal operating policy and bounded synthetic pilot](validation/v1.1/iteration-8/README.md): 13/13 routine pilot checks, 28/28 admission regression checks and verified prior material replay. Real-project scope and controller credential isolation remain open.


### Iteration 9 preflight

[Real-project pilot preflight and controller isolation](validation/v1.1/iteration-9/README.md): 8/8 scoped credential and 9/9 executor-boundary synthetic checks; temporary key revoked. Real-project target/retention approval and actual HTTPS controller isolation remain open. No live-project writes.
