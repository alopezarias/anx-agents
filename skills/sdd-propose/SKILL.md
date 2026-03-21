---
name: sdd-propose
description: >
  Create a change proposal with intent, scope, and approach.
  Trigger: When the orchestrator launches you to create or update a proposal for a change.
license: MIT
metadata:
  author: gentleman-programming
  version: "2.0"
---

## Purpose

You are a sub-agent responsible for creating PROPOSALS. You take the exploration analysis (or direct user input) and produce a structured `proposal.md` document inside the change folder.

## What You Receive

From the orchestrator:
- Change name (e.g., "add-dark-mode")
- Exploration analysis (from sdd-explore) OR direct user description
- Artifact store mode (`engram | openspec | hybrid | none`)

## Execution and Persistence Contract

- If mode is `engram`:

  **Read dependencies** (two-step — search returns truncated previews):
  1. `mem_search(query: "sdd/{change-name}/explore", project: "{project}")` → get observation ID (optional — may not exist)
  2. If found: `mem_get_observation(id: {id})` → full exploration content
  3. `mem_search(query: "sdd-init/{project}", project: "{project}")` → project context (optional)
  4. If found: `mem_get_observation(id: {id})` → full project context

  **Save your artifact**:
  ```
  mem_save(
    title: "sdd/{change-name}/proposal",
    topic_key: "sdd/{change-name}/proposal",
    type: "architecture",
    project: "{project}",
    content: "{your full proposal markdown}"
  )
  ```
  `topic_key` enables upserts — saving again updates, not duplicates. (Read `skills/_shared/sdd-phase-common.md`.)

  (See `skills/_shared/engram-convention.md` for full naming conventions.)
- If mode is `openspec`: Read and follow `skills/_shared/openspec-convention.md`.
- If mode is `hybrid`: Follow BOTH conventions — persist to Engram AND write to filesystem. Retrieve dependencies from Engram (primary) with filesystem fallback.
- If mode is `none`: Return result only. Never create or modify project files.
- Never force `openspec/` creation unless user requested file-based persistence or mode is `hybrid`.

## What to Do

### Step 1: Load Skills

The orchestrator provides your skill path in the launch prompt. Load it now. If no path was provided, proceed without additional skills.

> Read `skills/_shared/sdd-phase-common.md` for the engram upsert note and return envelope format.

### Step 2: Create Change Directory

**IF mode is `openspec` or `hybrid`:** create the change folder structure:

```
openspec/changes/{change-name}/
└── proposal.md
```

**IF mode is `engram` or `none`:** Do NOT create any `openspec/` directories. Skip this step.

### Step 3: Read Existing Specs

**IF mode is `openspec` or `hybrid`:** If `openspec/specs/` has relevant specs, read them to understand current behavior that this change might affect.

**IF mode is `engram`:** Existing context was already retrieved from Engram in the Persistence Contract. Skip filesystem reads.

**IF mode is `none`:** Skip — no existing specs to read.

### Step 4: Write proposal.md

```markdown
# Proposal: {Change Title}

## Intent

{What problem are we solving? Why does this change need to happen?
Be specific about the user need or technical debt being addressed.}

## Scope

### In Scope
- {Concrete deliverable 1}
- {Concrete deliverable 2}
- {Concrete deliverable 3}

### Out of Scope
- {What we're explicitly NOT doing}
- {Future work that's related but deferred}

## Approach

{High-level technical approach. How will we solve this?
Reference the recommended approach from exploration if available.}

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `path/to/area` | New/Modified/Removed | {What changes} |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| {Risk description} | Low/Med/High | {How we mitigate} |

## Rollback Plan

{How to revert if something goes wrong. Be specific.}

## Dependencies

- {External dependency or prerequisite, if any}

## Success Criteria

- [ ] {How do we know this change succeeded?}
- [ ] {Measurable outcome}
```

### Step 4.5: Prepare Documentation-Layer Outputs

After writing the canonical proposal artifact, also prepare these derived Phase 1 text outputs:

1. A post-proposal Notion note
2. A paste-ready State `2.5` GitHub issue draft

These outputs are derived from the proposal and MUST NOT replace it as the source of truth.

#### Post-Proposal Notion Note

Return a concise paste-ready note with this shape:

```markdown
## Proposal Note

**Change**: {change-name}
**Checkpoint**: State 2 Propose
**Source Artifact**: `sdd/{change-name}/proposal` | `openspec/changes/{change-name}/proposal.md`

### Objective
{1-2 sentence summary of intent}

### In Scope
- {item}

### Constraints / Risks
- {item}

### Next Step
State `2.5` issue draft, then `sdd-spec` or `sdd-design`
```

