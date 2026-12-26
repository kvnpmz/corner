"""Collector checks with a small Goose DB and fake Claude/Codex transcripts.

Run with: python3 -m unittest test_collect
"""
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tempfile
import time
import unittest

import collect
import recall


SID = "11111111-aaaa-7000-9999-000000000000"
SID2 = "22222222-bbbb-7000-9999-000000000000"
CX = "33333333-cccc-7000-9999-000000000000"
A = "20261214_300"
B = "20261214_301"
A1 = "aaaaaaaa-0001-7000-9999-000000000000"
A2 = "aaaaaaaa-0002-7000-9999-000000000000"
B1 = "bbbbbbbb-0001-7000-9999-000000000000"
OLD_ASK = "To approve this exact cut, send approve a-f1f5?"
B_ASK = "To approve this exact cut, send approve b-a2ed?"
RELEASED = "Part A is released."


def now_utc():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def ago_utc(seconds):
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(time.time() - seconds))


def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def text_block(text):
    return {"type": "text", "text": text}


def think_block(text):
    return {"type": "thinking", "thinking": text}


def tool_request(name, args):
    return {"type": "toolRequest",
            "toolCall": {"value": {"name": name, "arguments": args}}}


def tool_response(text):
    return {"type": "toolResponse",
            "toolResult": {"value": {"content": [{"type": "text", "text": text}]}}}


class CollectorTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.db_path = self.home / ".local/share/goose/sessions/sessions.db"
        self.db_path.parent.mkdir(parents=True)
        self.projects = self.home / ".claude/projects/-work"
        self.projects.mkdir(parents=True)
        self.claude_sessions = self.home / ".claude/sessions"
        self.claude_sessions.mkdir(parents=True)
        self.codex_root = self.home / ".codex"
        self.rollouts = self.codex_root / "sessions/2026/12/14"
        self.rollouts.mkdir(parents=True)

        self._saved = {
            "HOME": collect.HOME, "STATE_DIR": collect.STATE_DIR,
            "STATE_PATH": collect.STATE_PATH, "SETTINGS_PATH": collect.SETTINGS_PATH,
            "SRC": recall.SRC, "CLAUDE_PROJECTS": recall.CLAUDE_PROJECTS,
            "CLAUDE_SESSIONS": recall.CLAUDE_SESSIONS,
        }
        collect.HOME = str(self.home)
        collect.STATE_DIR = str(self.home / ".local/share/goose/session-monitor")
        collect.STATE_PATH = os.path.join(collect.STATE_DIR, "state.json")
        collect.SETTINGS_PATH = os.path.join(collect.STATE_DIR, "settings.json")
        recall.SRC = str(self.db_path)
        recall.CLAUDE_PROJECTS = str(self.home / ".claude/projects")
        recall.CLAUDE_SESSIONS = str(self.home / ".claude/sessions")
        self.addCleanup(self._restore)
        collect._SECRET_CACHE["mtime"] = None
        collect._SECRET_CACHE["values"] = []

        reader = recall.codex_reader()
        self._saved["CODEX_DIR"] = reader.CODEX_DIR
        reader.CODEX_DIR = str(self.codex_root)
        self.codex_reader = reader

        with sqlite3.connect(self.db_path) as db:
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

    def _restore(self):
        for key in ("HOME", "STATE_DIR", "STATE_PATH", "SETTINGS_PATH"):
            setattr(collect, key, self._saved[key])
        for key in ("SRC", "CLAUDE_PROJECTS", "CLAUDE_SESSIONS"):
            setattr(recall, key, self._saved[key])
        self.codex_reader.CODEX_DIR = self._saved["CODEX_DIR"]


    def add_session(self, sid, name="Test session", kind="user", provider="opencode_go",
                    parent=None, recipe=None, updated=None, created=None):
        with sqlite3.connect(self.db_path) as db:
            db.execute("INSERT INTO sessions VALUES (?,?,?,?,?,?,?,?,?,?)", (
                sid, name, kind, parent, provider, "/work",
                created or ago_utc(600), updated or now_utc(),
                json.dumps(recipe) if recipe else None, None))

    def add_message(self, sid, mid, role, blocks, ts=None, created=None, thread=None):
        ts = ts or time.time()
        metadata = {"inference": {"providerSessionId": thread}} if thread else {}
        with sqlite3.connect(self.db_path) as db:
            if db.execute("SELECT 1 FROM messages WHERE id=?", (mid,)).fetchone():
                mid = db.execute(
                    "SELECT COALESCE(MAX(id),0)+1 FROM messages").fetchone()[0]
            db.execute("INSERT INTO messages VALUES (?,?,?,?,?,?,?)", (
                mid, sid, role, json.dumps(blocks), json.dumps(metadata),
                time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(ts)), created or ts))

    def add_claude(self, sid, status="busy", name="Claude demo", started=None,
                   lines=(), pid=None):
        started = started or time.time() - 60
        (self.claude_sessions / f"{started:.0f}.json").write_text(json.dumps({
            "sessionId": sid, "pid": pid or int(started), "cwd": "/work",
            "name": name, "status": status,
            "startedAt": int(started * 1000),
            "statusUpdatedAt": int(time.time() * 1000),
        }))
        path = self.projects / f"{sid}.jsonl"
        with path.open("a") as f:
            for block in lines:
                f.write(json.dumps({
                    "type": "assistant", "uuid": f"m-{time.time()}",
                    "timestamp": iso_now(),
                    "message": {"content": [block]},
                }) + "\n")
        return path

    def add_codex(self, sid, name="Codex demo", events=(), started=None):
        started = started or time.time() - 60
        stamp = time.strftime("%Y-%m-%dT%H-%M-%S", time.localtime(started))
        path = self.rollouts / f"rollout-{stamp}-{sid}.jsonl"
        with path.open("w") as f:
            f.write(json.dumps({"type": "session_meta",
                                "payload": {"cwd": "/work", "originator": "acp"}}) + "\n")
            f.write(json.dumps({"type": "turn_context",
                                "payload": {"model": "test-model"}}) + "\n")
            for event in events:
                if "timestamp" not in event:
                    event = dict(event, timestamp=iso_now())
                f.write(json.dumps(event) + "\n")
        index = self.codex_root / "session_index.jsonl"
        with index.open("a") as f:
            f.write(json.dumps({"id": sid, "thread_name": name}) + "\n")
        return path

    def poll(self):
        return collect.poll()

    def digest(self):
        return collect.digest()

    def state(self):
        with open(collect.STATE_PATH) as f:
            return json.load(f)

    def row(self, result, key):
        for row in result["sessions"]:
            if row["key"] == key or row["id"] == key:
                return row
        return None


    def test_status_transitions_finished_once(self):
        self.add_session("20261214_100", name="Builder")
        self.add_message("20261214_100", 1, "user", [text_block("go")])
        self.add_message("20261214_100", 2, "assistant",
                         [tool_request("developer__shell", {"command": "make"})])
        result = self.poll()
        row = self.row(result, "20261214_100")
        self.assertEqual(row["status"], "running")
        self.assertTrue(result["changed"])
        self.digest()

        self.add_message("20261214_100", 3, "assistant",
                         [text_block("All checks passed. PASS seam check")])
        result = self.poll()
        row = self.row(result, "20261214_100")
        self.assertEqual(row["status"], "finished")
        self.assertIn("finished", self.state()["sessions"]["20261214_100"]["report"])
        self.assertTrue(result["material"])
        digest = self.digest()
        self.assertIn("finished", digest)
        self.assertIn("final:", digest)
        self.assertIn("PASS seam check", digest)
        self.assertEqual(self.state()["sessions"]["20261214_100"]["report"], [])

        result = self.poll()
        self.assertFalse(result["changed"])
        self.assertFalse(result["material"])
        self.assertFalse(result["pending_digest"])
        self.assertEqual(self.digest(), "No change.\nwaiting on you: nothing")

        later = collect.collect(now=time.time() + 400)
        self.assertIsNone(self.row({"sessions": later["visible"]}, "20261214_100"))

    def test_needs_user_reports_once_and_stays_visible(self):
        self.add_session("20261214_110", name="Asker")
        self.add_message("20261214_110", 1, "assistant",
                         [text_block("Should I also update FILMMAKING.md?")])
        result = self.poll()
        row = self.row(result, "20261214_110")
        self.assertEqual(row["status"], "needs")
        self.assertIn("FILMMAKING", row["question"])
        self.assertTrue(result["material"])
        self.assertIn("NEEDS YOU", self.digest())
        result = self.poll()
        self.assertFalse(result["material"])
        self.assertFalse(result["pending_digest"])
        self.assertEqual(self.row(result, "20261214_110")["status"], "needs")

    def test_self_exclusion_and_hidden(self):
        self.add_session("20261214_120", name="Monitor", recipe={"title": "Session Monitor"})
        self.add_session("20261214_121", name="Hidden", kind="hidden")
        self.add_session("20261214_122", name="Visible")
        self.add_message("20261214_122", 1, "assistant",
                         [tool_request("developer__shell", {"command": "ls"})])
        result = self.poll()
        self.assertIsNone(self.row(result, "20261214_120"))
        self.assertIsNone(self.row(result, "20261214_121"))
        self.assertIsNotNone(self.row(result, "20261214_122"))

    def test_subagent_is_folded_into_parent(self):
        self.add_session("20261214_130", name="Parent")
        self.add_session("20261214_131", name="Child", kind="sub_agent",
                         parent="20261214_130")
        self.add_message("20261214_130", 1, "assistant",
                         [tool_request("developer__shell", {"command": "ls"})])
        self.add_message("20261214_131", 1, "assistant",
                         [tool_response("FAIL sub check")])
        result = self.poll()
        self.assertIsNone(self.row(result, "20261214_131"))
        parent = self.row(result, "20261214_130")
        self.assertEqual(len(parent["subs"]), 1)
        self.assertEqual(parent["subs"][0]["id"], "20261214_131")
        self.assertTrue(any("FAIL" in v for v in parent["subs"][0]["verdicts"]))

    def test_claude_merges_into_goose_row_and_standalone(self):
        started = time.time() - 120
        self.add_session("20261214_140", name="Claude row", provider="claude-acp",
                         created=time.strftime("%Y-%m-%d %H:%M:%S",
                                               time.gmtime(started)))
        self.add_claude(SID, started=started + 1.5,
                        lines=[tool_response("claude marker")])
        self.add_claude(SID2, started=started - 600,
                        lines=[text_block("terminal claude")])
        result = self.poll()
        merged = self.row(result, "20261214_140")
        self.assertIsNotNone(merged)
        self.assertEqual(merged["provider"], "claude-acp")
        self.assertIsNone(self.row(result, SID))
        standalone = self.row(result, SID2)
        self.assertIsNotNone(standalone)
        self.assertEqual(standalone["provider"], "claude-acp")

    def test_touched_old_claude_transcript_does_not_resurface(self):
        sid = "55555555-eeee-7000-9999-000000000000"
        old_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                time.gmtime(time.time() - 18 * 3600))
        path = self.projects / f"{sid}.jsonl"
        with path.open("w") as f:
            f.write(json.dumps({
                "type": "assistant", "uuid": "m-old", "timestamp": old_iso,
                "message": {"content": [text_block("Should I go on?")]},
            }) + "\n")
        os.utime(path, None)
        result = self.poll()
        self.assertIsNone(self.row(result, sid))
        self.assertFalse(result["material"])

    def test_codex_running_then_finished(self):
        self.add_session("20261214_150", name="Codex row", provider="codex-acp",
                         created=now_utc())
        path = self.add_codex(CX, events=[
            {"type": "event_msg", "payload": {"type": "task_started"}},
            {"type": "response_item",
             "payload": {"type": "custom_tool_call", "name": "exec",
                         "input": "render"}},
        ])
        result = self.poll()
        row = self.row(result, "20261214_150")
        self.assertEqual(row["status"], "running")
        self.digest()
        with path.open("a") as f:
            f.write(json.dumps({"type": "event_msg",
                                "payload": {"type": "task_complete"}}) + "\n")
        result = self.poll()
        row = self.row(result, "20261214_150")
        self.assertEqual(row["status"], "finished")
        self.assertTrue(result["material"])
        self.assertIn("finished", self.digest())

    def test_codex_big_line_does_not_stall_cursor(self):
        self.add_session("20261214_160", name="Codex big", provider="codex-acp",
                         created=now_utc())
        path = self.add_codex(CX, events=[
            {"type": "event_msg", "payload": {"type": "task_started"}},
        ])
        self.poll()
        self.digest()
        with path.open("a") as f:
            f.write(json.dumps({
                "type": "response_item",
                "payload": {"type": "custom_tool_call_output",
                            "output": "x" * (1100 * 1024)}}) + "\n")
            f.write(json.dumps({
                "type": "response_item",
                "payload": {"type": "message", "role": "assistant",
                            "content": [{"type": "output_text",
                                         "text": "after the big line"}]}}) + "\n")
        result = collect.collect()
        row = [r for r in result["rows"] if r["key"] == "20261214_160"][0]
        texts = " ".join(b.get("text") or "" for b in row["blocks"])
        self.assertIn("after the big line", texts)
        self.assertTrue(result["changed"])
        self.assertGreater(row["new_cursor"], path.stat().st_size - 200)

    def test_codex_task_started_outside_tail_stays_running(self):
        self.add_session("20261214_180", name="Long Codex", provider="codex-acp",
                         created=now_utc())
        big = "x" * (1100 * 1024)
        self.add_codex(CX, events=[
            {"type": "event_msg", "payload": {"type": "task_started"}},
            {"type": "response_item",
             "payload": {"type": "custom_tool_call_output", "output": big}},
            {"type": "response_item",
             "payload": {"type": "custom_tool_call", "name": "exec",
                         "input": "build"}},
        ])
        later = time.time() + 200
        res = collect.collect(now=later)
        row = [r for r in res["rows"] if r["key"] == "20261214_180"][0]
        self.assertEqual(row["codex_task"], "started")
        self.assertEqual(row["status"], "running")

    def test_old_acp_session_with_touched_updated_at_is_not_a_candidate(self):
        self.add_session("20261214_170", name="Old ACP", provider="codex-acp",
                         created=ago_utc(13 * 3600), updated=now_utc())
        state = collect.load_state()
        state["sessions"]["20261214_170"] = {
            "status": "needs", "last_text": "Should I go on?",
            "last_activity": time.time() - 3600, "last_seen": time.time(),
        }
        collect.save_state(state)
        result = collect.collect()
        self.assertNotIn("20261214_170", [r["key"] for r in result["rows"]])
        self.assertNotIn("20261214_170", [r["key"] for r in result["visible"]])
        polled = collect.poll()
        self.assertIsNone(self.row(polled, "20261214_170"))

    def test_approved_candidate_is_not_a_question(self):
        self.assertFalse(collect.needs_user("The approved candidate was promoted."))
        self.assertTrue(collect.needs_user("Please approve the plan."))
        self.assertTrue(collect.needs_user("Should I go on?"))
        self.add_session("20261214_171", name="Delivery")
        self.add_message("20261214_171", 1, "assistant", [text_block(
            "Part 10 is released. The approved candidate was promoted "
            "without re-encoding.")])
        result = collect.collect()
        row = [r for r in result["rows"] if r["key"] == "20261214_171"][0]
        self.assertEqual(row["status"], "idle")
        self.assertEqual(row["question"], "")

    def test_old_question_ages_out_of_needs(self):
        old = time.time() - 18 * 3600
        self.add_session("20261214_172", name="Old ask", updated=now_utc())
        self.add_message("20261214_172", 1, "assistant",
                         [text_block("Should I go on?")], ts=old)
        result = collect.collect()
        row = [r for r in result["rows"] if r["key"] == "20261214_172"][0]
        self.assertEqual(row["status"], "idle")
        self.assertEqual(row["question"], "")
        self.assertFalse(row["material"])

    def test_seeded_stale_needs_is_not_reported_again(self):
        old = time.time() - 18 * 3600
        self.add_session("20261214_174", name="Old flagged", updated=now_utc())
        self.add_message("20261214_174", 1, "assistant",
                         [text_block("Should I go on?")], ts=old)
        state = collect.load_state()
        state["cursors"]["20261214_174"] = {"kind": "goose", "id": 1}
        state["sessions"]["20261214_174"] = {
            "status": "needs", "last_text": "Should I go on?",
            "last_activity": time.time(), "last_real_ts": old,
            "last_seen": time.time(), "codex_task": None,
        }
        collect.save_state(state)
        result = collect.collect()
        row = [r for r in result["rows"] if r["key"] == "20261214_174"][0]
        self.assertEqual(row["status"], "idle")
        self.assertFalse(row["changed"])
        self.assertFalse(row["material"])

    def test_touched_old_codex_rollout_does_not_resurface(self):
        old_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                time.gmtime(time.time() - 18 * 3600))
        sid = "66666666-ffff-7000-9999-000000000000"
        self.add_session("20261214_173", name="Old Codex", provider="codex-acp",
                         created=ago_utc(13 * 3600), updated=now_utc())
        path = self.add_codex(sid, events=[
            {"type": "response_item", "timestamp": old_iso,
             "payload": {"type": "message", "role": "assistant",
                         "content": [{"type": "output_text",
                                      "text": "The approved candidate was promoted."}]}},
            {"type": "event_msg", "timestamp": old_iso,
             "payload": {"type": "task_complete"}},
        ])
        with path.open("a") as f:
            f.write(json.dumps({
                "type": "event_msg", "timestamp": iso_now(),
                "payload": {"type": "thread_settings_applied"}}) + "\n")
        os.utime(path, None)
        result = collect.collect()
        self.assertNotIn("20261214_173", [r["key"] for r in result["rows"]])
        self.assertFalse(result["material"])

    def test_redaction_keeps_hashes(self):
        sha = "a" * 64
        (self.home / ".opencode-key").write_text("LITERALKEY123456\n")
        self.add_session("20261214_160", name="Secrets")
        self.add_message("20261214_160", 1, "user", [
            tool_response("api_key=LITERALKEY123456 sk-ABCDEFGH12345678 "
                          "Bearer TOPSECRETVALUE token=SECRET123"),
        ])
        self.add_message("20261214_160", 2, "assistant",
                         [text_block(f"verdict PASS sha {sha}")])
        text = self.digest()
        for secret in ("LITERALKEY123456", "sk-ABCDEFGH12345678",
                       "TOPSECRETVALUE", "SECRET123"):
            self.assertNotIn(secret, text)
        self.assertIn(sha, text)

    def test_verdict_priority_and_budget(self):
        self.add_session("20261214_170", name="Noisy")
        self.add_message("20261214_170", 1, "user", [
            tool_response("misc verdict mention"),
            tool_response("Error: boom"),
            tool_response("FAIL seam check"),
            tool_response("Traceback (most recent call last):"),
            tool_response("Encoded part11 183.6"),
        ])
        text = self.digest()
        verdict_line = [l for l in text.splitlines() if l.startswith("  verdicts:")][0]
        self.assertIn("FAIL seam check", verdict_line)
        self.assertLess(verdict_line.index("FAIL seam check"),
                        verdict_line.index("Error: boom"))
        self.assertIn("Encoded part11 183.6", verdict_line)

        self.add_session("20261214_171", name="Verbose")
        self.add_message("20261214_171", 1, "assistant",
                         [text_block("word " * 900)])
        for i in range(8):
            sid = f"20261214_18{i}"
            self.add_session(sid, name=f"Filler {i}")
            self.add_message(sid, 1, "assistant", [text_block("filler " * 200)])
        text = self.digest()
        self.assertLessEqual(len(text), collect.DIGEST_CHARS + 40)
        blocks = text.split("\n- ")
        verbose = next(b for b in blocks if "20261214_171" in b)
        self.assertLessEqual(len(verbose), collect.PER_SESSION_CHARS + 80)

    def ask(self, sid, text, name="Asker", minutes_ago=0, **session):
        self.add_session(sid, name=name, **session)
        self.add_message(sid, 1, "assistant", [text_block(text)],
                         ts=time.time() - minutes_ago * 60)

    def age_session(self, sid, hours):
        with sqlite3.connect(self.db_path) as db:
            db.execute("UPDATE sessions SET updated_at=? WHERE id=?",
                       (ago_utc(hours * 3600), sid))

    def waiting_ids(self, hours_later=0):
        result = collect.collect(now=time.time() + hours_later * 3600)
        return sorted(w["id"] for w in result["waiting"].values())

    def test_question_at_the_end_of_a_long_reply_is_waiting(self):
        self.ask("20261214_200", "I rebuilt the index. " * 60
                 + "Should I also update FILMMAKING.md?")
        row = self.row(self.poll(), "20261214_200")
        self.assertEqual(row["status"], "needs")
        self.assertEqual(row["question"], "Should I also update FILMMAKING.md?")

    def test_every_digest_names_what_is_still_waiting(self):
        self.ask("20261214_201", "Which skill should I remove?", name="Cleanup")
        self.assertIn('20261214_201 "Cleanup"', self.digest().split("waiting on you")[1])

        self.add_session("20261214_202", name="Builder")
        self.add_message("20261214_202", 1, "assistant",
                         [tool_request("developer__shell", {"command": "make"})])
        blocks, tail = self.digest().split("waiting on you (1):")
        self.assertNotIn("20261214_201", blocks)
        self.assertIn('20261214_201 "Cleanup"', tail)
        self.assertIn("Which skill should I remove?", tail)

        quiet = self.digest()
        self.assertTrue(quiet.startswith("No change."))
        self.assertIn('20261214_201 "Cleanup"', quiet)
        self.assertEqual([w["name"] for w in self.poll()["waiting"]], ["Cleanup"])

    def test_waiting_stays_past_the_hour_until_answered(self):
        self.ask("20261214_203", "Should I go on?", minutes_ago=50,
                 created=ago_utc(3 * 3600))
        self.digest()
        self.age_session("20261214_203", 2)
        self.assertEqual(self.waiting_ids(hours_later=2), ["20261214_203"])
        self.assertEqual(self.waiting_ids(hours_later=13), [])

        self.age_session("20261214_203", 0)
        self.add_message("20261214_203", 2, "user", [text_block("yes")])
        self.add_message("20261214_203", 3, "assistant", [text_block("Done.")])
        self.assertEqual(self.waiting_ids(), [])

    def test_terminal_claude_question_stays_after_its_window(self):
        path = self.add_claude(SID, status="idle",
                               lines=[text_block("Should I push it?")])
        self.poll()
        old = time.time() - 2 * 3600
        os.utime(path, (old, old))
        self.assertEqual(self.waiting_ids(hours_later=2), [SID])

    def test_claude_prompt_on_screen_is_waiting(self):
        self.add_claude(SID, status="waiting",
                        lines=[text_block("Running the deploy script now.")])
        record = next(self.claude_sessions.glob("*.json"))
        meta = json.loads(record.read_text())
        record.write_text(json.dumps(dict(meta, waitingFor="permission prompt")))
        row = self.row(self.poll(), SID)
        self.assertEqual(row["status"], "needs")
        self.assertIn("permission prompt", row["question"])
        collect.dismiss(SID)
        self.assertEqual(self.waiting_ids(), [])

    def test_sign_offs_and_quoted_prompts_are_not_questions(self):
        for text in (
                "Done. Let me know if you need anything else.",
                "Let me know if you have any questions.",
                "Is there anything else I can help with?",
                "Paste this:\n```\nConfirm each file exists. Choose one.\n```\nIt is ready."):
            self.assertFalse(collect.needs_user(text), text)
        for text in ("Let me know if you want me to push it.",
                     "Please confirm the new default.",
                     "Should I delete it? Nothing has changed yet.",
                     "**Which one do you prefer?**"):
            self.assertTrue(collect.needs_user(text), text)

    def test_long_reply_read_before_this_rule_is_judged_again(self):
        self.ask("20261214_204", "Checked every file. " * 40 + "Should I commit?")
        self.digest()
        state = collect.load_state()
        entry = state["sessions"]["20261214_204"]
        del entry["ask"]
        entry.update(status="idle", last_text=entry["last_text"][:400])
        state["waiting"] = {}
        collect.save_state(state)
        self.assertEqual(self.waiting_ids(), ["20261214_204"])

    def test_dismissed_question_stays_off_until_the_session_speaks_again(self):
        self.ask("20261214_205", "Should I go on?", minutes_ago=5)
        self.digest()
        self.assertIn("Dropped", collect.dismiss("20261214_205"))
        self.assertEqual(self.waiting_ids(), [])
        self.assertIn("waiting on you: nothing", self.digest())
        self.add_message("20261214_205", 2, "assistant",
                         [text_block("One more thing: should I tag it too?")])
        self.assertEqual(self.waiting_ids(), ["20261214_205"])
        self.assertIn("Nothing", collect.dismiss("20261214_999"))

    def test_poll_keeps_cursors_until_digest(self):
        self.add_session("20261214_190", name="Cursor")
        self.add_message("20261214_190", 1, "assistant",
                         [tool_request("developer__shell", {"command": "ls"})])
        self.poll()
        self.assertEqual(self.state()["cursors"], {})
        self.digest()
        self.assertIn("20261214_190", self.state()["cursors"])
        self.assertFalse(self.state()["pending_digest"])
        self.add_message("20261214_190", 2, "assistant", [text_block("done")])
        result = self.poll()
        self.assertTrue(result["changed"])
        self.assertEqual(self.state()["cursors"]["20261214_190"]["id"], 1)
        self.digest()
        self.assertEqual(self.state()["cursors"]["20261214_190"]["id"], 2)

    def said(self, at, role, *texts):
        kind = "input_text" if role == "user" else "output_text"
        return {"type": "response_item", "timestamp": self.iso(at),
                "payload": {"type": "message", "role": role,
                            "content": [{"type": kind, "text": t} for t in texts]}}

    def task(self, at, kind):
        return {"type": "event_msg", "timestamp": self.iso(at),
                "payload": {"type": kind}}

    def iso(self, at):
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self.t0 + at))

    def chat(self, sid, name, at, prompt, prompt_at):
        self.add_session(sid, name=name, provider="codex-acp", created=time.strftime(
            "%Y-%m-%d %H:%M:%S", time.gmtime(self.t0 + at)))
        self.add_message(sid, 1, "user", [text_block(prompt)], ts=self.t0 + prompt_at)

    def thread(self, sid, started, prompt_at, prompts, reply=None, reply_at=None):
        events = [self.task(prompt_at, "task_started"),
                  self.said(prompt_at, "user", *prompts)]
        if reply:
            events += [self.said(reply_at, "assistant", reply),
                       self.task(reply_at, "task_complete")]
        return self.add_codex(sid, events=events, started=self.t0 + started)

    def originals(self, age=1000):
        """Chats A and B made 106 s apart, each with its first Codex thread.
        A second thread for A then starts 16 s before B and 90 s after A."""
        self.t0 = time.time() - age
        self.chat(A, "Part A", 0, "Implement Part A", 31)
        self.chat(B, "Part B", 106, "Implement Part B", 112)
        first = self.thread(A1, 24, 31, ["Implement Part A"], OLD_ASK, 500)
        other = self.thread(B1, 107, 112, ["Implement Part B"], B_ASK, 600)
        return first, other

    def resumed(self, reply=None, saved=True):
        self.add_message(A, 2, "user", [text_block("make the ending funnier")],
                         ts=self.t0 + 700)
        path = self.thread(A2, 90, 702,
                           ["Implement Part A", "make the ending funnier",
                            "<turn-context>now</turn-context>"], reply, 900)
        if reply and saved:
            self.add_message(A, 3, "assistant", [text_block(reply)],
                             ts=self.t0 + 900, thread=A2)
        return path

    def assert_rows(self, result, a_reads, b_reads):
        rows = {r["key"]: r for r in result["rows"]}
        self.assertEqual(sorted(rows), [A, B])
        self.assertEqual(rows[A]["transcript"], str(a_reads))
        self.assertEqual(rows[B]["transcript"], str(b_reads))
        return rows

    def test_start_time_links_threads_with_nothing_else_to_go_on(self):
        first, other = self.originals()
        with sqlite3.connect(self.db_path) as db:
            db.execute("DELETE FROM messages")
        self.assert_rows(collect.collect(), first, other)

    def test_resumed_thread_nearer_the_neighbour_stays_with_its_chat(self):
        _, other = self.originals()
        second = self.resumed(RELEASED)
        rows = self.assert_rows(collect.collect(), second, other)
        self.assertEqual((rows[A]["status"], rows[A]["question"]), ("idle", ""))
        self.assertEqual(rows[A]["text"], RELEASED)
        self.assertEqual(rows[B]["question"], B_ASK)
        waiting = collect.collect()["waiting"]
        self.assertEqual(list(waiting), [B])

    def test_resumed_thread_is_matched_by_prompt_before_any_reply_is_saved(self):
        _, other = self.originals()
        second = self.resumed()
        result = collect.collect()
        rows = self.assert_rows(result, second, other)
        self.assertEqual(rows[A]["status"], "running")
        self.assertNotIn(A, result["waiting"])
        self.assertEqual(rows[B]["question"], B_ASK)

    def test_saved_reply_beats_prompt_and_start_time(self):
        self.originals()
        self.add_message(B, 2, "user", [text_block("Implement Part B")],
                         ts=self.t0 + 700)
        path = self.add_codex(A2, started=self.t0 + 107, events=[
            self.said(702, "user", "Implement Part B"),
            self.said(900, "assistant", RELEASED)])
        self.add_message(A, 2, "assistant", [text_block(RELEASED)],
                         ts=self.t0 + 900, thread=A2)
        rows = {r["key"]: r for r in collect.collect()["rows"]}
        self.assertEqual(rows[A]["transcript"], str(path))

    def test_older_thread_still_working_keeps_the_chat_running(self):
        first, _ = self.originals()
        self.resumed(RELEASED)
        self.digest()
        with first.open("a") as f:
            f.write(json.dumps(self.task(800, "task_started")) + "\n")
            f.write(json.dumps({
                "type": "response_item", "timestamp": self.iso(850),
                "payload": {"type": "custom_tool_call", "name": "exec",
                            "input": "render"}}) + "\n")
        result = collect.collect()
        row = {r["key"]: r for r in result["rows"]}[A]
        self.assertEqual(row["status"], "running")
        self.assertEqual(row["tools"], {"exec": 1})

    def left_behind(self, working=True):
        """A's first thread never finishes and A moves on to a second one."""
        first, _ = self.originals()
        if working:
            self.thread(A1, 24, 31, ["Implement Part A"])
        self.resumed(RELEASED)
        return first

    def hold_open(self, path):
        held = path.open("rb")
        self.addCleanup(held.close)

    def claude_process(self):
        process = subprocess.Popen(["claude-stand-in", "60"],
                                   executable=shutil.which("sleep"))
        self.addCleanup(process.wait)
        self.addCleanup(process.kill)
        return process.pid

    def test_old_thread_still_working_after_the_chat_moved_on_warns(self):
        self.hold_open(self.left_behind())
        polled = self.poll()
        self.assertTrue(polled["material"])
        self.assertTrue(self.row(polled, A)["unseen"])
        self.assertFalse(self.row(polled, B)["unseen"])
        warning = ('Heads up: "Part A" has an older session still working '
                   "that Goose isn't showing you.")
        self.assertIn(warning, self.digest().splitlines())
        self.assertFalse(self.poll()["material"])
        later = self.digest()
        self.assertTrue(later.startswith(warning), later)

    def test_a_quiet_old_thread_is_still_listed_and_named(self):
        self.originals(age=3000)
        first = self.thread(A1, 24, 31, ["Implement Part A"])
        self.resumed(RELEASED)
        os.utime(first, (time.time() - 1800, time.time() - 1800))
        self.hold_open(first)
        self.assertTrue(self.row(self.poll(), A)["unseen"])

    def test_no_warning_once_the_old_thread_has_no_process(self):
        self.left_behind()
        self.assertNotIn("Heads up", self.digest())

    def test_no_warning_once_the_old_thread_has_finished(self):
        self.hold_open(self.left_behind(working=False))
        self.assertNotIn("Heads up", self.digest())

    def test_a_newer_thread_that_has_not_replied_in_the_chat_does_not_warn(self):
        self.originals()
        first = self.thread(A1, 24, 31, ["Implement Part A"])
        self.add_message(A, 2, "assistant", [text_block("On it.")],
                         ts=self.t0 + 40, thread=A1)
        self.thread(A2, 90, 702, ["Implement Part A", "make the ending funnier"])
        self.hold_open(first)
        self.assertNotIn("Heads up", self.digest())

    def claude_left_behind(self, pid):
        self.t0 = time.time() - 1000
        self.add_session(A, name="Part A", provider="claude-acp", created=time.strftime(
            "%Y-%m-%d %H:%M:%S", time.gmtime(self.t0)))
        self.add_message(A, 1, "user", [text_block("Implement Part A")], ts=self.t0 + 31)
        path = self.add_claude(A1, started=self.t0 + 24, pid=pid)
        with path.open("a") as f:
            f.write(json.dumps({
                "type": "user", "timestamp": self.iso(31),
                "message": {"role": "user", "content": [
                    text_block("Implement Part A")]}}) + "\n")
        self.add_message(A, 2, "assistant", [text_block(RELEASED)],
                         ts=self.t0 + 900, thread=A2)

    def test_old_claude_thread_still_working_warns(self):
        self.claude_left_behind(self.claude_process())
        self.assertIn('Heads up: "Part A"', self.digest())

    def test_busy_claude_record_with_no_process_does_not_warn(self):
        self.claude_left_behind(pid=999999999)
        self.assertNotIn("Heads up", self.digest())

    def test_idle_second_copy_does_not_hide_a_busy_claude_thread(self):
        self.add_claude(SID, status="busy", started=time.time() - 300,
                        pid=self.claude_process())
        self.add_claude(SID, status="idle", started=time.time() - 200)
        found = collect.claude_candidates()
        self.assertEqual([a["status"] for a in found], ["busy"])

    def waiting_on(self, sid, ask, thread):
        state = collect.load_state()
        state["waiting"][sid] = {"id": sid, "name": sid, "ask": ask,
                                 "since": self.t0, "last_real_ts": self.t0}
        state["sessions"][sid] = {"status": "needs", "ask": ask,
                                  "last_text": ask, "thread": "cx:" + thread}
        collect.save_state(state)

    def test_resumed_question_stays_listed_after_its_window(self):
        self.originals(age=3 * 3600)
        second = self.resumed("Should I publish it?")
        for path in self.rollouts.glob("*.jsonl"):
            os.utime(path, (self.t0 + 900, self.t0 + 900))
        self.waiting_on(A, OLD_ASK, A1)
        result = collect.collect()
        rows = {r["key"]: r for r in result["rows"]}
        self.assertEqual(list(rows), [A])
        self.assertEqual(rows[A]["transcript"], str(second))
        self.assertEqual(result["waiting"][A]["ask"], "Should I publish it?")

    def test_state_written_by_the_old_matching_is_repaired(self):
        first, other = self.originals()
        second = self.resumed(RELEASED)
        state = collect.load_state()
        state["cursors"][A] = {"kind": "bytes", "path": str(first),
                               "offset": first.stat().st_size}
        state["cursors"][B] = {"kind": "bytes", "path": str(second),
                               "offset": second.stat().st_size}
        state["sessions"][A] = {"status": "needs", "ask": OLD_ASK,
                                "last_text": OLD_ASK}
        state["sessions"][B] = {"status": "idle", "ask": "",
                                "last_text": RELEASED}
        state["waiting"][A] = {"id": A, "name": "Part A", "ask": OLD_ASK,
                               "since": self.t0 + 500, "last_real_ts": self.t0 + 500}
        os.makedirs(collect.STATE_DIR, exist_ok=True)
        with open(collect.STATE_PATH, "w") as f:
            json.dump(state, f)

        report = self.digest()
        saved = self.state()
        self.assertNotIn("a-f1f5", report)
        self.assertNotIn(RELEASED, saved["sessions"][B]["last_text"])
        self.assertEqual(saved["sessions"][B]["ask"], B_ASK)
        self.assertEqual(saved["sessions"][A]["last_text"], RELEASED)
        self.assertEqual(list(saved["waiting"]), [B])
        self.assertNotIn(A, saved["cursors"])
        self.assertNotIn(B, saved["cursors"])
        for sid, path in ((A1, first), (A2, second), (B1, other)):
            self.assertEqual(saved["cursors"]["cx:" + sid]["offset"],
                             path.stat().st_size)
        self.assertTrue(self.digest().startswith("No change."))


if __name__ == "__main__":
    unittest.main()
