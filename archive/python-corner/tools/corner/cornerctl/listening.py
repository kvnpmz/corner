"""Put questions about audio to GPT-6.3 Astra through Codex app-server.

Codex signs in with the owner's ChatGPT login. A throwaway home links to that login,
and nothing here opens it. Every question gets its own short-lived thread without tools.

Asking sends sound to OpenAI, so only Corner's own recordings may go, each request says so
before anything leaves, and nothing but an explicit command asks.
"""

import fcntl
import hashlib
import io
import json
import os
import queue
import random
import re
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import wave
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from pathlib import Path

from .errors import EnvError, RefusedError, UsageError
from .util import iso_utc

MODEL = 'gpt-6.3-astra'
EFFORTS = ('low', 'medium', 'high')
RATE = 24000
SHORTEST, LONGEST = .1, 180
TAKES = 'ABCDEF'
SEATS = 3
STARTUP = 45
KEPT = ('at', 'seconds', 'waits', 'input_tokens', 'output_tokens')
PREFIX = 'corner-listen-'
AGAIN = 'rerun the same command, finished answers are kept'
ADVICE = 'Advice from a model that hears one mono channel, not a check. '
ALONE = ADVICE + 'Context can hide a damaged sound in a single recording, so compare it with a good take.'
COMPARED = ADVICE + 'It can miss a subtle fault the question does not name.'
SAME, UNSURE = 'no audible difference', 'cannot tell'
ORDINALS = 'first second third fourth fifth sixth'.split()
NUMBERED = re.compile(rf"\b(?:the ({'|'.join(ORDINALS)}) (?:recording|take|clip|version|file|audio)"
                      r"|(?:recording|take|clip|version|audio) #?([1-6]))\b", re.I)
INSTRUCTIONS = ('You evaluate audio recordings. Answer only from what you hear in the attached audio. '
                'If no audio reached you or you cannot hear it, say so plainly instead of guessing.')
DEVELOPER = 'There are no tools in this conversation. Reply directly with your answer.'
CONFIG = '''cli_auth_credentials_store = "file"
check_for_update_on_startup = false

[history]
persistence = "none"

[analytics]
enabled = false

[features]
plugins = false
'''


def origin(path, root):
    """'corner' for sound Corner is known to have made, 'elsewhere' for reference media, None when a path cannot say."""
    path, root = Path(path).resolve(), Path(root).resolve()
    from .contracts import workspace
    base = root.parent if path.is_relative_to(root.parent) else workspace(root)
    parts = path.relative_to(base).parts if path.is_relative_to(base) else path.parts
    if any('reference' in part.lower() or part.lower() in ('ref', 'refs', 'downloads') for part in parts[:-1]):
        return 'elsewhere'
    if 'reference' in path.stem.lower() or 'ref' in re.split(r'[\W_]+', path.stem.lower()):
        return None
    if path.is_relative_to(root):
        made = path.relative_to(root).parts
        known = (made[:1] == ('films',) or made[:2] == ('library', 'vo')
                 or made[:1] == ('episodes',) and len(made) > 2 and made[2] != 'media')
    else:
        known = (parts[:2] == ('archive', 'corner') and len(parts) > 3 and re.fullmatch(r'part\d+', parts[2])
                 and parts[3] != 'media')
    return 'corner' if known else None


