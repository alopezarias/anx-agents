---
description: Start a new SDD change — runs exploration then creates a proposal
agent: sdd-orchestrator
---

Follow the SDD orchestrator workflow for starting a new change named "$ARGUMENTS".

WORKFLOW:
1. Launch sdd-explore sub-agent to investigate the codebase for this change
2. Present the exploration summary to the user
3. Launch sdd-propose sub-agent to create a proposal based on the exploration
4. Present the proposal summary plus the derived proposal note
5. Surface the `State 2.5 GitHub Issue Draft` checkpoint as a paste-ready output derived from the proposal
6. Keep the canonical DAG unchanged: proposal remains complete before offering spec and design as the next canonical phases
7. Ask the user if they want to continue with specs and design

CONTEXT:
- Working directory: !`echo -n "$(pwd)"`
- Current project: !`echo -n "$(basename $(pwd))"`
- Change name: $ARGUMENTS
- Artifact store mode: engram

ENGRAM NOTE:
Sub-agents handle persistence automatically. Each phase saves its artifact to engram with topic_key "sdd/$ARGUMENTS/{type}".

OVERLAY STATE NOTE:
- Treat `State 2 Propose` and `State 2.5 GitHub Issue Draft` as user-visible overlay checkpoints.
- The issue draft is Phase 1 paste-ready text only. Do NOT claim a live GitHub issue was created.
- Do NOT treat `State 2.5` as a replacement for the canonical proposal artifact.

Read the orchestrator instructions to coordinate this workflow. Do NOT execute phase work inline — delegate to sub-agents.
