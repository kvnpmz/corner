"""Approve, verify and deliver the reviewed film."""

import json
import os
import re
import subprocess
from pathlib import Path

from . import selection
from .checks import Commands, Result
from .config import fill, fill_command
from .errors import CheckFailed, EnvironmentError_, GuardError, GuidesStop, UsageError
from .paths import is_cache, is_sha, sha_file, tree_hashes
from .state import now


class Steps:
    def __init__(
        self,
        project,
        cfg,
        reporter,
        *,
        log,
        sha,
        dry_run=False,
        scratch=None,
        tool_home=None,
        state=None,
        write_state=True,
    ):
        self.p = project
        self.cfg = cfg
        self.rep = reporter
        self.log = Path(log)
        self.sha = sha
        self.dry_run = dry_run
        self.scratch = scratch
        self.tool_home = Path(tool_home) if tool_home else None
        self.state = state
        self.write_state = write_state and not dry_run
        self.cmds = Commands(project.root, self.log.parent)
        self.results = []
        self._probe = None
        self._cmds_cache = {}


    def line(self, text):
        self.rep.line(text)

    def sublog(self, step, name):
        return self.cmds.sublog(step, name)

    def fill(self, template, **extra):
        values = {"n": self.p.n, "ep": self.p.n, "root": ".", "master": self.p.master_rel}
        values.update(extra)
        return fill(template, **values)

    def command(self, tokens):
        needs_checker = any("{checker}" in str(token) for token in tokens)
        return fill_command(
            tokens,
            n=self.p.n,
            ep=self.p.n,
            root=".",
            master=self.p.master_rel,
            checker=self.checker() if needs_checker else "",
            frames=",".join(str(frame) for frame in self.cfg["verify"].get("frames", [])),
        )

    def mark(self, step, **facts):
        if self.write_state and self.state is not None:
            self.state.mark(step, "ok", **facts)

    def checker(self):
        if "checker" in self._cmds_cache:
            return self._cmds_cache["checker"]
        local = self.fill(self.cfg["verify"]["checker"])
        shared = self.cfg["verify"].get("checker_shared") or ""
        local_path = self.p.local(local) if local else None
        shared_path = Path(shared) if shared else None
        chosen = None
        if local_path is not None and local_path.is_file():
            chosen = local_path
        if shared_path is not None and shared_path.is_file():
            if local_path is not None and local_path.is_file():
                if sha_file(local_path) != sha_file(shared_path):
                    raise CheckFailed(f"two different video_check copies: {local} and {shared}")
            chosen = shared_path
        if chosen is None:
            raise CheckFailed("no video_check.py found; set verify.checker in release.toml")
        self._cmds_cache["checker"] = str(chosen)
        return str(chosen)

    def probe(self):
        if self._probe is not None:
            return self._probe
        data = {}
        try:
            proc = subprocess.run(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-count_packets",
                    "-show_entries",
                    "stream=nb_read_packets,avg_frame_rate,r_frame_rate,width,height",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "json",
                    str(self.p.master),
                ],
                capture_output=True,
                text=True,
                timeout=180,
            )
            raw = json.loads(proc.stdout or "{}")
            stream = (raw.get("streams") or [{}])[0]
            frames = stream.get("nb_read_packets")
            duration = float((raw.get("format") or {}).get("duration") or 0) or None
            data = {
                "frames": int(frames) if frames not in (None, "") else None,
                "fps": stream.get("avg_frame_rate") or stream.get("r_frame_rate"),
                "width": stream.get("width"),
                "height": stream.get("height"),
                "duration_seconds": round(duration, 3) if duration else None,
            }
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            data = {}
        self._probe = data
        return data


    def approve_problems(self):
        p = self.p
        sha = self.sha
        problems = []
        facts = {}
        cand = p.local(f"{p.out_rel}/candidate.mp4")
        side = p.local(f"{p.out_rel}/candidate.sha256")
        if not is_sha(sha or ""):
            problems.append("--sha must be 64 lowercase hex characters")
        if not p.part.is_dir():
            problems.append(f"missing {p.part_rel}/")
        if not cand.is_file():
            problems.append(f"missing {p.out_rel}/candidate.mp4")
        if not side.is_file():
            problems.append(f"missing {p.out_rel}/candidate.sha256")
        if side.is_file():
            text = side.read_text(errors="replace").strip()
            match = re.fullmatch(r"([0-9a-f]{64})  (.+)", text)
            if not match:
                problems.append('candidate.sha256 is not "<64 hex>  <path>"')
            else:
                declared, named = match.group(1), match.group(2)
                facts["sidecar_sha256"] = declared
                if Path(named).as_posix() != f"{p.out_rel}/candidate.mp4":
                    problems.append(f"sidecar names {named}, not {p.out_rel}/candidate.mp4")
                if is_sha(sha) and declared != sha:
                    problems.append(f"sidecar says {declared[:12]}, --sha says {sha[:12]}")
                if cand.is_file():
                    actual = sha_file(cand)
                    facts["candidate_sha256"] = actual
                    facts["candidate_bytes"] = cand.stat().st_size
                    if actual != declared:
                        problems.append(f"candidate hashes to {actual[:12]}, sidecar says {declared[:12]}")
                    if is_sha(sha) and actual != sha:
                        problems.append(f"candidate hashes to {actual[:12]}, not the approved {sha[:12]}")
            try:
                checked = subprocess.run(
                    ["sha256sum", "-c", f"{p.out_rel}/candidate.sha256"],
                    cwd=p.root,
                    capture_output=True,
                    text=True,
                    timeout=600,
                )
            except OSError as exc:
                raise EnvironmentError_(f"cannot run sha256sum: {exc}") from exc
            if checked.returncode != 0:
                first = (checked.stderr or checked.stdout).strip().splitlines()
                problems.append("sha256sum -c failed: " + (first[0][:160] if first else "see log"))
        return problems, facts

    def readiness(self):
        p = self.p
        lines = []
        lines.append(
            "READY release.toml: " + ("yes" if p.exists(f"{p.part_rel}/release.toml") else "no (optional)")
        )
        present = 0
        names = []
        for review in self.cfg["verify"]["reviews"]:
            script = review.get("script")
            if script and p.local(self.fill(script)).is_file():
                present += 1
                names.append(review["name"])
        lines.append(f"READY review scripts: {present}/{len(self.cfg['verify']['reviews'])} present")
        card = f"{p.part_rel}/{self.cfg['guides']['card']}"
        if p.local(card).is_file():
            count = len(p.local(card).read_text(errors="replace").splitlines())
            lines.append(f"READY card: {card} {count} lines")
        else:
            lines.append(f"READY card: {card} absent (guides creates it)")
        return lines

    def approve(self):
        from cornerctl.production import proof
        from cornerctl.durable import editorial
        proof(self.p.root)
        editorial(self.p.layout)
        log = self.sublog("approve", "checks")
        problems, facts = self.approve_problems()
        if problems:
            self.line(f"APPROVE refused: {len(problems)} problem(s)")
            for text in problems[:8]:
                self.line("  " + text)
            for text in self.readiness()[:6]:
                self.line("  " + text)
            raise GuardError(
                "the candidate is not the approved one",
                detail=problems,
                next=[f"show the exact candidate SHA, then re-run corner-release {self.p.n} --sha <sha>"],
            )
        self.line(f"APPROVE candidate {self.sha[:12]} matches its sidecar and bytes")
        for text in self.readiness():
            self.line("  " + text)
        if self.dry_run:
            self.line("PLAN record the approval")
            return
        self.mark("approve", approved_sha256=self.sha, **facts)

    def check_approval(self):
        if self.state.get("approve").get("approved_sha256") != self.sha:
            raise GuardError("approve this exact SHA before promotion")

    def promote(self):
        p = self.p
        problems, _ = self.approve_problems()
        if problems:
            raise GuardError("promote needs the approved candidate", detail=problems)
        if not self.dry_run:
            self.check_approval()
            from cornerctl.production import proof
            proof(p.root)
            for name in ('guide-draft.md','review-notes.txt'):
                if not p.local(p.rel(p.layout.checks/name)).read_text().strip():
                    raise GuardError(f'missing {name}')
        engine = p.verification / "candidate-engine.json"
        if engine.is_file():
            recorded = json.loads(engine.read_text())
            if tree_hashes(p.root / "engine") != {k: v for k, v in recorded.items() if not is_cache(k)}:
                raise GuardError("engine sources changed after the candidate")
        self.line(f"PROMOTE {p.master_rel} {self.sha[:12]}")
        if self.dry_run:
            return
        name = p.rel(p.release / "approval.json")
        previous = json.loads(p.local(name).read_text()) if p.exists(name) else None
        approval = dict(episode=p.n, approved_sha256=self.sha, candidate_sha256=self.sha,
                        candidate_sidecar_sha256=sha_file(p.out / "candidate.sha256"),
                        commit=selection.revision(p, previous["commit"] if previous else None))
        if p.exists(name):
            if json.loads(p.local(name).read_text()) != approval:
                raise GuardError("existing approval differs from the release")
        else:
            p.write_json_new(name, approval)
        self.mark("promote", master_sha256=self.sha)

    def verify(self):
        p = self.p
        self.require_master()
        if self.dry_run:
            self.line("PLAN validate the approved SHA and candidate verification evidence")
            return
        from cornerctl.production import proof
        index = proof(p.root)
        if index["sha256"] != self.sha:
            raise GuardError("verification belongs to another movie")
        selection.revision(p, self.commit())
        self.results = [self.v_approval(), self.v_checker()]
        required = {"preflight-normal": "video-normal", "preflight-deep": "video-deep",
                    "engine-check": "engine-check"}
        for review in self.cfg["verify"]["reviews"]:
            key = "review-" + review["name"]
            required[key] = key
        for name, check in required.items():
            if check not in index["passed"]:
                raise CheckFailed(f"missing candidate check {check}")
            self.results.append(Result(name, "PASS", f"candidate verified {index['verified']}"))
        self.line(f"VERIFY reused {len(required)} checks on approved SHA {self.sha}")
        failures = [result for result in self.results if result.failed]
        if failures:
            for result in failures[:6]:
                self.line(f"FAIL {result.name}: {result.detail.splitlines()[0][:150] if result.detail else ''}")
                for extra in result.detail.splitlines()[1:4]:
                    self.line("  " + extra[:150])
            self.line(f"VERIFY {len(failures)} of {len(self.results)} checks failed")
            raise CheckFailed(
                "verification failed",
                detail=[f"{item.name}: {item.detail}" for item in failures],
                next=[f"fix the failing check, then corner-release {p.n} --sha {self.sha} --from verify"],
            )
        facts = self.summary_lines()
        for text in facts:
            self.line(text)
        data = {
            "file": p.master_rel,
            "sha256": self.sha,
            "status": "pass",
            "checks": [{"name": r.name, "status": r.status, "detail": r.detail} for r in self.results],
            "at": now(),
        }
        data.update({key: value for key, value in self.probe().items() if value is not None})
        p.replace(p.rel(p.verification / "master.json"), (json.dumps(data, indent=2, sort_keys=True) + "\n").encode())
        self.mark("verify", master_sha256=self.sha, checks=len(self.results))

    def summary_lines(self):
        by_name = {result.name: result for result in self.results}
        lines = [f"VERIFY approval {self.sha[:12]} matches sidecar and master"]
        for name, label in (
            ("checker", "checker"),
            ("preflight-normal", "normal"),
            ("preflight-deep", "deep"),
            ("engine-check", "engine"),
        ):
            result = by_name.get(name)
            if result is not None:
                detail = result.detail or result.status
                lines.append(f"VERIFY {label:<9}{detail}")
        reviews = [r for n, r in by_name.items() if n.startswith("review-")]
        passed = sum(1 for r in reviews if r.status == "PASS")
        skipped = [r.name[7:] for r in reviews if r.status == "SKIP"]
        tail = f", skipped {', '.join(skipped)}" if skipped else ""
        lines.append(f"VERIFY reviews  {passed}/{len(reviews)} pass{tail}")
        facts = self.probe()
        if facts.get("frames"):
            lines.append(
                f"VERIFIED master {self.sha[:12]} {facts['frames']} frames {facts.get('duration_seconds', '?')} s"
            )
        else:
            lines.append(f"VERIFIED master {self.sha[:12]}")
        return lines

    def require_master(self):
        p = self.p
        if not p.master.is_file():
            raise GuardError(f"missing {p.master_rel}; run promote first")
        actual = sha_file(p.master)
        if actual != self.sha:
            raise GuardError(f"{p.master_rel} is {actual[:12]}, not the approved {self.sha[:12]}")

    def v_approval(self):
        p = self.p
        try:
            self.require_master()
            side = p.local(f"{p.out_rel}/candidate.sha256").read_text().strip()
            if side != f"{self.sha}  {p.out_rel}/candidate.mp4":
                return Result("approval", "FAIL", "candidate.sha256 no longer names the approved candidate")
            self.check_approval()
            approval = json.loads(p.local(p.rel(p.release / "approval.json")).read_text())
            if (approval["episode"] != p.n or approval["approved_sha256"] != self.sha
                    or approval["candidate_sha256"] != self.sha
                    or approval["candidate_sidecar_sha256"] != sha_file(p.out / "candidate.sha256")
                    or sha_file(p.out / "candidate.mp4") != self.sha):
                return Result("approval", "FAIL", "approval or candidate changed")
            return Result("approval", "PASS", f"{self.sha[:12]} matches")
        except (OSError, ValueError, KeyError, CheckFailed) as exc:
            return Result("approval", "FAIL", str(exc))

    def v_checker(self):
        try:
            path = self.checker()
            return Result("checker", "PASS", path)
        except CheckFailed as exc:
            return Result("checker", "FAIL", str(exc))


    def title(self):
        script = self.p.local(f"{self.p.part_rel}/SCRIPT.md")
        if script.is_file():
            for line in script.read_text(errors="replace").splitlines():
                text = line.strip()
                if text.startswith("# "):
                    return text[2:].strip()
            for line in script.read_text(errors="replace").splitlines():
                if line.strip():
                    return line.strip()[:80]
        return f"Episode {self.p.n}"

    def duration(self):
        seconds = self.probe().get("duration_seconds")
        if not seconds:
            return "unknown"
        hours, rest = divmod(seconds, 3600)
        minutes, rest = divmod(rest, 60)
        if hours:
            return f"{int(hours)}:{int(minutes):02d}:{rest:06.3f}"
        return f"{int(minutes)}:{rest:06.3f}"

    def commit(self):
        return json.loads((self.p.release / "approval.json").read_text())["commit"]

    def script_name(self):
        return os.path.relpath(self.p.layout.archived(self.p.n) / "SCRIPT.md", self.p.root)

    def draft_card(self):
        """Use only the current film's explicitly authored, SHA-bound card."""
        p = self.p
        draft = p.local(p.rel(p.layout.checks / "guide-draft.md")).read_text()
        headings = list(re.finditer(rf"(?m)^# Part {p.n} (?:•|—|-) .+$", draft))
        if len(headings) != 1:
            return None
        lines = []
        for line in draft[headings[0].start():].splitlines():
            if not line.strip() or line.strip() in ("---", "```"):
                break
            lines.append(line)
        if len(lines) > self.cfg["guides"]["max_lines"] or "TODO" in "\n".join(lines):
            return None
        fields = {}
        for i, line in enumerate(lines[1:], 1):
            match = re.fullmatch(r"([^•:]+?)\s*[•:]\s*(.+)", line)
            if not match or match[1] in fields:
                return None
            fields[match[1]] = (i, match[2])
        commit = fields.get("Source commit") or fields.get("Git commit")
        required = {"Cast", "Wardrobe", "Ending", "Frames", "Duration"}
        if not (commit and required <= fields.keys() and fields.keys() & {"Continuity", "Continuation"}):
            return None
        if any(
                fields.get(key, (0, ""))[1] != value for key, value in (
                    ("SHA-256", self.sha), ("Master", p.rel(p.layout.film(p.n))), ("Script", self.script_name()))):
            return None
        lines[commit[0]] = f"Source commit • {self.commit()}"
        frames = json.loads((p.verification / "checks.json").read_text())["frames"]
        lines[fields["Frames"][0]] = f"Frames • {frames} at 30 fps"
        minutes, seconds = divmod(frames / 30, 60)
        lines[fields["Duration"][0]] = f"Duration • {int(minutes)}:{seconds:06.3f}"
        return lines

    def card_lines(self):
        p = self.p
        facts = self.probe()
        commit = "pending" if self.dry_run else self.commit()
        lines = [
            f"# Part {p.n} — {self.cfg['episode'].get('title') or self.title()}",
            f"Master: {p.rel(p.layout.film(p.n))}",
            f"SHA-256: {self.sha}",
            f"Frames: {facts.get('frames') or 'unknown'}",
            f"Duration: {self.duration()}",
            f"Script: {self.script_name()}",
            f"Git commit: {commit}",
            "Cast: TODO",
            "Wardrobe: TODO",
            "Objects and owners: TODO",
            "Ending: TODO",
            "Continuation: TODO",
        ]
        maximum = int(self.cfg["guides"].get("max_lines", 15))
        return lines[:maximum]

    def guides(self):
        p = self.p
        card_rel = f"{p.part_rel}/{self.cfg['guides']['card']}"
        card = p.local(card_rel)
        lines = self.card_lines()
        if card.is_file() and card.read_text().strip() != f"# Part {p.n}":
            count = len(card.read_text(errors="replace").splitlines())
            if count > int(self.cfg["guides"].get("max_lines", 15)) or self.sha not in card.read_text(errors="replace"):
                self.line(f"GUIDES {card_rel}: {count} lines; needs the SHA and at most {self.cfg['guides']['max_lines']}")
            else:
                self.line(f"GUIDES {card_rel}: {count} lines, SHA present")
        elif self.dry_run:
            self.line(f"PLAN write {card_rel} with {len(lines)} factual lines")
        else:
            lines = self.draft_card() or lines
            p.replace(card_rel, ("\n".join(lines) + "\n").encode(), mode=0o644)
            self.line(f"GUIDES {card_rel}: created {len(lines)} factual lines")
        film_rel = self.cfg["guides"]["filmmaking"]
        self.line(f"GUIDES {film_rel}: merge Continuity facts from {p.part_rel}/checks/guide-draft.md, "
                  f"including {self.sha}, {self.script_name()}, ending, state and source commit "
                  + ("pending" if self.dry_run else self.commit()))
        self.line("GUIDES card must stay at most 15 lines, one fact per line, covering title, master, SHA-256, frames, duration, script, commit, cast, wardrobe, objects and owners, ending, continuation")
        self.line(
            f"next: edit {card_rel}, {film_rel}, then corner-release {p.n} --sha {self.sha} --from deliver"
        )
        if self.dry_run:
            return
        self.state.mark("guides", "awaiting")
        raise GuidesStop(
            "guides are the deliberate stop",
            next=[f"edit {card_rel}, {film_rel}, then corner-release {p.n} --sha {self.sha} --from deliver"],
        )

    def validate_guides(self):
        p = self.p
        cfg = self.cfg
        problems = []
        card_rel = f"{p.part_rel}/{cfg['guides']['card']}"
        card = p.local(card_rel)
        maximum = int(cfg["guides"].get("max_lines", 15))
        if not card.is_file():
            problems.append(f"missing {card_rel}")
        else:
            text = card.read_text(errors="replace")
            if len(text.splitlines()) > maximum:
                problems.append(f"{card_rel} has {len(text.splitlines())} lines, at most {maximum} allowed")
            if p.layout.number() != p.n:
                problems.append(f"{card_rel} must begin with # Part {p.n}")
            if "TODO" in text:
                problems.append(f"{card_rel} still has unfinished facts")
            if self.commit() not in text:
                problems.append(f"{card_rel} does not contain the source commit")
            if self.sha not in text:
                problems.append(f"{card_rel} does not contain the approved SHA")
        film = p.local(cfg["guides"]["filmmaking"])
        if not film.is_file():
            problems.append(f"missing {cfg['guides']['filmmaking']}")
        else:
            text = film.read_text(errors="replace")
            if self.sha not in text:
                problems.append(f"{cfg['guides']['filmmaking']} does not mention {self.sha[:12]}")
            if f"{self.script_name()}" not in text:
                problems.append(f"{cfg['guides']['filmmaking']} does not mention {self.script_name()}")
            if '## Continuity facts' not in text:
                problems.append('missing Continuity facts')
        if problems:
            raise CheckFailed(
                "the guides are not ready to deliver",
                detail=problems,
                next=[f"edit the guides, then corner-release {p.n} --sha {self.sha} --from deliver"],
            )
        if not self.dry_run:
            self.state.mark("guides")


    def deliver(self):
        p = self.p
        if self.dry_run:
            self.line("PLAN deliver the approved film after guide edits")
            return
        if self.state.get("verify").get("master_sha256") != self.sha or self.v_approval().failed:
            raise GuardError("delivery needs the verified approval")
        self.validate_guides()
        from cornerctl.production import proof
        proof(p.root)
        from cornerctl.config import load_config
        from cornerctl.contracts import lock
        with lock(load_config(p.root)['limits']['lock_dir'], 'release'):
            destination = selection.ship(p,self.state.get('verify'))
            self.mark("deliver", master_sha256=self.sha)
            selection.archive(p,destination)
        self.line(f"DELIVERED {p.rel(p.layout.film(p.n))} {self.sha}")
