"""Read-only release preflight: predict corner-release refusals before the approval gate.

Every probe mirrors a guard of corner-release (approve, promote, verify, pack, deliver)
using the release tool's own library, so a clean preflight means those guards pass for
the current bytes.  Nothing here writes to the project.
"""

import json
import re
from pathlib import Path

from . import releaselib, repairs
from .errors import CornerError
from .util import SHA_RE, sha256_file, sidecar_parts

SIDECAR_RE = re.compile(r'([0-9a-f]{64})  (.+)')
SCRIPT_TOKEN = re.compile(r'(?<![\w/.-])((?:part\d+/[\w./-]+\.(?:py|sh))|(?:part\d+/run)|(?:build_part\d+\.sh))(?![\w/.-])')
PROBES = ('state', 'lock', 'candidate', 'master', 'config', 'wrapper', 'engine', 'sources',
          'checker', 'reviews', 'pack', 'delivery', 'history', 'guide-draft')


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
        self.part_rel = f'part{self.n}'
        self.out_rel = f'out/part{self.n}'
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
        path = self.root / self.out_rel / 'release' / 'state.json'
        try:
            data = json.loads(path.read_text())
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def done(self, step):
        return step in self.ok_steps

    @property
    def promoted(self):
        return self.done('promote') or (self.root / self.part_rel / 'frozen').exists()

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
                          f'named SHA {self.named_sha[:12]}… does not match out/part{self.n}/candidate.sha256 ({current[:12]}…)')
        approved = self.approved_sha()
        if approved and current and approved != current:
            self.fail('approval-stale',
                      f'release state approved {approved[:12]} but the candidate is now {current[:12]}')

    def p_master(self):
        master = self.root / f'out/part{self.n}.mp4'
        if not master.exists():
            return
        actual = sha256_file(master)
        expected = self.approved_sha() if self.done('promote') else self.sha()
        if expected and actual != expected:
            self.fail('master-conflict',
                      f'out/part{self.n}.mp4 already exists with {actual[:12]}, not the approved {expected[:12]}')
        else:
            self.notes.append(f'master out/part{self.n}.mp4 present ({actual[:12]})')

    def p_config(self):
        try:
            self.rcfg = self.lib.load_config(self.project)
        except self.lib.errors.ReleaseError as exc:
            self.fail('config-toml', str(exc).splitlines()[0][:200])
            return
        if self.rcfg.get('_carried'):
            self.notes.append('release config carried ' + ', '.join(self.rcfg['_carried'])
                              + ' from ' + (self.rcfg.get('_carried_from') or 'an earlier episode'))
        elif self.rcfg.get('_sources'):
            self.notes.append('release config ' + ', '.join(
                Path(s).relative_to(self.root).as_posix() if Path(s).is_relative_to(self.root) else s
                for s in self.rcfg['_sources']))

    def _missing_scripts(self, commands):
        missing = []
        for command in commands:
            for token in command:
                for rel in SCRIPT_TOKEN.findall(str(token)):
                    if rel not in missing and not self.exists(rel):
                        missing.append(rel)
        return missing

    def p_wrapper(self):
        for rel, key in ((f'build_part{self.n}.sh', 'wrapper-missing'), (f'{self.part_rel}/run', 'run-missing')):
            if not self.exists(rel):
                self.fail(key, f'{rel} is missing')
        if self.rcfg is None:
            return
        commands = [[self.fill(t) for t in cmd] for cmd in self.rcfg['rebuild'].get('commands', [])]
        missing = [rel for rel in self._missing_scripts(commands)
                   if rel not in (f'build_part{self.n}.sh', f'{self.part_rel}/run')]
        if missing:
            self.fail('rebuild-missing', f'rebuild command names missing {", ".join(missing[:4])}',
                      detail=missing[4:8])

    def p_engine(self):
        frozen = self.root / self.part_rel / 'frozen'
        if frozen.exists():
            self._frozen_engine(frozen)
            return
        live = self.root / 'engine'
        if not live.is_dir():
            self.fail('engine-stale', 'the live engine/ directory is missing; promote seals it',
                      fixes=[], note='restore engine/ before the release')
            return
        cache = getattr(self.lib.paths, 'is_cache', is_bytecode)
        bytecode = sorted(p.relative_to(self.root).as_posix() for p in live.rglob('*')
                          if p.is_file() and cache(p.relative_to(live)))
        if bytecode:
            self.warn('engine-cache',
                      f'{len(bytecode)} bytecode files under engine/ (left out of the seal; something '
                      'ran python without -B): ' + ', '.join(bytecode[:2])
                      + (' …' if len(bytecode) > 2 else ''))
        try:
            tree = self.lib.paths.tree_hashes(live)
        except self.lib.errors.ReleaseError as exc:
            self.fail('engine-symlink', str(exc)[:200])
            return
        self.facts['engine_files'] = len(tree)
        record_path = self.root / self.out_rel / 'verification' / 'candidate-engine.json'
        if not record_path.is_file():
            if (self.root / self.out_rel / 'candidate.mp4').is_file():
                self.warn('engine-unrecorded',
                          f'{self.out_rel}/verification/candidate-engine.json is missing; '
                          'promote would seal engine/ unchecked')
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

    def _frozen_engine(self, frozen):
        manifest_path = frozen / 'manifest.json'
        engine = frozen / 'engine'
        if not engine.is_dir() or not manifest_path.is_file():
            self.fail('frozen-drift', f'{self.part_rel}/frozen exists without engine/ and manifest.json',
                      note='an interrupted or manual seal; stop and report')
            return
        try:
            recorded = json.loads(manifest_path.read_text())
            tree = self.lib.paths.tree_hashes(engine)
        except (OSError, ValueError, self.lib.errors.ReleaseError) as exc:
            self.fail('frozen-drift', f'cannot read the sealed engine: {exc}')
            return
        if tree != recorded:
            changed = sorted(k for k in set(tree) | set(recorded) if tree.get(k) != recorded.get(k))
            self.fail('frozen-drift', f'sealed engine does not match its manifest: {", ".join(changed[:3])}')
        every = {p.relative_to(engine).as_posix() for p in engine.rglob('*') if p.is_file()}
        extra = sorted(every - set(recorded))
        if extra:
            self.fail('frozen-extra',
                      f'{self.part_rel}/frozen/engine has {len(extra)} files outside manifest.json: '
                      + ', '.join(extra[:2]))
        writable = [p for p in [frozen, *frozen.rglob('*')] if p.stat().st_mode & 0o222]
        if writable:
            self.fail('frozen-writable', f'writable sealed files: {writable[0].relative_to(self.root)}'
                      + (f' and {len(writable) - 1} more' if len(writable) > 1 else ''))

    def p_sources(self):
        record_path = self.root / self.out_rel / 'source_hashes.json'
        if record_path.is_file() and not self.promoted:
            self.fail('sources-premature',
                      f'{self.out_rel}/source_hashes.json exists before promote; '
                      f'{self.part_rel}/run now switches to the frozen engine')
            return
        if record_path.is_file():
            try:
                recorded = self.lib.selection.recorded_sources(self.project) or {}
            except (OSError, ValueError, self.lib.errors.ReleaseError) as exc:
                self.fail('sources-drift', f'cannot read {self.out_rel}/source_hashes.json: {exc}')
                return
            changed = []
            for rel, digest in sorted(recorded.items()):
                path = self.root / rel
                if not path.is_file() or sha256_file(path) != digest:
                    changed.append(rel)
            self.facts['sources'] = len(recorded)
            if changed:
                self.fail('sources-drift',
                          f'{len(changed)} recorded source files changed since promote: '
                          + ', '.join(changed[:3]) + (' …' if len(changed) > 3 else ''))
            return
        try:
            identity = self.lib.selection.identity(self.project)
        except (OSError, ValueError, self.lib.errors.ReleaseError) as exc:
            self.fail('sources-unreadable', f'source inventory cannot be hashed: {exc}')
            return
        self.facts['sources'] = len(identity)

    def resolve_checker(self):
        """(path, None) or (None, Finding) exactly as Steps.checker() decides."""
        verify = self.rcfg['verify']
        local = self.fill(verify.get('checker') or '')
        shared = verify.get('checker_shared') or ''
        local_path = (self.root / local) if local else None
        shared_path = Path(shared) if shared else None
        chosen = local_path if local_path is not None and local_path.is_file() else None
        restore = (self.root / 'input-manifest.json').is_file()
        if shared_path is not None and shared_path.is_file() and not restore:
            if chosen is not None and sha256_file(chosen) != sha256_file(shared_path):
                fixes = repairs.fixes('checker-copies', self.values())
                note = repairs.BY_KEY['checker-copies'].notes
                if self.promoted:
                    fixes, note = [], 'set checker_shared = "" under [verify] in partN/release.toml'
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

    def p_pack(self):
        if self.rcfg is None:
            return
        pack = self.rcfg.get('pack') or {}
        for rel in [*pack.get('extra_sources', []), *pack.get('extra_dirs', [])]:
            rel = str(rel)
            try:
                self.lib.paths.safe_rel(rel)
            except self.lib.errors.ReleaseError:
                self.fail('pack-unpinned', f'unsafe [pack] path {rel!r}')
                continue
            if Path(rel).parts[0] in ('engine', 'shared'):
                self.fail('pack-unpinned', f'package would carry an unpinned tree: {rel}')
        missing = [str(rel) for rel in pack.get('extra_sources', []) if not self.exists(str(rel))]
        if missing and not self.done('pack'):
            self.fail('pack-missing', f'extra source {missing[0]} is missing'
                      + (f' (+{len(missing) - 1} more)' if len(missing) > 1 else ''),
                      detail=missing[1:4])
        archive = self.root / self.out_rel / f'Part-{self.n}-production.zip'
        if archive.exists() and not self.done('pack'):
            self.fail('package-exists', f'a package already exists at {archive.relative_to(self.root)}')

    def p_delivery(self):
        delivery = self.root / self.out_rel / 'delivery'
        if delivery.exists() and not self.done('deliver'):
            self.fail('delivery-exists', f'{self.out_rel}/delivery exists before deliver')

    def p_history(self):
        from .commands.status import expected_master_sha
        changed = []
        checked = 0
        for k in range(1, self.n):
            master = self.root / f'out/part{k}.mp4'
            if not master.is_file():
                continue
            expected, _source = expected_master_sha(self.root, k)
            if not expected or _source == 'candidate sidecar':
                continue
            checked += 1
            if sha256_file(master) != expected:
                changed.append(k)
        self.facts['history_checked'] = checked
        if changed:
            first = changed[0]
            self.fail('history-changed', f'earlier master out/part{first}.mp4 changed since its release'
                      + (f' (+{len(changed) - 1} more)' if len(changed) > 1 else ''),
                      fixes=[f'corner status {first}'])

    def p_guide_draft(self):
        if self.done('guides') or self.done('approve'):
            return
        if not (self.root / self.out_rel / 'candidate.mp4').is_file():
            return
        draft = self.root / self.out_rel / 'verification' / 'guide-draft.md'
        if not draft.is_file():
            self.warn('guide-draft-missing', f'{self.out_rel}/verification/guide-draft.md is missing '
                      '(Tier 1 writes it at each candidate)', fixes=[])


    def run(self, probes=None, skip=()):
        wanted = [p for p in (probes or PROBES) if p not in skip]
        self.p_state()
        self.checked.append('state')
        if self.facts.get('stage') == 'released':
            return self
        if not (self.root / self.part_rel).is_dir():
            self.fail('episode-missing', f'{self.part_rel}/ does not exist')
            return self
        if 'config' not in wanted and any(p in wanted for p in ('wrapper', 'checker', 'reviews', 'pack')):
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
