"""Read-only release preflight: predict corner-release refusals before the approval gate.

Every probe mirrors a guard of corner-release (approve, promote, verify, deliver)
using the release tool's own library, so a clean preflight means those guards pass for
the current bytes.  Nothing here writes to the project.
"""

from .config import Layout

import json
import re
from pathlib import Path

from . import jobs, recovery, releaselib, repairs
from .errors import CornerError
from .util import SHA_RE, sha256_file, sidecar_parts

SIDECAR_RE = re.compile(r'([0-9a-f]{64})  (.+)')
PROBES = ('state', 'lock', 'wrapper', 'candidate', 'direction', 'master', 'config', 'engine',
          'checker', 'reviews', 'delivery', 'sources', 'production', 'review')


class Finding:
    __slots__ = ('key', 'level', 'message', 'detail', 'fixes', 'note', 'stop')

    def __init__(self, key, level, message, detail=None, fixes=None, note=None, stop=None):
        self.key = key
        self.level = level
        self.message = message
        self.detail = [str(d) for d in (detail or [])]
        self.fixes = list(fixes or [])
        self.note = note
        self.stop = stop

    def as_dict(self):
        out = {'key': self.key, 'level': self.level, 'message': self.message}
        if self.detail:
            out['detail'] = self.detail
        if self.fixes:
            out['fixes'] = self.fixes
        if self.note:
            out['note'] = self.note
        if self.stop:
            out['stop'] = self.stop
        return out


