# AgentCraft Status Digest

`agentcraft_digest.py` prints a short digest of AgentCraft status.
It reads only. It writes no files. It does not answer decisions.

## Command

```sh
python3 tools/agentcraft_digest.py
python3 tools/agentcraft_digest.py --port 9000 --port 9001
python3 tools/agentcraft_digest.py --json
```

Default ports are `7879`, `7880`, `7881`, and `7882`.
Use each repeated `--port` flag to set the port list.
For each port, the script runs `agentcraft status --json` with `AGENTCRAFT_PORT` set to that port.
The command uses `subprocess.run` with a list of arguments. No shell is used.
The command has a fixed timeout and captures stdout and stderr.

The default output is plain text with one line per port.
`--json` prints one compact JSON object.

## Fields printed

- `port`: the port read.
- `goals`: goals with status `active` or `planning`. Each goal has `id`, `status`, and `progress`.
- `agents`: agents with a state other than `idle`. Each agent has `id`, `state`, and `activity`. Activity is cut to 48 characters.
- `blockedTasks`: tasks with status `blocked`. Each task has `id` and `title`.
- `openDecisions`: decisions with status `open`. Each decision has `id`, `agentId`, and `kind`.
- `decisionCountByStatus`: count of decisions for each status. Unknown statuses are included.
- `totalDecisionCount`: count of all decisions.

The digest does not print feed text.
The digest does not print decision question bodies.

## Fail-closed rules

The script marks a port as failed when any of these is true:

- `agentcraft status --json` exits with a non-zero code.
- The output is not valid JSON.
- A required top-level key is missing.
- A needed list has the wrong type.
- A needed item field is missing or has the wrong type.
- The command cannot run or times out.

For a failed port, the script prints a short error for that port.
It keeps reading the other ports.
It exits with code `1` if any port failed.
It exits with code `0` only if all ports passed.

Required top-level keys are `v`, `type`, `foreman`, `agents`, `tasks`, `decisions`, `repos`, `memory`, `goal`, `goals`, `feed`, and `logs`.

## No-write guarantee

The script opens no file for writing.
It creates no logs and no temporary files.
It calls only `agentcraft status --json`.
It does not call `agentcraft answer`.
It does not call any state-changing command.
