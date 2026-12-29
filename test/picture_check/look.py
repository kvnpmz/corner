"""Take one full-size picture a second from every shot of a film and ask a fresh chat whether a body or a piece of clothing is broken."""
import argparse
import base64
import io
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
CORNER = HERE.parents[1] / 'corner'
FPS = 30
STRIP = 44
ANSWER = {
    'type': 'object', 'additionalProperties': False, 'required': ['pictures', 'faults'],
    'properties': {
        'pictures': {'type': 'array', 'items': {
            'type': 'object', 'additionalProperties': False, 'required': ['picture', 'seen'],
            'properties': {'picture': {'type': 'integer'}, 'seen': {'type': 'string'}}}},
        'faults': {'type': 'array', 'items': {
            'type': 'object', 'additionalProperties': False, 'required': ['pictures', 'who', 'part', 'wrong', 'should', 'level'],
            'properties': {
                'pictures': {'type': 'array', 'items': {'type': 'integer'}}, 'who': {'type': 'string'}, 'part': {'type': 'string'},
                'wrong': {'type': 'string'}, 'should': {'type': 'string'}, 'level': {'type': 'string', 'enum': ['broken', 'rough']}}}}}}


def picks(shots, every):
    """Frames spread evenly over each shot, one for every started stretch of this many frames."""
    out = []
    for s in shots:
        length = s['end'] - s['start']
        count = max(1, -(-length // every))
        out += [(s['id'], s['start'] + int(length * (i + 0.5) / count)) for i in range(count)]
    return out


def pictures(movie, chosen, scale=1.0):
    """The chosen frames as labelled JPEGs, in order."""
    want = '+'.join(rf'eq(n\,{f})' for _, f in chosen)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(movie), '-vf', f"select='{want}'", '-fps_mode', 'passthrough',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    size = 720 * 1280 * 3
    if len(raw) != size * len(chosen):
        raise SystemExit(f'{movie}: expected {len(chosen)} pictures, got {len(raw) / size:.2f}')
    font = ImageFont.truetype(str(next((CORNER / 'engine' / 'fonts').rglob('*.ttf'))), 26)
    out = []
    for i, (shot, frame) in enumerate(chosen):
        still = Image.frombytes('RGB', (720, 1280), raw[i * size:(i + 1) * size])
        if scale != 1:
            still = still.resize((round(720 * scale), round(1280 * scale)), Image.LANCZOS)
        page = Image.new('RGB', (still.width, still.height + STRIP), 'white')
        page.paste(still, (0, STRIP))
        ImageDraw.Draw(page).text((10, 6), f'Picture {i + 1}   {frame / FPS:.1f} s   {shot}', fill='black', font=font)
        held = io.BytesIO()
        page.save(held, 'JPEG', quality=90)
        out.append(held.getvalue())
    return out


def ask_claude(model, text, images, minutes):
    blocks = [{'type': 'text', 'text': text}]
    blocks += [{'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': base64.b64encode(b).decode()}} for b in images]
    sent = json.dumps({'type': 'user', 'message': {'role': 'user', 'content': blocks}}) + '\n'
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run(
            ['claude', '-p', '--model', model, '--input-format', 'stream-json', '--output-format', 'stream-json', '--verbose',
             '--tools', '', '--safe-mode', '--strict-mcp-config', '--no-session-persistence', '--json-schema', json.dumps(ANSWER),
             '--system-prompt', 'You check pictures from an animated film for mistakes.'],
            input=sent, capture_output=True, text=True, cwd=empty, timeout=minutes * 60, env=dict(os.environ, CLAUDE_CODE_DISABLE_AUTO_MEMORY='1'))
    last = [json.loads(line) for line in done.stdout.splitlines() if line.startswith('{')]
    last = next((e for e in reversed(last) if e.get('type') == 'result'), None)
    if last is None or last.get('is_error') or not last.get('structured_output'):
        raise SystemExit(f'claude gave no answer: {(last or {}).get("result") or done.stderr[-500:] or done.stdout[-500:]}')
    return last['structured_output'], dict(usage=last.get('usage'), dollars=last.get('total_cost_usd'), turns=last.get('num_turns'), models=list(last.get('modelUsage') or {}))


def ask_codex(model, text, images, minutes):
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        names = []
        for i, b in enumerate(images):
            names.append(folder / f'{i + 1:03d}.jpg')
            names[-1].write_bytes(b)
        (folder / 'schema.json').write_text(json.dumps(ANSWER))
        done = subprocess.run(
            ['codex', 'exec', '-m', model, '--json', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--ignore-rules', '-s', 'read-only',
             '-C', str(folder), '--output-schema', str(folder / 'schema.json'), '-o', str(folder / 'answer.json'),
             *[x for n in names for x in ('-i', str(n))], '-'],
            input=text, capture_output=True, text=True, timeout=minutes * 60)
        events = [json.loads(line) for line in done.stdout.splitlines() if line.startswith('{')]
        answer = folder / 'answer.json'
        if done.returncode or not answer.exists() or not answer.read_text().strip():
            raise SystemExit(f'codex gave no answer: {done.stderr[-500:]} {done.stdout[-500:]}')
        usage = next((e.get('usage') for e in reversed(events) if e.get('usage')), None)
        return json.loads(answer.read_text()), dict(usage=usage, steps=sum(1 for e in events if e.get('type') == 'item.completed'))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('movie')
    p.add_argument('--shots', required=True, help='shots.json of the film')
    p.add_argument('--out', required=True, help='where the answer goes, as JSON')
    p.add_argument('--by', default='claude:opus', help='claude:MODEL or codex:MODEL')
    p.add_argument('--every', type=int, default=30, help='one picture for every started stretch of this many frames')
    p.add_argument('--scale', type=float, default=1.0)
    p.add_argument('--guide', default=str(HERE / 'VIEWER.md'))
    p.add_argument('--minutes', type=int, default=15)
    a = p.parse_args()
    chosen = picks(json.loads(Path(a.shots).read_text())['shots'], a.every)
    images = pictures(a.movie, chosen, a.scale)
    service, _, model = a.by.partition(':')
    began = time.time()
    said, cost = (ask_claude if service == 'claude' else ask_codex)(model, Path(a.guide).read_text(), images, a.minutes)
    for f in said['faults']:
        f['at'] = [dict(shot=chosen[n - 1][0], frame=chosen[n - 1][1], second=round(chosen[n - 1][1] / FPS, 1)) for n in f['pictures'] if 0 < n <= len(chosen)]
    result = dict(movie=str(a.movie), by=a.by, every=a.every, scale=a.scale, shown=len(images), took=round(time.time() - began), cost=cost, **said)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False))
    print(f"{out.name}: {len(images)} pictures, {result['took']} s, {len(said['faults'])} faults, looked at {len(said['pictures'])}")
    for f in said['faults']:
        print(f"  {f['level']:6} {f['at'][0]['shot'] if f['at'] else '?'} {'/'.join(str(x['second']) for x in f['at'])} s  {f['who']}, {f['part']}: {f['wrong']}")


if __name__ == '__main__':
    main()
