"""Known Corner failures: one catalogue shared by preflight, verify and explain.

Each entry names a failure, the error text that identifies it, its usual cause and
the exact repair commands.  Templates use {n} (episode), {m} (previous episode),
{next}, {sha}, {root} (project root) and {python} (venv python).  Probes name the
preflight checks that diagnose the live project when an episode is known.
"""

import re

CLEAN_BYTECODE = ("cd {root} && find engine -name '*.py[co]' -delete && "
                  "find engine -type d -name __pycache__ -empty -delete")
STRIP_RECORD = (
    "cd {root} && {python} -B -c 'import json;f=\"out/part{n}/verification/candidate-engine.json\";"
    "d=json.load(open(f));json.dump({{k:v for k,v in d.items() if \"__pycache__\" not in k "
    "and not k.endswith((\".pyc\",\".pyo\"))}},open(f,\"w\"),indent=1,sort_keys=True)'")
SHA_PLACEHOLDER = '<approved SHA-256>'


class Entry:
    __slots__ = ('key', 'title', 'patterns', 'cause', 'fixes', 'notes', 'probe')

    def __init__(self, key, title, patterns, cause, fixes=(), notes='', probe=None):
        self.key = key
        self.title = title
        self.patterns = [re.compile(p, re.I | re.M) for p in patterns]
        self.cause = cause
        self.fixes = list(fixes)
        self.notes = notes
        self.probe = probe


