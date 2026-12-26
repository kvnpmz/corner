#!/usr/bin/env python3
"""Scripted stdio client test for server.py.

Runs the real MCP extension as a subprocess against a throwaway HOME with a
small Goose database and Claude transcript, then walks the protocol: initialize,
tools/list, resources/list, resources/read, every tool, error paths and the log.

  python3 -m unittest test_server
"""
import hashlib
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

import server

HERE = Path(__file__).resolve().parent
SERVER = HERE / "server.py"
BOARD = HERE / "board.html"
HASH = hashlib.sha256(BOARD.read_bytes()).hexdigest()[:8]
URI = "ui://session-monitor/strip-computer-" + HASH
PHONE_URI = "ui://session-monitor/strip-phone-" + HASH
GOOSE_STANDIN = ("import subprocess, sys; "
                 "sys.exit(subprocess.call([sys.executable, sys.argv[1]]))")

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


HOW_LINE = ("When your other chats change, a tick shows up here within about 5 min. "
            'Type "update" to check now, "every 10 minutes" to change how often, '
            '"pause" to stop ticks, or "resume" to turn ticks back on.')


class Client:
    def __init__(self, proc):
        self.proc = proc
        self.next_id = 0
        self.notes = []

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
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError(f"server exited during {method}")
            msg = json.loads(line)
            if "id" in msg or "method" not in msg:
                break
            self.notes.append(msg["method"])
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
        env.pop("GOOSE_SERVER__SECRET_KEY", None)
        env.pop("AGENT_SESSION_ID", None)
        env["HOME"] = str(cls.home)
        env["PYTHONUNBUFFERED"] = "1"
        cls.env = env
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


    def under_goose(self, host, chat):
        """A server whose parent looks like a Goose server bound to that host."""
        env = dict(self.env, AGENT_SESSION_ID=chat, GOOSE_SERVER__SECRET_KEY="test-key")
        proc = subprocess.Popen(
            [sys.executable, "-c", GOOSE_STANDIN, str(SERVER), "serve", "--host", host,
             "--port", "9"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1, env=env)
        self.addCleanup(proc.stdout.close)
        self.addCleanup(proc.wait, 10)
        self.addCleanup(proc.stdin.close)
        return Client(proc)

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
                                 "monitor_settings", "monitor_dismiss"])
        by_name = {t["name"]: t for t in tools}
        self.assertEqual(by_name["monitor_board"]["_meta"]["ui"]["resourceUri"], URI)
        self.assertEqual(by_name["monitor_poll"]["_meta"]["ui"]["visibility"],
                         ["app"])
        self.assertNotIn("_meta", by_name["monitor_settings"])
        self.assertNotIn("_meta", by_name["monitor_dismiss"])
        self.assertIn("id", by_name["monitor_session"]["inputSchema"]["required"])
        self.assertNotIn("_meta", by_name["monitor_digest"])

    def test_03_resources_list(self):
        resources = self.client.result("resources/list")["resources"]
        self.assertEqual(len(resources), 1)
        self.assertEqual(resources[0]["uri"], URI)
        self.assertEqual(resources[0]["mimeType"], "text/html;profile=mcp-app")

    def test_04_resources_read(self):
        contents = self.client.result(
            "resources/read", {"uri": URI})["contents"]
        self.assertEqual(len(contents), 1)
        self.assertEqual(contents[0]["text"], BOARD.read_text())
        self.assertFalse(contents[0]["_meta"]["ui"]["prefersBorder"])
        self.assertIn("monitor_poll", contents[0]["text"])
        self.assertIn("ui/message", contents[0]["text"])
        old = self.client.result(
            "resources/read", {"uri": "ui://session-monitor/board"})["contents"]
        self.assertEqual(old[0]["text"], BOARD.read_text())

    def test_05_board(self):
        result = self.client.result("tools/call", {"name": "monitor_board",
                                                   "arguments": {}})
        self.assertFalse(result.get("isError"))
        self.assertEqual(result["_meta"]["ui"]["resourceUri"], URI)
        self.assertNotIn("structuredContent", result)
        lines = result["content"][0]["text"].splitlines()
        self.assertEqual(len(lines), 3, lines)
        self.assertTrue(lines[0].startswith("board: "), lines)
        self.assertIn("updates: every 5 min.", lines[0])
        self.assertEqual(lines[1], "Reply with exactly this and nothing else:")
        self.assertEqual(lines[2], HOW_LINE)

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
        self.assertEqual(written["content"][0]["text"],
                         'Ticks are paused. Type "resume" to turn ticks back on.'
                         "\nwaiting on you: nothing")
        self.assertEqual(written["structuredContent"]["routine_minutes"], 10)
        path = self.home / ".local/share/goose/session-monitor/settings.json"
        saved = json.loads(path.read_text())
        self.assertTrue(saved["paused"])
        self.assertEqual(saved["routine_minutes"], 10)

        bad = self.client.result("tools/call", {
            "name": "monitor_settings", "arguments": {"routine_minutes": 0}})
        self.assertFalse(bad.get("isError"))
        self.assertIn("from 1 to 60", bad["content"][0]["text"])

        back = self.client.result("tools/call", {
            "name": "monitor_settings",
            "arguments": {"routine_minutes": 20, "paused": False}})
        self.assertIn("within about 20 min", back["structuredContent"]["summary"])
        self.client.result("tools/call", {
            "name": "monitor_settings", "arguments": {"routine_minutes": 5}})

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
        self.assertEqual(second["content"][0]["text"],
                         "No change.\nwaiting on you: nothing")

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

    def test_14_waiting_named_until_dismissed(self):
        def tool(name, **args):
            return self.client.result("tools/call",
                                      {"name": name, "arguments": args})["content"][0]["text"]

        with (self.home / f".claude/projects/-work/{CSID}.jsonl").open("a") as f:
            f.write(json.dumps({
                "type": "assistant", "uuid": "m-2", "timestamp": iso_now(),
                "message": {"content": [{"type": "text",
                                         "text": "Should I ship it?"}]},
            }) + "\n")
        record = next((self.home / ".claude/sessions").glob("*.json"))
        record.write_text(json.dumps(dict(json.loads(record.read_text()),
                                          status="idle")))
        self.assertIn('"Should I ship it?"', tool("monitor_digest"))
        self.assertEqual(tool("monitor_board").splitlines()[-1],
                         'Waiting on you: Claude fixture ("Should I ship it?")')
        self.assertIn("Should I ship it?", tool("monitor_settings"))
        self.assertTrue(tool("monitor_dismiss", id=CSID).startswith(
            'Dropped "Claude fixture".\nwaiting on you: nothing'))
        self.assertIn("waiting on you: nothing", tool("monitor_digest"))

    def call_on(self, client, name, **args):
        return client.result("tools/call", {"name": name, "arguments": args})

    def said(self, client, name):
        return self.call_on(client, name)["content"][0]["text"]

    def replaced(self, client, inst):
        data = self.call_on(client, "monitor_poll", inst=inst, boot=True)
        return data["structuredContent"]["superseded"]

    def owner(self):
        record = self.home / ".local/share/goose/session-monitor/phone_board.json"
        return json.loads(record.read_text())

    def add_message(self, number, chat, blocks):
        with sqlite3.connect(self.home / ".local/share/goose/sessions/sessions.db") as db:
            db.execute("INSERT INTO messages VALUES (?,?,?,?,?,?,?)", (
                number, chat, "user", json.dumps(blocks), "{}",
                ago_utc(60), time.time() - 60))

    def test_15_a_phone_monitor_takes_over_from_the_computer(self):
        folder = self.home / ".local/share/goose/session-monitor"

        def panel(client, uri):
            return client.result("resources/read", {"uri": uri})["contents"][0]["text"]

        computer = self.under_goose("127.0.0.1", "20261214_1")
        phone = self.under_goose("0.0.0.0", GID)
        self.assertIn(HOW_LINE, self.said(computer, "monitor_board"))
        self.assertEqual((self.owner()["chat"], self.owner()["phone"]), ("20261214_1", False))
        self.assertFalse(self.replaced(computer, "desk"))

        self.assertEqual(self.said(phone, "monitor_board").splitlines()[2], HOW_LINE)
        self.assertEqual((self.owner()["chat"], self.owner()["phone"]), (GID, True))
        self.assertIn("TICKER started " + GID, (folder / "server.log").read_text())
        self.assertIn(HOW_LINE, self.said(phone, "monitor_settings"))
        self.assertTrue(self.replaced(computer, "desk"))
        self.assertIn("This chat gets no ticks", self.said(computer, "monitor_settings"))

        uri = phone.result("resources/list")["resources"][0]["uri"]
        self.assertEqual(uri, PHONE_URI)
        self.assertIn("var ON_PHONE = true;", panel(computer, PHONE_URI))
        self.assertIn("var ON_PHONE = false;", panel(phone, URI))

    def test_16_a_computer_monitor_takes_over_from_the_phone(self):
        phone = self.under_goose("0.0.0.0", GID)
        self.call_on(phone, "monitor_board")
        older = self.under_goose("127.0.0.1", "20261214_1")
        newer = self.under_goose("127.0.0.1", "20261214_2")
        self.call_on(newer, "monitor_board")
        self.assertEqual(self.owner()["chat"], "20261214_2")
        self.assertFalse(self.replaced(newer, "new"))
        self.assertTrue(self.replaced(older, "reopened"))
        self.assertIn("This chat gets no ticks", self.said(phone, "monitor_settings"))

    def test_17_a_chat_draws_the_strip_only_once(self):
        fresh = self.under_goose("127.0.0.1", "20261214_8")
        first = self.call_on(fresh, "monitor_board")
        self.assertEqual(first["_meta"]["ui"]["resourceUri"], URI)
        tools = fresh.result("tools/list")["tools"]
        self.assertEqual(fresh.notes, ["notifications/tools/list_changed"])
        self.assertNotIn("_meta", tools[0])

        self.add_message(900, "20261214_9",
                         [{"type": "toolResponse", "mcpApp": {"resourceUri": URI}}])
        later = self.under_goose("127.0.0.1", "20261214_9")
        self.assertNotIn("_meta", later.result("tools/list")["tools"][0])
        for client in (fresh, later):
            again = self.call_on(client, "monitor_board")
            self.assertFalse(again.get("isError"))
            self.assertNotIn("_meta", again)
            self.assertIn("monitor_digest", again["content"][0]["text"])
        self.assertEqual(self.owner()["chat"], "20261214_8")


class StartReplyTests(unittest.TestCase):
    def test_a_new_monitor_names_an_old_session_still_working(self):
        rows = [{"name": "Part A", "status": "running", "unseen": True},
                {"name": "Part B", "status": "running", "unseen": False}]
        lines = server.start_text({"sessions": rows}, True).splitlines()
        self.assertEqual(lines[2:], [HOW_LINE, (
            'Heads up: "Part A" has an older session still working '
            "that Goose isn't showing you.")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
