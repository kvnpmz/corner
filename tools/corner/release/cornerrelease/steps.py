"""Approve, verify and deliver the reviewed film."""

import json
import re
import subprocess
from pathlib import Path

from cornerctl import card, contracts, packet
from cornerctl.config import load_config
from cornerctl.errors import RefusedError
from cornerctl.production import proof
from cornerctl.util import place

from . import selection
from .checks import Result
from .config import fill
from .errors import CheckFailed, EnvironmentError_, GuardError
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
        self.results = []
        self._probe = None
        self._cmds_cache = {}


    def line(self, text):
        self.rep.line(text)

    def fill(self, template, **extra):
        values = {"n": self.p.n, "ep": self.p.n, "root": ".", "master": self.p.master_rel}
        values.update(extra)
        return fill(template, **values)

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
            raise CheckFailed(f"no video_check.py found at {shared or local}")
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

    def approve(self):
        proof(self.p.root)
        problems, facts = self.approve_problems()
        if problems:
            self.line(f"APPROVE refused: {len(problems)} problem(s)")
            for text in problems[:8]:
                self.line("  " + text)
            raise GuardError(
                "the candidate is not the approved one",
                detail=problems,
                next=[f"corner gate {self.p.n} --sha <the SHA the owner approved>"],
            )
        packet.insist(self.p.layout, self.p.n, self.sha)
        selection.revision(self.p)
        self.line(f"APPROVE candidate {self.sha[:12]} matches its sidecar and bytes, its sources are committed, "
                  "its card, notes and review packet are complete")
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
            proof(p.root)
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


    def commit(self):
        return json.loads((self.p.release / "approval.json").read_text())["commit"]

    def final_card(self, commit):
        """The filmmaker's facts under the ones this approval settles. Nobody edits a guide for a release."""
        p = self.p
        try:
            text = contracts.read(p.layout.card).decode()
            return card.final(text, p.n, card.movie_facts(p.layout, p.n, self.sha, commit))
        except (RefusedError, UnicodeDecodeError) as exc:
            raise CheckFailed(str(exc), next=[f"finish the card, then corner release {p.n} --sha {self.sha}"]) from exc

    def fill_card(self):
        p = self.p
        text = self.final_card(self.commit())
        if contracts.read(p.layout.card).decode() != text:
            place(p.layout.next, p.layout.card.name, text.encode(), replace=True)
        return len(text.splitlines())

    def card(self):
        name = self.p.rel(self.p.layout.card)
        if self.dry_run:
            self.final_card("the approved commit")
            self.line(f"PLAN add {', '.join(card.GENERATED)} to {name}")
            return
        self.line(f"CARD {name} {self.fill_card()} lines, movie facts filled in")
        self.mark("card")

    def deliver(self):
        p = self.p
        if self.dry_run:
            self.line("PLAN deliver the approved film with its card and checks")
            return
        with contracts.lock(load_config(p.root)["limits"]["lock_dir"], "release"):
            if self.state.get("verify").get("master_sha256") != self.sha or self.v_approval().failed:
                raise GuardError("delivery needs the verified approval")
            self.fill_card()
            proof(p.root)
            destination = selection.ship(p, self.state.get("verify"))
            self.mark("deliver", master_sha256=self.sha)
            selection.archive(p, destination)
        self.rep.log = str(destination / Path(self.log).relative_to(p.part))
        self.line(f"DELIVERED {p.rel(p.layout.film(p.n))} {self.sha}")
        self.line(selection.whereabouts(p))
