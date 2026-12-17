"""The seven release steps, generalised from Part 10."""

import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path

from . import selection
from .checks import Commands, Result, base_env, excerpt, read_tail
from .config import fill, fill_command
from .errors import CheckFailed, EnvironmentError_, GuardError, GuidesStop, UsageError
from .paths import (
    Project,
    copy_tree,
    exclusive_link,
    is_cache,
    is_sha,
    safe_rel,
    seal,
    sha_bytes,
    sha_file,
    tree_hashes,
    walk_files,
)
from .state import now

MANIFEST = "input-manifest.json"
GENERATED = {MANIFEST, "RESTORE.md"}


def _unique_pairs(pairs):
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)):
        raise CheckFailed("duplicate entries in the input manifest")
    return dict(pairs)


def inventory(archive):
    with zipfile.ZipFile(archive) as bundle:
        names = bundle.namelist()
        if len(set(names)) != len(names):
            raise CheckFailed("duplicate names in the package")
        if MANIFEST not in names:
            raise CheckFailed("the package has no input manifest")
        for info in bundle.infolist():
            safe_rel(info.filename)
            if info.is_dir():
                raise CheckFailed(f"directory entry in the package: {info.filename}")
            if stat.S_IFMT(info.external_attr >> 16) not in (0, stat.S_IFREG):
                raise CheckFailed(f"not a regular file: {info.filename}")
            if info.orig_filename != info.filename:
                raise CheckFailed(f"unstable member name: {info.filename}")
            if info.flag_bits & 1:
                raise CheckFailed(f"encrypted member: {info.filename}")
        data = bundle.read(MANIFEST)
        record = json.loads(data, object_pairs_hook=_unique_pairs)
        if not isinstance(record, dict):
            raise CheckFailed("the input manifest is not an object")
        if not set(record) <= set(names) <= set(record) | GENERATED:
            raise CheckFailed("the package file list does not match its manifest")
        if any(not re.fullmatch(r"[0-9a-f]{64}", value) for value in record.values()):
            raise CheckFailed("bad SHA-256 in the input manifest")
        if any(name.startswith(("engine/", "shared/")) for name in names):
            raise CheckFailed("the package carries an unpinned tree")
    return data, record, names


def verify_archive(archive, root=None):
    data, record, names = inventory(archive)
    with zipfile.ZipFile(archive) as bundle:
        for name, digest in record.items():
            with bundle.open(name) as stream:
                hasher = __import__("hashlib").sha256()
                for block in iter(lambda: stream.read(1 << 20), b""):
                    hasher.update(block)
            if hasher.hexdigest() != digest:
                raise CheckFailed(f"packed file does not match its manifest: {name}")
            if root is not None:
                live = Path(root) / name
                if not live.is_file() or sha_file(live) != digest:
                    raise CheckFailed(f"packed file differs from the live one: {name}")
    return data, record


