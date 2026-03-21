Reference documentation for the SDD phase sub-agents and skill system. For quick start, see the [main README](../README.md).

# Sub-Agents & Skill Registry

## SDD Phase Sub-Agents

Each sub-agent is a SKILL.md file — pure Markdown instructions that any AI assistant can follow. The orchestrator resolves skill paths from the [skill registry](#skill-registry) and passes them directly in each sub-agent's launch prompt. In fresh-context recovery flows, a sub-agent may still perform the standard Engram-first skill-registry check before continuing.

| Sub-Agent | Skill File | What It Does |
|-----------|-----------|-------------|
| **Init** | `sdd-init/SKILL.md` | Detects project stack, bootstraps persistence, builds skill registry |
| **Explorer** | `sdd-explore/SKILL.md` | Reads codebase, compares approaches, identifies risks |
| **Proposer** | `sdd-propose/SKILL.md` | Creates `proposal.md` with intent, scope, rollback plan |
| **Spec Writer** | `sdd-spec/SKILL.md` | Writes delta specs (ADDED/MODIFIED/REMOVED) with Given/When/Then |
| **Designer** | `sdd-design/SKILL.md` | Creates `design.md` with architecture decisions and rationale |
| **Task Planner** | `sdd-tasks/SKILL.md` | Breaks down into phased, numbered task checklist |
| **Implementer** | `sdd-apply/SKILL.md` | Writes code following specs and design, marks tasks complete. v2.0: TDD workflow support |
| **Verifier** | `sdd-verify/SKILL.md` | Validates implementation against specs with real test execution. v2.0: spec compliance matrix |
| **Archiver** | `sdd-archive/SKILL.md` | Merges delta specs into main specs, moves to archive |
| **Skill Registry** | `skill-registry/SKILL.md` | Scans user skills + project conventions, writes `.atl/skill-registry.md` |

## Overlay Checkpoints

The SDD dependency graph stays canonical:

```text
proposal -> spec + design -> tasks -> apply -> verify -> archive
```

This repo can also expose user-visible workflow states beside that graph:

```text
State 0 Bootstrap
State 1 Explore
State 2 Propose
State 2.5 GitHub Issue Draft
State 3 Spec
State 4 Design
State 5 Tasks
State 6 Apply
State 7 Verify
State 8 Pull Request Draft / Open PR
State 9 Complete / Archive
State 10 Medium Backlog Note
```

These are overlay checkpoints, not new canonical roots.

- `State 2.5` is a derived issue-draft checkpoint produced from the canonical proposal output
- `State 8` is a derived PR-output checkpoint produced from the canonical verify output
- `State 9` means canonical archive completion is done
- `State 10` is a derived post-archive backlog note
- Phase 1 keeps every documentation-layer output as paste-ready text; no live Notion, GitHub, or Medium integration happens here

### Sub-Agent Result Contract

Each sub-agent must return a structured envelope with these fields:

| Field | Description |
|-------|-------------|
| `status` | `success`, `partial`, or `blocked` |
| `executive_summary` | 1-3 sentence summary of what was done |
| `detailed_report` | (optional) Full phase output, or omit if already inline |
| `artifacts` | List of artifact keys/paths written |
| `next_recommended` | The next SDD phase to run, or "none" |
| `risks` | Risks discovered, or "None" |

When a phase also emits a derived documentation output, return it inline in `detailed_report` or include it in the narrative summary. Do not treat those outputs as separate canonical artifacts unless a persistence contract explicitly adds that behavior later.

Example:

```markdown
**Status**: success
**Summary**: Proposal created for `{change-name}`. Defined scope, approach, and rollback plan.
**Artifacts**: Engram `sdd/{change-name}/proposal` | `openspec/changes/{change-name}/proposal.md`
**Next**: sdd-spec or sdd-design
**Risks**: None
```

`executive_summary` is intentionally short. `detailed_report` can be as long as needed for complex architecture work.

### Sub-Agent Context Protocol

Sub-agents start with a **fresh context** — they don't know what user skills exist (React, TDD, Playwright, etc.). The orchestrator controls context access.

Each sub-agent receives the **pre-resolved paths** directly in its launch prompt whenever the orchestrator already has them. In fresh-context recovery flows, the sub-agent may still run the standard Engram-first registry lookup so it can recover the same conventions safely.

Sub-agents are also instructed to save discoveries, decisions, and bug fixes to engram automatically (non-SDD sub-agents) or via the mandatory persist step (SDD phases).

---

## Shared Conventions

All skills reference three shared convention files in `skills/_shared/`. Critical engram calls (`mem_search`, `mem_save`, `mem_get_observation`) are also **inlined directly in each skill** so sub-agents don't need to follow multi-hop file references.

| File | Purpose |
|------|---------|
| `persistence-contract.md` | Mode resolution rules, sub-agent context protocol, skill registry loading protocol |
| `engram-convention.md` | Supplementary reference for deterministic naming (`sdd/{change-name}/{artifact-type}`) and two-step recovery. Critical calls are inlined in skills. |
| `openspec-convention.md` | Filesystem paths for each artifact, directory structure, config.yaml reference, and archive layout |

**Why inline + shared:**
- **Sub-agents fail multi-hop chains** — A 3-hop read chain (skill → convention file → actual instructions) breaks non-Claude models. Inlining the critical calls eliminates this.
- **Deterministic recovery** — Engram artifact naming follows a strict `sdd/{change}/{type}` convention with `topic_key`, so any skill can reliably find artifacts created by other skills.
- **Consistent mode behavior** — All skills resolve `engram | openspec | hybrid | none` the same way. `openspec` and `hybrid` are never chosen automatically.

---

## Skill Registry

Sub-agents start with a **fresh context** — they don't know what user skills exist (React, TDD, Playwright, etc.). The skill registry solves this — but the key is **who reads it**.

**How it works:**
1. `/sdd-init` or `/skill-registry` scans your installed skills and project conventions
2. Writes `.atl/skill-registry.md` in the project root (mode-independent, always created)
3. If engram is available, also saves to engram (cross-session bonus)
4. The **orchestrator** reads the registry once per session and resolves the relevant skill paths
5. Each sub-agent receives the **pre-resolved paths** directly in its launch prompt — no registry search needed

**Orchestrator reads the registry first. Sub-agents may still be instructed to check Engram first and `.atl/skill-registry.md` as fallback so they can recover the same conventions inside a fresh context.**

**Orchestrator read priority:** Engram first (fast, survives compaction) → `.atl/skill-registry.md` as fallback.

**What it contains:**
- User skills table: trigger → skill name → path (e.g., "React components" → `react-19` → `~/.claude/skills/react-19/SKILL.md`)
- Project conventions found: `agents.md`, `CLAUDE.md`, `.cursorrules`, etc.

**When to update:** Run `/skill-registry` after installing or removing skills.
