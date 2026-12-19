"""Read-only release preflight: predict corner-release refusals before the approval gate.

Every probe mirrors a guard of corner-release (approve, promote, verify, deliver)
using the release tool's own library, so a clean preflight means those guards pass for
the current bytes.  Nothing here writes to the project.
"""

from .config import Layout

import json
import re
from pathlib import Path

from . import releaselib, repairs
from .errors import CornerError
from .util import SHA_RE, sha256_file, sidecar_parts

SIDECAR_RE = re.compile(r'([0-9a-f]{64})  (.+)')
PROBES = ('state', 'lock', 'candidate', 'master', 'config', 'wrapper', 'engine',
          'checker', 'reviews', 'delivery', 'guide-draft', 'production')


class Finding:
    __slots__ = ('key', 'level', 'message', 'detail', 'fixes', 'note')

    def __init__(self, key, level, message, detail=None, fixes=None, note=None):
        self.key = key
        self.level = level
        self.message = message
        self.detail = [str(d) for d in (detail or [])]
        self.fixes = list(fixes or [])
        self.note = note

    def as_dict(self):
        out = {'key': self.key, 'level': self.level, 'message': self.message}
        if self.detail:
            out['detail'] = self.detail
        if self.fixes:
            out['fixes'] = self.fixes
        if self.note:
            out['note'] = self.note
        return out


