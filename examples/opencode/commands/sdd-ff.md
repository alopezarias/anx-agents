---
description: Fast-forward all SDD planning phases — proposal through tasks
agent: sdd-orchestrator
---

Follow the SDD orchestrator workflow to fast-forward all planning phases for change "$ARGUMENTS".

WORKFLOW:
Run these sub-agents in sequence:
1. sdd-propose — create the proposal
2. sdd-spec — write specifications
3. sdd-design — create technical design
4. sdd-tasks — break down into implementation tasks

Present a combined summary after ALL phases complete (not between each one).

PLANNING OUTPUT BUNDLE:
- Include the derived proposal note from `State 2 Propose`
- Include the paste-ready `State 2.5 GitHub Issue Draft`
- Include the derived spec note from `State 3 Spec`
- Include the derived design note from `State 4 Design`
- Include the derived task note from `State 5 Tasks`, grouped under exact buckets `todo`, `in_progress`, and `done`
- Keep all outputs as Phase 1 structured text only; do NOT claim live Notion or GitHub actions

CONTEXT:
- Working directory: !`echo -n "$(pwd)"`
- Current project: !`echo -n "$(basename $(pwd))"`
- Change name: $ARGUMENTS
- Artifact store mode: engram

ENGRAM NOTE:
Sub-agents handle persistence automatically. Each phase saves its artifact to engram with topic_key "sdd/$ARGUMENTS/{type}" where type is: proposal, spec, design, tasks.

OVERLAY STATE NOTE:
- The canonical planning DAG stays `proposal -> spec + design -> tasks`.
- The documentation layer is an overlay on top of that DAG, not a replacement for it.

Read the orchestrator instructions to coordinate this workflow. Do NOT execute phase work inline — delegate to sub-agents.
