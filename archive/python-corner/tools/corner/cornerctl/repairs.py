"""Known failures: the text that identifies each one, its usual cause, and the way out.

fixes are public corner commands that are safe to repeat. stop is what to say to the owner when no
command is safe. Nothing here deletes an approval, writes a fingerprint by hand, relaxes a check or
edits a file that every film shares. recovery.advise decides which of it applies to a film right now,
because a repair that helps a film in production can harm one whose release has begun.

stop reads on after "stop:". {n} is the episode number and {slot} its folder. anytime marks advice that only looks, so it stays
right after an approval. probe names the preflight check that tests the live film for this failure.
"""
from dataclasses import dataclass
import re

REBUILD = ('corner prepare {n} --candidate',)
REUSE = 'Finished work whose inputs still match is reused. A movie with other bytes needs a new approval.'
UNTOUCHED = 'Leave the film, its folder and its records exactly as they are.'


@dataclass(frozen=True)
class Entry:
    key: str
    title: str
    patterns: tuple
    cause: str
    fixes: tuple = ()
    note: str = ''
    stop: str = ''
    probe: str | None = None
    anytime: bool = False


CATALOGUE = [
    Entry('approval-stale', 'the approved movie is not the current one',
          (r'release state approved \w+', r'the candidate is not the approved one',
           r'candidate hashes to \w+, not the approved', r'existing approval differs from the release'),
          'an approval covers one exact file, and {slot}/candidate.mp4 holds other bytes now',
          stop='tell the owner which movie was approved and which one is there now. ' + UNTOUCHED,
          probe='candidate'),
    Entry('changed-after-approval', 'sources changed after the approval',
          (r'changed since the approval', r"tools changed since the approval"),
          'the approval covers the movie and the sources it was made from',
          stop='tell the owner what changed. ' + UNTOUCHED, probe='sources'),
    Entry('release-started', 'the release of this film has begun',
          (r'release already started',),
          'an approved film is never rebuilt, prepared again or edited',
          ('corner release {n} --status',), 'It names the approved movie and the next step.', anytime=True),
    Entry('delivery-incomplete', 'the delivery was interrupted',
          (r'delivery incomplete', r'release archive is incomplete', r'the episode slot still exists',
           r'missing release archive'),
          'the film is published and the last steps have not finished',
          ('corner release {n} --status',),
          'The same release command with the same SHA-256 carries on where it stopped. Never start again, delete the '
          'film or encode it anew.', anytime=True),
    Entry('uncommitted-shared', 'files that all films share have uncommitted changes',
          (r'shared files have uncommitted changes',),
          'somebody may still be working on them',
          ('git -C {root} status --short -- engine kit library ../tools/corner',),
          'Commit or revert only what is yours. Otherwise wait, or tell the owner.', probe='sources', anytime=True),
    Entry('uncommitted-own', 'the film is not prepared from what Git holds now',
          (r'run corner prepare \d+, which commits', r'changed since the last preparation'),
          'a release needs the film exactly as Git holds it, made by the tools that are here now',
          ('corner prepare {n} --candidate',), REUSE, probe='sources'),
    Entry('direction-stale', 'the prepared film no longer matches its sources',
          (r'corner build (?:N|\d+) prep\b', r'stale recovery manifest', r'candidate directions need attention'),
          'the scene, the takes, the mix or a shared file changed after the film was last put together',
          ('corner build {n} prep',),
          'For the review movie use corner prepare {n} --candidate, which also commits the film, builds it and checks it.',
          probe='direction'),
    Entry('takes-unlocked', 'the voice takes are not locked, or changed since',
          (r'nothing has been auditioned', r'corner build (?:N|\d+) voices', r'lock the takes first',
           r'stale lock, audition and approve again'),
          'the scene is timed from approved takes, and these are missing or different',
          ('corner build {n} voices', 'corner direct {n} takes', 'corner build {n} approve'),
          'Voices reuses every reading that has not changed. Choosing the takes is up to the filmmaker.'),
    Entry('production-stale', 'the movie needs its checks again',
          (r'production evidence missing or stale', r'verified evidence changed'),
          'a check, a report or something a check read differs from when this movie was verified',
          ('corner verify {n}',), 'Checks whose inputs still match are reused.', probe='production'),
    Entry('contract-unknown', 'this film was started under another version of the production rules',
          (r'unsupported, stale or downgraded production contract', r'unsupported release, use its source checkout',
           r'archived stamp mismatch'),
          '{slot}/contract.toml does not match the rules this copy of Corner enforces',
          stop='tell the owner. Never edit contract.toml. The commit the film was made from still reads it.',
          probe='wrapper'),
    Entry('managed-changed', 'a starter file that every film shares was changed',
          (r'restore managed ', r'differs from the starter files'),
          'run, build.sh, play.py and the other starter files must keep their original bytes',
          ('corner fork {n}',),
          'It puts back a file that is missing and never overwrites one, so first move your changed copy out of {slot}. '
          'Your own work belongs in staging.py, blocking.py, mix.py and craft.py.', probe='wrapper'),
    Entry('wiring-changed', 'the film no longer asks for all of its checks',
          (r'restore release\.toml forced checks', r'extra reviews must use an explicit local script',
           r'review script outside this episode', r'invalid verification defaults',
           r'contract and card disagree', r'invalid episode heading', r'repair Part \d+ wiring',
           r'SLOT/(?:(?:contract|release|verify-inputs)\.toml|EPISODE\.md) is missing',
           r'put back its last version from Git'),
          'a settings file or the first line of the card is gone, or says something Corner refuses',
          ('git -C {root} diff -- {slot}/contract.toml {slot}/release.toml {slot}/verify-inputs.toml {slot}/EPISODE.md',),
          'The last good version is in Git. In release.toml keep the reviews that came with it and add your own after them. '
          'Never edit contract.toml.', probe='wrapper'),
    Entry('linked-file', 'the slot holds a link',
          (r'is a link, put the real file there',),
          'what a link points at can change unseen, so checks and releases only take real files',
          note='Replace the link that the message names with the file itself.', probe='wrapper'),
    Entry('starter-missing', 'a starter file that every film shares is missing',
          (r'wrapper not found', r'SLOT/\S+ is missing or is not a plain file', r"can't open file \S*/run",
           r'cannot open \S*/run'),
          'something removed it after corner fork installed it',
          ('corner fork {n}',), 'It puts back lost starter files and never overwrites one.', probe='wrapper'),
    Entry('source-refused', 'a script of this film breaks a rule for its sources',
          (r'^(?:ERROR:? )?F[12] ',),
          'it does not read as Python, repeats an engine file, or imports another film, an archive or media',
          ('corner lint {n}',), 'It names each file. Correct it, then run the command that failed again.', probe='wrapper'),
    Entry('install-interrupted', 'the starter files were not all installed',
          (r'interrupted installation', r'interrupted fork differs'),
          'corner fork was cut off before it finished',
          ('corner fork {n}',), 'The same command finishes the job and never overwrites a file.'),
    Entry('episode-missing', 'no film in production has this number',
          (r'EPISODE\.md does not identify', r'SLOT/ does not exist', r'Part \d+ is free', r'nothing to verify'),
          'the number is unused, only planned, already released, or a slip',
          ('corner prompt check {n}',), 'It says what the number means and what comes next.'),
    Entry('engine-stale', 'the shared engine changed after this movie was made',
          (r'the live engine changed after the candidate was reviewed', r'engine sources? changed after the candidate',
           r'engine source files changed after the candidate', r'sealed engine differs'),
          'a file under engine/ differs from checks/candidate-engine.json',
          ('git -C {root} status --short -- engine', *REBUILD),
          'Another film or session may own that change, so never revert it. ' + REUSE, probe='engine'),
    Entry('engine-unrecorded', 'there is no record of the engine that made this movie',
          (r'candidate-engine\.json is missing', r'candidate-engine\.json is unreadable'),
          'the build stopped before it wrote checks/candidate-engine.json', REBUILD, REUSE, probe='engine'),
    Entry('engine-symlink', 'engine/ holds a link or misses a file',
          (r'refusing symlink \S*engine', r'restore the live engine/'),
          'the engine must hold all of its files as real files, so their contents can be recorded',
          stop='tell the owner, or whoever changed it. Every film shares engine/.', probe='engine'),
    Entry('candidate-missing', 'there is no review movie yet',
          (r'missing SLOT/candidate\.mp4', r'candidate file is missing', r'SLOT/candidate\.mp4 is missing',
           r'SLOT/candidate\.mp4 and candidate\.sha256 are missing'),
          'the review movie has not been built, or its build has not finished', REBUILD,
          'Review the early cut first.', probe='candidate'),
    Entry('sidecar-missing', 'the movie has no recorded SHA-256',
          (r'missing SLOT/candidate\.sha256', r'candidate sidecar is missing'),
          'a build writes candidate.sha256 last, once every check has passed. It failed, or is still running',
          REBUILD, REUSE + ' Never write that file by hand.', probe='candidate'),
    Entry('sidecar-format', 'candidate.sha256 is not what a build writes',
          (r'candidate\.sha256 is not', r'sidecar names', r'sidecar must name', r'candidate sidecar is malformed'),
          'it was edited or written by something else', REBUILD,
          REUSE + ' Never write that file by hand.', probe='candidate'),
    Entry('sidecar-stale', 'the movie is not the one its SHA-256 was recorded for',
          (r'candidate hashes to \w+, sidecar says', r'sha256sum -c failed', r'candidate bytes hash to',
           r'candidate sidecar does not match movie'),
          'the movie changed after its checks passed', REBUILD, REUSE, probe='candidate'),
    Entry('sha-mismatch', 'the SHA-256 you named is not the current movie',
          (r'sidecar says \w+, --sha says', r'named SHA \w+\S* does not match', r'--sha \w+\S* does not match'),
          'the number was copied from another cut, or the movie changed since',
          ('corner status {n}',),
          'Never swap in another number to get past this. An approval covers one exact file, so show the owner the current '
          'movie and wait for a new answer.', probe='candidate', anytime=True),
    Entry('sha-format', 'the SHA-256 is incomplete', (r'--sha must be',),
          'a full SHA-256 has 64 characters, 0 to 9 and a to f',
          ('corner status {n}',), 'It prints the whole number.', anytime=True),
    Entry('master-conflict', 'films/part{n}.mp4 already holds another movie',
          (r'already exists with \w+, not the approved', r'films/part\d+\.mp4 is \w+, not the approved'),
          'a released film is never overwritten, and this approval names other bytes',
          stop='tell the owner. Never delete or replace a released film.', probe='master'),
    Entry('delivery-exists', 'part of this film is already in films/ or the archive',
          (r'delivery target already exists', r'refusing to overwrite a released file',
           r'refusing an existing or linked archive'),
          'a release only adds files and never replaces one',
          ('corner status {n}',), stop='if the film is not released, tell the owner what is there. ' + UNTOUCHED,
          probe='delivery', anytime=True),
    Entry('no-place', 'the archive or the discard folder cannot take the film',
          (r'has to be a plain folder on the same disk as the film',),
          'a release moves files there without copying them, which only works on one disk',
          stop='tell the owner which folder is a link, a file or on another disk. ' + UNTOUCHED, probe='delivery'),
    Entry('already-released', 'the film is already released',
          (r'already released', r'all steps are recorded as complete', r'part \d+ is released'),
          'the film, its card and its archive are in place', ('corner status {n}',),
          'Nothing is waiting for it.', anytime=True),
    Entry('job-running', 'a job for this film is still running',
          (r'state=running', r'attached to running', r'another corner job or release is running',
           r'another corner-release is running', r'episode lock is held', r'different job, attach'),
          'one job at a time may write to a film',
          ('corner status {n}',), 'It names the job and the command that joins it. Never start a second one.',
          probe='lock', anytime=True),
    Entry('review-missing', 'a review this film asks for has no script',
          (r'required review',),
          'release.toml names a review script that does not exist',
          note='Write the script that {slot}/release.toml names, or put back its last version from Git.', probe='reviews'),
    Entry('config-toml', '{slot}/release.toml has a mistake in it', (r'bad TOML in',),
          'nothing can be checked or released until it reads as TOML',
          ('corner release {n} --preflight',), 'The message names the line. Change only your own reviews in it.',
          probe='config'),
    Entry('checker-missing', 'the scene checker is missing', (r'no video_check\.py found', r'video_check\.py not found'),
          '/workspace/archive/python-corner/tools/video_check.py is shared by every film',
          stop='tell the owner, or whoever changed /workspace/tools.', probe='checker'),
    Entry('card-unfinished', 'the episode card still needs its story facts',
          (r'EPISODE\.md needs its story facts', r'EPISODE\.md is not finished'),
          'the filmmaker writes the title, Story, Cast, Wardrobe, Ending and Worth copying. Corner adds the movie facts at release',
          note='Edit {slot}/EPISODE.md, one "Label • fact" per line.', probe='review'),
    Entry('notes-missing', 'nobody has written about this exact movie',
          (r'review-notes\.txt has nothing under',),
          'notes on an earlier cut do not describe this one',
          note='Watch and listen to {slot}/candidate.mp4, then write under its heading in {slot}/checks/review-notes.txt.',
          probe='review'),
    Entry('packet-stale', 'the review packet describes another movie or older results',
          (r'review-packet\.md does not describe', r'review packet not written'),
          'the packet is written after a full verify, and its page is not meant to be edited',
          ('corner evidence {n} --packet',), probe='review'),
    Entry('pass-line', 'a check ended without its PASS line', (r'without the PASS line',),
          'a check that says nothing cannot show that it tested anything',
          ('corner verify {n}',), 'Print one PASS line in the first 4 KB when it succeeds.'),
    Entry('step-timeout', 'a check took too long', (r'timed out after \d+',),
          'it ran longer than step_timeout_seconds in corner.toml, or it hangs',
          ('corner verify {n} --dry-run --json',), 'It prints the command of every check. Run that one alone to see where '
          'it stops.', anytime=True),
    Entry('scene-check', 'the scene checker found a fault',
          (r'^FAIL (?:next|SLOT|episodes/part\d+)\b.* time=',),
          'an invented change of timing or a real frame broke a rule of the scene',
          ('corner check {n}',), 'Its message names the rule and the frame. /workspace/tools/video_check.md explains them.'),
    Entry('egl', 'the graphics card is not reachable',
          (r'\bEGL\b', r'create_standalone_context', r'moderngl\.Error'),
          'no drawing context could be opened, so nothing can be rendered here', ('corner doctor',), anytime=True),
    Entry('transcriber', 'the transcriber does not start', (r'Nano cannot run on',),
          'Nano never moves from the graphics chip to the processor by itself, so nothing new can be transcribed',
          ('corner doctor',), 'It says what is wrong. If that lasts, tell the owner. Running Nano on the processor is their '
          'choice, with transcribe_backend = "cpu" in tools/corner/corner.toml.', anytime=True),
    Entry('disk', 'the disk is full', (r'No space left on device',), 'a write failed', ('corner doctor',),
          'It shows the free space. The same command carries on once there is room.', anytime=True),
    Entry('module-missing', 'an import failed', (r"ModuleNotFoundError: No module named",),
          'a module name is wrong, or it belongs to another film', ('corner verify {n}',),
          'Import from the shared engine or from {slot}, never from another film or an archive.'),
    Entry('traceback', 'a check failed or crashed',
          (r'Traceback \(most recent call last\)', r'AssertionError'),
          'the last line of the message says what was wrong', ('corner verify {n}',),
          'Fix the file and line it names, then run it again.'),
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


def values(n=None, root='/workspace/archive/python-corner/corner'):
    name = 'N' if n is None else str(n)
    return dict(n=name, slot=f'episodes/part{name}', root=str(root))


def fill(template, vals):
    """Fill {n}, {slot} and {root}. Any other brace is text."""
    return re.sub(r'\{(n|slot|root)\}', lambda m: vals[m[1]], template)


def match(text):
    """Entries whose patterns occur in text, most specific first."""
    text = re.sub(r'(?:[\w./-]*/)?(?:episodes/part\d+|\bnext)/', 'SLOT/', text or '')
    return [entry for entry in CATALOGUE if any(re.search(p, text, re.I | re.M) for p in entry.patterns)]


def lookup(query):
    """An exact key, or the entries matching the error text."""
    key = (query or '').strip()
    return [BY_KEY[key]] if key in BY_KEY else match(query)


def infer_episode(text):
    for pattern in EP_PATTERNS:
        found = pattern.search(text or '')
        if found:
            return int(found.group(1))
    return None


def infer_sha(text):
    found = SHA_IN_TEXT.search((text or '').lower())
    return found.group(1) if found else None
