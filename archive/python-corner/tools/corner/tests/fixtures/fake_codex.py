#!/workspace/venv/bin/python3 -B
"""Stand in for `codex app-server`. Read plan.json beside this file and log every request there.

It "hears" only peak level, so a test can make the right answer follow the audio, a position,
or nothing at all.
"""

import json
import os
import signal
import sys
import threading
import time
import wave
from array import array
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE / 'plan.json').read_text())
WRITE = threading.Lock()


def log(**row):
    with WRITE, (HERE / 'log.jsonl').open('a') as handle:
        handle.write(json.dumps(dict(row, pid=os.getpid(), at=time.monotonic())) + '\n')


def without(value, name):
    """Leave one field out at every depth, as a changed protocol might."""
    if isinstance(value, dict):
        return {k: without(v, name) for k, v in value.items() if k != name}
    return [without(v, name) for v in value] if isinstance(value, list) else value


def send(**message):
    message = without(message, PLAN.get('drop'))
    with WRITE:
        sys.stdout.write(json.dumps(message) + '\n')
        sys.stdout.flush()


def notify(method, thread, **params):
    send(method=method, params=dict(threadId=thread, **params))


def peak(path):
    with wave.open(path) as audio:
        assert (audio.getframerate(), audio.getnchannels(), audio.getsampwidth()) == (24000, 1, 2)
        return max(map(abs, array('h', audio.readframes(audio.getnframes()))))


def reply(schema, peaks):
    """Fill the requested shape. The plan picks what an enum answer follows."""
    out = {}
    for name, field in schema['properties'].items():
        values = field.get('enum')
        if field.get('type') == 'boolean':
            out[name] = PLAN.get('arrived', True)
        elif not values:
            out[name] = PLAN.get('text', f"Peaks {peaks}, Audio #1 first.")
        elif PLAN.get('follow') == 'position':
            out[name] = values[-1] if len(peaks) < 2 else f'Audio #{len(peaks)}'
        elif PLAN.get('follow') in values:
            out[name] = PLAN['follow']
        elif len(peaks) > 1:
            out[name] = f'Audio #{1 + peaks.index(max(peaks))}'
        else:
            out[name] = min(values[:-1])
    return json.dumps(without(out, PLAN.get('drop')))


def turn(params, number):
    thread, trouble = params['threadId'], PLAN.get('trouble')
    paths = [item['path'] for item in params['input'] if item['type'] == 'localAudio']
    log(event='start', effort=params['effort'], prompt=params['input'][0]['text'], paths=paths)
    if trouble == 'hang' or number > PLAN.get('answers', number):
        return
    time.sleep(PLAN.get('seconds', 0))
    if trouble == 'crash':
        os._exit(7)
    if trouble == 'busy':
        notify('error', thread, willRetry=True, error=dict(message='exceeded retry limit, last status: 429',
               codexErrorInfo=dict(responseStreamDisconnected=dict(httpStatusCode=429))))
    elif trouble:
        error = dict(message=f'made up {trouble}\nsecond line', codexErrorInfo=trouble)
        notify('error', thread, willRetry=False, error=error)
        notify('turn/completed', thread, turn=dict(id='t', status='failed', error=error))
        return
    text = reply(params['outputSchema'], [peak(p) for p in paths])
    log(event='end')
    notify('item/completed', thread, item=dict(type='agentMessage', text=text))
    notify('thread/tokenUsage/updated', thread, tokenUsage=dict(total=dict(inputTokens=100, outputTokens=20)))
    send(method='account/rateLimits/updated',
         params=dict(rateLimits=dict(primary=dict(usedPercent=24, windowDurationMins=10080), secondary=None)))
    notify('turn/completed', thread, turn=dict(id='t', status='completed'))


def main():
    if sys.argv[1:] == ['login', 'status']:
        print('Logged in using ChatGPT')
        return
    assert sys.argv[1:] == ['app-server'], sys.argv
    if PLAN.get('stubborn'):
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    home = Path(os.environ['CODEX_HOME'])
    log(event='boot', env=sorted(os.environ), linked=(home / 'auth.json').is_symlink(),
        target=os.readlink(home / 'auth.json'), files=sorted(p.name for p in home.iterdir()))
    threads = turns = 0
    for line in sys.stdin:
        message = json.loads(line)
        method, params, number = message['method'], message.get('params'), message.get('id')
        if PLAN.get('mute'):
            continue
        if method == PLAN.get('refuse'):
            send(id=number, error=dict(code=-32603, message='made up refusal'))
            continue
        if method == 'account/read':
            send(id=number, result=dict(account=dict(type=PLAN.get('account', 'chatgpt'), planType='test',
                                                     email='private@example.invalid')))
        elif method == 'model/list':
            kinds = PLAN.get('modalities', ['text', 'audio'])
            send(id=number, result=dict(data=[dict(model='gpt-6.3-astra', inputModalities=kinds)]))
        elif method == 'thread/start':
            threads += 1
            log(event='thread', params=params)
            if threads == 1 and PLAN.get('first_thread_fails'):
                send(id=number, error=dict(code=-32600, message='Session policy changed during startup; '
                                                                'retry starting the thread'))
            else:
                send(id=number, result=dict(thread=dict(id=f'thread-{threads}')))
        elif method == 'turn/start':
            turns += 1
            send(id=number, result=dict(turn=dict(id='t')))
            threading.Thread(target=turn, args=(params, turns), daemon=True).start()
        elif number is not None:
            send(id=number, result={})
    while PLAN.get('stubborn'):
        time.sleep(1)


if __name__ == '__main__':
    main()
