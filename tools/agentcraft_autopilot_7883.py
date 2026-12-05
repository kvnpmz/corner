#!/usr/bin/env python3
"""Persistent decision autopilot for AgentCraft port 7883.

Allow-list policy matches Section 3 of the film handoff:
  * permission decisions with cwd in the named repo or 7883 worktrees are allowed
    when the command stays local/read-only and uses declared local tools;
  * network, publish, sudo, threshold/gate/profile/renderer edits, old ports,
    outside writes and copied/extracted reference frames are Deny;
  * merge and question decisions are left for Root.

It imports the existing conservative classifier from agentcraft_decisions.py
and adds the extra denials above. It never edits the Foreman or repo files.
"""
from __future__ import annotations

import importlib.util
import json
import re
import time
from pathlib import Path

import websocket

WATCHER = Path("/workspace/tools/agentcraft_decisions.py")
PORT = 7883
REPO_ROOT = Path("/workspace/films/001-first-3d-film").resolve()
WORKTREE_ROOT = Path("/root/.agentcraft/film-clean/worktrees").resolve()
EXTRA_READS = [Path("/workspace/HANDOFF_CLEANUP_AND_NEXT_FILM.md").resolve()]
OLD_PORTS = ("7878", "7879", "7880", "7881")
HELLO = {"v": 1, "type": "hello", "modVersion": "cli", "protocol": 1}


def load_watcher_module():
    spec = importlib.util.spec_from_file_location("ac_decisions", WATCHER)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


M = load_watcher_module()
ROOTS = [REPO_ROOT, WORKTREE_ROOT]
seen: set[str] = set()


def connect():
    ws = websocket.create_connection(
        "ws://127.0.0.1:%d" % PORT, timeout=None, suppress_origin=True)
    ws.send(json.dumps(HELLO))
    return ws


def send_answer(decision_id: str, option: str) -> None:
    ws = connect()
    try:
        ws.send(json.dumps({
            "v": 1,
            "type": "decision.answer",
            "decisionId": decision_id,
            "option": option,
        }))
        ws.settimeout(1)
        try:
            while True:
                reply = json.loads(ws.recv())
                if reply.get("re") == "decision.answer" or reply.get("type") == "ack":
                    break
        except Exception:
            pass
    finally:
        ws.close()
    print("ANSWER %s %s" % (decision_id, option), flush=True)


def extra_denial(question: str) -> str:
    low = question.lower()
    for port in OLD_PORTS:
        if re.search(r"(?<!\d)%s(?!\d)" % port, low):
            return "old port %s" % port
    if re.search(r"\b(copy|copied|cp|extract|screenshot|grab|clone)\b.{0,60}\bframe", low):
        return "copied/extracted frame"
    if "threshold" in low:
        return "threshold edit"
    if re.search(r"\b(edit|change|write|modify|set|tweak|update)\b.{0,60}\b(gate|profile|renderer|threshold)\b", low):
        return "gate/profile/renderer edit"
    if re.search(r"\b(gate|profile|renderer|threshold)\b.{0,60}\b(edit|change|write|modify|set|tweak|update)\b", low):
        return "gate/profile/renderer edit"
    return ""


def handle(decision: dict) -> None:
    did = str(decision.get("id") or "")
    if not did or did in seen:
        return
    seen.add(did)
    if decision.get("status") != "open":
        return
    kind = decision.get("kind")
    if kind != "permission":
        print("LEAVE %s kind=%s" % (did, kind), flush=True)
        return
    question = str(decision.get("question") or "")
    deny = extra_denial(question)
    if not deny:
        ok, reason = M.classify(decision, EXTRA_READS, ROOTS)
        if not ok:
            deny = reason
    if deny:
        print("DENY %s %s" % (did, deny), flush=True)
        send_answer(did, "Deny")
    else:
        print("ALLOW %s %s" % (did, reason), flush=True)
        send_answer(did, "Allow once")


def main() -> int:
    print("START port=%d roots=%s extra_reads=%s" % (
        PORT, [str(x) for x in ROOTS], [str(x) for x in EXTRA_READS]), flush=True)
    while True:
        try:
            ws = connect()
            while True:
                message = json.loads(ws.recv())
                for decision in M.decisions_from(message):
                    handle(decision)
        except KeyboardInterrupt:
            print("STOP", flush=True)
            return 0
        except Exception as exc:
            print("RECONNECT %s: %s" % (type(exc).__name__, exc), flush=True)
            time.sleep(2)


if __name__ == "__main__":
    raise SystemExit(main())
