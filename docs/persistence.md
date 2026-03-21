# Persistence Modes

Agent Teams Lite supports multiple artifact storage backends. For quick start, see the [main README](../README.md).

## Modes

| Mode | Description |
|------|-------------|
| `engram` | Default. Persistent memory across sessions. |
| `openspec` | File-based artifacts in `openspec/` directory. |
| `hybrid` | Both engram + openspec simultaneously. |
| `none` | No persistence. Results inline only. |

## Configuration

```yaml
# Agent-team storage policy
artifact_store:
  mode: engram      # Recommended: persistent, repo-clean
```

```yaml
# Privacy/local-only (no persistence)
artifact_store:
  mode: none
```

```yaml
# File artifacts in project (OpenSpec flow)
artifact_store:
  mode: openspec
```

```yaml
# Both backends: cross-session recovery + local files (uses more tokens)
artifact_store:
  mode: hybrid
```

Default policy is conservative:

- If Engram is available, persist to Engram (recommended)
- If user explicitly asks for file artifacts, use `openspec`
- If user wants both cross-session recovery AND local files, use `hybrid`
- Otherwise use `none` (no writes)
- `openspec` and `hybrid` are NEVER chosen automatically — only when the user explicitly asks

## Workflow State vs Canonical Artifacts

The canonical SDD DAG stays:

```text
proposal -> spec + design -> tasks -> apply -> verify -> archive
```

This repo can also surface user-visible workflow states without changing that DAG:

```yaml
canonical_phase: proposal|spec|design|tasks|apply|verify|archive
workflow_state: 0|1|2|2.5|3|4|5|6|7|8|9|10
derived_checkpoints:
  state_2_5_issue_draft: pending|done
  state_8_pr_output: pending|done
  state_9_archive_complete: pending|done
  state_10_medium_note: pending|done
```

- `canonical_phase` is the source of truth for the real SDD dependency graph
- `workflow_state` is the user-visible checkpoint label
- `State 2.5`, `State 8`, and `State 10` are derived documentation checkpoints layered on top of canonical phase artifacts
- `State 9` represents canonical archive completion

## Phase 1 Documentation Outputs

In Phase 1, the documentation layer stays text-only:

- proposal/spec/design/tasks phases return paste-ready Notion-oriented notes inline
- proposal also returns a paste-ready `State 2.5 GitHub Issue Draft`
- verify returns the paste-ready `State 8 Pull Request Draft / Open PR`
- archive returns the paste-ready `State 10 Medium Backlog Note`
- these outputs are derived from canonical artifacts and session context; they are not live integrations and do not replace the canonical artifacts

## OpenSpec File Structure

When `openspec` mode is enabled, a change can produce a self-contained folder:

```
openspec/
├── config.yaml                        ← Project context (stack, conventions)
├── specs/                             ← Source of truth: how the system works TODAY
│   ├── auth/spec.md
│   ├── export/spec.md
│   └── ui/spec.md
└── changes/
    ├── add-csv-export/                ← Active change
    │   ├── proposal.md                ← WHY + SCOPE + APPROACH
    │   ├── specs/                     ← Delta specs (ADDED/MODIFIED/REMOVED)
    │   │   └── export/spec.md
    │   ├── design.md                  ← HOW (architecture decisions)
    │   └── tasks.md                   ← WHAT (implementation checklist)
    └── archive/                       ← Completed changes (audit trail)
        └── 2026-02-16-fix-auth/
```
