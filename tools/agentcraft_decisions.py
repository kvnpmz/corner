#!/usr/bin/env python3
"""Allowlisted Root-side watcher for AgentCraft permission decisions.

This script does NOT edit the Foreman, tasks, worktrees, gate, thresholds,
profile or reference video. It connects to the running Foreman through the
same public WebSocket protocol as the `agentcraft` CLI and answers only the
permission decisions that match a conservative allowlist.

Default mode is dry run. Use --apply to actually send answers.

Usage:
    python3 tools/agentcraft_decisions.py --dry-run --once --port 7879
    AGENTCRAFT_PORT=7878 python3 tools/agentcraft_decisions.py --apply

The allowlist:
  * merge and question decisions are always left for the user
  * permission decisions with cwd inside any known AgentCraft worktree are candidates
  * reads from declared local roots are allowed
  * inline Python is stricter: absolute paths must stay in the worktree,
    apart from the declared Python executable
  * network, sudo, push, publish, deploy, profile edits, threshold edits and
    reference-frame copies are always left for the user

Worktree roots cover the four live foremen by default; use --worktree-root
to add another root. The publish deny uses a word-boundary regex so
verify_publish_inputs.py is not a false positive.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    import websocket
except ImportError:
    raise SystemExit("needs websocket-client: python3 -m pip install websocket-client")

HELLO = {"v": 1, "type": "hello", "modVersion": "cli", "protocol": 1}
DEFAULT_WORKTREE_ROOTS = [
    Path("/root/.agentcraft/goose/worktrees").resolve(),       # 7878
    Path("/root/.agentcraft/session2/worktrees").resolve(),    # 7879
    Path("/root/.agentcraft/film/worktrees").resolve(),        # 7880
    Path("/root/.agentcraft/keepwarm/worktrees").resolve(),    # 7881
]
READ_ROOTS = [
    Path("/workspace/assets").resolve(),
    Path("/workspace/shorts").resolve(),
    Path("/workspace/films").resolve(),
    Path("/workspace/frameloop").resolve(),
    Path("/workspace/rea-video").resolve(),
    Path("/workspace/tools").resolve(),
    Path("/workspace/venv").resolve(),
    Path("/workspace/HANDOFF.md").resolve(),
    Path("/workspace/HANDOFF_FILM_SYSTEM.md").resolve(),
    Path("/workspace/README.md").resolve(),
]
SCRATCH_ROOTS = [Path("/tmp").resolve()]
PYTHON_BINS = {
    str(Path("/workspace/venv/bin/python").resolve()),
    str(Path("/workspace/venv/bin/python3").resolve()),
}
DENY_WORDS = (
    "sudo", "git push", "curl ", "wget ", "pip install", "npm install",
    "pnpm install", "apt-get", "apt install", "docker push",
    "deploy", "rm -rf /", "chmod 777", "chown ", "ssh ", "scp ",
)
DENY_PATTERNS = (
    r"\bpublish\b",
)
FORBIDDEN_PATH_BITS = (
    "video-pass/profiles", "gates/profiles", "thresholds.json",
    "picture_gate.py", "gate_stills.py", "profile.json", "renderer_sha",
)


def log(line: str, path: Path) -> None:
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    text = "%s %s" % (stamp, line)
    print(text, flush=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(text + "\n")


def resolve(path: str) -> Path:
    return Path(path).expanduser().resolve()


def inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def inside_worktree(path: Path, roots: list[Path]) -> bool:
    return any(inside(path, root) for root in roots)


def cwd_of(decision: dict) -> Path | None:
    context = str(decision.get("context") or "")
    m = re.search(r"cwd:\s*(\S+)", context)
    if m:
        return resolve(m.group(1))
    question = str(decision.get("question") or "")
    m = re.search(r"cd\s+(\S+)", question)
    return resolve(m.group(1)) if m else None


def abs_paths(command: str) -> list[str]:
    found = []
    for raw in re.findall(r"(?<![\w])/(?:[^\s'\"<>|;&]+)", command):
        clean = raw.rstrip(".,:;)]}")
        if clean and clean not in found:
            found.append(clean)
    return found


def classify(decision: dict, extra_reads: list[Path],
             worktree_roots: list[Path]) -> tuple[bool, str]:
    if decision.get("kind") != "permission":
        return False, "kind is %s, not permission" % decision.get("kind")
    opts = [str(x) for x in decision.get("options") or []]
    if "Allow once" not in opts:
        return False, "no Allow once option"
    cwd = cwd_of(decision)
    if cwd is None:
        return False, "no cwd in decision"
    if not inside_worktree(cwd, worktree_roots):
        return False, "cwd outside worktrees: %s" % cwd
    question = str(decision.get("question") or "")
    low = question.lower()
    for word in DENY_WORDS:
        if word in low:
            return False, "deny word: %s" % word.strip()
    for pattern in DENY_PATTERNS:
        if re.search(pattern, low):
            return False, "deny pattern: %s" % pattern
    for bit in FORBIDDEN_PATH_BITS:
        if bit in low:
            return False, "forbidden path or setting: %s" % bit
    inline = ("<<" in question) or bool(re.search(r"\bpython\w*\s+-c\b", low))
    roots = READ_ROOTS + extra_reads + SCRATCH_ROOTS
    for raw in abs_paths(question):
        p = resolve(raw)
        if inside_worktree(p, worktree_roots) or inside(p, cwd):
            continue
        if raw in PYTHON_BINS or str(p) in PYTHON_BINS:
            continue
        if inline:
            return False, "inline command touches outside path: %s" % p
        if any(inside(p, root) for root in roots):
            continue
        return False, "outside path not on allowlist: %s" % p
    return True, "worktree-local safe permission"


def connect(port: int):
    ws = websocket.create_connection(
        "ws://127.0.0.1:%d" % port, timeout=None, suppress_origin=True)
    ws.send(json.dumps(HELLO))
    return ws


def answer(port: int, decision_id: str, apply: bool, log_path: Path) -> None:
    msg = {"v": 1, "type": "decision.answer",
           "decisionId": decision_id, "option": "Allow once"}
    if not apply:
        log("DRY would answer %s Allow once" % decision_id, log_path)
        return
    ws = connect(port)
    try:
        ws.send(json.dumps(msg))
        ws.settimeout(1)
        try:
            while True:
                reply = json.loads(ws.recv())
                if reply.get("re") == "decision.answer" or reply.get("type") == "ack":
                    log("ACK %s %s" % (decision_id,
                                       reply.get("ok", reply.get("error", ""))),
                        log_path)
                    break
        except Exception:
            pass
    finally:
        ws.close()
    log("SENT %s Allow once" % decision_id, log_path)


def decisions_from(message: dict) -> list[dict]:
    if message.get("type") == "decision.upsert":
        item = message.get("decision")
        return [item] if isinstance(item, dict) else []
    if message.get("type") == "snapshot":
        items = message.get("decisions") or []
        return [x for x in items if isinstance(x, dict)]
    return []


def process(items: list[dict], port: int, seen: set[str], apply: bool,
            log_path: Path, extra_reads: list[Path], max_answer: int,
            answered: list[str], worktree_roots: list[Path]) -> None:
    for decision in items:
        did = str(decision.get("id") or "")
        if not did or did in seen:
            continue
        seen.add(did)
        if decision.get("status") != "open":
            log("SKIP %s status=%s" % (did, decision.get("status")), log_path)
            continue
        ok, reason = classify(decision, extra_reads, worktree_roots)
        if not ok:
            log("SKIP %s %s" % (did, reason), log_path)
            continue
        if max_answer and len(answered) >= max_answer:
            log("SKIP %s max answers reached" % did, log_path)
            continue
        agent = decision.get("agentId", "?")
        task = decision.get("taskId", "?")
        log("MATCH %s agent=%s task=%s %s" % (did, agent, task, reason),
            log_path)
        answer(port, did, apply, log_path)
        answered.append(did)


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int,
                   default=int(os.environ.get("AGENTCRAFT_PORT", "7878")))
    p.add_argument("--dry-run", action="store_true",
                   help="print matches without sending answers (default)")
    p.add_argument("--apply", action="store_true",
                   help="actually send Allow once for matches")
    p.add_argument("--once", action="store_true",
                   help="process the first snapshot then exit")
    p.add_argument("--max", type=int, default=0,
                   help="maximum answers this run, 0 means unlimited")
    p.add_argument("--log", default="/tmp/agentcraft-decisions.log")
    p.add_argument("--allow-read", action="append", default=[],
                   help="extra read-only path to allow")
    p.add_argument("--worktree-root", action="append", default=[],
                   help="extra AgentCraft worktree root (repeatable)")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    apply = bool(args.apply and not args.dry_run)
    log_path = resolve(args.log)
    extra = [resolve(x) for x in args.allow_read]
    worktree_roots = [resolve(x) for x in args.worktree_root] or DEFAULT_WORKTREE_ROOTS
    seen: set[str] = set()
    answered: list[str] = []
    mode = "APPLY" if apply else "DRY-RUN"
    log("START port=%d mode=%s log=%s" % (args.port, mode, log_path), log_path)
    while True:
        try:
            ws = connect(args.port)
            got_snapshot = False
            while True:
                message = json.loads(ws.recv())
                items = decisions_from(message)
                if items:
                    process(items, args.port, seen, apply, log_path,
                            extra, args.max, answered, worktree_roots)
                if message.get("type") == "snapshot":
                    got_snapshot = True
                    if args.once:
                        ws.close()
                        log("DONE answered=%d" % len(answered), log_path)
                        return 0
        except KeyboardInterrupt:
            log("STOP answered=%d" % len(answered), log_path)
            return 0
        except Exception as exc:
            log("RECONNECT %s: %s" % (type(exc).__name__, exc), log_path)
            if args.once and got_snapshot:
                return 0
            time.sleep(2)


if __name__ == "__main__":
    raise SystemExit(main())