class Preflight:
    def __init__(self, cfg, root, n, sha=None):
        self.cfg = cfg
        self.root = Path(root).resolve()
        self.n = int(n)
        self.named_sha = (sha or '').strip().lower() or None
        self.lib = releaselib.load(cfg)
        self.project = self.lib.project(self.root, self.n)
        self.layout = Layout(self.root)
        self.part_rel = self.out_rel = self.layout.relative
        self.findings = []
        self.checked = []
        self.notes = []
        self.facts = {}
        self.rcfg = None
        self.state = self._read_state()
        self.ok_steps = {step for step, record in (self.state.get('steps') or {}).items()
                         if isinstance(record, dict) and record.get('status') == 'ok'}
        self.candidate_sha = None
        self.sidecar_sha = None
        self._now = None

    def _read_state(self):
        path = self.layout.release / 'state.json'
        try:
            data = json.loads(path.read_text())
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def done(self, step):
        return step in self.ok_steps

    def approved_sha(self):
        record = (self.state.get('steps') or {}).get('approve') or {}
        value = str(record.get('approved_sha256') or '').lower()
        return value if SHA_RE.match(value) else None

    def sha(self):
        return self.named_sha or self.approved_sha() or self.sidecar_sha or self.candidate_sha

    @property
    def now(self):
        """What state the film is in, read once and only when something needs advice."""
        if self._now is None:
            self._now = recovery.situation(self.cfg, self.root, self.n)
        return self._now

    def add(self, key, level, message, detail=None, fixes=None, note=None):
        """One finding, with the advice for the state this film is in. fixes replaces the usual commands."""
        stop = None
        if key in repairs.BY_KEY:
            fixes, usual, stop = recovery.advise(repairs.BY_KEY[key], self.now, self.root, fixes, True)
            note = note or usual
        self.findings.append(Finding(key, level, message, detail, fixes, note or None, stop or None))

    def fail(self, key, message, detail=None, fixes=None, note=None):
        self.add(key, 'fail', message, detail, fixes, note)

    def warn(self, key, message, detail=None, fixes=None, note=None):
        self.add(key, 'warn', message, detail, fixes, note)

    def exists(self, rel):
        return (self.root / rel).exists()

    def fill(self, template, **extra):
        values = {'n': self.n, 'ep': self.n, 'root': '.', 'master': self.project.master_rel}
        values.update(extra)
        return self.lib.config.fill(template, **values)


    def p_state(self):
        steps = self.lib.steps_order
        self.facts['release_steps_ok'] = [s for s in steps if self.done(s)]
        self.facts['next_step'] = next((s for s in steps if not self.done(s)), None)
        if self.state and self.facts['next_step'] is None:
            self.facts['stage'] = 'released'
        elif self.ok_steps:
            self.facts['stage'] = 'releasing'
        else:
            self.facts['stage'] = 'pre-approval'

    def p_lock(self):
        if recovery.running(self.now):
            self.warn('job-running', jobs.describe(self.now['job']))

    def p_candidate(self):
        cand = self.root / self.out_rel / 'candidate.mp4'
        side = self.root / self.out_rel / 'candidate.sha256'
        if not cand.is_file() and not side.is_file():
            self.fail('candidate-missing',
                      f'{self.out_rel}/candidate.mp4 and candidate.sha256 are missing (no candidate yet)')
            return
        if not cand.is_file():
            self.fail('candidate-missing', f'{self.out_rel}/candidate.mp4 is missing')
        else:
            self.candidate_sha = sha256_file(cand)
            self.facts['candidate_sha256'] = self.candidate_sha
        if not side.is_file():
            self.fail('sidecar-missing', f'missing {self.out_rel}/candidate.sha256')
            return
        text = side.read_text(errors='replace').strip()
        match = SIDECAR_RE.fullmatch(text)
        loose, _rel = sidecar_parts(side)
        self.sidecar_sha = match.group(1) if match else (loose if loose and SHA_RE.match(loose) else None)
        self.facts['sidecar_sha256'] = self.sidecar_sha
        expected_name = f'{self.out_rel}/candidate.mp4'
        if not match or Path(match.group(2)).as_posix() != expected_name:
            shown = text.splitlines()[0][:90] if text else '(empty)'
            same = self.candidate_sha and self.sidecar_sha == self.candidate_sha
            self.fail('sidecar-format',
                      f'candidate.sha256 is not "<64 hex>  {expected_name}": {shown}')
            if not same:
                return
        if self.candidate_sha and self.sidecar_sha and self.candidate_sha != self.sidecar_sha:
            self.fail('sidecar-stale',
                      f'candidate hashes to {self.candidate_sha[:12]}, sidecar says {self.sidecar_sha[:12]}')
            return
        current = self.candidate_sha or self.sidecar_sha
        if self.named_sha:
            if not SHA_RE.match(self.named_sha):
                self.fail('sha-format', '--sha must be exactly 64 hex characters')
            elif current and self.named_sha != current:
                self.fail('sha-mismatch',
                          f'named SHA {self.named_sha[:12]}… does not match {self.out_rel}/candidate.sha256 '
                          f'({current[:12]}…)')
        approved = self.approved_sha()
        if approved and current and approved != current:
            self.fail('approval-stale',
                      f'release state approved {approved[:12]} but the candidate is now {current[:12]}')

    def p_direction(self):
        """Check the existing receipts without executing episode code or writing files."""
        movie = self.candidate_sha
        if 'candidate' in self.checked and (not movie or movie != self.sidecar_sha) or self.refused():
            return
        if not self.exists(f'{self.part_rel}/direction.json') and not movie:
            return

        def checked(name):
            path = self.root / name
            if (not path.is_relative_to(self.root) or path.resolve() != path
                    or not path.is_file() or Path(name).is_absolute()):
                raise ValueError(f'restore {name}')
            return path

        def match(name, expected):
            if sha256_file(checked(name)) != expected:
                raise ValueError(f'{name} changed')

        try:
            receipt = json.loads(checked(f'{self.part_rel}/direction.json').read_bytes())
            prepared = json.loads(checked(f'{self.part_rel}/prepared.json').read_bytes())
            match(f'{self.part_rel}/direction.json', prepared['direction'])
            match(f'{self.part_rel}/audio/mix.wav', prepared['mix'])
            for stem in ('dialogue','atmosphere','foley','music','premix'):
                match(f'{self.part_rel}/audio/{stem}.wav', prepared['stems'][stem])
            if movie:
                self._rendered(json.loads(checked(f'{self.part_rel}/checks/render.json').read_bytes()), prepared,
                               json.loads(checked(f'{self.part_rel}/shots.json').read_bytes())['frames'])
            for name, sha in receipt['inputs'].items():
                match(name, sha)
            for name in receipt['saved']:
                sha = receipt['inputs'][name]
                match(f'{self.part_rel}/checks/direction-inputs/{sha}', sha)
            for name, sha in receipt['outputs'].items():
                match(f'{self.part_rel}/' + name, sha)
        except (ValueError, OSError, KeyError, AttributeError, TypeError) as exc:
            self.fail('direction-stale', f'candidate directions need attention: {exc}',
                      fixes=['corner prepare {n} --candidate'] if movie else None)

    def _rendered(self, report, prepared, count):
        """The movie was rendered from this preparation, by the whole pipeline."""
        if (report['movie'] != self.candidate_sha or report['direction'] != prepared['direction']
                or report['audio'] != prepared['mix']):
            raise ValueError('render predates the current edit or mix')
        pipeline = report.get('pipeline')
        if (not isinstance(pipeline, dict) or pipeline.get('renderer') != 'engine/movie.py@1'
                or pipeline.get('encodedFrames') != count
                or pipeline.get('meshWorkers') != min(3, count)
                or pipeline.get('readbacks') != min(3, count)
                or pipeline.get('encoderThread') is not True or pipeline.get('workerFallback') is not None):
            raise ValueError('missing or incomplete movie pipeline evidence')

    def p_sources(self):
        """The release refuses files Git does not hold, and tools other than the ones that made the film."""
        if 'candidate' in self.checked and not self.candidate_sha or self.refused():
            return
        approval = self.layout.release/'approval.json'
        try:
            commit = json.loads(approval.read_bytes())['commit'] if approval.is_file() else None
            self.lib.selection.revision(self.project, commit)
        except (self.lib.errors.ReleaseError, CornerError, OSError, ValueError, KeyError) as exc:
            entry = next((e for e in repairs.match(str(exc)) if e.probe == 'sources'), None)
            self.fail(entry.key if entry else 'uncommitted-own', str(exc))

    def p_production(self):
        if self.candidate_sha and not self.refused():
            from .production import proof
            try:
                proof(self.root)
            except CornerError as exc:
                self.fail('production-stale', str(exc))

    def p_master(self):
        master = self.layout.film(self.n)
        if not master.exists():
            return
        actual = sha256_file(master)
        expected = self.approved_sha() if self.done('promote') else self.sha()
        if expected and actual != expected:
            self.fail('master-conflict',
                      f'films/part{self.n}.mp4 already exists with {actual[:12]}, not the approved {expected[:12]}')
        else:
            self.notes.append(f'master films/part{self.n}.mp4 present ({actual[:12]})')

    def p_config(self):
        try:
            self.rcfg = self.lib.load_config(self.project)
        except self.lib.errors.ReleaseError as exc:
            self.fail('config-toml', str(exc).splitlines()[0][:200])
            return
        if self.rcfg.get('_sources'):
            self.notes.append('release config ' + ', '.join(
                Path(s).relative_to(self.root).as_posix() if Path(s).is_relative_to(self.root) else s
                for s in self.rcfg['_sources']))

    def p_wrapper(self):
        """The contract, the starter files, the wiring and the sources, as every command that works on the film checks them."""
        broken = recovery.trouble(self.now)
        if broken and broken.probe == 'wrapper':
            self.fail(broken.key, self.now['wiring'])

    def p_engine(self):
        live = self.root / 'engine'
        if not live.is_dir():
            self.fail('engine-stale', 'the live engine/ directory is missing', fixes=[],
                      note='Every film shares it. Stop and tell the owner.')
            return
        cache = self.lib.paths.is_cache
        bytecode = sorted(p.relative_to(self.root).as_posix() for p in live.rglob('*')
                          if p.is_file() and cache(p.relative_to(live)))
        if bytecode:
            self.notes.append(f'{len(bytecode)} bytecode files under engine/, which no check or release counts')
        try:
            tree = self.lib.paths.tree_hashes(live)
        except self.lib.errors.ReleaseError as exc:
            self.fail('engine-symlink', str(exc)[:200])
            return
        self.facts['engine_files'] = len(tree)
        record_path = self.root / self.out_rel / 'checks' / 'candidate-engine.json'
        if not record_path.is_file():
            if (self.root / self.out_rel / 'candidate.mp4').is_file():
                self.warn('engine-unrecorded',
                          f'{self.out_rel}/checks/candidate-engine.json is missing; '
                          'cannot compare the reviewed engine')
            return
        try:
            record = json.loads(record_path.read_text())
            if not isinstance(record, dict):
                raise ValueError('not an object')
        except (OSError, ValueError) as exc:
            self.fail('engine-unrecorded', f'candidate-engine.json is unreadable: {exc}')
            return
        recorded_bytecode = sorted(k for k in record if cache(k))
        sources = {k: v for k, v in record.items() if not cache(k)}
        changed = sorted(k for k in set(sources) | set(tree) if sources.get(k) != tree.get(k))
        if recorded_bytecode:
            self.notes.append(f'candidate-engine.json lists {len(recorded_bytecode)} bytecode entries; '
                              'corner-release ignores them')
        if changed:
            labels = []
            for rel in changed[:4]:
                state = 'added' if rel not in sources else ('removed' if rel not in tree else 'changed')
                labels.append(f'engine/{rel} {state}')
            self.fail('engine-stale',
                      f'{len(changed)} engine source files changed after the candidate: ' + ', '.join(labels))

    def checker(self):
        """The scene checker the release will use. A stamped film can only name the shared one."""
        shared = Path(self.rcfg['verify'].get('checker_shared') or self.cfg['project']['checker'])
        return str(shared) if shared.is_file() else None

    def p_checker(self):
        if self.rcfg is None:
            return
        self.facts['checker'] = self.checker()
        if not self.facts['checker']:
            self.fail('checker-missing', 'no video_check.py found for the release')

    def p_reviews(self):
        if self.rcfg is None:
            return
        missing = []
        for review in self.rcfg['verify'].get('reviews', []):
            script = self.fill(review.get('script') or '')
            if script and not self.exists(script) and review.get('required'):
                missing.append(script)
        if missing:
            self.fail('review-missing', 'required review scripts are missing: ' + ', '.join(missing[:4]),
                      detail=missing[4:8])

    def p_delivery(self):
        for target in (self.layout.archived(self.n), self.layout.released_card(self.n),
                       self.layout.record(self.n)):
            if target.exists() or target.is_symlink():
                self.fail('delivery-exists', f'delivery target already exists: {target}')
                break
        from .durable import homes
        trouble = homes(self.layout)
        if trouble:
            self.fail('no-place', trouble)

    def refused(self):
        """Whether Corner refuses the files of this film. Preparing and verifying it stop there, so nothing about them
        can be said before that is repaired."""
        return any(f.level == 'fail' and repairs.BY_KEY.get(f.key) and repairs.BY_KEY[f.key].probe == 'wrapper'
                   for f in self.findings)

    def p_review(self):
        """The packet, the notes and the card. They only make sense for a movie whose evidence is current."""
        if self.done('approve') or not self.candidate_sha or self.refused() or any(
                f.level == 'fail' and f.key in ('production-stale', 'sidecar-stale', 'sidecar-missing')
                for f in self.findings):
            return
        from . import packet
        for key, message in packet.problems(self.layout, self.n, self.candidate_sha):
            self.fail(key, message)


    def run(self, probes=None, skip=()):
        wanted = [p for p in (probes or PROBES) if p not in skip]
        if self.layout.film(self.n).is_file():
            from .durable import complete
            try:
                complete(self.layout,self.n)
            except (OSError,ValueError,KeyError,CornerError) as exc:
                self.facts.update(stage='releasing',release_steps_ok=[])
                self.fail('delivery-incomplete',str(exc))
                return self
            self.facts.update(stage='released', release_steps_ok=[])
            return self
        if self.layout.number() != self.n:
            self.p_wrapper()
            if not self.findings:
                self.fail('episode-missing', f'{self.part_rel}/EPISODE.md does not identify Part {self.n}')
            return self
        self.p_state()
        self.checked.append('state')
        if self.facts.get('stage') == 'released':
            return self
        if not (self.root / self.part_rel).is_dir():
            self.fail('episode-missing', f'{self.part_rel}/ does not exist')
            return self
        if 'config' not in wanted and any(p in wanted for p in ('checker', 'reviews')):
            wanted.insert(0, 'config')
        if 'candidate' not in wanted:
            self._quiet_candidate()
        for name in wanted:
            if name == 'state':
                continue
            method = getattr(self, 'p_' + name.replace('-', '_'))
            try:
                method()
            except CornerError:
                raise
            except Exception as exc:
                self.fail('preflight-error', f'{name} probe crashed: {exc.__class__.__name__}: {exc}',
                          fixes=[], note='Run it again with CORNER_DEBUG=1 for the traceback.')
            self.checked.append(name)
        return self

    def _quiet_candidate(self):
        side = self.root / self.out_rel / 'candidate.sha256'
        if side.is_file():
            sha, _rel = sidecar_parts(side)
            if sha and SHA_RE.match(sha):
                self.sidecar_sha = sha

    def report(self):
        failures = [f for f in self.findings if f.level == 'fail']
        warnings = [f for f in self.findings if f.level == 'warn']
        return {
            'episode': self.n,
            'ok': not failures,
            'stage': self.facts.get('stage'),
            'next_step': self.facts.get('next_step'),
            'sha': self.sha(),
            'failures': len(failures),
            'warnings': len(warnings),
            'findings': [f.as_dict() for f in self.findings],
            'checked': self.checked,
            'notes': self.notes,
            'facts': self.facts,
        }