CATALOGUE = [
    Entry('episode-missing', 'the episode directory does not exist',
          [r'part\d+/ does not exist', r'part\d+/ not found'],
          'nothing is planned or produced for this episode yet',
          ['corner prompt plan {n}', 'corner fork {n} --from {m}']),
    Entry('engine-record-bytecode', 'the candidate engine record lists bytecode',
          [r'candidate-engine\.json lists \d+ bytecode'],
          'engine_files() hashed engine/__pycache__ that a run without -B wrote; corner-release '
          'before 2026-12-15 refused it at promote, the current one ignores bytecode entries',
          [CLEAN_BYTECODE, STRIP_RECORD],
          'only needed with an older corner-release, and only while the recorded sources match engine/',
          probe='engine'),
    Entry('engine-cache', 'bytecode under the live engine/',
          [r'bytecode files? under engine/', r'engine/(?:\S+/)?__pycache__', r'engine/\S+\.py[co]\b'],
          'a python run without -B wrote bytecode into the shared engine/ (often another '
          'session); promote leaves it out of the seal, so it is a warning, not a blocker',
          [CLEAN_BYTECODE], probe='engine'),
    Entry('engine-stale', 'engine/ changed after the candidate was built',
          [r'the live engine changed after the candidate was reviewed',
           r'sealed engine differs from the reviewed candidate engine',
           r'engine sources? changed after the candidate'],
          'an engine source file differs from out/partN/verification/candidate-engine.json, so '
          'engine/ was edited after the render (before 2026-12-15, bytecode in the record also did this)',
          ['corner release {n} --preflight', 'cd {root} && git status --short -- engine',
           'corner build {n} candidate'],
          'a source edit needs a new candidate and a fresh approval of its SHA',
          probe='engine'),
    Entry('engine-unrecorded', 'no record of the reviewed candidate engine',
          [r'candidate-engine\.json is missing'],
          'the candidate build did not write out/partN/verification/candidate-engine.json, '
          'so promote would seal engine/ without comparing it',
          ['corner build {n} candidate'], probe='engine'),
    Entry('engine-symlink', 'a symlink inside engine/',
          [r'refusing symlink \S*engine'],
          'corner-release refuses symlinks when it hashes and seals the engine',
          ['cd {root} && find engine -type l'], 'replace each link with the real file',
          probe='engine'),
    Entry('frozen-extra', 'files in partN/frozen/engine outside its manifest',
          [r'frozen/engine has \d+ files? outside'],
          'partN/run hashes every file of the frozen engine in frozen mode and exits 1',
          ['cd {root} && chmod u+w part{n}/frozen/engine part{n}/frozen/engine/__pycache__ && '
           'rm -rf part{n}/frozen/engine/__pycache__ && chmod a-w part{n}/frozen/engine'],
          probe='engine'),
    Entry('frozen-drift', 'a sealed file changed after promote',
          [r'sealed engine (?:does not|no longer) match', r'engine manifest is not the approved one',
           r'sealed (?:release )?tool (?:does not|no longer) match'],
          'a file under partN/frozen differs from its manifest; sealed trees are never edited',
          ['cd {root} && git status --short -- part{n}/frozen'],
          'stop and report; do not re-seal or edit the frozen tree', probe='engine'),
    Entry('frozen-writable', 'sealed files are writable',
          [r'writable sealed files', r'the sealed engine is writable'],
          'verify requires the sealed trees to be read-only',
          ['cd {root} && chmod -R a-w part{n}/frozen'], probe='engine'),
    Entry('sources-premature', 'source_hashes.json exists before promote',
          [r'source_hashes\.json exists before promote'],
          'only promote writes it; while it exists partN/run switches to the frozen engine '
          'and promote compares the sources with this stale record',
          ['cd {root} && mkdir -p out/part{n}/tmp && mv out/part{n}/source_hashes.json '
           'out/part{n}/tmp/source_hashes.premature.json'], probe='sources'),
    Entry('sources-drift', 'recorded source files changed',
          [r'the source inventory changed since', r'a recorded source file changed',
           r'source_hashes\.json does not record the approved master',
           r'the restored sources did not rebuild', r'recorded source files? changed'],
          'a file listed in out/partN/source_hashes.json no longer has its recorded hash',
          ['corner release {n} --preflight', 'cd {root} && git status --short'],
          'restore each listed file to its recorded bytes (never re-render after approval), '
          'then corner release N --sha SHA --from verify', probe='sources'),
    Entry('sources-unreadable', 'the release source inventory cannot be hashed',
          [r'source inventory cannot be hashed'],
          'a selected input is unsafe, a symlink or unreadable, so promote would crash',
          ['corner release {n} --preflight'], probe='sources'),
    Entry('approval-stale', 'the release state approved an older candidate',
          [r'release state approved \w+'],
          'out/partN/release records an approval for different candidate bytes',
          ['cd {root} && mv out/part{n}/release out/part{n}/release-stale-$(date -u +%Y%m%dT%H%M%SZ)'],
          'then ask for approval of the current SHA; only an exact approval unlocks release',
          probe='candidate'),
    Entry('candidate-missing', 'no review candidate',
          [r'missing out/part\d+/candidate\.mp4', r'candidate file is missing',
           r'out/part\d+/candidate\.mp4 is missing'],
          'the candidate build has not finished', ['corner build {n} candidate'],
          probe='candidate'),
    Entry('sidecar-missing', 'no candidate.sha256 sidecar',
          [r'missing out/part\d+/candidate\.sha256', r'candidate sidecar is missing'],
          'the candidate build writes the sidecar last; it failed or is still running',
          ['corner status {n} --brief', 'corner build {n} candidate'], probe='candidate'),
    Entry('sidecar-format', 'candidate.sha256 is not in corner-release format',
          [r'candidate\.sha256 is not', r'sidecar names', r'candidate sidecar is malformed'],
          'corner-release needs exactly "<64 lowercase hex>  out/partN/candidate.mp4"',
          ['cd {root} && sha256sum out/part{n}/candidate.mp4 > out/part{n}/candidate.sha256'],
          'only when the bytes are the reviewed ones; otherwise corner build N candidate',
          probe='candidate'),
    Entry('sidecar-stale', 'the candidate bytes no longer match the sidecar',
          [r'candidate hashes to \w+, sidecar says', r'sha256sum -c failed',
           r'candidate bytes hash to'],
          'the candidate changed after its sidecar was written, or a render is still running',
          ['corner status {n} --brief', 'corner build {n} candidate'], probe='candidate'),
    Entry('sha-mismatch', 'the named SHA is not the current candidate',
          [r'sidecar says \w+, --sha says', r'named SHA \w+\S* does not match',
           r'does not match out/part\d+/candidate\.sha256', r'the candidate is not the approved one',
           r'candidate hashes to \w+, not the approved'],
          'the approval or command names different bytes than out/partN/candidate.sha256',
          ["corner gate {n} --sha \"$(cut -d' ' -f1 {root}/out/part{n}/candidate.sha256)\""],
          'only an explicit approval of the exact current SHA unlocks release',
          probe='candidate'),
    Entry('sha-format', '--sha is not 64 hex characters', [r'--sha must be'],
          'the SHA argument is truncated or malformed',
          ["cut -d' ' -f1 {root}/out/part{n}/candidate.sha256"]),
    Entry('master-conflict', 'out/partN.mp4 holds different bytes',
          [r'already exists with \w+, not the approved', r'out/part\d+\.mp4 is \w+, not the approved'],
          'masters are never overwritten; the approval names other bytes',
          ['corner status {n}'], 'stop and report; never delete or replace a master',
          probe='master'),
    Entry('already-released', 'the episode is already released',
          [r'already released', r'all seven steps are recorded as complete'],
          'every release step is recorded as complete',
          ['corner status {n} --brief', 'corner prompt plan {next}']),
    Entry('release-locked', 'another job or release holds the episode lock',
          [r'another corner-release is running', r'another corner job or release is running',
           r'episode lock is held'],
          'one build, check, verify or release runs per episode at a time',
          ['corner status {n} --brief', 'corner release {n} --status'],
          'wait for the holder; never start a second run', probe='lock'),
    Entry('checker-copies', 'two different video_check.py copies',
          [r'two different video_check copies'],
          'the episode snapshot out/partN/checker/tools/video_check.py differs from the shared '
          '/workspace/tools/video_check.py',
          ['cd {root} && cp /workspace/tools/video_check.py out/part{n}/checker/tools/video_check.py',
           'corner verify {n} --only standard'],
          'after promote, set checker_shared = "" under [verify] in partN/release.toml instead',
          probe='checker'),
    Entry('checker-missing', 'no video_check.py for the release',
          [r'no video_check\.py found'],
          'neither the episode snapshot nor the shared checker exists',
          ['cd {root} && mkdir -p out/part{n}/checker/tools && cp /workspace/tools/video_check.py '
           'out/part{n}/checker/tools/video_check.py'], probe='checker'),
    Entry('checker-args', 'the release passes video_check a bare episode number',
          [r'FAIL \d+ ValueError missing \S*/\d+/run', r'video_check gets'],
          'video_check needs "partN", not "N"',
          ['corner release {n} --preflight'],
          'use "part{n}" in [verify] video_check and video_check_deep in partN/release.toml',
          probe='checker'),
    Entry('wrapper-missing', 'build_partN.sh is missing',
          [r'wrapper not found', r'build_part\d+\.sh is missing'],
          'corner build and the release rebuild run build_partN.sh',
          ['corner fork {n} --from {m}'], probe='wrapper'),
    Entry('run-missing', 'partN/run is missing',
          [r'part\d+/run is missing', r"can't open file \S*part\d+/run", r'cannot open part\d+/run'],
          'every episode check and release step runs through partN/run',
          ['corner fork {n} --from {m}'], probe='wrapper'),
    Entry('rebuild-missing', 'a release rebuild command names a missing script',
          [r'rebuild command names missing'],
          'the isolated rebuild runs these commands in the restored tree',
          [], 'write the script, or fix [rebuild] commands in part{n}/release.toml',
          probe='wrapper'),
    Entry('review-missing', 'a required release review script is missing',
          [r'missing part\d+/\w+\.py', r'required review'],
          'corner-release verify fails required reviews whose script does not exist',
          [], 'write the script, or declare the reviews in part{n}/release.toml with required = false',
          probe='reviews'),
    Entry('pass-prefix', 'a check exited 0 without its PASS line',
          [r"exit 0 without 'PASS", r'without the PASS line'],
          'corner-release requires the PASS line within the first 4 KB of the check output',
          ['corner verify {n} --only standard']),
    Entry('config-toml', 'partN/release.toml does not parse', [r'bad TOML in'],
          'a TOML syntax error stops every release step',
          ['corner release {n} --preflight'], 'fix the syntax in partN/release.toml',
          probe='config'),
    Entry('pack-missing', 'a [pack] extra source is missing',
          [r'selected file is missing', r'extra source \S+ is missing'],
          'pack refuses a selection that names a missing file',
          ['corner release {n} --preflight'],
          'create it or remove it from [pack] extra_sources in partN/release.toml', probe='pack'),
    Entry('pack-unpinned', 'the package would carry an unpinned tree',
          [r'package would carry an unpinned tree', r"package would carry another episode's core"],
          'engine/ and shared/ travel only as the sealed partN/frozen copy',
          ['corner release {n} --preflight'],
          'remove engine/ or shared/ paths from [pack] in partN/release.toml', probe='pack'),
    Entry('package-exists', 'a package with that name already exists',
          [r'a package already exists at'],
          'packages are never overwritten; a failed rebuild needs a fresh archive',
          ['corner release {n} --sha {sha} --from pack --until pack --package Part-{n}-production-2.zip'],
          probe='pack'),
    Entry('delivery-exists', 'out/partN/delivery already exists',
          [r'a delivery already exists', r'delivery exists before deliver'],
          'deliver refuses to write over an existing delivery folder',
          ['corner release {n} --status'],
          'if deliver is not recorded, move the stale folder aside: '
          'mv out/partN/delivery out/partN/delivery-stale', probe='delivery'),
    Entry('history-changed', 'an earlier master changed',
          [r'earlier releases? changed', r'earlier master \S+ changed',
           r'an earlier master or package changed'],
          'earlier masters and packages are read-only release records',
          ['corner status {m}'], 'stop and report; never rewrite an earlier release',
          probe='history'),
    Entry('guides-stop', 'the deliberate Tier 2 guides stop',
          [r'RESULT guides', r'the guides are not ready', r'does not contain the approved SHA',
           r'first sentence is not Part', r'does not mention part\d+/SCRIPT\.md'],
          'EPISODE.md, the FILMMAKING.md continuity facts and PLAN_NEXT.md need the release edits',
          ['corner release {n} --sha {sha} --from pack --until pack'],
          'edit partN/EPISODE.md (<=15 lines with the SHA), FILMMAKING.md (SHA and '
          'partN/SCRIPT.md) and the PLAN_NEXT.md first sentence, then run the fix'),
    Entry('rebuild-mismatch', 'the isolated rebuild did not reproduce the master',
          [r'the rebuilt master is \w+, not the approved', r'did not reproduce the approved master',
           r'the packaged build produced no candidate'],
          'a needed input is not packed, or the build is not deterministic',
          ['corner release {n} --status'],
          'read the rebuild log, add missing inputs to [pack] extra_sources, then pack a '
          'fresh archive with --package and rebuild'),
    Entry('frozen-mode', 'partN/run is in frozen mode',
          [r'frozen/manifest\.json'],
          'partN/run uses the frozen engine once partN/frozen, input-manifest.json, '
          'out/partN.mp4 or out/partN/source_hashes.json exists',
          ['corner release {n} --preflight'], probe='sources'),
    Entry('wait-cap', '--wait is above the five-minute tool limit',
          [r'--wait must be at most'],
          'calls must return before the 300 s tool timeout',
          ['corner verify {n} --detach'], 'or pass --wait 240'),
    Entry('job-running', 'the job is still running',
          [r'state=running', r'attached to running'],
          'not an error: the detached job keeps running after the call returns',
          ['corner status {n} --brief'], 'rerun the same command to keep waiting'),
    Entry('step-timeout', 'a verify step timed out',
          [r'timed out after \d+'],
          'the check ran longer than [verify] step_timeout_seconds',
          ['corner verify {n} --dry-run'], 'run the step on its own to see where it stalls'),
    Entry('video-check-fail', 'video_check reported a failure',
          [r'^FAIL part\d+ '],
          'video_check found a failing property, frame or input',
          ['corner check {n}'],
          'the FAIL line names the property and frame; see /workspace/tools/video_check.md'),
    Entry('egl', 'no EGL/OpenGL context',
          [r'\bEGL\b', r'create_standalone_context', r'moderngl\.Error'],
          'the GPU context could not be created', ['corner doctor']),
    Entry('disk', 'the disk is full', [r'No space left on device'],
          'a write failed for lack of space', ['corner doctor']),
    Entry('module-missing', 'an import failed',
          [r"ModuleNotFoundError: No module named"],
          'partN/run imports with -S -P from engine/, partN/, part5/lib and partN/runtime only',
          ['corner verify {n} --dry-run'],
          'vendor the package into partN/runtime or fix the import path'),
    Entry('traceback', 'a check raised an exception',
          [r'Traceback \(most recent call last\)', r'AssertionError'],
          'a check failed an assertion or crashed',
          ['corner verify {n}'], 'fix the file:line named by the last traceback frame, then rerun'),
]

