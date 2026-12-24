"""The output contract: at most 15 body lines, one RESULT line, optional JSON."""

import json
import sys
import time


class Reporter:
    def __init__(self, *, json_mode=False, quiet=False):
        self.json_mode = json_mode
        self.quiet = quiet
        self.body = []
        self.errors = []
        self.next = []
        self.artifacts = {}
        self.log = None
        self.step = None
        self.sections = []
        self.started = time.monotonic()

    def finish_step(self, step):
        self.sections.append((step, self.body[:15]))
        self.body = []

    def line(self, text=""):
        self.body.append(str(text))

    def error(self, text):
        self.errors.append(str(text))
        self.body.append("ERROR " + str(text))

    def plan(self, text):
        self.body.append("PLAN " + str(text))

    def artifact(self, key, value):
        self.artifacts[key] = str(value)

    def add_next(self, text):
        if text and text not in self.next:
            self.next.append(str(text))

    def elapsed(self):
        return round(time.monotonic() - self.started, 2)

    def emit(self, *, result, code, episode, summary=None, error=None, extra=None):
        secs = self.elapsed()
        if summary is not None:
            self.body = list(summary)
        if error is not None and str(error) not in self.errors:
            self.errors.append(str(error))
        sections = list(self.sections)
        if self.body and (not sections or self.body != sections[-1][1]):
            sections.append((self.step, self.body[:15]))
        if self.json_mode:
            last = sections[-1][1] if sections else []
            payload = {
                "ok": code == 0,
                "result": result,
                "cmd": "corner-release",
                "episode": episode,
                "step": self.step,
                "secs": secs,
                "summary": last[:15],
                "artifacts": self.artifacts,
                "errors": self.errors,
                "next": self.next,
                "log": self.log,
            }
            if extra:
                payload.update(extra)
            sys.stdout.write(json.dumps(payload, sort_keys=False) + "\n")
            return
        for _, lines in sections:
            for text in lines:
                sys.stdout.write(text + "\n")
        for text in self.next[:2]:
            sys.stdout.write(f"NEXT {text}\n")
        log_part = f" log={self.log}" if self.log else ""
        sys.stdout.write(
            f"RESULT {result} cmd=corner-release ep={episode} step={self.step or '-'} secs={secs}{log_part}\n"
        )