class Clip:
    """Decoded samples of one recording. A renamed or rewrapped copy has the same digest.

    room adds that many seconds on both sides with soft edges, so a cut does not sound like a fault.
    """

    def __init__(self, source, bases=(Path(),), room=0):
        window = re.fullmatch(r'(.+)@(\d+(?:\.\d+)?):(\d+(?:\.\d+)?)', source)
        self.source = source
        name, start, end = window.groups() if window else (source, 0, LONGEST + 1)
        found = [p for p in (base / Path(name).expanduser() for base in bases) if p.is_file()]
        if not found:
            raise UsageError(f'no file {name}')
        path, start, end = found[0].resolve(), float(start), float(end)
        if end <= start:
            raise UsageError(f'{source} needs @START:END in seconds')
        self.path, self.start, self.end = path, start, end if window else None
        lead = min(start, room)
        start, end = start - lead, min(end, start + LONGEST + 1) + room
        trim = f'atrim=start={start}:end={end},asetpts=PTS-STARTPTS'
        if lead > .01:
            trim += f',afade=t=in:d={min(.1, lead):.3f}'
        if room:
            trim += f',afade=t=out:st={end - start - .1:.3f}:d=0.1'
        proc = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(path), '-map', '0:a:0', '-ac', '1',
                               '-af', trim, '-ar', str(RATE), '-f', 's16le', '-'], capture_output=True, timeout=120)
        self.pcm = proc.stdout
        self.seconds = len(self.pcm) / 2 / RATE
        if proc.returncode or self.seconds < SHORTEST:
            reason = proc.stderr.decode(errors='replace').strip().splitlines()
            raise UsageError(f'no usable audio in {source}' + (f' ({reason[0][:120]})' if reason else ''))
        if self.seconds > LONGEST:
            raise UsageError(f'{source} is longer than {LONGEST} s, add @START:END in seconds')
        self.sha256 = hashlib.sha256(self.pcm).hexdigest()

    def wav(self):
        out = io.BytesIO()
        with wave.open(out, 'wb') as handle:
            handle.setparams((1, 2, RATE, 0, 'NONE', ''))
            handle.writeframes(self.pcm)
        return out.getvalue()


class Home:
    """A throwaway Codex home with nothing of the owner's in reach except the linked login."""

    def __init__(self, cfg):
        self.codex = shutil.which(cfg['listen']['codex'])
        if not self.codex:
            raise EnvError('needs the Codex CLI')
        login = Path(cfg['listen']['login']).resolve()
        if not login.is_file():
            raise EnvError('Codex is not signed in', next_hint='codex login')
        sweep()
        self.folder = Path(tempfile.mkdtemp(prefix=PREFIX))
        self.path = self.folder / 'home'
        self.path.mkdir()
        (self.path / 'auth.json').symlink_to(login)
        (self.path / 'config.toml').write_text(CONFIG)
        self.env = dict(PATH=os.environ.get('PATH', os.defpath), LANG='C.UTF-8', HOME=str(self.folder),
                        CODEX_HOME=str(self.path))

    def clear(self):
        (self.path / 'auth.json').unlink(missing_ok=True)
        shutil.rmtree(self.folder, ignore_errors=True)


def signed_in(cfg):
    """What Codex says about its sign-in, for corner doctor."""
    try:
        home = Home(cfg)
    except EnvError as exc:
        return str(exc)
    try:
        proc = subprocess.run([home.codex, 'login', 'status'], env=home.env, cwd=home.path, capture_output=True,
                              text=True, timeout=15, stdin=subprocess.DEVNULL)
        lines = [line for line in (proc.stdout + proc.stderr).splitlines() if 'ogged in' in line]
        return lines[-1][:60] if lines else 'sign-in unknown'
    except (OSError, subprocess.SubprocessError) as exc:
        return str(exc)[:60]
    finally:
        home.clear()


