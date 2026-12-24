"""Ask GPT-6.3 Astra about local audio through an isolated Codex app-server.

The server runs in a throwaway CODEX_HOME. It borrows the current ChatGPT access
token in memory through chatgptAuthTokens, so the saved login is only read.
Every question gets a fresh ephemeral thread with no tools or inherited instructions.
"""

import argparse
import base64
import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AUTH_FILE = Path(os.environ.get('ASTRA_AUTH_FILE', '/root/.codex/auth.json'))
MODEL = 'gpt-6.3-astra'
INSTRUCTIONS = ('You evaluate audio recordings. Answer only from what you hear in the attached audio. '
                'If no audio reached you or you cannot hear it, say so plainly instead of guessing.')
DEVELOPER = 'There are no tools in this conversation. Reply directly with your answer.'
CONFIG = '''model = "gpt-6.3-astra"
check_for_update_on_startup = false

[history]
persistence = "none"

[analytics]
enabled = false

[feedback]
enabled = false
'''


def claims(token):
    part = token.split('.')[1]
    part += '=' * (-len(part) % 4)
    return json.loads(base64.urlsafe_b64decode(part))


def borrowed_tokens():
    saved = json.loads(AUTH_FILE.read_text())['tokens']
    plan = claims(saved['access_token']).get('https://api.openai.com/auth', {}).get('chatgpt_plan_type')
    return dict(accessToken=saved['access_token'], chatgptAccountId=saved['account_id'], chatgptPlanType=plan)


def clip(value, limit=400):
    if isinstance(value, str):
        return value if len(value) <= limit else value[:limit] + f'...<{len(value)} chars>'
    if isinstance(value, dict):
        return {key: clip(item, limit) for key, item in value.items()}
    if isinstance(value, list):
        return [clip(item, limit) for item in value]
    return value


