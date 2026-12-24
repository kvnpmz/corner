"""Word timings from the local Parakeet server, used only to build answer keys."""

import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid
from pathlib import Path

PARAKEET = Path('/workspace/tools/parakeet')
DIRECT = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def form(path, fields):
    boundary = uuid.uuid4().hex
    head = ''.join(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k, v in fields)
    head += f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="audio.wav"\r\nContent-Type: audio/wav\r\n\r\n'
    return head.encode() + Path(path).read_bytes() + f'\r\n--{boundary}--\r\n'.encode(), f'multipart/form-data; boundary={boundary}'


def timings(paths):
    import socket
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    url = f'http://127.0.0.1:{port}'
    runtime = PARAKEET / 'onnxruntime-linux-x64-1.25.1' / 'lib'
    env = dict(os.environ, ONNXRUNTIME_LIB=str(runtime / 'libonnxruntime.so'), LD_LIBRARY_PATH=str(runtime))
    command = [str(PARAKEET / 'parakeet'), '-port', str(port), '-models', str(PARAKEET / 'models'), '-workers', '1',
               '-long-audio', '-log-level', 'warn']
    fields = (('model', 'parakeet-tdt-0.6b-v3'), ('language', 'en'), ('response_format', 'verbose_json'),
              ('timestamp_granularities[]', 'word'))
    out = {}
    with tempfile.TemporaryFile() as log:
        server = subprocess.Popen(command, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=log)
        try:
            deadline = time.time() + 120
            while time.time() < deadline:
                try:
                    with DIRECT.open(url + '/v1/models', timeout=2):
                        break
                except OSError:
                    time.sleep(0.2)
            for path in paths:
                body, kind = form(path, fields)
                request = urllib.request.Request(url + '/v1/audio/transcriptions', body, {'Content-Type': kind})
                with DIRECT.open(request, timeout=600) as reply:
                    out[str(path)] = json.load(reply)
        finally:
            server.terminate()
            server.wait(10)
    return out


if __name__ == '__main__':
    print(json.dumps(timings(sys.argv[1:]), indent=1)[:4000])
