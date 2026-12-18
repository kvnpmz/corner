"""Deterministic file selection for pack, restore and delivery.

The rules reproduce Part 10's prepare.inputs(), release.identity(),
publication.pack_files() and publication.plan(), with the episode number and
the optional TOML replacing the hard-coded names.
"""

import json
import re
from pathlib import Path

from .errors import CheckFailed, GuardError
from .paths import safe_rel, sha_file, walk_files

GUIDES = ("FILMMAKING.md", "PLAN_NEXT.md")
OPTIONAL = ("AGENTS.md", "PROMPT_TEMPLATE.md")
DISTRIBUTION = {"package.py", "rebuild.py", "deliver.py", "publication.py"}
AUDITION_NAMES = ("audition.json", "audition.wav")
VERIFICATION_NAMES = ("isolated.txt", "pitches.txt", "auditions.txt")
EDITORIAL = ("approved", "animation", "articulation", "cameras", "performance", "shots")
OUT_EXTRAS = (
    "captions.srt",
    "production_report.md",
    "Picture-notes.pdf",
    "contact_sheet.jpg",
    "ending.mp4",
    "comparisons",
    "detail",
    "verification",
    "early",
    "mixcheck.json",
    "blender_import.json",
    "source_hashes.json",
)
MEDIA_SUFFIXES = (".glb", ".json", ".wav")


def _exists(project, rel):
    return project.local(rel).exists()


def _ours(project, rel):
    return rel == project.part_rel or rel.startswith(project.part_rel + "/")


def inputs(project):
    n = project.n
    part = project.part_rel
    base = [
        f"build_part{n}.sh",
        f"{part}/run",
        f"{part}/SCRIPT.md",
        f"{part}/requirements.txt",
        f"{part}/approved.json",
        f"audio/mix_part{n}.py",
        "kit/glb.py",
        "media/part4/car_cut_uv.glb",
        "media/part4/car_door_w_uv.glb",
        f"out/part{n}/audition.json",
    ]
    chosen = [rel for rel in base if _exists(project, rel)]
    chosen += [
        rel
        for rel in walk_files(project.root, part)
        if Path(rel).parent.as_posix() == part and rel.endswith(".py")
    ]
    engine = f"{part}/frozen/engine" if _exists(project, f"{part}/frozen/engine") else "engine"
    places = [
        engine,
        f"{part}/characters",
        f"{part}/reference",
        f"{part}/runtime",
        "part5/lib",
        "media/cast_sh2",
        "media/tex/p4",
        "media/part5/textures",
        f"out/part{n}/checker/tools",
    ]
    for place in places:
        chosen.extend(walk_files(project.root, place))
    audition = project.local(f"out/part{n}/audition.json")
    if audition.is_file():
        for item in json.loads(audition.read_text()):
            if isinstance(item, dict) and item.get("path"):
                chosen.append(item["path"])
    return chosen


def artifacts(project):
    n = project.n
    part = project.part_rel
    out = project.out_rel
    paths = [
        project.master_rel,
        f"{out}/candidate.sha256",
        f"{out}/blender_import.json",
        f"{out}/verification/blender_food.json",
        f"{out}/captions.srt",
        f"{out}/mixcheck.json",
        f"{out}/verification/captions.json",
    ]
    paths += [f"{part}/{name}.json" for name in ("shots", "performance", "articulation", "animation", "cameras")]
    paths += [
        rel
        for rel in walk_files(project.root, f"{part}/storyboard")
        if Path(rel).name.startswith("STORYBOARD.")
    ]
    for folder in (f"media/part{n}", f"media/cast_part{n}", f"audio/part{n}"):
        paths += [
            rel
            for rel in walk_files(project.root, folder)
            if Path(rel).suffix in MEDIA_SUFFIXES
        ]
    return [rel for rel in paths if _exists(project, rel)]


def identity(project):
    part = project.part_rel
    chosen = set(inputs(project))
    chosen |= set(artifacts(project))
    chosen |= {
        f"{part}/storyboard/initial."
        + Path(rel).suffix.lstrip(".")
        for rel in walk_files(project.root, f"{part}/storyboard")
        if Path(rel).name.startswith("initial.")
    }
    chosen |= {
        f"{project.out_rel}/verification/candidate-engine.json",
        f"{part}/frozen/manifest.json",
        f"{project.out_rel}/audition.wav",
    }
    chosen = {rel for rel in chosen if _exists(project, rel) and Path(rel).name not in DISTRIBUTION}
    return {rel: sha_file(project.local(rel)) for rel in sorted(chosen)}


def recorded_sources(project):
    path = project.local(f"{project.out_rel}/source_hashes.json")
    if not path.is_file():
        return None
    data = json.loads(path.read_text())
    if not isinstance(data, dict):
        raise CheckFailed(f"{path} is not a JSON object")
    return data