class Server:
    """One app-server process, ready to answer once entered."""

    def __init__(self, cfg, until):
        self.deadline = until
        self.until = min(until, time.monotonic() + STARTUP)
        self.lock = threading.Lock()
        self.count, self.boxes, self.inboxes, self.week = 0, {}, {}, None
        self.closed = self.ended = False
        self.home = Home(cfg)
        try:
            self.proc = subprocess.Popen([self.home.codex, 'app-server'], cwd=self.home.path, env=self.home.env,
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                         start_new_session=True)
        except OSError as exc:
            self.home.clear()
            raise EnvError(f'Codex did not start: {exc}') from None
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()

    def __enter__(self):
        try:
            self.call('initialize', dict(clientInfo=dict(name='corner_listen', title='Corner listen', version='1'),
                                         capabilities=dict(experimentalApi=True)))
            self._send(dict(method='initialized'))
            account = self.call('account/read', dict(refreshToken=False)).get('account') or {}
            if account.get('type') != 'chatgpt':
                raise EnvError('listening uses the ChatGPT sign-in only, and Codex is not signed in with it',
                               next_hint='codex login')
            models = self.call('model/list', dict(includeHidden=True)).get('data', [])
            if not any(m.get('model') == MODEL and 'audio' in m.get('inputModalities', ()) for m in models):
                raise EnvError(f'this sign-in does not offer {MODEL} with audio')
        except BaseException:
            self.close()
            raise
        self.until = self.deadline
        return self

    def __exit__(self, *_):
        self.close()

    def close(self):
        """Closing stdin ends the server. The process group is stopped if that takes too long."""
        with self.lock:
            if self.closed:
                return
            self.closed = True
        try:
            self.proc.stdin.close()
        except OSError:
            pass
        for sig in (None, signal.SIGTERM, signal.SIGKILL):
            try:
                if sig:
                    os.killpg(self.proc.pid, sig)
                self.proc.wait(timeout=2)
                break
            except (subprocess.TimeoutExpired, ProcessLookupError):
                continue
        self._wake()
        self.reader.join(timeout=2)
        self.home.clear()

    def _wake(self):
        for box in [*self.boxes.values(), *self.inboxes.values()]:
            box.put(None)

    def _send(self, message):
        try:
            with self.lock:
                self.proc.stdin.write((json.dumps(message) + '\n').encode())
                self.proc.stdin.flush()
        except (OSError, ValueError):
            raise EnvError('Codex app-server stopped', next_hint=AGAIN) from None

    def _read(self):
        """Hand each message to whoever waits for it. However this ends, nobody is left waiting."""
        try:
            for raw in self.proc.stdout:
                try:
                    message = json.loads(raw)
                except ValueError:
                    continue
                params = message.get('params') or {}
                if 'method' in message and 'id' in message:
                    self._send(dict(id=message['id'], error=dict(code=-32601, message='not available')))
                elif 'id' in message:
                    box = self.boxes.pop(message['id'], None)
                    if box:
                        box.put(message)
                elif message.get('method') == 'account/rateLimits/updated':
                    self._meter(params.get('rateLimits'))
                elif params.get('threadId') in self.inboxes:
                    self.inboxes[params['threadId']].put(message)
        except EnvError:
            pass
        finally:
            self.ended = True
            self._wake()
            self.proc.stdout.close()

    def _meter(self, limits):
        """Share of the weekly ChatGPT allowance already used, which every Codex film draws on too."""
        for window in ((limits or {}).get('primary'), (limits or {}).get('secondary')):
            if window and window.get('windowDurationMins') == 10080:
                self.week = window.get('usedPercent', self.week)

    def _take(self, box):
        try:
            message = box.get(timeout=max(.01, self.until - time.monotonic()))
        except queue.Empty:
            raise EnvError('no answer from Codex in time', next_hint=AGAIN) from None
        if message is None:
            raise EnvError('Codex app-server stopped', next_hint=AGAIN)
        return message

    def call(self, method, params):
        for attempt in range(1, 9):
            with self.lock:
                self.count += 1
                number = self.count
                box = self.boxes[number] = queue.Queue()
            if self.ended:
                raise EnvError('Codex app-server stopped', next_hint=AGAIN)
            self._send(dict(id=number, method=method, params=params))
            reply = self._take(box)
            if 'error' not in reply:
                return reply['result']
            error = reply['error']
            if error.get('code') != -32001 and 'retry starting the thread' not in str(error.get('message')):
                break
            time.sleep(random.uniform(.2, .4) * attempt)
        raise EnvError(f"Codex refused {method}: {str(error.get('message'))[:200]}",
                       next_hint='check the connection and corner doctor, then ' + AGAIN)

    def ask(self, prompt, clips, schema, effort):
        began = time.monotonic()
        thread = self.call('thread/start', dict(
            model=MODEL, ephemeral=True, isolatedDynamicTools=True, dynamicTools=[], environments=[],
            baseInstructions=INSTRUCTIONS, developerInstructions=DEVELOPER))['thread']['id']
        inbox = self.inboxes[thread] = queue.Queue()
        items = [dict(type='text', text=prompt, text_elements=[])]
        for clip in clips:
            path = self.home.folder / f'{secrets.token_hex(5)}.wav'
            path.write_bytes(clip.wav())
            items.append(dict(type='localAudio', path=str(path)))
        self.call('turn/start', dict(threadId=thread, input=items, effort=effort, outputSchema=schema))
        text, usage, waits, problem = None, {}, 0, None
        while True:
            message = self._take(inbox)
            method, params = message['method'], message.get('params') or {}
            if method == 'item/completed' and (params.get('item') or {}).get('type') == 'agentMessage':
                text = params['item'].get('text')
            elif method == 'thread/tokenUsage/updated':
                usage = (params.get('tokenUsage') or {}).get('total') or usage
            elif method == 'error':
                problem = params.get('error')
                waits += bool(params.get('willRetry'))
            elif method == 'turn/completed':
                break
        del self.inboxes[thread]
        turn = params['turn']
        if turn['status'] != 'completed' or text is None:
            raise explain(turn.get('error') or problem or {})
        try:
            answer = json.loads(text)
        except ValueError:
            answer = None
        if not isinstance(answer, dict) or not set(schema['required']) <= set(answer):
            raise EnvError('Codex returned an unreadable answer', next_hint=AGAIN)
        return dict(answer=answer, seconds=round(time.monotonic() - began, 1), waits=waits,
                    input_tokens=usage.get('inputTokens', 0), output_tokens=usage.get('outputTokens', 0))


