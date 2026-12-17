#!/usr/bin/env python3
"""Scripted stdio client test for server.py.

Runs the real MCP extension as a subprocess against a throwaway HOME with a
small Goose database and Claude transcript, then walks the protocol: initialize,
tools/list, resources/list, resources/read, every tool, error paths and the log.

  python3 -m unittest test_server
"""
import json
import os
from pathlib import Path
import select
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

HERE = Path(__file__).resolve().parent
SERVER = HERE / "server.py"
BOARD = HERE / "board.html"

GID = "20261214_99"
CSID = "44444444-dddd-7000-9999-000000000000"


def ago_utc(seconds):
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(time.time() - seconds))


def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def block_user(text):
    return {"type": "text", "text": text}


def block_tool_request(name, args):
    return {"type": "toolRequest",
            "toolCall": {"value": {"name": name, "arguments": args}}}


def block_tool_response(text):
    return {"type": "toolResponse",
            "toolResult": {"value": {"content": [{"type": "text", "text": text}]}}}


class Client:
    def __init__(self, proc):
        self.proc = proc
        self.next_id = 0

    def send(self, obj):
        self.proc.stdin.write(json.dumps(obj) + "\n")
        self.proc.stdin.flush()

    def call(self, method, params=None, timeout=40):
        self.next_id += 1
        msg_id = self.next_id
        self.send({"jsonrpc": "2.0", "id": msg_id, "method": method,
                   "params": params or {}})
        ready, _, _ = select.select([self.proc.stdout], [], [], timeout)
        if not ready:
            raise TimeoutError(f"no reply to {method}")
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError(f"server exited during {method}")
        msg = json.loads(line)
        if msg.get("id") != msg_id:
            raise AssertionError(f"unexpected id for {method}: {msg}")
        return msg

    def result(self, method, params=None):
        msg = self.call(method, params)
        if "error" in msg:
            raise AssertionError(f"{method} failed: {msg['error']}")
        return msg["result"]


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.home = Path(tmp.name)
        db_path = cls.home / ".local/share/goose/sessions/sessions.db"
        db_path.parent.mkdir(parents=True)
        projects = cls.home / ".claude/projects/-work"
        projects.mkdir(parents=True)
        sessions = cls.home / ".claude/sessions"
        sessions.mkdir(parents=True)

        with sqlite3.connect(db_path) as db:
            db.executescript("""
                CREATE TABLE sessions(
                    id TEXT PRIMARY KEY, name TEXT, session_type TEXT,
                    parent_session_id TEXT, provider_name TEXT, working_dir TEXT,
                    created_at TEXT, updated_at TEXT, recipe_json TEXT,
                    archived_at TEXT);
                CREATE TABLE messages(
                    id INTEGER PRIMARY KEY, session_id TEXT, role TEXT,
                    content_json TEXT, metadata_json TEXT, timestamp TEXT,
                    created_timestamp REAL);
            """)
            db.execute("INSERT INTO sessions VALUES (?,?,?,?,?,?,?,?,?,?)", (
                GID, "Fixture checks", "user", None, "opencode_go", "/work",
                ago_utc(900), ago_utc(0), None, None))
            rows = [
                (1, "user", [block_user("run the seam checks")]),
                (2, "assistant", [block_tool_request("Bash", {"command": "check"})]),
                (3, "user", [block_tool_response(
                    "PASS seam check\nEncoded part11 183.6")]),
            ]
            for mid, role, blocks in rows:
                db.execute("INSERT INTO messages VALUES (?,?,?,?,?,?,?)", (
                    mid, GID, role, json.dumps(blocks), "{}",
                    ago_utc(60), time.time() - 60))

        started = time.time() - 120
        (sessions / f"{int(started)}.json").write_text(json.dumps({
            "sessionId": CSID, "pid": int(started), "cwd": "/work",
            "name": "Claude fixture", "status": "busy",
            "startedAt": int(started * 1000),
            "statusUpdatedAt": int(time.time() * 1000),
        }))
        with (projects / f"{CSID}.jsonl").open("a") as f:
            f.write(json.dumps({
                "type": "assistant", "uuid": "m-1", "timestamp": iso_now(),
                "message": {"content": [{"type": "text",
                                         "text": "thinking about seam checks"}]},
            }) + "\n")

        env = dict(os.environ)
        env["HOME"] = str(cls.home)
        env["PYTHONUNBUFFERED"] = "1"
        cls.stderr_path = cls.home / "server.stderr"
        cls.proc = subprocess.Popen(
            [sys.executable, str(SERVER)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=open(cls.stderr_path, "w"), text=True, bufsize=1, env=env)
        cls.addClassCleanup(cls.stop)
        cls.client = Client(cls.proc)

    @classmethod
    def stop(cls):
        if cls.client.next_id:
            try:
                cls.client.send({"jsonrpc": "2.0",
                                 "method": "notifications/cancelled",
                                 "params": {}})
            except (OSError, ValueError):
                pass
        try:
            cls.proc.stdin.close()
        except (OSError, ValueError):
            pass
        try:
            cls.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            cls.proc.kill()
            cls.proc.wait(timeout=10)


    def test_01_initialize(self):
        result = self.client.result("initialize", {
            "protocolVersion": "2025-11-21",
            "clientInfo": {"name": "test_server", "version": "0"},
            "capabilities": {},
        })
        self.assertIn("protocolVersion", result)
        self.assertIn("tools", result["capabilities"])
        self.assertEqual(result["serverInfo"]["name"], "session_monitor")

    def test_02_tools_list(self):
        tools = self.client.result("tools/list")["tools"]
        names = [t["name"] for t in tools]
        self.assertEqual(names, ["monitor_board", "monitor_poll",
                                 "monitor_digest", "monitor_session",
                                 "monitor_settings"])
        by_name = {t["name"]: t for t in tools}
        self.assertEqual(by_name["monitor_board"]["_meta"]["ui"]["resourceUri"],
                         "ui://session-monitor/board")
        self.assertEqual(by_name["monitor_poll"]["_meta"]["ui"]["visibility"],
                         ["app"])
        self.assertEqual(by_name["monitor_settings"]["_meta"]["ui"]["visibility"],
                         ["app"])
        self.assertIn("id", by_name["monitor_session"]["inputSchema"]["required"])
        self.assertNotIn("_meta", by_name["monitor_digest"])

    def test_03_resources_list(self):
        resources = self.client.result("resources/list")["resources"]
        self.assertEqual(len(resources), 1)
        self.assertEqual(resources[0]["uri"], "ui://session-monitor/board")
        self.assertEqual(resources[0]["mimeType"], "text/html;profile=mcp-app")

    def test_04_resources_read(self):
        contents = self.client.result(
            "resources/read", {"uri": "ui://session-monitor/board"})["contents"]
        self.assertEqual(len(contents), 1)
        self.assertEqual(contents[0]["text"], BOARD.read_text())
        self.assertIn("monitor_poll", contents[0]["text"])
        self.assertIn("ui/message", contents[0]["text"])

    def test_05_board(self):
        result = self.client.result("tools/call", {"name": "monitor_board",
                                                   "arguments": {}})
        self.assertFalse(result.get("isError"))
        self.assertEqual(result["_meta"]["ui"]["resourceUri"],
                         "ui://session-monitor/board")
        self.assertNotIn("structuredContent", result)
        text = result["content"][0]["text"]
        self.assertTrue(text.startswith("board: "), text)
        self.assertLess(len(text), 200)

    def test_06_poll(self):
        result = self.client.result("tools/call", {"name": "monitor_poll",
                                                   "arguments": {}})
        data = result["structuredContent"]
        for key in ("now", "changed", "material", "pending_digest",
                    "last_digest_ts", "settings", "sessions",
                    "server_started_ts"):
            self.assertIn(key, data)
        self.assertEqual(len(data["sessions"]), 2)
        by_id = {r["id"]: r for r in data["sessions"]}
        self.assertEqual(set(by_id), {GID, CSID})
        row = by_id[GID]
        self.assertEqual(row["status"], "running")
        self.assertEqual(by_id[CSID]["status"], "running")
        self.assertEqual(row["tally_text"][:6], "[text:")
        self.assertIn("tool", row["tally"])
        self.assertTrue(row["changed"])
        self.assertTrue(data["pending_digest"])
        again = self.client.result("tools/call", {"name": "monitor_poll",
                                                  "arguments": {}})
        self.assertEqual(again["structuredContent"]["now"], data["now"])

    def test_07_session_drilldown(self):
        result = self.client.result("tools/call", {
            "name": "monitor_session", "arguments": {"id": GID, "n": 6}})
        text = result["content"][0]["text"]
        self.assertIn(GID, text)
        self.assertIn("PASS seam check", text)
        self.assertLessEqual(len(text), 4000)

    def test_08_settings(self):
        got = self.client.result("tools/call", {"name": "monitor_settings",
                                                "arguments": {}})
        self.assertEqual(got["structuredContent"]["routine_minutes"], 5)
        self.assertFalse(got["structuredContent"]["paused"])

        written = self.client.result("tools/call", {
            "name": "monitor_settings",
            "arguments": {"routine_minutes": 10, "paused": True}})
        self.assertTrue(written["structuredContent"]["paused"])
        self.assertEqual(written["structuredContent"]["routine_minutes"], 10)
        path = self.home / ".local/share/goose/session-monitor/settings.json"
        saved = json.loads(path.read_text())
        self.assertTrue(saved["paused"])
        self.assertEqual(saved["routine_minutes"], 10)

        bad = self.client.result("tools/call", {
            "name": "monitor_settings", "arguments": {"routine_minutes": 0}})
        self.assertTrue(bad.get("isError"))

        self.client.result("tools/call", {
            "name": "monitor_settings",
            "arguments": {"routine_minutes": 5, "paused": False}})

    def test_09_digest(self):
        first = self.client.result("tools/call", {"name": "monitor_digest",
                                                  "arguments": {}})
        text = first["content"][0]["text"]
        self.assertIn(GID, text)
        self.assertIn("PASS seam check", text)
        self.assertNotIn("sk-", text)

        poll = self.client.result("tools/call", {"name": "monitor_poll",
                                                 "arguments": {}})
        self.assertFalse(poll["structuredContent"]["pending_digest"])
        self.assertFalse(poll["structuredContent"]["changed"])

        second = self.client.result("tools/call", {"name": "monitor_digest",
                                                   "arguments": {}})
        self.assertEqual(second["content"][0]["text"], "No change.")

    def test_10_errors(self):
        unknown_tool = self.client.result("tools/call", {
            "name": "no_such_tool", "arguments": {}})
        self.assertTrue(unknown_tool.get("isError"))

        unknown_method = self.client.call("no/such/method")
        self.assertEqual(unknown_method["error"]["code"], -32601)

        missing = self.client.result("tools/call", {
            "name": "monitor_session", "arguments": {}})
        self.assertIn("needs an id", missing["content"][0]["text"])

        bad_resource = self.client.call("resources/read", {"uri": "ui://nope"})
        self.assertEqual(bad_resource["error"]["code"], -32601)

    def test_11_log(self):
        log_path = self.home / ".local/share/goose/session-monitor/server.log"
        self.assertTrue(log_path.exists())
        log = log_path.read_text()
        self.assertIn("START pid", log)
        self.assertIn("CALL monitor_poll", log)
        self.assertIn("CALL monitor_digest", log)
        self.assertIn("SETTINGS", log)

    def test_13_board_supersession(self):
        def poll(inst, boot=False):
            r = self.client.result("tools/call", {
                "name": "monitor_poll",
                "arguments": {"inst": inst, "boot": boot}})
            return r["structuredContent"]

        old = poll("oldboard", boot=True)
        self.assertFalse(old["superseded"])
        new = poll("newboard", boot=True)
        self.assertFalse(new["superseded"])
        self.assertTrue(poll("oldboard")["superseded"])
        self.assertTrue(poll("oldboard")["superseded"])
        self.assertFalse(poll("oldboard", boot=True)["superseded"])
        self.assertTrue(poll("newboard")["superseded"])
        plain = self.client.result("tools/call", {"name": "monitor_poll",
                                                  "arguments": {}})
        self.assertFalse(plain["structuredContent"]["superseded"])
        active = self.home / ".local/share/goose/session-monitor/active_board.json"
        self.assertEqual(json.loads(active.read_text())["inst"], "oldboard")

    def test_12_ping_and_discover(self):
        self.assertEqual(self.client.result("ping"), {})
        discover = self.client.call("server/discover")
        self.assertEqual(discover["error"]["code"], -32601)
        again = self.client.result("initialize", {"protocolVersion": "2025-11-25"})
        self.assertEqual(again["serverInfo"]["name"], "session_monitor")


if __name__ == "__main__":
    unittest.main(verbosity=2)
