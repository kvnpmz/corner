"""Known Corner failures: one catalogue shared by preflight, verify and explain.

Each entry names a failure, the error text that identifies it, its usual cause and
the exact repair commands.  Templates use {n} (episode), {sha}, {root} (project root)
and {python} (venv python).  Probes name the preflight checks that diagnose the live
project when an episode is known.
"""

import re

CLEAN_BYTECODE = ("cd {root} && find engine -name '*.py[co]' -delete && "
                  "find engine -type d -name __pycache__ -empty -delete")
STRIP_RECORD = (
    "cd {root} && {python} -B -c 'import json;f=\"next/checks/candidate-engine.json\";"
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
    Entry('direction-stale', 'the prepared episode no longer matches its inputs',
          [r'stale direction', r'stale recovery manifest', r'candidate directions need attention'],
          'the sources, tool versions, take locks, mix or tracked inputs changed after preparation',
          ['corner prepare {n}'],
          'Review the changes before committing. After workprint review, use corner prepare {n} --candidate.',
          probe='candidate'),
    Entry('production-stale', 'the candidate needs current evidence',
          [r'production evidence missing or stale'],
          'a required check, report or input differs from the verified movie',
          ['corner verify {n}'],
          'For a failed build or missing sidecar resume corner prepare {n} --candidate.', probe='production'),
    Entry('episode-missing', 'no live production has this episode number',
          [r'next/EPISODE\.md', r'next/ does not exist', r'Part \d+ is free'],
          'the number is unused, only planned, or belongs to another state',
          ['corner prompt check {n}'], 'it names the state of the number and the next command'),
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
          'session); engine comparison ignores it, so it is a warning, not a blocker',
          [CLEAN_BYTECODE], probe='engine'),
    Entry('engine-stale', 'engine/ changed after the candidate was built',
          [r'the live engine changed after the candidate was reviewed',
           r'sealed engine differs from the reviewed candidate engine',
           r'engine sources? changed after the candidate'],
          'an engine source file differs from next/checks/candidate-engine.json, so '
          'engine/ was edited after the render (before 2026-12-15, bytecode in the record also did this)',
          ['corner release {n} --preflight', 'cd {root} && git status --short -- engine',
           'corner build {n} candidate'],
          'a source edit needs a new candidate and a fresh approval of its SHA',
          probe='engine'),
    Entry('engine-unrecorded', 'no record of the reviewed candidate engine',
          [r'candidate-engine\.json is missing'],
          'the candidate build did not write next/checks/candidate-engine.json, '
          'so the engine cannot be compared',
          ['corner build {n} candidate'], probe='engine'),
    Entry('engine-symlink', 'a symlink inside engine/',
          [r'refusing symlink \S*engine'],
          'corner-release refuses symlinks when it checks the engine',
          ['cd {root} && find engine -type l'], 'replace each link with the real file',
          probe='engine'),
    Entry('approval-stale', 'the release state approved an older candidate',
          [r'release state approved \w+'],
          'next/checks/release records an approval for different candidate bytes',
          ['cd {root} && mv next/checks/release next/checks/release-stale-$(date -u +%Y%m%dT%H%M%SZ)'],
          'then ask for approval of the current SHA; only an exact approval unlocks release',
          probe='candidate'),
    Entry('candidate-missing', 'no review candidate',
          [r'missing next/candidate\.mp4', r'candidate file is missing',
           r'next/candidate\.mp4 is missing'],
          'the candidate build has not finished', ['corner build {n} candidate'],
          probe='candidate'),
    Entry('sidecar-missing', 'no candidate.sha256 sidecar',
          [r'missing next/candidate\.sha256', r'candidate sidecar is missing'],
          'the candidate build writes the sidecar last; it failed or is still running',
          ['corner status {n} --brief', 'corner build {n} candidate'], probe='candidate'),
    Entry('sidecar-format', 'candidate.sha256 is not in corner-release format',
          [r'candidate\.sha256 is not', r'sidecar names', r'candidate sidecar is malformed'],
          'corner-release needs exactly "<64 lowercase hex>  next/candidate.mp4"',
          ['cd {root} && sha256sum next/candidate.mp4 > next/candidate.sha256'],
          'only when the bytes are the reviewed ones; otherwise corner build N candidate',
          probe='candidate'),
    Entry('sidecar-stale', 'the candidate bytes no longer match the sidecar',
          [r'candidate hashes to \w+, sidecar says', r'sha256sum -c failed',
           r'candidate bytes hash to'],
          'the candidate changed after its sidecar was written, or a render is still running',
          ['corner status {n} --brief', 'corner build {n} candidate'], probe='candidate'),
    Entry('sha-mismatch', 'the named SHA is not the current candidate',
          [r'sidecar says \w+, --sha says', r'named SHA \w+\S* does not match',
           r'does not match next/candidate\.sha256', r'the candidate is not the approved one',
           r'candidate hashes to \w+, not the approved'],
          'the approval or command names different bytes than next/candidate.sha256',
          ["corner gate {n} --sha \"$(cut -d' ' -f1 {root}/next/candidate.sha256)\""],
          'only an explicit approval of the exact current SHA unlocks release',
          probe='candidate'),
    Entry('sha-format', '--sha is not 64 hex characters', [r'--sha must be'],
          'the SHA argument is truncated or malformed',
          ["cut -d' ' -f1 {root}/next/candidate.sha256"]),
    Entry('master-conflict', 'films/partN.mp4 holds different bytes',
          [r'already exists with \w+, not the approved', r'films/part\d+\.mp4 is \w+, not the approved'],
          'masters are never overwritten; the approval names other bytes',
          ['corner status {n}'], 'stop and report; never delete or replace a master',
          probe='master'),
    Entry('already-released', 'the episode is already released',
          [r'already released', r'all steps are recorded as complete'],
          'the released film exists and nothing is waiting for it',
          ['corner status {n} --brief'], 'the owner names the next part'),
    Entry('release-locked', 'another job or release holds the episode lock',
          [r'another corner-release is running', r'another corner job or release is running',
           r'episode lock is held'],
          'one build, check, verify or release runs per episode at a time',
          ['corner status {n} --brief', 'corner release {n} --status'],
          'wait for the holder; never start a second run', probe='lock'),
    Entry('checker-copies', 'two different video_check.py copies',
          [r'two different video_check copies'],
          'the episode snapshot next/checker/tools/video_check.py differs from the shared '
          '/workspace/tools/video_check.py',
          ['cd {root} && cp /workspace/tools/video_check.py next/checker/tools/video_check.py',
           'corner verify {n} --only standard'],
          'after promote, set checker_shared = "" under [verify] in next/release.toml instead',
          probe='checker'),
    Entry('checker-missing', 'no video_check.py for the release',
          [r'no video_check\.py found'],
          'neither the episode snapshot nor the shared checker exists',
          ['cd {root} && mkdir -p next/checker/tools && cp /workspace/tools/video_check.py '
           'next/checker/tools/video_check.py'], probe='checker'),
    Entry('checker-args', 'the release passes video_check a bare episode number',
          [r'FAIL \d+ ValueError missing \S*/\d+/run', r'video_check gets'],
          'video_check expects the episode directory "next"',
          ['corner release {n} --preflight'],
          'use "next" in [verify] video_check and video_check_deep in next/release.toml',
          probe='checker'),
    Entry('wrapper-missing', 'next/build.sh is missing',
          [r'wrapper not found', r'next/build\.sh is missing'],
          'corner build runs next/build.sh, a managed starter file',
          ['corner fork {n}'], 'it puts back lost managed files and never overwrites one', probe='wrapper'),
    Entry('run-missing', 'next/run is missing',
          [r'next/run is missing', r"can't open file \S*next/run", r'cannot open next/run'],
          'every episode check and release step runs through next/run, a managed starter file',
          ['corner fork {n}'], 'it puts back lost managed files and never overwrites one', probe='wrapper'),
    Entry('review-missing', 'a required release review script is missing',
          [r'missing next/\w+\.py', r'required review'],
          'corner-release verify fails required reviews whose script does not exist',
          [], 'restore the required review declared in episodes/part{n}/release.toml',
          probe='reviews'),
    Entry('pass-prefix', 'a check exited 0 without its PASS line',
          [r"exit 0 without 'PASS", r'without the PASS line'],
          'corner-release requires the PASS line within the first 4 KB of the check output',
          ['corner verify {n} --only standard']),
    Entry('config-toml', 'next/release.toml does not parse', [r'bad TOML in'],
          'a TOML syntax error stops every release step',
          ['corner release {n} --preflight'], 'fix the syntax in next/release.toml',
          probe='config'),
    Entry('delivery-exists', 'the film, card, checks or archive already exist',
          [r'delivery target already exists', r'refusing to overwrite a released file'],
          'delivery preserves existing files and directories',
          ['corner status {n}'], 'check the existing release before continuing', probe='delivery'),
    Entry('card-unfinished', 'the episode card still needs its story facts',
          [r'EPISODE\.md needs its story facts', r'EPISODE\.md is not finished'],
          'the filmmaker writes the title, Story, Cast, Wardrobe and Ending. Corner adds the movie facts at release',
          [], 'edit next/EPISODE.md, one "Label • fact" per line, at most 15 lines once released', probe='review'),
    Entry('notes-missing', 'nobody has written about this exact movie',
          [r'review-notes\.txt has nothing under'],
          'notes on an earlier candidate do not describe this one',
          [], 'watch and listen to next/candidate.mp4, then write under its heading in next/checks/review-notes.txt',
          probe='review'),
    Entry('packet-stale', 'the review packet describes another movie or older evidence',
          [r'review-packet\.md does not describe', r'review packet not written'],
          'the packet is generated after a full verify, and its page is not meant to be edited',
          ['corner evidence {n} --packet'], probe='review'),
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
          [r'^FAIL next '],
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
          'next/run uses the project engine and workspace virtual environment',
          ['corner verify {n} --dry-run'],
          'check /workspace/venv/bin/python3 or fix the import path'),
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
        'sha': sha or SHA_PLACEHOLDER,
        'root': str(root) if root else '/workspace/corner',
        'python': python or '/workspace/venv/bin/python3',
    }


def fill(template, vals):
    template = template.replace('next/', 'episodes/part{n}/')
    try:
        return template.format(**vals)
    except (KeyError, IndexError, ValueError):
        return template


def fixes(key, vals):
    entry = BY_KEY.get(key)
    return [fill(t, vals) for t in entry.fixes] if entry else []


def match(text):
    """Entries whose patterns occur in text, most specific first."""
    text = re.sub(r'episodes/part\d+/', 'next/', text or '')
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
