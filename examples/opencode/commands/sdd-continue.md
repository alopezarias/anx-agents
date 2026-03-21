---
description: Continue the next SDD phase in the dependency chain
agent: sdd-orchestrator
---

Follow the SDD orchestrator workflow to continue the active change.

WORKFLOW:
1. Check which artifacts already exist for the active change (proposal, specs, design, tasks)
2. Determine the next phase needed based on the dependency graph:
   proposal → [specs ∥ design] → tasks → apply → verify → archive
3. Check whether any derived overlay checkpoints are now ready or still pending (`State 2.5` after proposal, `State 8` after verify, `State 10` after archive)
4. Launch the appropriate sub-agent(s) for the next canonical phase without changing the dependency graph
5. Present the result, including any newly available paste-ready documentation outputs, and ask the user to proceed

CONTEXT:
- Working directory: !`echo -n "$(pwd)"`
- Current project: !`echo -n "$(basename $(pwd))"`
- Change name: $ARGUMENTS
- Artifact store mode: engram

ENGRAM NOTE:
To check which artifacts exist, search: mem_search(query: "sdd/$ARGUMENTS/", project: "{project}") to list all artifacts for this change.
Sub-agents handle persistence automatically with topic_key "sdd/$ARGUMENTS/{type}".

OVERLAY STATE NOTE:
- Keep `canonical_phase` as the source of truth for phase ordering.
- Use `workflow_state` only to surface visible checkpoints `0, 1, 2, 2.5, 3, 4, 5, 6, 7, 8, 9, 10`.
- Derived checkpoints are Phase 1 text outputs, not extra canonical phases.

Read the orchestrator instructions to coordinate this workflow. Do NOT execute phase work inline — delegate to sub-agents.
