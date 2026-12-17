"""Black-box recall checks. Run with python3 -m unittest discover -s tools/recall."""
import datetime
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
SID = "01234567-aaaa-7000-9999-000000000000"
OTHER = "01234567-bbbb-7000-9999-000000000000"
GOOSE = "20261213_1"
STAMP = "2026-12-13T00:25:29Z"
GOOSE_START = datetime.datetime(2026, 12, 13, 0, 25, 28, tzinfo=datetime.timezone.utc)


def line(**payload):
    return json.dumps(dict(type="response_item", timestamp=STAMP, payload=payload)) + "\n"


def message(text):
    return line(type="message", role="user", content=[dict(type="input_text", text=text)])


class RecallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = dict(os.environ, HOME=tmp.name, TZ="America/Chicago")
        self.share = self.home / ".local/share/goose"
        (self.share / "sessions").mkdir(parents=True)
        self.index = self.share / "recall-codex-index.db"
        self.rollouts = self.home / ".codex/sessions/2026/12/12"
        self.rollouts.mkdir(parents=True)
        self.path = self.rollouts / f"rollout-2026-12-12T18-25-29-{SID}.jsonl"
        self.names = self.home / ".codex/session_index.jsonl"
        self.names.write_text(json.dumps(dict(id=SID, thread_name="Blue jay")) + "\n")
        self.path.write_text(
            json.dumps(dict(type="session_meta", payload=dict(cwd="/work", originator="acp"))) + "\n"
            + json.dumps(dict(type="turn_context", payload=dict(model="testmodel"))) + "\n"
            + message("codexmarker hello")
        )

    def cli(self, *args, script="recall.py", status=0):
        proc = subprocess.run([sys.executable, HERE / script, *args], env=self.env,
                              capture_output=True, text=True, timeout=15)
        self.assertEqual(proc.returncode, status, (args, proc.stderr))
        self.assertNotIn("Traceback", proc.stderr)
        return proc.stderr if status else proc.stdout.rstrip("\n")

    def build(self, *args):
        return self.cli(*args, script="build_codex_index.py")

    def test_private_index_preserves_neighbor_files(self):
        neighbor = self.index.with_name(self.index.name + ".building-notes")
        neighbor.write_text("keep")
        os.utime(neighbor, (100, 100))
        self.build()
        self.build()
        self.assertEqual(neighbor.read_text(), "keep")
        self.assertEqual(self.index.stat().st_mode & 0o777, 0o600)

    def legacy_sources(self):
        with sqlite3.connect(self.share / "sessions/sessions.db") as db:
            db.executescript("""
                CREATE TABLE sessions(id, name, session_type, working_dir, created_at, updated_at);
                CREATE TABLE messages(id INTEGER PRIMARY KEY, session_id, role, content_json,
                                      metadata_json, timestamp, created_timestamp);
            """)
            db.execute("INSERT INTO sessions VALUES (?, 'Goose demo', 'user', '/work', "
                       "'2026-12-13 00:25:28', datetime('now'))", (GOOSE,))
            db.execute("INSERT INTO messages VALUES (1, ?, 'user', ?, '{}', datetime('now'), 1)",
                       (GOOSE, json.dumps([dict(type="text", text="goosemarker")])))
        projects = self.home / ".claude/projects/-work"
        sessions = self.home / ".claude/sessions"
        projects.mkdir(parents=True)
        sessions.mkdir(parents=True)
        (sessions / "123.json").write_text(json.dumps(dict(
            sessionId=OTHER, pid=123, cwd="/work", name="Claude demo", status="active",
            startedAt=int(GOOSE_START.timestamp() * 1000) + 1800)))
        blocks = [dict(type="text", text="claudemarker"), dict(type="thinking", thinking="ccsummary")]
        (projects / f"{OTHER}.jsonl").write_text(json.dumps(dict(
            type="assistant", uuid="msg", timestamp=STAMP, message=dict(content=blocks))) + "\n")

    def test_all_sources_are_independent(self):
        self.legacy_sources()
        self.cli(script="build_index.py")
        self.cli(script="build_claude_index.py")
        files = [self.share / name for name in
                 ("sessions/sessions.db", "recall-claude-index.db", "recall-index.db")]
        before = [p.read_bytes() for p in files]
        self.build("--full")
        # The filename is in Chicago time, Goose stores UTC on the next day.
        self.assertIn(SID, self.cli("codex-pid", GOOSE))
        self.assertIn("codexmarker", self.cli("codex-live", GOOSE))
        self.assertIn("testmodel", self.cli("codex-recent"))
        self.assertEqual(before, [p.read_bytes() for p in files])
        codex = self.index.read_bytes()
        self.assertIn(GOOSE, self.cli("recent", "-l", "1"))
        self.assertIn("goosemarker", self.cli("show", GOOSE, "--kind", "text"))
        self.assertIn(OTHER, self.cli("claude-recent"))
        self.assertIn(OTHER, self.cli("claude-pid", "123"))
        self.assertIn("claudemarker", self.cli("claude-live", "123"))
        self.assertIn("ccsummary", self.cli("claude-thinking", "--session", "123"))
        self.assertIn("ccsummary", self.cli("claude-search", "ccsummary"))
        self.assertIn("no Claude matches", self.cli("claude-search", "claudemarker"))
        for source in ("claude", "goose", "codex"):
            cmd = "search" if source == "goose" else source + "-search"
            result = self.cli(cmd, "goosemarker claudemarker codexmarker", "--kind", "all")
            self.assertIn(f"[{source}marker]", result)
            self.assertIn("1 hits", result)
        self.assertEqual(codex, self.index.read_bytes())

    def test_index_optional_for_lookup_and_tail(self):
        for key in (SID, "cx:" + SID, SID[:9], "18-25-29", "BLUE"):
            self.assertIn(SID, self.cli("codex-pid", key))
        self.assertIn("codexmarker", self.cli("codex-live", SID))
        for args in (("codex-recent",), ("codex-thinking",), ("codex-search", "mark")):
            self.assertIn("build_codex_index.py", self.cli(*args, status=2))
        self.assertFalse(self.index.exists())

    def test_block_types_filters_and_order(self):
        with self.path.open("a") as f:
            f.write(message("<turn-context>hidden"))
            f.write(line(type="message", role="developer", content="hidden"))
            f.write(line(type="reasoning", encrypted_content="hidden", summary=[]))
            f.write(line(type="function_call", name="fetch", arguments="codexmarker"))
            f.write(line(type="function_call_output", output="codexmarker result"))
            f.write(line(type="reasoning", summary=[dict(text="earlier codexmarker")]))
            f.write(line(type="reasoning", summary=[dict(text="latest codexmarker")]))
            f.write(line(type="custom_tool_call", name="run", input="custominput"))
            f.write(line(type="custom_tool_call_output", output=[dict(text="customoutput")]))
            f.write(line(type="message", role="assistant", phase="final_answer", content="done"))
        self.build()
        self.assertIn("no Codex matches", self.cli("codex-search", "hidden"))
        self.assertIn("5 hits", self.cli("codex-search", "codexmarker", "--per-session", "1"))
        self.assertIn("3 hits", self.cli("codex-search", "codexmarker", "--kind", "text,tool"))
        self.assertIn("no Codex matches", self.cli("codex-search", "codexmarker", "--since", "2000000000"))
        tail = self.cli("codex-live", SID, "-n", "3")
        self.assertIn("custominput", tail)
        self.assertIn("customoutput", tail)
        self.assertTrue(tail.endswith("[assistant] done"))
        self.assertIn("latest", self.cli("codex-thinking", "--session", SID[:10], "-n", "1"))

    def test_incremental_partial_and_corrupt_lines(self):
        partial = message("complete")
        with self.path.open("a") as f:
            f.write("broken\n" + partial[:-1])
        self.build()
        self.assertNotIn("complete", self.cli("codex-live", SID))
        self.assertIn("no Codex matches", self.cli("codex-search", "complete"))
        with self.path.open("a") as f:
            f.write("\n")
        self.assertIn("1 hits", self.cli("codex-search", "complete"))
        self.assertIn("0 new blocks", self.build())
        self.assertIn(SID, self.cli("codex-recent"))
        self.assertIn("over last 5 lines", self.cli("codex-live", SID))

    def test_live_tail_starts_on_a_line_boundary(self):
        last = message("boundary")
        # The first byte of the last MiB is also the start of a complete line.
        with self.path.open("a") as f:
            f.write(last + " " * (1024 * 1024 - len(last)))
        tail = self.cli("codex-live", SID)
        self.assertIn("boundary", tail)
        self.assertNotIn("codexmarker", tail)
        self.assertIn("over last 1 line", tail)

    def test_refresh_cooldown_and_rebuild(self):
        self.build()
        with self.path.open("a") as f:
            f.write(message("appended"))
        self.assertIn("1 hits", self.cli("codex-search", "appended"))
        stamp = self.share / "recall-codex-refresh.stamp"
        self.assertTrue(stamp.exists())
        # A same-length rewrite must replace the old hits after the cooldown.
        self.path.write_text(self.path.read_text().replace("appended", "replaced"))
        os.utime(self.path, (100, 100))
        self.assertIn("no Codex matches", self.cli("codex-search", "replaced"))
        self.assertIn("replaced", self.cli("codex-live", SID))
        os.utime(stamp, (100, 100))
        self.assertIn("1 hits", self.cli("codex-search", "replaced"))
        self.assertIn("no Codex matches", self.cli("codex-search", "appended"))
        fresh = self.home / "fresh.db"
        self.build("--full", "--db", str(fresh))
        with sqlite3.connect(self.index) as db:
            db.execute("ATTACH DATABASE ? AS fresh", (str(fresh),))
            for table in ("msg", "seen", "cx_session", "ingest_state"):
                self.assertEqual(sorted(db.execute(f"SELECT * FROM main.{table}")),
                                 sorted(db.execute(f"SELECT * FROM fresh.{table}")))

    def test_duplicate_switch_and_removal(self):
        duplicate = self.rollouts / f"rollout-2026-12-12T18-30-29-{SID}.jsonl"
        duplicate.write_text(message("oldcopy"))
        os.utime(duplicate, (100, 100))
        self.build()
        self.assertIn("codexmarker", self.cli("codex-live", SID))
        self.assertIn("no Codex matches", self.cli("codex-search", "oldcopy"))
        self.path.unlink()
        self.build()
        self.assertIn("1 hits", self.cli("codex-search", "oldcopy"))
        duplicate.unlink()
        self.build()
        self.assertNotIn(SID, self.cli("codex-recent"))
        self.assertIn("no Codex matches", self.cli("codex-search", "oldcopy codexmarker"))

    def test_target_disambiguation(self):
        (self.rollouts / f"rollout-2026-12-12T18-30-29-{OTHER}.jsonl").write_text(message("another"))
        self.assertIn("ambiguous", self.cli("codex-pid", SID[:8], status=1))
        self.assertIn("no Codex session", self.cli("codex-live", "", status=1))

    def test_name_change(self):
        self.build()
        with self.names.open("a") as f:
            f.write(json.dumps(dict(id=SID, thread_name="New title")) + "\n")
        self.assertIn("New title", self.cli("codex-pid", "title"))
        self.assertIn("New title", self.cli("codex-recent"))

    def test_budget_including_empty_results(self):
        self.build()
        for args in (("codex-pid", SID), ("codex-live", SID), ("codex-thinking",),
                     ("codex-search", "missing"), ("codex-recent", "--within", "0")):
            with self.subTest(args=args):
                out = self.cli("--budget", "10", *args)
                self.assertLessEqual(len(out), 10)
                self.assertEqual(out, self.cli(*args, "--budget", "10"))


    def test_json_shapes(self):
        self.legacy_sources()
        self.cli(script="build_index.py")
        self.cli(script="build_claude_index.py")
        self.build()
        recent = json.loads(self.cli("recent", "-l", "1", "--json"))
        self.assertEqual(set(recent["sessions"][0]),
                         {"id", "name", "age_minutes", "messages", "working_dir"})
        show = json.loads(self.cli("show", GOOSE, "--json"))
        self.assertEqual(show["session"]["id"], GOOSE)
        self.assertGreaterEqual(show["cursor"], 1)
        self.assertEqual(show["blocks"][-1]["text"], "goosemarker")
        live = json.loads(self.cli("claude-live", "123", "--json"))
        self.assertEqual(live["session"]["session_id"], OTHER)
        self.assertEqual(live["session"]["status"], "active")
        self.assertIn("claudemarker", [b["text"] for b in live["blocks"]])
        crecent = json.loads(self.cli("claude-recent", "--json"))
        self.assertEqual(crecent["sessions"][0]["session_id"], OTHER)
        clive = json.loads(self.cli("codex-live", SID, "--json"))
        self.assertEqual(clive["session"]["session_id"], SID)
        self.assertIn("codexmarker", clive["blocks"][0]["text"])
        xrecent = json.loads(self.cli("codex-recent", "--json"))
        self.assertEqual(xrecent["sessions"][0]["session_id"], SID)

    def test_after_cursors(self):
        self.legacy_sources()
        self.cli(script="build_index.py")
        first = json.loads(self.cli("show", GOOSE, "--json"))
        cursor = first["cursor"]
        with sqlite3.connect(self.share / "sessions/sessions.db") as db:
            db.execute("INSERT INTO messages VALUES (2, ?, 'assistant', ?, '{}', "
                       "datetime('now'), 2)",
                       (GOOSE, json.dumps([dict(type="text", text="gooseafter")])))
        later = json.loads(self.cli("show", GOOSE, "--after", str(cursor), "--json"))
        self.assertEqual([b["text"] for b in later["blocks"]], ["gooseafter"])
        self.assertEqual(later["cursor"], 2)
        empty = json.loads(self.cli("show", GOOSE, "--after", "2", "--json"))
        self.assertEqual(empty["blocks"], [])
        self.assertEqual(empty["cursor"], 2)
        self.assertIn("cursor: 2", self.cli("show", GOOSE, "--after", "1",
                                            "--kind", "text"))

        live = json.loads(self.cli("claude-live", "123", "--json"))
        with (self.home / ".claude/projects/-work" / f"{OTHER}.jsonl").open("a") as f:
            f.write(json.dumps(dict(type="assistant", uuid="m2", timestamp=STAMP,
                                    message=dict(content=[dict(type="text",
                                                               text="claudeafter")]))) + "\n")
        later = json.loads(self.cli("claude-live", "123", "--after",
                                    str(live["cursor"]), "--json"))
        self.assertEqual([b["text"] for b in later["blocks"]], ["claudeafter"])
        self.assertGreater(later["cursor"], live["cursor"])
        again = json.loads(self.cli("claude-live", "123", "--after",
                                    str(later["cursor"]), "--json"))
        self.assertEqual(again["blocks"], [])
        self.assertEqual(again["cursor"], later["cursor"])

        codex = json.loads(self.cli("codex-live", SID, "--json"))
        with self.path.open("a") as f:
            f.write(message("codexafter"))
        later = json.loads(self.cli("codex-live", SID, "--after",
                                    str(codex["cursor"]), "--json"))
        self.assertEqual([b["text"] for b in later["blocks"]], ["codexafter"])
        self.assertGreater(later["cursor"], codex["cursor"])

        # A half-written last line stays unread until its newline arrives.
        with self.path.open("a") as f:
            f.write(message("codexpartial")[:-1])
        mid = json.loads(self.cli("codex-live", SID, "--after",
                                  str(later["cursor"]), "--json"))
        self.assertEqual(mid["blocks"], [])
        self.assertEqual(mid["cursor"], later["cursor"])
        with self.path.open("a") as f:
            f.write("\n")
        fin = json.loads(self.cli("codex-live", SID, "--after",
                                  str(later["cursor"]), "--json"))
        self.assertEqual([b["text"] for b in fin["blocks"]], ["codexpartial"])

    def test_read_after_long_line(self):
        sys.path.insert(0, str(HERE))
        import recall
        path = self.home / "big.jsonl"
        rec1 = json.dumps({"type": "response_item",
                           "payload": {"type": "custom_tool_call_output",
                                       "output": "x" * 5000}})
        rec2 = json.dumps({"type": "response_item",
                           "payload": {"type": "message", "role": "user",
                                       "content": [{"type": "input_text",
                                                    "text": "after"}]}})
        path.write_text(rec1 + "\n" + rec2 + "\n")
        records, lines, cursor, reset = recall.read_after(str(path), 0, size=64)
        self.assertGreaterEqual(len(records), 1)
        self.assertEqual(records[0]["payload"]["output"], "x" * 5000)
        self.assertGreater(cursor, len(rec1))
        self.assertFalse(reset)
        rest, lines, cursor2, reset2 = recall.read_after(str(path), cursor, size=64)
        self.assertEqual(len(rest), 1)
        self.assertIn("after", json.dumps(rest[0]))
        self.assertEqual(cursor2, path.stat().st_size)
        self.assertFalse(reset2)

    def test_claude_accepts_goose_id(self):
        self.legacy_sources()
        self.assertIn("claudemarker", self.cli("claude-live", GOOSE))
        self.assertIn(OTHER, self.cli("claude-pid", GOOSE))
        self.assertIn("no Claude session", self.cli("claude-live", "20261213_999",
                                                    status=1))

        # The nearest start time wins; a farther record never shadows it.
        far = "01234567-cccc-7000-9999-000000000000"
        (self.home / ".claude/sessions/124.json").write_text(json.dumps(dict(
            sessionId=far, pid=124, cwd="/work", name="far", status="idle",
            startedAt=int(GOOSE_START.timestamp() * 1000) + 100000)))
        (self.home / ".claude/projects/-work" / f"{far}.jsonl").write_text(
            json.dumps(dict(type="assistant", uuid="m9", timestamp=STAMP,
                            message=dict(content=[dict(type="text",
                                                       text="farmarker")]))) + "\n")
        self.assertIn("claudemarker", self.cli("claude-live", GOOSE))
        self.assertNotIn("farmarker", self.cli("claude-live", GOOSE))

        # More than 120 s away is not a match.
        with sqlite3.connect(self.share / "sessions/sessions.db") as db:
            db.execute("INSERT INTO sessions VALUES (?, 'Orphan', 'user', '/work', "
                       "?, datetime('now'))", ("20261213_2", "2026-12-13 01:00:00"))
        self.assertIn("no Claude session", self.cli("claude-live", "20261213_2",
                                                    status=1))


if __name__ == "__main__":
    unittest.main()
