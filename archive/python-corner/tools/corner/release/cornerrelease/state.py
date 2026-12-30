"""Resumable state, written only during a real release."""

import datetime
import json
import os
import tempfile


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class State:
    def __init__(self, project, *, write):
        self.project = project
        self.path = project.state_file
        self.write_allowed = write
        self.data = {"episode": project.n, "steps": {}}
        if self.path.is_file():
            self.data = json.loads(self.path.read_text())
            self.data.setdefault("episode", project.n)
            self.data.setdefault("steps", {})

    def get(self, step):
        return self.data["steps"].get(step, {})

    def status(self, step):
        return self.get(step).get("status")

    def mark(self, step, status="ok", **facts):
        record = {"status": status, "at": now()}
        record.update({key: value for key, value in facts.items() if value is not None})
        self.data["steps"][step] = record
        self.data["updated"] = record["at"]
        self.save()

    def save(self):
        if not self.write_allowed:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(self.data, indent=2, sort_keys=True) + "\n"
        with tempfile.NamedTemporaryFile(
            "w", dir=self.path.parent, prefix=".state-", delete=False
        ) as stream:
            stream.write(text)
            temp = stream.name
        os.replace(temp, self.path)
        self.path.chmod(0o444)

    def unlock(self):
        if self.path.exists():
            self.path.chmod(0o644)

    def first_incomplete(self, steps):
        for step in steps:
            if self.status(step) != "ok":
                return step
        return None