def restore_text(project, archive_name):
    n = project.n
    return (
        f"# Restore Part {n}\n\n"
        f"1. Extract {archive_name} into an empty directory.\n"
        f"2. Check every file against input-manifest.json.\n"
        f"3. Run the packaged build with the packaged engine:\n"
        f"   bash build_part{n}.sh\n"
        f"4. Require out/part{n}/candidate.mp4 to hash to the approved SHA-256.\n"
        f"5. Promote and verify with the sealed tool:\n"
        f"   python3 part{n}/frozen/release/corner-release {n} --sha <sha> --from promote\n"
        f"6. The master bytes must equal the approved master exactly.\n"
        f"The frozen engine and the frozen release tool are read-only. Do not edit them.\n"
    )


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
        package=None,
        restored=False,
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
        self.package_arg = package
        self.restored = restored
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
        restore = (self.p.root / "input-manifest.json").is_file()
        if shared_path is not None and shared_path.is_file() and not restore:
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
        frozen = p.frozen / "engine"
        lines.append(f"READY frozen engine: {'sealed' if frozen.is_dir() else 'absent'}")
        lines.append(
            f"READY source hashes: {'recorded' if p.exists(f'{p.out_rel}/source_hashes.json') else 'absent'}"
        )
        lines.append(
            "READY release.toml: " + ("yes" if p.exists(f"{p.part_rel}/release.toml") else "no (optional)")
        )
        proof = self.fill(self.cfg["verify"]["proof_script"])
        lines.append(f"READY render proof: {proof if p.local(proof).is_file() else proof + ' absent (optional)'}")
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
            self.line("PLAN record the approval and the earlier-release baseline")
            return
        baseline = self.baseline()
        existing = self.p.local(f"{self.p.out_rel}/release/baseline.json")
        if existing.is_file():
            if json.loads(existing.read_text()) != baseline:
                raise GuardError("an earlier master or package changed since approval")
        else:
            self.p.write_json_new(f"{self.p.out_rel}/release/baseline.json", baseline)
        self.line(f"APPROVE recorded {len(baseline)} earlier release file(s)")
        self.mark("approve", approved_sha256=self.sha, **facts)

    def baseline(self):
        p = self.p
        data = {}
        for episode in range(1, p.n):
            rel = f"out/part{episode}.mp4"
            if p.exists(rel):
                data[rel] = sha_file(p.local(rel))
            folder = p.root / f"out/part{episode}"
            if folder.is_dir():
                for path in sorted(folder.glob("*.zip")) + sorted(folder.glob("*.zip.sha256")):
                    if path.is_file() and not path.is_symlink():
                        data[path.relative_to(p.root).as_posix()] = sha_file(path)
        legacy = p.root / "out/legacy-deliveries"
        if legacy.is_dir():
            for path in sorted(legacy.glob("*.zip*")):
                if path.is_file() and not path.is_symlink():
                    data[path.relative_to(p.root).as_posix()] = sha_file(path)
        return data


    def promote(self):
        p = self.p
        problems, _ = self.approve_problems()
        if problems:
            raise GuardError("promote needs the approved candidate", detail=problems)
        master_exists = p.master.exists()
        if master_exists:
            actual = sha_file(p.master)
            if actual != self.sha:
                raise GuardError(
                    f"{p.master_rel} already exists with {actual[:12]}, not the approved {self.sha[:12]}"
                )
            self.line(f"PROMOTE master already present, bytes identical")
        elif self.dry_run:
            self.line(f"PLAN copy candidate to {p.master_rel} (exclusive, byte copy)")
        else:
            self.copy_master()
            self.line(f"PROMOTE master {p.master_rel} {self.sha[:12]}")
        self.seal_engine()
        self.seal_tool()
        if self.dry_run:
            self.line("PLAN record out/partN/source_hashes.json and release/approval.json")
            return
        self.record()
        self.mark(
            "promote",
            master_sha256=self.sha,
            engine_manifest_sha256=sha_file(p.frozen / "manifest.json"),
            release_tool_manifest_sha256=sha_file(p.frozen / "release/manifest.json"),
        )

    def copy_master(self):
        p = self.p
        source = p.local(f"{p.out_rel}/candidate.mp4")
        with tempfile.TemporaryDirectory(dir=p.out, prefix=".promote-") as job:
            temporary = Path(job) / "movie.mp4"
            shutil.copyfile(source, temporary)
            if sha_file(temporary) != self.sha:
                raise CheckFailed("the copied master changed bytes")
            temporary.chmod(0o444)
            exclusive_link(temporary, p.master)
        if sha_file(p.master) != self.sha:
            raise CheckFailed("the promoted master does not match the approval")

    def seal_engine(self):
        p = self.p
        frozen = p.frozen / "engine"
        if p.frozen.exists() and not frozen.is_dir():
            raise GuardError(f"{p.part_rel}/frozen exists without an engine snapshot")
        candidate = p.local(f"{p.out_rel}/verification/candidate-engine.json")
        expected = json.loads(candidate.read_text()) if candidate.is_file() else None
        if expected is not None:
            cached = [rel for rel in expected if is_cache(rel)]
            if cached:
                expected = {rel: digest for rel, digest in expected.items() if not is_cache(rel)}
                self.line(f"PROMOTE ignoring {len(cached)} bytecode entries in candidate-engine.json")
        if frozen.is_dir():
            manifest = p.frozen / "manifest.json"
            if not manifest.is_file():
                raise GuardError(f"{p.part_rel}/frozen/manifest.json is missing")
            recorded = json.loads(manifest.read_text())
            if tree_hashes(frozen) != recorded:
                raise CheckFailed("the sealed engine no longer matches its manifest")
            if expected is not None and recorded != expected:
                raise CheckFailed("the sealed engine differs from the reviewed candidate engine")
            if any(path.stat().st_mode & 0o222 for path in [p.frozen, *p.frozen.rglob("*")]):
                raise GuardError("the sealed engine is writable")
            self.line(f"PROMOTE engine already sealed, {len(recorded)} files")
            return
        if self.dry_run:
            self.line(f"PLAN seal engine/ into {p.part_rel}/frozen/engine/ with a manifest")
            return
        live = p.root / "engine"
        if not live.is_dir():
            raise GuardError("promote needs the live engine/ directory to seal")
        live_tree = tree_hashes(live)
        if expected is not None and live_tree != expected:
            raise GuardError("the live engine changed after the candidate was reviewed")
        if expected is None:
            expected = live_tree
        if not expected:
            raise CheckFailed("refusing to seal an empty engine")
        with tempfile.TemporaryDirectory(dir=p.part, prefix=".seal-") as job:
            snapshot = Path(job) / "snapshot"
            copy_tree(live, snapshot / "engine", skip=is_cache)
            manifest = snapshot / "manifest.json"
            manifest.write_text(json.dumps(expected, indent=2, sort_keys=True) + "\n")
            if tree_hashes(snapshot / "engine") != expected:
                raise CheckFailed("the engine snapshot changed while copying")
            seal(snapshot)
            snapshot.rename(p.frozen)
        self.line(f"PROMOTE sealed engine {len(expected)} files")

    def seal_tool(self):
        p = self.p
        target = p.frozen / "release"
        if target.is_dir():
            manifest = target / "manifest.json"
            if not manifest.is_file():
                raise GuardError(f"{p.part_rel}/frozen/release/manifest.json is missing")
            recorded = json.loads(manifest.read_text())
            actual = {
                rel: sha_file(target / rel)
                for rel in walk_files(target)
                if rel != "manifest.json"
            }
            if actual != recorded:
                raise CheckFailed("the sealed release tool no longer matches its manifest")
            self.line(f"PROMOTE release tool already sealed, {len(recorded)} files")
            return
        if self.dry_run:
            self.line(f"PLAN seal this tool into {p.part_rel}/frozen/release/ with a manifest")
            return
        home = self.tool_home
        if home is None or not (home / "corner-release").is_file():
            raise GuardError("cannot find this tool to seal")
        files = ["corner-release"] + [
            rel for rel in walk_files(home, "cornerrelease") if rel.endswith(".py")
        ]
        with tempfile.TemporaryDirectory(dir=p.part, prefix=".release-") as job:
            snapshot = Path(job) / "snapshot"
            snapshot.mkdir()
            hashes = {}
            for rel in files:
                destination = snapshot / rel
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(home / rel, destination)
                hashes[rel] = sha_file(destination)
            (snapshot / "manifest.json").write_text(json.dumps(hashes, indent=2, sort_keys=True) + "\n")
            seal(snapshot)
            snapshot.rename(target)
        self.line(f"PROMOTE sealed release tool {len(files)} files")

    def record(self):
        p = self.p
        current = selection.identity(p)
        recorded = selection.recorded_sources(p)
        source = p.local(f"{p.out_rel}/source_hashes.json")
        if source.is_file():
            if self.restored:
                changed = sorted(
                    rel
                    for rel, digest in (recorded or {}).items()
                    if not p.local(rel).is_file() or sha_file(p.local(rel)) != digest
                )
                if changed:
                    raise GuardError(
                        "the restored sources did not rebuild the recorded inventory",
                        detail=changed[:4],
                    )
            elif recorded != current:
                missing = sorted(set(recorded) - set(current))[:4]
                changed = sorted(k for k in recorded if k in current and recorded[k] != current[k])[:4]
                raise GuardError(
                    "the source inventory changed since the candidate was reviewed",
                    detail=[f"missing={missing}", f"changed={changed}"],
                )
        else:
            p.write_json_new(f"{p.out_rel}/source_hashes.json", current)
        approval = p.local(f"{p.out_rel}/release/approval.json")
        data = {
            "episode": p.n,
            "approved_sha256": self.sha,
            "candidate_sha256": sha_file(p.local(f"{p.out_rel}/candidate.mp4")),
            "candidate_sidecar_sha256": sha_file(p.local(f"{p.out_rel}/candidate.sha256")),
            "engine_manifest_sha256": sha_file(p.frozen / "manifest.json"),
            "release_tool_manifest_sha256": sha_file(p.frozen / "release/manifest.json"),
            "source_hashes_sha256": sha_file(source),
            "approved_at": now(),
        }
        if approval.is_file():
            old = json.loads(approval.read_text())
            if old.get("approved_sha256") != self.sha:
                raise GuardError("a different approval is already recorded")
        else:
            p.write_json_new(f"{p.out_rel}/release/approval.json", data)
        self.line(f"PROMOTE recorded {len(current)} source hashes")


    def verify(self):
        p = self.p
        if self.dry_run and not p.master.exists():
            self.line("PLAN promote has not run; the checks that follow run on the promoted bytes")
        else:
            self.require_master()
        checks = [
            ("approval", self.v_approval),
            ("frozen-engine", self.v_frozen_engine),
            ("frozen-release", self.v_frozen_release),
            ("frozen-imports", self.v_frozen_imports),
            ("checker", self.v_checker),
            ("preflight-normal", lambda: self.v_video("normal")),
            ("preflight-deep", lambda: self.v_video("deep")),
            ("engine-check", self.v_engine),
            ("render-proof", self.v_proof),
        ]
        for review in self.cfg["verify"]["reviews"]:
            checks.append((f"review-{review['name']}", lambda r=review: self.v_review(r)))
        if self.cfg["verify"].get("history"):
            checks.append(("history", self.v_history))
        if self.dry_run:
            for name, _ in checks:
                self.line(f"PLAN verify {name}")
            return
        for name, function in checks:
            result = function()
            self.results.append(result)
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
            "source_hashes_sha256": sha_file(p.local(f"{p.out_rel}/source_hashes.json")),
            "engine_manifest_sha256": sha_file(p.frozen / "manifest.json"),
            "checks": [{"name": r.name, "status": r.status, "detail": r.detail} for r in self.results],
            "at": now(),
        }
        data.update({key: value for key, value in self.probe().items() if value is not None})
        p.replace(f"{p.out_rel}/verification/master.json", (json.dumps(data, indent=2, sort_keys=True) + "\n").encode())
        self.mark("verify", master_sha256=self.sha, checks=len(self.results))

    def summary_lines(self):
        by_name = {result.name: result for result in self.results}
        lines = [f"VERIFY approval {self.sha[:12]} matches sidecar and master"]
        engine = by_name.get("frozen-engine")
        tool = by_name.get("frozen-release")
        if engine and tool:
            lines.append(f"VERIFY frozen   engine {engine.detail}, tool {tool.detail}")
        for name, label in (
            ("frozen-imports", "imports"),
            ("checker", "checker"),
            ("preflight-normal", "normal"),
            ("preflight-deep", "deep"),
            ("engine-check", "engine"),
            ("render-proof", "proof"),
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
        history = by_name.get("history")
        if history is not None:
            lines.append(f"VERIFY history  {history.detail or history.status}")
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
            sources = selection.recorded_sources(p)
            if sources is None or sources.get(p.master_rel) != self.sha:
                return Result("approval", "FAIL", "source_hashes.json does not record the approved master")
            if any(sha_file(p.local(rel)) != digest for rel, digest in sources.items()):
                return Result("approval", "FAIL", "a recorded source file changed")
            return Result("approval", "PASS", f"{self.sha[:12]} matches")
        except (OSError, CheckFailed) as exc:
            return Result("approval", "FAIL", str(exc))

    def v_frozen_engine(self):
        p = self.p
        try:
            manifest = p.frozen / "manifest.json"
            if not manifest.is_file():
                return Result("frozen-engine", "FAIL", "no sealed engine")
            recorded = json.loads(manifest.read_text())
            if tree_hashes(p.frozen / "engine") != recorded:
                return Result("frozen-engine", "FAIL", "sealed engine does not match its manifest")
            approval = p.local(f"{p.out_rel}/release/approval.json")
            if approval.is_file():
                if sha_file(manifest) != json.loads(approval.read_text())["engine_manifest_sha256"]:
                    return Result("frozen-engine", "FAIL", "engine manifest is not the approved one")
            writable = [str(path) for path in [p.frozen, *p.frozen.rglob("*")] if path.stat().st_mode & 0o222]
            if writable:
                return Result("frozen-engine", "FAIL", f"writable sealed files: {writable[:2]}")
            return Result("frozen-engine", "PASS", f"{len(recorded)} files")
        except (OSError, ValueError, KeyError) as exc:
            return Result("frozen-engine", "FAIL", str(exc))

    def v_frozen_release(self):
        p = self.p
        try:
            target = p.frozen / "release"
            manifest = target / "manifest.json"
            if not manifest.is_file():
                return Result("frozen-release", "FAIL", "no sealed release tool")
            recorded = json.loads(manifest.read_text())
            actual = {
                rel: sha_file(target / rel) for rel in walk_files(target) if rel != "manifest.json"
            }
            if actual != recorded:
                return Result("frozen-release", "FAIL", "sealed tool does not match its manifest")
            if not (target / "corner-release").is_file():
                return Result("frozen-release", "FAIL", "sealed tool has no corner-release entry")
            writable = [str(path) for path in target.rglob("*") if path.stat().st_mode & 0o222]
            if writable:
                return Result("frozen-release", "FAIL", f"writable sealed files: {writable[:2]}")
            return Result("frozen-release", "PASS", f"{len(recorded)} files")
        except (OSError, ValueError) as exc:
            return Result("frozen-release", "FAIL", str(exc))

    def v_frozen_imports(self):
        code = (
            "import importlib, os, pathlib, sys\n"
            "base = pathlib.Path(os.environ['CORNER_ENGINE']).resolve()\n"
            "want = pathlib.Path(sys.argv[1]).resolve()\n"
            "assert base == want, (base, want)\n"
            "names = []\n"
            "for src in sorted(base.glob('*.py')):\n"
            "    module = importlib.import_module(src.stem)\n"
            "    assert pathlib.Path(module.__file__).resolve() == src.resolve(), (src, module.__file__)\n"
            "    names.append(src.stem)\n"
            "assert 'engine.registry' not in sys.modules\n"
            "print('PASS frozen imports', len(names), base)\n"
        )
        return self.cmds.check(
            "frozen-imports",
            ["sh", f"{self.p.part_rel}/run", "-c", code, f"{self.p.part_rel}/frozen/engine"],
            self.sublog("verify", "frozen-imports"),
            prefix="PASS frozen imports",
        )

    def v_checker(self):
        try:
            path = self.checker()
            return Result("checker", "PASS", path)
        except CheckFailed as exc:
            return Result("checker", "FAIL", str(exc))

    def v_video(self, kind):
        key = "video_check" if kind == "normal" else "video_check_deep"
        name = f"preflight-{kind}"
        try:
            command = self.command(self.cfg["verify"][key])
        except CheckFailed as exc:
            return Result(name, "FAIL", str(exc))
        prefix = self.fill(self.cfg["verify"]["pass_prefix"])
        return self.cmds.check(
            name, command, self.sublog("verify", name), prefix=prefix
        )

    def v_engine(self):
        command = self.command(self.cfg["verify"]["engine_check"])
        return self.cmds.check("engine-check", command, self.sublog("verify", "engine-check"))

    def v_proof(self):
        p = self.p
        script = self.fill(self.cfg["verify"]["proof_script"])
        if not p.local(script).is_file():
            if self.cfg["verify"].get("proof_required"):
                return Result("render-proof", "FAIL", f"missing {script}")
            return Result("render-proof", "SKIP", f"{script} absent")
        outputs = {
            mode: p.local(self.fill(template, mode=mode))
            for mode, template in (("live", self.cfg["verify"]["proof_outputs"][0]), ("frozen", self.cfg["verify"]["proof_outputs"][-1]))
        }
        log = self.sublog("verify", "render-proof")
        for mode in ("frozen",):
            command = self.command(self.cfg["verify"]["render_proof"])
            command = [token.replace("{mode}", mode) for token in command]
            code = self.cmds.run(command, log)
            if code != 0:
                return Result("render-proof", "FAIL", excerpt(log) or f"{mode} run exited {code}")
        try:
            live = json.loads(outputs["live"].read_text())
            frozen = json.loads(outputs["frozen"].read_text())
        except (OSError, ValueError) as exc:
            return Result("render-proof", "FAIL", f"missing proof output: {exc}")
        compared = []
        for key in self.cfg["verify"]["proof_keys"]:
            if key in live and key in frozen:
                if live[key] != frozen[key]:
                    return Result("render-proof", "FAIL", f"raw {key} differs between live and frozen")
                compared.append(key)
        if "rgb" not in compared:
            return Result("render-proof", "FAIL", "the proof has no raw RGB comparison")
        frames = len(live.get("rgb") or {})
        if not frames:
            return Result("render-proof", "FAIL", "the proof compared no frames")
        return Result("render-proof", "PASS", f"{frames} raw frames match {live.get('renderer', '')}")

    def v_review(self, review):
        p = self.p
        name = f"review-{review['name']}"
        script = review.get("script")
        if script and not p.local(self.fill(script)).is_file():
            status = "FAIL" if review.get("required") else "SKIP"
            return Result(name, status, f"missing {self.fill(script)}")
        command = self.command(review["command"])
        return self.cmds.check(name, command, self.sublog("verify", name))

    def v_history(self):
        p = self.p
        baseline = p.local(f"{p.out_rel}/release/baseline.json")
        if not baseline.is_file():
            return Result("history", "SKIP", "no baseline recorded")
        try:
            recorded = json.loads(baseline.read_text())
            changed = []
            for rel, digest in recorded.items():
                if not p.local(rel).is_file() or sha_file(p.local(rel)) != digest:
                    changed.append(rel)
            if changed:
                return Result("history", "FAIL", f"earlier releases changed: {', '.join(changed[:3])}")
            return Result("history", "PASS", f"{len(recorded)} earlier files unchanged")
        except (OSError, ValueError) as exc:
            return Result("history", "FAIL", str(exc))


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

    def card_lines(self):
        p = self.p
        facts = self.probe()
        if self.package_arg:
            package = f"{p.out_rel}/{Path(self.package_arg).name}"
        else:
            package = f"{p.out_rel}/Part-{p.n}-production.zip"
        lines = [
            f"# The Corner • Part {p.n}: {self.cfg['episode'].get('title') or self.title()}",
            f"Master: {p.master_rel}",
            f"SHA-256: {self.sha}",
            f"Frames: {facts.get('frames') or 'unknown'}",
            f"Duration: {self.duration()}",
            f"Script: {p.part_rel}/SCRIPT.md",
            f"Package: {package}",
            f"Delivery: {p.out_rel}/delivery",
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
        if card.is_file():
            count = len(card.read_text(errors="replace").splitlines())
            if count > int(self.cfg["guides"].get("max_lines", 15)) or self.sha not in card.read_text(errors="replace"):
                self.line(f"GUIDES {card_rel}: {count} lines; needs the SHA and at most {self.cfg['guides']['max_lines']}")
            else:
                self.line(f"GUIDES {card_rel}: {count} lines, SHA present")
        elif self.dry_run:
            self.line(f"PLAN write {card_rel} with {len(lines)} factual lines")
        else:
            p.write_new(card_rel, ("\n".join(lines) + "\n").encode(), mode=0o644)
            self.line(f"GUIDES {card_rel}: created {len(lines)} factual lines")
        plan_rel = self.cfg["guides"]["plan_next"]
        status, detail = self.bump_plan_next()
        self.line(f"GUIDES {plan_rel}: {detail}")
        film_rel = self.cfg["guides"]["filmmaking"]
        self.line(f"GUIDES {film_rel}: Continuity facts need the SHA {self.sha[:12]}, script {p.part_rel}/SCRIPT.md, ending, state, build/restore pointers")
        self.line("GUIDES card must stay at most 15 lines, one fact per line, covering title, master, SHA-256, frames, duration, script, package, delivery, cast, wardrobe, objects and owners, ending, continuation")
        card_name = self.cfg["guides"]["card"]
        self.line(
            f"next: edit {card_rel}, {film_rel} and {plan_rel}, then corner-release {p.n} --sha {self.sha} --from pack"
        )
        if self.dry_run:
            return
        self.state.mark("guides", "awaiting")
        raise GuidesStop(
            "guides are the deliberate stop",
            next=[f"edit {card_rel}, {film_rel} and {plan_rel}, then corner-release {p.n} --sha {self.sha} --from pack"],
        )

    def first_sentence(self, text):
        match = re.search(r"\.(?=\s|$)", text)
        return text[: match.end()] if match else text

    def bump_plan_next(self):
        p = self.p
        rel = self.cfg["guides"]["plan_next"]
        path = p.local(rel)
        if not path.is_file():
            return "missing", "file is missing; create it with Part " + str(p.n + 1) + " in the first sentence"
        text = path.read_text()
        head = self.first_sentence(text)
        if re.search(rf"\bPart\s+{p.n + 1}\b", head):
            return "ok", f"first sentence already says Part {p.n + 1}"
        match = re.search(rf"\bPart\s+{p.n}\b", head)
        if not match:
            return "manual", f"change Part {p.n} to Part {p.n + 1} in the first sentence yourself"
        start, end = match.span()
        replacement = f"Part {p.n + 1}"
        new = text[:start] + replacement + text[end:]
        if new != text[:start] + replacement + text[end:]:
            raise CheckFailed("refusing an unsafe PLAN_NEXT edit")
        import difflib
        changes = [
            op
            for op in difflib.SequenceMatcher(None, text, new, autojunk=False).get_opcodes()
            if op[0] != "equal"
        ]
        if not changes or any(op[1] < start or op[2] > end for op in changes):
            raise CheckFailed("refusing an unsafe PLAN_NEXT edit: text outside the number changed")
        if not self.dry_run:
            mode = path.stat().st_mode
            temporary = path.with_name(path.name + ".bump")
            temporary.write_text(new)
            os.chmod(temporary, mode)
            os.replace(temporary, path)
            if path.read_text() != new:
                raise CheckFailed("PLAN_NEXT did not keep the edit")
        if self.dry_run:
            return "ok", f"first sentence would become Part {p.n + 1} (only that number changes)"
        return "ok", f"first sentence now Part {p.n + 1} (only that number changed)"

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
            if self.sha not in text:
                problems.append(f"{card_rel} does not contain the approved SHA")
        film = p.local(cfg["guides"]["filmmaking"])
        if not film.is_file():
            problems.append(f"missing {cfg['guides']['filmmaking']}")
        else:
            text = film.read_text(errors="replace")
            if self.sha not in text:
                problems.append(f"{cfg['guides']['filmmaking']} does not mention {self.sha[:12]}")
            if f"{p.part_rel}/SCRIPT.md" not in text:
                problems.append(f"{cfg['guides']['filmmaking']} does not mention {p.part_rel}/SCRIPT.md")
        plan = p.local(cfg["guides"]["plan_next"])
        if not plan.is_file():
            problems.append(f"missing {cfg['guides']['plan_next']}")
        else:
            head = self.first_sentence(plan.read_text(errors="replace"))
            if not re.search(rf"\bPart\s+{p.n + 1}\b", head):
                problems.append(f"{cfg['guides']['plan_next']} first sentence is not Part {p.n + 1}")
        if problems:
            raise CheckFailed(
                "the guides are not ready to pack",
                detail=problems,
                next=[f"edit the guides, then corner-release {p.n} --sha {self.sha} --from pack"],
            )
        if not self.dry_run:
            self.state.mark("guides")


    def archive_path(self):
        p = self.p
        name = Path(self.package_arg).name if self.package_arg else f"Part-{p.n}-production.zip"
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*\.zip", name):
            raise UsageError(f"bad package name {name!r}")
        rel = f"{p.out_rel}/{name}"
        archive = p.output(rel)
        if self.package_arg:
            given = Path(self.package_arg)
            if given.is_absolute() and given.resolve().parent != p.out:
                raise GuardError(f"packages must live in {p.out}")
        return archive

    def require_verified(self, soft=False):
        p = self.p
        record = p.local(f"{p.out_rel}/verification/master.json")
        if not record.is_file():
            if soft:
                self.line("PLAN verify has not run yet; its checks are listed above")
                return
            raise GuardError("no verification record; run verify first")
        data = json.loads(record.read_text())
        if data.get("status") != "pass" or data.get("sha256") != self.sha:
            raise GuardError("the verification record is not for the approved master")
        self.require_master()

    def pack(self):
        p = self.p
        self.require_verified(soft=self.dry_run)
        if self.dry_run:
            self.line("PLAN the guides are validated on the real pack")
        else:
            self.validate_guides()
        archive = self.archive_path()
        sidecar = Path(str(archive) + ".sha256")
        if archive.exists() or sidecar.exists():
            raise GuardError(f"a package already exists at {archive}; choose a fresh name")
        try:
            files = selection.pack_files(p, self.cfg)
            mapping, missing = selection.delivery_map(p, archive.name, self.cfg)
        except CheckFailed as exc:
            if not self.dry_run:
                raise
            self.line(f"PLAN pack details wait for promote and the guides: {exc}")
            self.line(f"PLAN write {archive.name} with input-manifest.json and a RESTORE.md")
            return
        if self.cfg["pack"].get("strict_links", True):
            found = selection.links(p, mapping)
        else:
            found = []
        recorded_sources = selection.recorded_sources(p)
        if recorded_sources is not None and selection.identity(p) != recorded_sources:
            raise CheckFailed("the source inventory changed since promote")
        if missing:
            self.line(f"PACK warning: {len(missing)} optional delivery source(s) absent")
        self.line(f"PACK selected {len(files)} files, {len(mapping)} delivery destinations")
        if self.dry_run:
            for rel in files[:5]:
                self.line("  " + rel)
            self.line(f"PLAN write {archive.name} with input-manifest.json and a RESTORE.md")
            return
        manifest = {rel: sha_file(p.local(rel)) for rel in files}
        with tempfile.TemporaryDirectory(dir=p.out, prefix=".pack-") as job:
            temporary = Path(job) / "production.zip"
            with zipfile.ZipFile(temporary, "x", zipfile.ZIP_DEFLATED, compresslevel=3, allowZip64=True) as bundle:
                for rel in files:
                    stored = Path(rel).suffix.lower() in (".png", ".jpg", ".mp4", ".pdf", ".gz")
                    bundle.write(
                        p.local(rel),
                        rel,
                        compress_type=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED,
                    )
                bundle.writestr(MANIFEST, json.dumps(manifest, indent=1, sort_keys=True) + "\n")
                bundle.writestr("RESTORE.md", restore_text(p, archive.name))
            data, record = verify_archive(temporary, root=p.root)
            if record != manifest:
                raise CheckFailed("the input manifest changed while packing")
            digest = sha_file(temporary)
            temporary.chmod(0o444)
            exclusive_link(temporary, archive)
            with open(sidecar, "x") as stream:
                stream.write(f"{digest}  {archive.name}\n")
            sidecar.chmod(0o444)
        p.replace(f"{p.out_rel}/verification/input-manifest.json", data)
        p.write_json_new(
            f"{p.out_rel}/release/package.json",
            {
                "archive": archive.relative_to(p.root).as_posix(),
                "sha256": digest,
                "sidecar": sidecar.relative_to(p.root).as_posix(),
                "manifest_sha256": sha_bytes(data),
                "files": len(record),
                "destinations": len(mapping),
                "created": now(),
            },
        )
        p.write_json_new(
            f"{p.out_rel}/release/delivery-map.json",
            {
                "files": mapping,
                "links": found,
                "optional_found": [name for name in selection.OPTIONAL if p.exists(name)],
            },
        )
        self.line(f"PACKED {len(record)} files {archive.name} {archive.stat().st_size} bytes {digest[:12]}")
        self.mark("pack", archive=archive.relative_to(p.root).as_posix(), archive_sha256=digest, files=len(record))


    def rebuild(self):
        p = self.p
        recorded = p.local(f"{p.out_rel}/release/package.json")
        external = not recorded.is_file() and bool(self.package_arg)
        if not recorded.is_file() and not external:
            if self.dry_run:
                self.line("PLAN pack has not run yet; the restore plan follows")
                self.line("PLAN restore into an empty root, verify every hash, rebuild with the frozen engine")
                return
            raise GuardError("no package record; run pack first")
        if external:
            package = {}
            self.line("REBUILD external package, no pack record in this tree")
        else:
            package = json.loads(recorded.read_text())
        self.require_verified(soft=self.dry_run)
        archive = Path(self.package_arg).resolve() if self.package_arg else p.local(package["archive"])
        sidecar = Path(str(archive) + ".sha256")
        if not archive.is_file():
            raise CheckFailed(f"missing package {archive}")
        if not sidecar.is_file():
            raise CheckFailed(f"missing package checksum {sidecar}")
        digest = sha_file(archive)
        expected = sidecar.read_text().strip()
        if expected != f"{digest}  {archive.name}":
            raise GuardError("the package does not match its .sha256 sidecar")
        if not external and digest != package["sha256"]:
            raise GuardError("the package is not the one that was packed")
        self.line(f"REBUILD package {archive.name} {digest[:12]}")
        if self.dry_run:
            self.line("PLAN restore into an empty root, verify every hash, rebuild with the frozen engine")
            self.line(f"PLAN commands: {self.cfg['rebuild'].get('commands')}")
            return
        root = self.scratch_root()
        started = time.monotonic()
        data, record = self.unpack(archive, root)
        self.line(f"REBUILD restored {len(record)} files into {root}")
        env = base_env(root)
        commands = self.rebuild_commands()
        for tokens in commands:
            command = fill_command(tokens, n=p.n, ep=p.n, root=".", master=p.master_rel)
            log = self.log
            code = self.cmds.run(command, log, cwd=root, env=env)
            if code != 0:
                raise CheckFailed(
                    "the packaged build failed",
                    detail=[excerpt(log)],
                    next=[f"fix the packaged inputs and choose a fresh archive"],
                )
        candidate = root / f"out/part{p.n}/candidate.mp4"
        if not candidate.is_file():
            raise CheckFailed("the packaged build produced no candidate.mp4")
        quiet = type(self.rep)(json_mode=False, quiet=True)
        quiet.log = str(self.sublog("rebuild", "inner"))
        inner = Steps(
            Project(root, p.n),
            self.cfg,
            quiet,
            log=quiet.log,
            sha=self.sha,
            dry_run=False,
            restored=True,
            tool_home=self.tool_home,
            write_state=False,
        )
        if self.cfg["rebuild"].get("promote", True) and not (root / f"out/part{p.n}.mp4").exists():
            inner.promote()
        if self.cfg["rebuild"].get("verify", True):
            inner.verify()
        rebuilt = sha_file(root / f"out/part{p.n}.mp4")
        if rebuilt != self.sha:
            raise CheckFailed(f"the rebuilt master is {rebuilt[:12]}, not the approved {self.sha[:12]}")
        changed = [
            rel
            for rel, value in record.items()
            if not rel.startswith("out/") and sha_file(root / rel) != value
        ]
        if changed:
            raise CheckFailed(
                "the rebuild changed packaged inputs",
                detail=changed[:5],
            )
        seconds = round(time.monotonic() - started, 2)
        result = {
            "status": "identical",
            "approved_sha256": self.sha,
            "candidate_sha256": sha_file(candidate),
            "rebuilt_sha256": rebuilt,
            "archive": archive.name,
            "archive_sha256": digest,
            "input_manifest_sha256": sha_bytes(data),
            "inputs_verified": len(record),
            "workdir": str(root),
            "commands": commands,
            "changed_inputs": changed,
            "seconds": seconds,
            "created": now(),
        }
        payload = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
        if external:
            evidence = root / "verification"
            evidence.mkdir(exist_ok=True)
            (evidence / "reproduction.json").write_bytes(payload)
            (evidence / "restore.log").write_bytes(Path(self.log).read_bytes())
            self.line(f"REBUILD evidence {evidence}")
        else:
            p.replace(f"{p.out_rel}/verification/reproduction.json", payload)
            p.replace(f"{p.out_rel}/verification/restore.log", Path(self.log).read_bytes())
        self.line(f"REBUILD identical {rebuilt[:12]} {len(record)} inputs {seconds} s")
        if not external:
            self.mark("rebuild", rebuilt_sha256=rebuilt, seconds=seconds)

    def scratch_root(self):
        p = self.p
        if self.scratch:
            root = Path(self.scratch).resolve()
            if root.exists() and any(root.iterdir()):
                raise GuardError(f"scratch directory is not empty: {root}")
            root.mkdir(parents=True, exist_ok=True)
            return root
        p.out.mkdir(parents=True, exist_ok=True)
        return Path(tempfile.mkdtemp(dir=p.out, prefix=f"corner-{p.n}-restore-"))

    def rebuild_commands(self):
        raw = self.cfg["rebuild"].get("commands") or []
        if raw and isinstance(raw[0], str):
            return [raw]
        return [list(item) for item in raw]

    def unpack(self, archive, root):
        p = self.p
        root.mkdir(parents=True, exist_ok=True)
        if any(root.iterdir()):
            raise GuardError("the restore root is not empty")
        data, record, names = inventory(archive)
        if f"{p.part_rel}/frozen/manifest.json" not in record:
            raise CheckFailed(f"the package is missing {p.part_rel}/frozen/manifest.json")
        if not any(rel.startswith(f"{p.part_rel}/frozen/engine/") for rel in record):
            raise CheckFailed("the package is missing the frozen engine")
        (root / MANIFEST).write_bytes(data)
        with zipfile.ZipFile(archive) as bundle:
            for rel in sorted(record):
                destination = root / safe_rel(rel)
                destination.parent.mkdir(parents=True, exist_ok=True)
                with bundle.open(rel) as source, open(destination, "xb") as writer:
                    shutil.copyfileobj(source, writer, 1 << 20)
                if sha_file(destination) != record[rel]:
                    raise CheckFailed(f"extraction changed {rel}")
            for rel in sorted(set(names) - set(record) - {MANIFEST}):
                destination = root / safe_rel(rel)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(bundle.read(rel))
        present = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()}
        if present != set(record) | GENERATED:
            extra = sorted(present - (set(record) | GENERATED))
            missing = sorted((set(record) | GENERATED) - present)
            raise CheckFailed(
                "the restore is incomplete or has extra files",
                detail=[f"extra={extra[:3]}", f"missing={missing[:3]}"],
            )
        for forbidden in ("engine", "shared", f"{p.part_rel}/core", p.master_rel):
            if (root / forbidden).exists():
                raise CheckFailed(f"the package carries {forbidden}")
        seal(root / f"{p.part_rel}/frozen")
        return data, record


    def deliver(self):
        p = self.p
        self.require_verified(soft=self.dry_run)
        reproduction = p.local(f"{p.out_rel}/verification/reproduction.json")
        if not reproduction.is_file():
            if self.dry_run:
                self.line("PLAN rebuild has not run yet; delivery would copy the map and check SHA256SUMS")
                return
            raise GuardError("no reproduction record; run rebuild first")
        rebuild = json.loads(reproduction.read_text())
        if rebuild.get("status") != "identical" or rebuild.get("rebuilt_sha256") != self.sha:
            raise GuardError("the isolated rebuild did not reproduce the approved master")
        package = json.loads(p.local(f"{p.out_rel}/release/package.json").read_text())
        archive = p.local(package["archive"])
        if sha_file(archive) != package["sha256"]:
            raise GuardError("the package changed after packing")
        sidecar = Path(str(archive) + ".sha256")
        digest = sha_file(archive)
        if not sidecar.is_file() or sidecar.read_text().strip() != f"{digest}  {archive.name}":
            raise GuardError("the package checksum sidecar is missing or stale")
        if rebuild.get("archive_sha256") != digest or rebuild.get("archive") != archive.name:
            raise GuardError("the reproduction record is for a different package")
        dest = p.local(f"{p.out_rel}/delivery")
        if dest.exists():
            raise GuardError("a delivery already exists")
        mapping, _ = selection.delivery_map(p, archive.name, self.cfg)
        recorded = json.loads(p.local(f"{p.out_rel}/release/delivery-map.json").read_text())
        if mapping != recorded["files"]:
            raise CheckFailed("the delivery map is not deterministic; re-run pack")
        found = selection.links(p, mapping)
        self.line(f"DELIVER {len(mapping)} destinations from {archive.name}")
        if self.dry_run:
            self.line("PLAN copy the map, write SHA256SUMS and INDEX.md, check every link")
            return
        with tempfile.TemporaryDirectory(dir=p.out, prefix=".delivery-") as job:
            folder = Path(job) / "delivery"
            folder.mkdir()
            hashes = {}
            for name, source in sorted(mapping.items()):
                origin = p.local(source)
                if origin.is_dir():
                    entries = [
                        (Path(rel).relative_to(source), p.local(rel))
                        for rel in walk_files(p.root, source)
                    ]
                else:
                    entries = [(Path("."), origin)]
                for inner, path in entries:
                    rel = Path(name) / inner if str(inner) != "." else Path(name)
                    key = rel.as_posix()
                    safe_rel(key)
                    target = folder / key
                    if target.exists():
                        raise CheckFailed(f"duplicate delivery file {key}")
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(path, target)
                    digest = sha_file(target)
                    if digest != sha_file(path):
                        raise CheckFailed(f"delivery copy changed {key}")
                    hashes[key] = digest
            if "INDEX.md" not in mapping:
                index = self.index_text(archive.name)
                (folder / "INDEX.md").write_text(index)
                hashes["INDEX.md"] = sha_bytes(index.encode())
                for url in re.findall(r"\]\(([^)]+)\)", index):
                    if not (folder / safe_rel(url)).is_file():
                        raise CheckFailed(f"generated INDEX.md link goes nowhere: {url}")
            lines = [f"{digest}  {name}" for name, digest in sorted(hashes.items())]
            (folder / "SHA256SUMS").write_text("\n".join(lines) + "\n")
            for name, url in recorded["links"]:
                target = folder / safe_rel(url)
                if not target.is_file():
                    raise CheckFailed(f"broken link {url} from {name}")
            present = {
                path.relative_to(folder).as_posix()
                for path in folder.rglob("*")
                if path.is_file()
            }
            if present != set(hashes) | {"SHA256SUMS"}:
                raise CheckFailed("the delivery has unlisted files")
            checked = subprocess.run(
                ["sha256sum", "--check", "--quiet", "SHA256SUMS"],
                cwd=folder,
                capture_output=True,
                text=True,
            )
            if checked.returncode != 0:
                raise CheckFailed("sha256sum --check failed: " + (checked.stderr or checked.stdout).strip()[:200])
            with zipfile.ZipFile(archive) as bundle:
                data = bundle.read(MANIFEST)
                record = json.loads(data)
                if sha_bytes(data) != rebuild.get("input_manifest_sha256"):
                    raise CheckFailed("the package manifest is not the reproduced one")
                if len(record) != rebuild.get("inputs_verified"):
                    raise CheckFailed("the package file count is not the reproduced one")
                for guide in selection.GUIDES:
                    if guide not in record:
                        raise CheckFailed(f"the package does not carry {guide}")
                    if bundle.read(guide) != p.local(guide).read_bytes():
                        raise CheckFailed(f"the packed {guide} differs from the live one")
            seal(folder)
            if dest.exists():
                raise GuardError("a delivery appeared while assembling")
            folder.rename(dest)
        self.line(f"DELIVERED {len(hashes)} files and {len(recorded['links'])} checked links")
        self.mark("deliver", delivery=dest.relative_to(p.root).as_posix(), files=len(hashes))

    def index_text(self, archive_name):
        p = self.p
        lines = [
            f"# The Corner • Part {p.n} delivery",
            "",
            f"Master: [{Path(p.master_rel).name}]({Path(p.master_rel).name}) SHA-256 {self.sha}",
            f"Package: [{archive_name}]({archive_name})",
            f"Card: [{self.cfg['guides']['card']}]({self.cfg['guides']['card']})",
            f"Script: [SCRIPT.md](SCRIPT.md)",
            "",
            "Every file is listed in SHA256SUMS. Check it with:",
            "",
            "    sha256sum --check --quiet SHA256SUMS",
        ]
        return "\n".join(lines) + "\n"