class AppServer:
    def __init__(self):
        self.home = Path(tempfile.mkdtemp(prefix='astra-listen-'))
        self.work = self.home / 'work'
        self.work.mkdir()
        (self.home / 'config.toml').write_text(CONFIG)
        env = dict(PATH=os.environ['PATH'], HOME=str(self.home), CODEX_HOME=str(self.home), LANG='C.UTF-8')
        self.stderr = open(self.home / 'stderr.log', 'wb')
        self.proc = subprocess.Popen(['codex', 'app-server'], cwd=self.work, env=env, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=self.stderr)
        self.lock = threading.Lock()
        self.counter = 0
        self.pending = {}
        self.threads = {}
        self.events = []
        self.refreshes = 0
        threading.Thread(target=self.read, daemon=True).start()

    def send(self, message):
        with self.lock:
            self.proc.stdin.write((json.dumps(message) + '\n').encode())
            self.proc.stdin.flush()

    def read(self):
        for raw in self.proc.stdout:
            message = json.loads(raw)
            if 'method' in message and 'id' in message:
                self.serve(message)
            elif 'id' in message:
                box = self.pending.pop(message['id'], None)
                if box:
                    box.put(message)
            else:
                params = message.get('params') or {}
                target = self.threads.get(params.get('threadId'))
                if target:
                    target.put((time.monotonic(), message))
                else:
                    self.events.append(clip(message))

    def serve(self, message):
        if message['method'] == 'account/chatgptAuthTokens/refresh':
            self.refreshes += 1
            self.send(dict(id=message['id'], result=borrowed_tokens()))
        else:
            self.send(dict(id=message['id'], error=dict(code=-32601, message='not available to this client')))

    def request(self, method, params, timeout=120):
        with self.lock:
            self.counter += 1
            number = self.counter
        box = queue.Queue(1)
        self.pending[number] = box
        self.send(dict(id=number, method=method, params=params))
        try:
            reply = box.get(timeout=timeout)
        except queue.Empty:
            raise RuntimeError(f'{method} timed out after {timeout} s') from None
        if 'error' in reply:
            raise RuntimeError(f"{method} failed: {reply['error']}")
        return reply['result']

    def start(self):
        info = dict(name='audio_probe', title=None, version='0.1')
        self.request('initialize', dict(clientInfo=info, capabilities=dict(experimentalApi=True, requestAttestation=False)))
        self.send(dict(method='initialized'))
        login = self.request('account/login/start', dict(type='chatgptAuthTokens', **borrowed_tokens()))
        account = self.request('account/read', dict(refreshToken=False))
        plan = (account.get('account') or {}).get('planType')
        return dict(login=login.get('type'), plan=plan, requiresOpenaiAuth=account.get('requiresOpenaiAuth'))

    def limits(self):
        reply = self.request('account/rateLimits/read', None)
        out = {}
        for limit_id, snap in (reply.get('rateLimitsByLimitId') or {'default': reply.get('rateLimits')}).items():
            if not snap:
                continue
            out[limit_id] = {name: snap[name] and dict(usedPercent=snap[name]['usedPercent'],
                                                       windowMins=snap[name]['windowDurationMins'],
                                                       resetsAt=snap[name]['resetsAt'])
                             for name in ('primary', 'secondary')}
        return out

    def model(self):
        reply = self.request('model/list', dict(includeHidden=True))
        for row in reply.get('data', []):
            if row.get('model') == MODEL or row.get('id') == MODEL:
                return clip(row, 200)
        return None

    def ask(self, prompt, audio, schema=None, effort='medium', timeout=900):
        began = time.monotonic()
        params = dict(model=MODEL, ephemeral=True, isolatedDynamicTools=True, dynamicTools=[], environments=[],
                      baseInstructions=INSTRUCTIONS, developerInstructions=DEVELOPER, experimentalRawEvents=True)
        for attempt in range(5):
            try:
                started = self.request('thread/start', params)
                break
            except RuntimeError as exc:
                if 'retry starting the thread' not in str(exc) or attempt == 4:
                    raise
                time.sleep(0.5)
        thread = started['thread']['id']
        inbox = queue.Queue()
        self.threads[thread] = inbox
        items = [dict(type='text', text=prompt, text_elements=[])]
        items += [dict(type='localAudio', path=str(Path(path).resolve())) for path in audio]
        sent = time.monotonic()
        self.request('turn/start', dict(threadId=thread, input=items, effort=effort, outputSchema=schema))
        result = dict(thread=thread, isolated=started.get('isolatedDynamicTools'), text=None, first_delta_s=None,
                      warnings=[], errors=[], raw=[], usage=None, status=None, duration_ms=None, user_items=None)
        deadline = sent + timeout
        while True:
            try:
                stamp, message = inbox.get(timeout=max(1, deadline - time.monotonic()))
            except queue.Empty:
                result['status'] = 'timeout'
                break
            method, params = message['method'], message.get('params') or {}
            if method == 'item/agentMessage/delta' and result['first_delta_s'] is None:
                result['first_delta_s'] = round(stamp - sent, 2)
            elif method == 'item/completed':
                item = params.get('item') or {}
                if item.get('type') == 'agentMessage':
                    result['text'] = item.get('text')
                elif item.get('type') == 'userMessage':
                    result['user_items'] = clip(item.get('content'), 160)
            elif method == 'thread/tokenUsage/updated':
                result['usage'] = params['tokenUsage']['total']
            elif method == 'rawResponseItem/completed':
                result['raw'].append(clip(params.get('item'), 240))
            elif method in ('warning', 'guardianWarning', 'configWarning'):
                result['warnings'].append(clip(params, 600))
            elif method == 'error':
                result['errors'].append(clip(params, 1200))
            elif method == 'turn/completed':
                turn = params['turn']
                result['status'] = turn['status']
                result['duration_ms'] = turn.get('durationMs')
                if turn.get('error'):
                    result['errors'].append(clip(turn['error'], 1200))
                break
        self.threads.pop(thread, None)
        result['wall_s'] = round(time.monotonic() - began, 2)
        if result['text'] and schema:
            try:
                result['answer'] = json.loads(result['text'])
            except json.JSONDecodeError:
                result['answer'] = None
        return result

    def ask_many(self, jobs, parallel=1):
        with ThreadPoolExecutor(max_workers=parallel) as pool:
            return list(pool.map(lambda job: self.ask(**job), jobs))

    def close(self):
        try:
            self.proc.stdin.close()
            self.proc.terminate()
            self.proc.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            self.proc.kill()
        self.stderr.close()
        log = (self.home / 'stderr.log').read_text(errors='replace')
        shutil.rmtree(self.home, ignore_errors=True)
        return log


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--prompt', required=True)
    parser.add_argument('--audio', action='append', default=[])
    parser.add_argument('--schema', help='JSON Schema file for a structured answer')
    parser.add_argument('--effort', default='medium')
    parser.add_argument('--json', action='store_true', help='print the full record')
    args = parser.parse_args()
    schema = json.loads(Path(args.schema).read_text()) if args.schema else None
    server = AppServer()
    try:
        session = server.start()
        result = server.ask(args.prompt, args.audio, schema, args.effort)
    finally:
        log = server.close()
    if args.json:
        print(json.dumps(dict(session=session, **result), indent=1))
    else:
        print(result['text'] if result['text'] is not None else json.dumps(result['errors'] or result['status']))
    if result['status'] != 'completed':
        sys.stderr.write(log[-2000:])
        sys.exit(1)


if __name__ == '__main__':
    main()
