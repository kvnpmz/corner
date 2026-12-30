"""Manual ACP transport probe. Isolate credentials and stop at a local dummy provider.

Run with the workspace venv. Only a synthetic tone is sent to the adapters.
A pass through transport says nothing about a particular model's hearing.
"""

import base64
import io
import json
import math
import os
import select
import struct
import subprocess
import tempfile
import threading
import time
import wave
from http.server import BaseHTTPRequestHandler, HTTPServer


def tone():
    data = io.BytesIO()
    with wave.open(data, 'wb') as wav:
        wav.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
        for i in range(6400):
            wav.writeframesraw(struct.pack('<h', int(4096 * math.sin(i * 770 * math.tau / 16000))))
    return base64.b64encode(data.getvalue()).decode()


def rpc(child, number, method, **params):
    request = dict(jsonrpc='2.0', id=number, method=method, params=params)
    child.stdin.write((json.dumps(request) + '\n').encode())
    deadline = time.monotonic() + 15
    while select.select([child.stdout], [], [], max(0, deadline - time.monotonic()))[0]:
        line = child.stdout.readline()
        if not line:
            break
        row = json.loads(line)
        if row.get('id') == number:
            return row
    raise RuntimeError(f'{method} failed to respond')


def probe(binary, audio, home, url):
    env = dict(PATH=os.environ['PATH'], HOME=home, CODEX_HOME=home,
               OPENAI_BASE_URL=url + '/v1', OPENAI_API_KEY='test', CODEX_API_KEY='test',
               ANTHROPIC_API_KEY='test', ANTHROPIC_BASE_URL=url,
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1',
               CODEX_CONFIG=json.dumps(dict(model='gpt-6.3-astra', openai_base_url=url + '/v1')))
    with subprocess.Popen([binary], cwd=home, env=env, stdin=subprocess.PIPE, bufsize=0,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as child:
        try:
            init = rpc(child, 1, 'initialize', protocolVersion=1, clientCapabilities={})['result']
            print(binary, init.get('agentInfo'), init['agentCapabilities'].get('promptCapabilities'))
            if binary == 'codex-acp':
                auth = rpc(child, 2, 'authenticate', methodId='api-key')
                if 'error' in auth:
                    raise RuntimeError(auth['error'])
            session = rpc(child, 3, 'session/new', cwd=home, mcpServers=[])['result']
            print('Session model', session.get('models', {}).get('currentModelId'))
            response = rpc(child, 4, 'session/prompt', sessionId=session['sessionId'], prompt=[
                dict(type='text', text='blind control'),
                dict(type='audio', data=audio, mimeType='audio/wav')])
            print('Response', response.get('error', response.get('result')))
        finally:
            child.terminate()
            try:
                child.wait(timeout=3)
            except subprocess.TimeoutExpired:
                child.kill()


def main():
    audio = tone()

    class Capture(BaseHTTPRequestHandler):
        def do_POST(self):
            data = self.rfile.read(int(self.headers.get('Content-Length', 0)))
            if b'blind control' in data or b'audio/wav' in data:
                print('Dummy provider received prompt, WAV prefix present', audio[:48].encode() in data)
            self.send_error(400)

        def log_message(self, *_):
            pass

    with HTTPServer(('127.0.0.1', 0), Capture) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            for binary in ('codex-acp', 'claude-agent-acp'):
                with tempfile.TemporaryDirectory() as home:
                    try:
                        probe(binary, audio, home, f'http://127.0.0.1:{server.server_port}')
                    except (KeyError, OSError, RuntimeError) as exc:
                        print(binary, 'inconclusive', exc)
        finally:
            server.shutdown()


if __name__ == '__main__':
    main()