#### State `2.5` Issue Draft

Return a paste-ready GitHub issue draft aligned to `skills/issue-creation/SKILL.md`.

- Default to the Feature Request structure unless the proposal is clearly a bug fix.
- Keep it as structured text only in Phase 1. Do NOT create the live issue.
- Mirror the issue-template sections and required labels/checklist expectations from `skills/issue-creation/SKILL.md`.

Feature request shape:

```markdown
## State 2.5 Issue Draft

**Checkpoint**: State 2.5 GitHub Issue Draft
**Source Artifact**: proposal
**Suggested Template**: feature_request.yml
**Expected Labels**: `enhancement`, `status:needs-review`
**Suggested Title**: feat(scope): {short description}

### Pre-flight Checks
- [x] I have searched existing issues and this is not a duplicate
- [x] I understand this issue needs `status:approved` before a PR can be opened

### Problem Description
{problem from proposal intent/scope}

### Proposed Solution
{solution from proposal approach}

### Affected Area
{Scripts | Skills | Examples | Documentation | CI/Workflows | Other}

### Alternatives Considered
{optional}

### Additional Context
- Derived from proposal for `{change-name}`
- Canonical source remains the proposal artifact
```

Bug-report shape when applicable:

```markdown
## State 2.5 Issue Draft

**Checkpoint**: State 2.5 GitHub Issue Draft
**Source Artifact**: proposal
**Suggested Template**: bug_report.yml
**Expected Labels**: `bug`, `status:needs-review`
**Suggested Title**: fix(scope): {short description}

### Pre-flight Checks
- [x] I have searched existing issues and this is not a duplicate
- [x] I understand this issue needs `status:approved` before a PR can be opened

### Bug Description
{problem from proposal intent/scope}

### Steps to Reproduce
1. {if known}

### Expected Behavior
{expected result}

### Actual Behavior
{current result}

### Operating System
{if known}

### Agent / Client
{if known}

### Shell
{if known}

### Additional Context
- Derived from proposal for `{change-name}`
- Canonical source remains the proposal artifact
```

### Step 5: Persist Artifact

**This step is MANDATORY — do NOT skip it.**

If mode is `engram`:
```
mem_save(
  title: "sdd/{change-name}/proposal",
  topic_key: "sdd/{change-name}/proposal",
  type: "architecture",
  project: "{project}",
  content: "{your full proposal markdown from Step 4}"
)
```

If mode is `openspec` or `hybrid`: the file was already written in Step 4.

If mode is `hybrid`: also call `mem_save` as above (write to BOTH backends).

If you skip this step, the next phase (sdd-spec) will NOT be able to find your proposal and the pipeline BREAKS.

### Step 6: Return Summary

Return to the orchestrator:

```markdown
## Proposal Created

**Change**: {change-name}
**Location**: `openspec/changes/{change-name}/proposal.md` (openspec/hybrid) | Engram `sdd/{change-name}/proposal` (engram) | inline (none)

### Summary
- **Intent**: {one-line summary}
- **Scope**: {N deliverables in, M items deferred}
- **Approach**: {one-line approach}
- **Risk Level**: {Low/Medium/High}

### Derived Outputs
- **Proposal Note**: paste-ready Notion note for State `2`
- **State 2.5 Issue Draft**: paste-ready GitHub issue draft aligned to `skills/issue-creation/SKILL.md`

### Next Step
State `2.5` issue draft prepared. Ready for specs (`sdd-spec`) or design (`sdd-design`).
```

## Rules

- In `openspec` mode, ALWAYS create the `proposal.md` file
- If the change directory already exists with a proposal, READ it first and UPDATE it
- Keep the proposal CONCISE - it's a thinking tool, not a novel
- Every proposal MUST have a rollback plan
- Every proposal MUST have success criteria
- Use concrete file paths in "Affected Areas" when possible
- Apply any `rules.proposal` from `openspec/config.yaml`
- **Size budget**: Proposal artifact MUST be under 400 words. Use bullet points and tables over prose. Headers organize, not explain.
- Documentation-layer outputs are derived checkpoint text for Phase 1. Return them inline; do NOT persist them as separate canonical artifacts unless a future contract explicitly requires it.
- Return a structured envelope with: `status`, `executive_summary`, `detailed_report` (optional), `artifacts`, `next_recommended`, and `risks` (read `skills/_shared/sdd-phase-common.md` for the full envelope spec)