def is_bytecode(rel):
    parts = Path(str(rel)).parts
    return '__pycache__' in parts or str(rel).endswith(('.pyc', '.pyo'))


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


    def _read_state(self):
        path = self.layout.release / 'state.json'
        try:
            data = json.loads(path.read_text())
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def done(self, step):
        return step in self.ok_steps

    @property
    def promoted(self):
        return self.done('promote')

    def approved_sha(self):
        record = (self.state.get('steps') or {}).get('approve') or {}
        value = str(record.get('approved_sha256') or '').lower()
        return value if SHA_RE.match(value) else None

    def sha(self):
        return self.named_sha or self.approved_sha() or self.sidecar_sha or self.candidate_sha

    def values(self):
        return repairs.values(self.n, self.sha(), self.root, self.cfg['project']['venv_python'])

    def add(self, key, level, message, detail=None, fixes=None, note=None):
        if fixes is None:
            fixes = repairs.fixes(key, self.values())
        if note is None and key in repairs.BY_KEY:
            note = repairs.fill(repairs.BY_KEY[key].notes, self.values()) or None
        self.findings.append(Finding(key, level, message, detail, fixes, note))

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
        from .runner import _holder_pid, _lock_held
        lock = Path(self.cfg['limits']['lock_dir']) / f'part{self.n}.lock'
        if lock.is_file() and _lock_held(lock):
            holder = _holder_pid(lock)
            self.warn('release-locked',
                      f'episode lock is held by pid {holder or "?"} (a job or release is running)')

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
                      f'candidate.sha256 is not "<64 hex>  {expected_name}": {shown}',
                      fixes=None if same else repairs.fixes('sidecar-stale', self.values()),
                      note=None if same else 'the recorded hash is not these bytes; rebuild the candidate')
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
                          f'named SHA {self.named_sha[:12]}… does not match next/candidate.sha256 ({current[:12]}…)')
        approved = self.approved_sha()
        if approved and current and approved != current:
            self.fail('approval-stale',
                      f'release state approved {approved[:12]} but the candidate is now {current[:12]}')
        if self.layout.card.exists():
            self._direction()

    def _direction(self):
        """Check the existing receipts without executing episode code or writing files."""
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
            report = json.loads(checked(f'{self.part_rel}/checks/render.json').read_bytes())
            match(f'{self.part_rel}/direction.json', prepared['direction'])
            match(f'{self.part_rel}/audio/mix.wav', prepared['mix'])
            for stem in ('dialogue','atmosphere','foley','music','premix'):
                match(f'{self.part_rel}/audio/{stem}.wav', prepared['stems'][stem])
            if (report['movie'] != self.candidate_sha or report['direction'] != prepared['direction']
                    or report['audio'] != prepared['mix']):
                raise ValueError('render predates the current edit or mix')
            # Inspect the recorded facts without importing code from the episode.
            count = json.loads(checked(f'{self.part_rel}/shots.json').read_bytes())['frames']
            pipeline = report.get('pipeline')
            if (not isinstance(pipeline, dict) or pipeline.get('renderer') != 'engine/movie.py@1'
                    or pipeline.get('encodedFrames') != count
                    or pipeline.get('meshWorkers') != min(3, count)
                    or pipeline.get('readbacks') != min(3, count)
                    or pipeline.get('encoderThread') is not True or pipeline.get('workerFallback') is not None):
                raise ValueError('missing or incomplete movie pipeline evidence')
            for name, sha in receipt['inputs'].items():
                match(name, sha)
            for name in receipt['saved']:
                sha = receipt['inputs'][name]
                match(f'{self.part_rel}/checks/direction-inputs/{sha}', sha)
            for name, sha in receipt['outputs'].items():
                match(f'{self.part_rel}/' + name, sha)
        except (ValueError, OSError, KeyError, AttributeError, TypeError) as exc:
            self.fail('direction-stale', f'candidate directions need attention: {exc}',
                      fixes=[f'corner build {self.n} prep', f'corner verify {self.n} --only standard,episode',
                             f'corner build {self.n} candidate', f'corner verify {self.n}'])

    def p_production(self):
        if self.candidate_sha:
            from .production import proof
            try:
                proof(self.root)
            except CornerError as exc:
                self.fail('production-stale', str(exc), fixes=[f'corner verify {self.n}'])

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
        for rel, key in ((f'{self.part_rel}/build.sh', 'wrapper-missing'), (f'{self.part_rel}/run', 'run-missing')):
            if not self.exists(rel):
                self.fail(key, f'{rel} is missing')

    def p_engine(self):
        live = self.root / 'engine'
        if not live.is_dir():
            self.fail('engine-stale', 'the live engine/ directory is missing',
                      fixes=[], note='restore engine/ before the release')
            return
        cache = getattr(self.lib.paths, 'is_cache', is_bytecode)
        bytecode = sorted(p.relative_to(self.root).as_posix() for p in live.rglob('*')
                          if p.is_file() and cache(p.relative_to(live)))
        if bytecode:
            self.warn('engine-cache',
                      f'{len(bytecode)} bytecode files under engine/ (ignored for engine comparison; something '
                      'ran python without -B): ' + ', '.join(bytecode[:2])
                      + (' …' if len(bytecode) > 2 else ''))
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
            self.fail('engine-stale', f'candidate-engine.json is unreadable: {exc}',
                      fixes=repairs.fixes('engine-unrecorded', self.values()))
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
                      f'{len(changed)} engine source files changed after the candidate: ' + ', '.join(labels),
                      fixes=[repairs.fill('cd {root} && git status --short -- engine', self.values()),
                             repairs.fill('corner build {n} candidate', self.values())],
                      note='revert an accidental edit; an intended one needs a new candidate and approval')

    def resolve_checker(self):
        """(path, None) or (None, Finding) exactly as Steps.checker() decides."""
        verify = self.rcfg['verify']
        local = self.fill(verify.get('checker') or '')
        shared = verify.get('checker_shared') or ''
        local_path = (self.root / local) if local else None
        shared_path = Path(shared) if shared else None
        chosen = local_path if local_path is not None and local_path.is_file() else None
        if shared_path is not None and shared_path.is_file():
            if chosen is not None and sha256_file(chosen) != sha256_file(shared_path):
                fixes = repairs.fixes('checker-copies', self.values())
                note = repairs.BY_KEY['checker-copies'].notes
                if self.promoted:
                    fixes, note = [], 'set checker_shared = "" under [verify] in next/release.toml'
                return None, Finding('checker-copies', 'fail',
                                     f'two different video_check copies: {local} and {shared}',
                                     fixes=fixes, note=note)
            chosen = shared_path
        if chosen is None:
            return None, Finding('checker-missing', 'fail', 'no video_check.py found for the release',
                                 fixes=repairs.fixes('checker-missing', self.values()))
        return str(chosen), None

    def p_checker(self):
        if self.rcfg is None:
            return
        path, finding = self.resolve_checker()
        if finding is not None:
            self.findings.append(finding)
        else:
            self.facts['checker'] = path
        for key in ('video_check', 'video_check_deep'):
            tokens = [self.fill(t, checker='{checker}') for t in self.rcfg['verify'].get(key, [])]
            if tokens and self.part_rel not in tokens:
                self.fail('checker-args', f'[verify] {key} gives video_check no "{self.part_rel}" argument',
                          detail=[' '.join(tokens)[:160]])
                break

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

    def p_guide_draft(self):
        if self.done('guides') or self.done('approve'):
            return
        if not (self.root / self.out_rel / 'candidate.mp4').is_file():
            return
        from .durable import editorial
        try:
            editorial(self.layout)
        except (ValueError, OSError, CornerError) as exc:
            self.fail('guide-draft-missing', str(exc), fixes=[])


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
            self.fail('episode-missing', f'{self.part_rel}/EPISODE.md does not identify Part {self.n}')
            return self
        self.p_state()
        self.checked.append('state')
        if self.facts.get('stage') == 'released':
            return self
        if not (self.root / self.part_rel).is_dir():
            self.fail('episode-missing', f'{self.part_rel}/ does not exist')
            return self
        if 'config' not in wanted and any(p in wanted for p in ('wrapper', 'checker', 'reviews')):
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
                          fixes=[], note='rerun with CORNER_DEBUG=1 for the traceback')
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


def render(findings, budget):
    """Failure and warning lines with deduplicated fixes, at most budget lines."""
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
        note = item.get('note')
        if note and not item.get('fixes') and len(lines) < budget:
            lines.append(f'  note: {note}')
    return lines[:budget]