BY_KEY = {entry.key: entry for entry in CATALOGUE}

EP_PATTERNS = [
    re.compile(r'\bep=(\d+)\b'),
    re.compile(r'corner-release (\d+)\b'),
    re.compile(r'\bcorner \w+ (\d+)\b'),
    re.compile(r'(?<![A-Za-z0-9])part(\d+)(?!\d)'),
    re.compile(r'\bPart (\d+)\b'),
]
SHA_IN_TEXT = re.compile(r'(?<![0-9a-f])([0-9a-f]{64})(?![0-9a-f])')


def values(n=None, sha=None, root=None, python=None):
    n_text = str(n) if n is not None else 'N'
    return {
        'n': n_text,
        'm': str(n - 1) if isinstance(n, int) and n > 1 else 'M',
        'next': str(n + 1) if isinstance(n, int) else 'N+1',
        'sha': sha or SHA_PLACEHOLDER,
        'root': str(root) if root else '/workspace/films/ps2/corner',
        'python': python or '/workspace/venv/bin/python3',
    }


def fill(template, vals):
    try:
        return template.format(**vals)
    except (KeyError, IndexError, ValueError):
        return template


def fixes(key, vals):
    entry = BY_KEY.get(key)
    return [fill(t, vals) for t in entry.fixes] if entry else []


def match(text):
    """Entries whose patterns occur in text, most specific first."""
    text = text or ''
    return [entry for entry in CATALOGUE if any(p.search(text) for p in entry.patterns)]


def lookup(query):
    """An exact key, or the entries matching the error text."""
    key = (query or '').strip()
    if key in BY_KEY:
        return [BY_KEY[key]]
    return match(query)


def infer_episode(text):
    for pattern in EP_PATTERNS:
        found = pattern.search(text or '')
        if found:
            return int(found.group(1))
    return None


def infer_sha(text):
    found = SHA_IN_TEXT.search((text or '').lower())
    return found.group(1) if found else None