def run(cfg, root, n, sha=None, probes=None, skip=()):
    return Preflight(cfg, root, n, sha).run(probes, skip).report()


def leading(failures):
    """The failure behind the others. Nothing works while Corner refuses the film's own files. Nothing can be prepared
    while files that all films share are uncommitted, and after an approval it matters most what changed."""
    for known in ([e.key for e in repairs.CATALOGUE if e.probe == 'wrapper'], ('uncommitted-shared', 'changed-after-approval')):
        found = next((f for f in failures if f['key'] in known), None)
        if found:
            return found
    return failures[0]


def render(findings, budget):
    """Failure and warning lines with deduplicated fixes, at most budget lines. Of a stop only what to say first:
    the rest is the same for every failure of an approved film, and the caller says it once."""
    lines = []
    seen = set()
    for item in findings:
        if len(lines) >= budget:
            break
        level = 'FAIL' if item['level'] == 'fail' else 'WARN'
        lines.append(f"{level} {item['key']}: {item['message']}")
        for extra in item.get('detail', [])[:1]:
            if len(lines) < budget:
                lines.append(f'  {extra}')
        for fix in item.get('fixes', []):
            if fix in seen or len(lines) >= budget:
                continue
            seen.add(fix)
            lines.append(f'  fix: {fix}')
        for word in ('stop', 'note'):
            if item.get(word) and not item.get('fixes') and len(lines) < budget:
                said = item[word].split('. ')[0].rstrip('.') if word == 'stop' else item[word]
                lines.append(f'  {word}: {said}')
    return lines[:budget]