def pack_files(project, cfg):
    sources = recorded_sources(project)
    if sources is None:
        sources = identity(project)
    names = {rel for rel in sources if rel != project.master_rel}
    names |= set(walk_files(project.root, project.part_rel))
    for rel in (*GUIDES, *OPTIONAL):
        if _exists(project, rel):
            names.add(rel)
    for rel in (f"{project.out_rel}/source_hashes.json",):
        if not _exists(project, rel):
            raise CheckFailed(f"missing {rel}; run promote first")
        names.add(rel)
    if _exists(project, f"{project.out_rel}/blender.log"):
        names.add(f"{project.out_rel}/blender.log")
    for name in OUT_EXTRAS:
        rel = f"{project.out_rel}/{name}"
        if name == "source_hashes.json":
            continue
        if _exists(project, rel):
            if project.local(rel).is_dir():
                names |= set(walk_files(project.root, rel))
            else:
                names.add(rel)
    for sub in ("detail", "checker", "early", "comparisons", "candidate", "verification"):
        names |= set(walk_files(project.root, f"{project.out_rel}/{sub}"))
    for stamp in cfg["pack"].get("iterations", []):
        folder = f"{project.out_rel}/iterations/{stamp}"
        for rel in walk_files(project.root, folder):
            inner = Path(rel).relative_to(folder)
            if inner.parts and inner.parts[0] in ("audio", "detail", "candidate", "candidate.mp4", "audition.wav"):
                continue
            names.add(rel)
    for rel in (
        f"{project.out_rel}/verification/input-manifest.json",
        f"{project.out_rel}/verification/reproduction.json",
        f"{project.out_rel}/verification/restore.log",
    ):
        names.discard(rel)
    for rel in cfg["pack"].get("extra_sources", []):
        names.add(str(rel))
    for rel in cfg["pack"].get("extra_dirs", []):
        safe_rel(str(rel))
        names |= set(walk_files(project.root, str(rel)))
    if project.master_rel in names:
        raise GuardError("the master must travel separately, not inside the package")
    for rel in sorted(names):
        parts = Path(rel).parts
        if parts[0] in ("engine", "shared"):
            raise GuardError(f"package would carry an unpinned tree: {rel}")
        if parts[0].startswith("part") and len(parts) > 2 and parts[1] == "core" and parts[0] != project.part_rel:
            raise GuardError(f"package would carry another episode's core: {rel}")
        if not _exists(project, rel):
            raise CheckFailed(f"selected file is missing: {rel}")
    return sorted(names)


def delivery_map(project, archive_name, cfg, *, strict=True):
    part = project.part_rel
    out = project.out_rel
    mapping = {}
    missing = []

    def add(src, name=None, required=False, allow_missing=False):
        rel = str(src).rstrip("/")
        if not _exists(project, rel):
            if allow_missing:
                key = str(name or Path(rel).name)
                safe_rel(key)
                if key in mapping:
                    raise CheckFailed(f"duplicate delivery destination {key}")
                mapping[key] = rel
                return
            if required and strict:
                raise CheckFailed(f"delivery source is missing: {rel}")
            if strict:
                missing.append(rel)
            return
        key = str(name or Path(rel).name)
        safe_rel(key)
        if key in mapping:
            raise CheckFailed(f"duplicate delivery destination {key}")
        mapping[key] = rel

    add(project.master_rel, required=True)
    for name in cfg["pack"].get("docs", []):
        add(f"{part}/{name}", name, required=name in cfg["pack"].get("docs_required", []))
    add(f"{part}/storyboard")
    for name in GUIDES:
        add(name, required=True)
    for name in OPTIONAL:
        add(name)
    for name in OUT_EXTRAS + (archive_name, archive_name + ".sha256"):
        required = name in (archive_name, archive_name + ".sha256") or name == "source_hashes.json"
        add(f"{out}/{name}", required=required, allow_missing=name in (archive_name, archive_name + ".sha256"))
    for name in EDITORIAL:
        add(f"{part}/{name}.json", f"editorial/{name}.json")
    add(f"{out}/audition.json", "auditions/audition.json")
    add(f"{out}/audition.wav", "auditions/audition.wav")
    for name in VERIFICATION_NAMES:
        add(f"{out}/verification/{name}", f"auditions/{name}")
    audition = project.local(f"{out}/audition.json")
    if audition.is_file():
        for item in json.loads(audition.read_text()):
            if not isinstance(item, dict):
                continue
            take, path = item.get("take"), item.get("path")
            if not take or not path:
                continue
            if _exists(project, path) and item.get("sha256"):
                if sha_file(project.local(path)) != item["sha256"]:
                    raise CheckFailed(f"audition take changed: {path}")
            add(path, f"auditions/takes/{take}.wav", required=True)
    add(f"audio/part{project.n}", "audio")
    add(f"media/cast_part{project.n}", f"models/cast_part{project.n}")
    add(f"media/part{project.n}", f"models/part{project.n}")
    return mapping, missing


def links(project, mapping):
    names = set(mapping) | {"SHA256SUMS"}
    checked = []

    def check(url):
        safe_rel(url)
        if url in names:
            return
        top, _, inner = url.partition("/")
        if top == "verification" and inner in ("reproduction.json", "restore.log", "input-manifest.json"):
            return
        for key, source in mapping.items():
            if url.startswith(key + "/"):
                candidate = Path(source) / url[len(key) + 1 :]
                if project.local(candidate.as_posix()).is_file():
                    return
        raise CheckFailed(f"delivery link goes nowhere: {url}")

    for name, source in mapping.items():
        if not name.endswith(".md"):
            continue
        path = project.local(source)
        if not path.is_file():
            continue
        for url in re.findall(r"\]\(([^)]+)\)", path.read_text(errors="replace")):
            check(url)
            checked.append([name, url])
    return checked