def explain(error):
    """Turn a failed turn into a message and a next step."""
    info = error.get('codexErrorInfo')
    kind = info if isinstance(info, str) else next(iter(info), '') if isinstance(info, dict) else ''
    message = str(error.get('message') or kind or 'no reason given').splitlines()[0][:200]
    if kind == 'unauthorized':
        return EnvError(f'the ChatGPT sign-in no longer works: {message}', next_hint='codex login')
    if kind == 'usageLimitExceeded':
        return EnvError(f'the ChatGPT usage limit is reached: {message}', next_hint=AGAIN)
    return EnvError(f'Codex could not answer: {message}', next_hint=AGAIN)


def sweep():
    """Remove folders a killed run left behind. No run lasts an hour."""
    for folder in Path(tempfile.gettempdir()).glob(PREFIX + '*'):
        try:
            if time.time() - folder.stat().st_mtime > 3600 and not folder.is_symlink():
                shutil.rmtree(folder, ignore_errors=True)
        except OSError:
            continue


@contextmanager
def seat(folder, until, stop):
    """Hold one of the places shared by every agent on this machine."""
    folder.mkdir(parents=True, exist_ok=True)
    while True:
        for i in range(SEATS):
            fd = os.open(folder / f'listen-{i}.lock', os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o644)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                os.close(fd)
                continue
            try:
                yield
            finally:
                os.close(fd)
            return
        if stop.wait(random.uniform(.1, .3)) or time.monotonic() > until:
            raise EnvError('other listening questions are still running', next_hint=AGAIN)


@contextmanager
def interruptible():
    """Ctrl-C and SIGTERM close the server and keep the finished answers."""
    signals = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)

    def stop(*_):
        for number in signals:
            signal.signal(number, signal.SIG_IGN)
        raise EnvError('interrupted', next_hint=AGAIN)

    before = {n: signal.getsignal(n) for n in signals}
    signals = [n for n in signals if before[n] is not signal.SIG_IGN]
    for number in signals:
        signal.signal(number, stop)
    try:
        yield
    finally:
        for number in signals:
            signal.signal(number, before[number])


class Question:
    """One prompt with its recordings in one order. Unchanged settings and samples give the same key."""

    def __init__(self, prompt, clips, order, heard, choices, effort):
        fields = dict(arrived=dict(type='boolean', description='Whether the attached audio reached you.'),
                      heard=dict(type='string', description=heard))
        if choices:
            fields['choice'] = dict(type='string', enum=choices)
        self.prompt, self.clips, self.order, self.effort = prompt, clips, order, effort
        self.schema = dict(type='object', additionalProperties=False, required=list(fields), properties=fields)
        settings = [MODEL, effort, INSTRUCTIONS, DEVELOPER, prompt, self.schema, [c.sha256 for c in clips]]
        self.key = hashlib.sha256(json.dumps(settings).encode()).hexdigest()


