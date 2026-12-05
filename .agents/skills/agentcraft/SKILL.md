---
name: agentcraft
description: Drive AgentCraft (multi-agent Claude orchestrator) from the CLI. Use when user wants to submit goals, message agents, add repos, answer decisions, pause/resume/stop agents.
---
# AgentCraft CLI

> **Status 2026-12-05 — there is no `agentcraft` command installed.** Nothing by that
> name is on `PATH`, and `AGENTCRAFT_PORT` has no client. The code was moved to
> `archive/legacy/agentcraft/`: the Foreman runs from `foreman/` with `npm start`
> (`node --import tsx src/main.ts`), and the working clients are
> `archive/legacy/agentcraft/tools/{foremancli,devcli}.mjs`. The verb list below is the
> old CLI's surface, kept for reference — do not rely on it until a CLI is reinstalled.

Commands (historical):
- `agentcraft goal <text>` — submit a new goal
- `agentcraft message <agent|all> <text>` — message an agent
- `agentcraft repo add <path>` — register a repo
- `agentcraft pause|resume|stop <agent>`
- `agentcraft answer <decisionId> <option>` — answer a decision (Merge/Request changes/Reject, Allow once, etc.)
- `agentcraft` (no args) — usage

Env: `AGENTCRAFT_PORT` (default 7878), `AGENTCRAFT_HOME`. Foreman must be running (`AGENTCRAFT_BACKEND=sim` for demos).

Pipe output through `jq` for filtering, e.g. `agentcraft goal "..." | jq -c '.type'`.