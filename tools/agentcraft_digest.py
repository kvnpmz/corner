#!/usr/bin/env python3
"""Print a small AgentCraft status digest.

The full status output is large. Baseline byte sizes:
7879=387439, 7880=186977, 7881=268337, 7882=139795.
The digest keeps only the fields needed for review.

This tool reads status only. It writes no files. It changes no state.
"""
import argparse
import json
import math
import os
import subprocess
import sys

DEFAULT_PORTS = (7879, 7880, 7881, 7882)
REQUIRED_KEYS = (
    "v",
    "type",
    "foreman",
    "agents",
    "tasks",
    "decisions",
    "repos",
    "memory",
    "goal",
    "goals",
    "feed",
    "logs",
)
LIST_KEYS = ("agents", "tasks", "decisions", "repos", "goals", "feed", "logs")
ACTIVE_GOAL_STATUSES = ("active", "planning")
KNOWN_DECISION_STATUSES = ("open", "answered", "cancelled")
ACTIVITY_LIMIT = 48
COMMAND_TIMEOUT_SECONDS = 15
AGENTCRAFT_COMMAND = "agentcraft"


class DigestError(Exception):
    """Raised when status data is not safe to digest."""


def one_line(value):
    return " ".join(str(value).split())


def truncate(value, limit):
    if len(value) <= limit:
        return value
    return value[: limit - 3] + "..."


def object_list(payload, key):
    value = payload.get(key)
    if not isinstance(value, list):
        raise DigestError("%s must be a list" % key)
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            raise DigestError("%s[%d] must be an object" % (key, index))
    return value


def text_field(item, key, where):
    value = item.get(key)
    if not isinstance(value, str):
        raise DigestError("%s needs string field %s" % (where, key))
    return one_line(value)


def number_field(item, key, where):
    value = item.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DigestError("%s needs number field %s" % (where, key))
    if not math.isfinite(value):
        raise DigestError("%s has non-finite field %s" % (where, key))
    return value


def build_digest(port, payload):
    if not isinstance(payload, dict):
        raise DigestError("top-level JSON value must be an object")

    missing = [key for key in REQUIRED_KEYS if key not in payload]
    if missing:
        raise DigestError("missing top-level keys: %s" % ", ".join(missing))

    for key in LIST_KEYS:
        object_list(payload, key)

    goals = []
    for index, item in enumerate(payload["goals"]):
        where = "goals[%d]" % index
        status = text_field(item, "status", where)
        if status in ACTIVE_GOAL_STATUSES:
            goals.append({
                "id": text_field(item, "id", where),
                "status": status,
                "progress": number_field(item, "progress", where),
            })
    goals.sort(key=lambda row: (row["id"], row["status"]))

    agents = []
    for index, item in enumerate(payload["agents"]):
        where = "agents[%d]" % index
        state = text_field(item, "state", where)
        if state != "idle":
            activity = text_field(item, "activity", where)
            agents.append({
                "id": text_field(item, "id", where),
                "state": state,
                "activity": truncate(activity, ACTIVITY_LIMIT),
            })
    agents.sort(key=lambda row: (row["id"], row["state"], row["activity"]))

    blocked_tasks = []
    for index, item in enumerate(payload["tasks"]):
        where = "tasks[%d]" % index
        status = text_field(item, "status", where)
        if status == "blocked":
            blocked_tasks.append({
                "id": text_field(item, "id", where),
                "title": text_field(item, "title", where),
            })
    blocked_tasks.sort(key=lambda row: (row["id"], row["title"]))

    counts = {status: 0 for status in KNOWN_DECISION_STATUSES}
    open_decisions = []
    for index, item in enumerate(payload["decisions"]):
        where = "decisions[%d]" % index
        status = text_field(item, "status", where)
        counts[status] = counts.get(status, 0) + 1
        if status == "open":
            open_decisions.append({
                "id": text_field(item, "id", where),
                "agentId": text_field(item, "agentId", where),
                "kind": text_field(item, "kind", where),
            })
    open_decisions.sort(key=lambda row: (row["id"], row["agentId"], row["kind"]))

    ordered_counts = {status: counts[status] for status in KNOWN_DECISION_STATUSES}
    for status in sorted(key for key in counts if key not in KNOWN_DECISION_STATUSES):
        ordered_counts[status] = counts[status]

    return {
        "port": port,
        "goals": goals,
        "agents": agents,
        "blockedTasks": blocked_tasks,
        "openDecisions": open_decisions,
        "decisionCountByStatus": ordered_counts,
        "totalDecisionCount": len(payload["decisions"]),
    }


def read_port(port):
    env = os.environ.copy()
    env["AGENTCRAFT_PORT"] = str(port)
    command = [AGENTCRAFT_COMMAND, "status", "--json"]

    try:
        result = subprocess.run(
            command,
            env=env,
            capture_output=True,
            text=True,
            timeout=COMMAND_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return None, "agentcraft status --json timed out"
    except OSError as exc:
        reason = exc.strerror or str(exc)
        return None, "cannot run agentcraft: %s" % one_line(reason)

    if result.returncode != 0:
        message = "agentcraft status --json exit code %d" % result.returncode
        detail = truncate(one_line(result.stderr), 200)
        if detail:
            message += "; " + detail
        return None, message

    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        return None, "invalid JSON: %s" % exc.msg

    try:
        return build_digest(port, payload), None
    except DigestError as exc:
        return None, str(exc)


def format_plain(record):
    if "error" in record:
        return "port=%d error=%s" % (record["port"], one_line(record["error"]))

    goals = ",".join(
        "%s:%s:%s" % (row["id"], row["status"], row["progress"])
        for row in record["goals"]
    )
    agents = ",".join(
        "%s:%s:%s" % (row["id"], row["state"], row["activity"])
        for row in record["agents"]
    )
    blocked = ",".join(
        "%s:%s" % (row["id"], row["title"])
        for row in record["blockedTasks"]
    )
    open_decisions = ",".join(
        "%s:%s:%s" % (row["id"], row["agentId"], row["kind"])
        for row in record["openDecisions"]
    )
    counts = ",".join(
        "%s:%d" % (status, count)
        for status, count in record["decisionCountByStatus"].items()
    )

    return (
        "port=%d goals=[%s] agents=[%s] blockedTasks=[%s] "
        "openDecisions=[%s] decisionCountByStatus={%s} totalDecisionCount=%d"
        % (
            record["port"],
            goals,
            agents,
            blocked,
            open_decisions,
            counts,
            record["totalDecisionCount"],
        )
    )


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Print a compact AgentCraft status digest."
    )
    parser.add_argument(
        "--port",
        action="append",
        type=int,
        metavar="N",
        help="Read port N. Use this flag more than once to set the port list.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print one compact JSON object.",
    )
    args = parser.parse_args(argv)

    ports = args.port if args.port else list(DEFAULT_PORTS)
    seen = set()
    unique_ports = []
    for port in ports:
        if port not in seen:
            seen.add(port)
            unique_ports.append(port)
    return unique_ports, args.json


def main(argv=None):
    ports, as_json = parse_args(sys.argv[1:] if argv is None else argv)
    records = []
    failed = False

    for port in ports:
        record, error = read_port(port)
        if error:
            failed = True
            records.append({"port": port, "error": error})
        else:
            records.append(record)

    if as_json:
        output = {"ports": records}
        print(json.dumps(output, separators=(",", ":")))
    else:
        for record in records:
            print(format_plain(record))

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