class Enquiry:
    """What an agent asked, expanded so that position and option order cannot decide the answer."""

    def __init__(self, ask, clips, choices=None, effort='medium'):
        self.ask, self.clips, self.effort = ' '.join(ask.split()), clips, effort
        self.takes = dict(zip(TAKES, clips))
        if not self.ask:
            raise UsageError('--ask needs a question')
        if len(clips) > len(TAKES) or sum(c.seconds for c in clips) > LONGEST:
            raise UsageError(f'compare up to {len(TAKES)} recordings and {LONGEST} s in total')
        if choices is not None and (len(clips) > 1 or len(set(choices)) < 2):
            raise UsageError('--choices takes two or more answers about one recording')
        distinct = len({c.sha256 for c in clips})
        self.identical = len(clips) > 1 and distinct == 1
        if 1 < distinct < len(clips):
            raise UsageError('some of these recordings are the same audio, list each take once')
        point = 'What you hear at the point the question is about, {}in one short sentence.'
        self.questions = []
        if self.identical:
            return
        if len(clips) == 1:
            if choices:
                for options in (choices, choices[::-1]):
                    self._add(self.ask + ' Choose from ' + ' or '.join(f'"{c}"' for c in options) + '.', 'A',
                              point.format(''), [*options, UNSURE])
            else:
                self._add(self.ask, 'A', 'Your answer, as short as the question allows.')
            return
        ring = sorted(self.takes, key=lambda name: self.takes[name].sha256)
        labels = [f'Audio #{i + 1}' for i in range(len(clips))]
        which = re.search(r'\bwhich\b', self.ask, re.I)
        ask, named = self._lettered()
        for i in range(len(ring)):
            order = ''.join(ring[i:] + ring[:i])
            names = ''.join(f'{label} is take {name}. ' for label, name in zip(labels, order)) if named else ''
            self._add(f"{' and '.join(labels) if len(labels) == 2 else ', '.join(labels)} are separate recordings. "
                      + names + ask, order,
                      point.format('recording by recording, ') if which else
                      'Your answer, as short as the question allows, naming recordings by number.',
                      [*labels, SAME] if which else None)

    def _lettered(self):
        """Recordings change places, so “the second take” becomes “take B”. Quoted speech stays as it is.

        Also says whether the question names a take, in which case the model needs to know which is which.
        """
        def letter(match):
            number = ORDINALS.index(match[1].lower()) if match[1] else int(match[2]) - 1
            return f'take {TAKES[number]}' if number < len(self.clips) else match[0]

        parts = re.split(r'("[^"]*"|“[^”]*”)', self.ask)
        parts[::2] = [NUMBERED.sub(letter, part) for part in parts[::2]]
        return ''.join(parts), re.search(rf"\b[{''.join(self.takes)}]\b", ' '.join(parts[::2]))

    def _add(self, prompt, order, heard, choices=None):
        self.questions.append(Question(prompt, [self.takes[n] for n in order], order, heard, choices, self.effort))

    def report(self, records):
        """Name takes by letter. A verdict needs the same answer every time it was asked."""
        def local(text, order):
            text = re.sub(r'Audio #(\d+)', lambda m: order[int(m[1]) - 1:int(m[1])] or m[0], text)
            return re.sub(rf'\b([{TAKES}]) \((?:take )?\1\)', r'\1', text)

        rows = [dict(order=q.order, heard=local(r['answer']['heard'], q.order),
                     choice=local(r['answer'].get('choice') or '', q.order) or None,
                     **{k: r[k] for k in ('reused', *KEPT)})
                for q, r in zip(self.questions, records)]
        tally = dict(Counter(r['choice'] for r in rows if r['choice']).most_common())
        verdict = 'identical samples' if self.identical else next(iter(tally)) if len(tally) == 1 else None
        return dict(question=self.ask, model=MODEL, effort=self.effort, verdict=verdict, tally=tally, answers=rows,
                    takes=[dict(id=k, source=c.source, seconds=round(c.seconds, 3), sha256=c.sha256)
                           for k, c in self.takes.items()])


