"""The one-line tick strip, run in node against a fake host.

board_harness.js takes a JSON list with one frame per poll, jumps the clock
ahead between polls and prints what the host saw.

  python3 -m unittest test_board
"""
import json
from pathlib import Path
import shutil
import subprocess
import unittest

HERE = Path(__file__).resolve().parent
CHANGE = {"changed": True}
LINE = 'Ticks show up below \u00b7 type "update" to check now'


def run(*frames):
    done = subprocess.run(
        ["node", str(HERE / "board_harness.js"), json.dumps(frames)],
        capture_output=True, text=True, timeout=30, check=True)
    return json.loads(done.stdout)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class BoardTests(unittest.TestCase):
    def texts(self, result):
        return [m["text"] for m in result["messages"]]

    def test_never_floats(self):
        result = run(CHANGE, CHANGE, CHANGE)
        self.assertEqual(result["modes"], ["inline"])
        self.assertNotIn("ui/request-display-mode", result["requests"])
        html = (HERE / "board.html").read_text()
        for part in ("request-display-mode", "<button", "<select"):
            self.assertNotIn(part, html)
        self.assertEqual(result["line"], LINE)

    def test_asks_only_twice_to_be_one_line(self):
        self.assertEqual(run(CHANGE, CHANGE, CHANGE, CHANGE)["sizes"], [24, 24])
        late = run({"hidden_for": 500}, CHANGE, CHANGE)["sizes"]
        self.assertEqual(late, [24])

    def test_takes_the_chat_color_only_in_the_dark_computer_app(self):
        dark = {"platform": "desktop", "theme": "dark"}
        self.assertEqual(run({"host": dark}, CHANGE)["background"], "#231f1d")
        to_light = run({"host": dark}, {"host_change": {"theme": "light"}}, CHANGE)
        self.assertEqual(to_light["background"], "")
        for host in ({}, {"platform": "desktop", "theme": "light"},
                     {"platform": "mobile", "theme": "dark"}):
            self.assertEqual(run({"host": host}, CHANGE)["background"], "", host)

    def test_line_never_changes(self):
        rows = [{"name": "Film", "status": "running"}]
        for frame in ({"sessions": rows}, {"waiting": ["Cleanup"]}, {"paused": True},
                      {"superseded": True}, {"no_app_calls": True}, {"on_phone": True}):
            self.assertEqual(run(frame, CHANGE)["line"], LINE, frame)
        board = (HERE / "board.html").read_text()
        self.assertNotIn("textContent", board)

    def test_tick_names_who_is_waiting(self):
        result = run({}, {"changed": True, "waiting": ["Cleanup", "Make Part 11"]})
        self.assertEqual(self.texts(result), [
            "monitor tick 12:00 (catch-up): 1 changed, "
            "waiting on you: Cleanup; Make Part 11"])
        self.assertIn("nothing waiting on you", self.texts(run({}, CHANGE))[0])

    def test_older_server_without_a_waiting_list(self):
        rows = [{"name": "Asker", "status": "needs", "changed": True}]
        result = run({}, {"changed": True, "old_server": True, "sessions": rows})
        self.assertIn("waiting on you: Asker", self.texts(result)[0])

    def test_nothing_changed_posts_nothing(self):
        self.assertEqual(run(*[{"waiting": ["Cleanup"]}] * 30)["messages"], [])

    def test_pause_stops_ticks_and_resume_restarts_them(self):
        paused = {"changed": True, "paused": True}
        result = run(*[paused] * 30)
        self.assertEqual(result["messages"], [])
        self.assertEqual(len(run(paused, paused, paused, CHANGE)["messages"]), 1)

    def test_timing_follows_the_setting(self):
        for minutes in (5, 10):
            frames = [{"changed": True, "routine_minutes": minutes}] * 60
            times = [m["at"] for m in run(*frames)["messages"]]
            gaps = {later - earlier for earlier, later in zip(times, times[1:])}
            self.assertEqual(gaps, {minutes * 60}, times)

    def test_app_that_swallows_requests_is_not_asked_again(self):
        result = run({"no_app_calls": True}, CHANGE, CHANGE)
        self.assertEqual((result["polls"], result["messages"]), (1, []))

    def test_phone_strip_never_checks_or_posts(self):
        result = run({"on_phone": True}, CHANGE, CHANGE)
        self.assertEqual((result["polls"], result["messages"]), (0, []))

    def test_replaced_strip_stops_checking(self):
        result = run(CHANGE, {"superseded": True}, CHANGE, CHANGE)
        self.assertEqual(result["polls"], 2)


if __name__ == "__main__":
    unittest.main()
