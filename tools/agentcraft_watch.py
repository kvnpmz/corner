#!/usr/bin/env python3
"""Safe launcher for the AgentCraft decision watcher.

This script builds command lines for tools/agentcraft_decisions.py.
It does not answer decisions. It does not connect to a Foreman port.
It writes no files by itself.

Default mode prints the commands. No command runs. No file is written.
With --execute, it runs the commands one by one. Only the existing
watcher writes the log.

Fixed rules:

* The first command for each port starts with --dry-run.
* --apply needs --execute and --approved-ids.
* --approved-ids alone is an error. The script refuses to continue.
* Port 7882 always gets /root/.agentcraft/bunker-rebuild/worktrees.
* --extra-root adds roots for the other ports. Adding
  /workspace/films/001-first-3d-film needs user approval. Current 7880
  decisions have cwd in that path.
* The script never builds an answer for a merge or question decision.
  It relies on the existing watcher. The watcher skips those kinds.
* --approved-ids is a gate, not an id filter. The watcher has no id
  filter. This script does not pick ids to answer. Review the ids
  before you use --apply.
"""
from __future__ import annotations

import argparse
import re
import shlex
import subprocess
import sys

WATCHER = "/workspace/tools/agentcraft_decisions.py"
DEFAULT_PORTS = [7879, 7880, 7881, 7882]
DEFAULT_MAX = 5
DEFAULT_LOG = "/workspace/reports/agentcraft-watch.log"
BUNKER_ROOT = "/root/.agentcraft/bunker-rebuild/worktrees"
FILM_ROOT = "/workspace/films/001-first-3d-film"
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def parse_args(argv=None):
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--port", type=int, action="append", default=None,
                   help="Foreman port. Repeat for more ports. Default: 7879 7880 7881 7882.")
    p.add_argument("--extra-root", action="append", default=[],
                   help="Extra worktree root. Absolute path. Repeat for more roots.")
    p.add_argument("--max", type=int, default=DEFAULT_MAX,
                   help="Maximum answers per watcher run. Default: 5. Use 0 for no limit.")
    p.add_argument("--log", default=DEFAULT_LOG,
                   help="Watcher log path. Default: /workspace/reports/agentcraft-watch.log.")
    p.add_argument("--execute", action="store_true",
                   help="Run the commands. Without this flag, only print them.")
    p.add_argument("--apply", action="store_true",
                   help="Let the watcher send answers. Needs --execute and --approved-ids.")
    p.add_argument("--approved-ids", default="",
                   help="Comma list of decision ids reviewed by the user.")
    return p.parse_args(argv)


def fail(message):
    print("ERROR: %s" % message, file=sys.stderr)
    raise SystemExit(2)


def validate(args):
    ports = list(args.port) if args.port else list(DEFAULT_PORTS)
    for port in ports:
        if port < 1 or port > 65535:
            fail("port is out of range: %s" % port)
    if args.max < 0:
        fail("--max must be 0 or more")
    if not args.log.strip():
        fail("--log must not be empty")

    for root in args.extra_root:
        if not root.startswith("/"):
            fail("--extra-root must be an absolute path: %s" % root)

    ids = [part.strip() for part in args.approved_ids.split(",") if part.strip()]
    if args.approved_ids.strip() and not ids:
        fail("--approved-ids has no decision id")
    for did in ids:
        if not ID_RE.match(did):
            fail("bad decision id: %s" % did)

    if ids and not args.apply:
        fail("--approved-ids needs --apply. Refuse to continue.")
    if args.apply and not args.execute:
        fail("--apply needs --execute. Refuse to continue.")
    if args.apply and not ids:
        fail("--apply needs --approved-ids with ids reviewed by the user.")

    return ports, ids


def build_command(port, args, mode):
    # The watcher treats --dry-run as stronger than --apply.
    # An apply command uses --apply and does not use --dry-run.
    cmd = ["python3", WATCHER, "--" + mode, "--once",
           "--port", str(port), "--max", str(args.max), "--log", args.log]
    roots = ([BUNKER_ROOT] if port == 7882 else []) + list(args.extra_root)
    seen = set()
    for root in roots:
        if root not in seen:
            seen.add(root)
            cmd.extend(["--worktree-root", root])
    return cmd


def command_list(ports, args):
    items = []
    for port in ports:
        items.append((port, "dry-run", build_command(port, args, "dry-run")))
        if args.apply and args.execute:
            items.append((port, "apply", build_command(port, args, "apply")))
    return items


def show(cmd):
    return " ".join(shlex.quote(part) for part in cmd)


def print_commands(ports, args, ids):
    print("# Print only. No command ran. No file was written.")
    print("# Log path printed here, not opened here: %s" % args.log)
    if any(r.rstrip("/") == FILM_ROOT for r in args.extra_root):
        print("# User approval is required for the film root at 7880: %s" % FILM_ROOT)
    for port, mode, cmd in command_list(ports, args):
        print("# port=%s mode=%s reviewed_ids=%s" % (port, mode, ",".join(ids) or "-"))
        print(show(cmd))


def execute_commands(ports, args, ids):
    print("# Execute mode. The watcher writes the log: %s" % args.log)
    for port, mode, cmd in command_list(ports, args):
        print("# RUN port=%s mode=%s reviewed_ids=%s" % (port, mode, ",".join(ids) or "-"))
        print("$ " + show(cmd))
        code = subprocess.run(cmd, check=False).returncode
        print("# exit=%s" % code)


def main(argv=None):
    args = parse_args(argv)
    ports, ids = validate(args)
    if args.execute:
        execute_commands(ports, args, ids)
    else:
        print_commands(ports, args, ids)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