class Listener:
    """Answer enquiries, reusing saved answers when the samples and settings are unchanged."""

    def __init__(self, cfg, fresh=False, wait=240, ours=False):
        self.cfg, self.ours = cfg, ours
        self.locks = Path(cfg['limits']['lock_dir'])
        self.store = Path(cfg['listen']['store'])
        self.fresh = fresh
        self.until = time.monotonic() + wait
        self.week = None
        self.asked = self.reused = self.tokens = self.sent = 0

    def fields(self):
        """Extra RESULT fields: what this command sent and used and how full the shared allowance is."""
        used = [('asked', self.asked), ('reused', self.reused), ('sent', f'{self.sent:.1f}s'), ('tokens', self.tokens)]
        return used + ([('week', f'{self.week}%')] if self.week is not None else [])

    def _saved(self, question):
        try:
            record = json.loads((self.store / f'{question.key}.json').read_bytes())
            whole = set(KEPT) <= set(record) and set(question.schema['required']) <= set(record['answer'])
            return dict(record, reused=True) if whole and record['answer']['arrived'] else None
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def _save(self, question, record):
        try:
            self.store.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=self.store) as folder:
                stage = Path(folder) / 'answer'
                stage.write_text(json.dumps(record) + '\n')
                os.replace(stage, self.store / f'{question.key}.json')
        except OSError:
            pass

    def _permit(self, clips):
        """Only Corner's own sound may leave this computer. A path that cannot say needs somebody's word."""
        for clip in clips:
            made = origin(clip.path, self.cfg['project']['root'])
            if made == 'elsewhere':
                raise RefusedError(f'{clip.path} is reference media from elsewhere, and that stays on this computer')
            if made is None and not self.ours:
                raise RefusedError(f'nothing shows that Corner made {clip.path}, and listening sends it to OpenAI. '
                                   'Add --ours if Corner made it. Anybody else\'s sound stays on this computer')

    def ask(self, *enquiries):
        """One report per enquiry. A failure still keeps every answer that had arrived."""
        self._permit([clip for e in enquiries for clip in e.clips])
        questions = {q.key: q for e in enquiries for q in e.questions}
        records = {} if self.fresh else {k: r for k, q in questions.items() if (r := self._saved(q))}
        self.reused += len(records)
        todo = [q for k, q in questions.items() if k not in records]
        if todo:
            try:
                with interruptible():
                    records.update(self._run(todo))
            except (KeyError, TypeError, AttributeError) as exc:
                raise EnvError(f'Codex answered in an unexpected form ({type(exc).__name__}: {exc})',
                               next_hint='go on without listening and tell the owner which Codex version this is') from exc
        return [e.report([records[q.key] for q in e.questions]) for e in enquiries]

    def _run(self, todo):
        stop = threading.Event()
        self.sent = sum({c.sha256: c.seconds for q in todo for c in q.clips}.values())
        count = f'{len(todo)} question' + 's' * (len(todo) > 1)
        print(f'Sending {self.sent:.1f} s of sound and {count} to OpenAI ({MODEL})', file=sys.stderr, flush=True)

        def one(question):
            with seat(self.locks, self.until, stop):
                if stop.is_set():
                    raise EnvError('stopped', next_hint=AGAIN)
                record = server.ask(question.prompt, question.clips, question.schema, question.effort)
            if not record['answer'].get('arrived'):
                raise EnvError(f'the audio did not reach {MODEL}', next_hint=AGAIN)
            record.update(prompt=question.prompt, model=MODEL, effort=question.effort, at=iso_utc(),
                          clips=[dict(sha256=c.sha256, seconds=round(c.seconds, 3)) for c in question.clips])
            self._save(question, record)
            return dict(record, reused=False)

        with Server(self.cfg, self.until) as server:
            pool = ThreadPoolExecutor(SEATS)
            jobs = {pool.submit(one, q): q.key for q in todo}
            try:
                records = {jobs[job]: job.result() for job in as_completed(jobs)}
            finally:
                stop.set()
                server.close()
                pool.shutdown(cancel_futures=True)
        self.week = server.week
        self.asked += len(records)
        self.tokens += sum(r['input_tokens'] + r['output_tokens'] for r in records.values())
        return records
