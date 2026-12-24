"""gate command: verify a candidate sidecar, bytes and named SHA read-only."""

from .. import packet, preflight
from ..config import Layout
from ..contract import Result
from ..errors import RefusedError
from ..util import SHA_RE, sha256_file, sidecar_parts

NAME = 'gate'
HELP = 'is this movie ready for the owner (read-only)'
EXAMPLES = [
    ('corner gate 14 --sha <sha>', 'the bytes, every release probe, the packet, the notes and the card'),
]


def add_arguments(parser):
    parser.add_argument('episode', type=int, help='episode number')
    parser.add_argument('--sha', required=True, help='expected 64 hex SHA-256')
    return parser


def run(args, ctx):
    n = args.episode
    layout = Layout(ctx.project_root)
    sidecar, candidate = layout.sidecar, layout.candidate
    name = candidate.relative_to(ctx.project_root).as_posix()
    named = (args.sha or '').strip().lower()
    if not SHA_RE.match(named):
        raise RefusedError('--sha must be exactly 64 hex characters', next_hint=f'corner evidence {n} --packet')
    if not sidecar.is_file():
        raise RefusedError(f'candidate sidecar is missing: episodes/part{n}/candidate.sha256',
                           next_hint=f'corner build {n} candidate')
    recorded, rel = sidecar_parts(sidecar)
    if not recorded or not SHA_RE.match(recorded):
        raise RefusedError(f'candidate sidecar is malformed: episodes/part{n}/candidate.sha256')
    if rel and rel != name:
        raise RefusedError(f'sidecar must name {name}')
    if not candidate.is_file():
        raise RefusedError(f'candidate file is missing: {name}')
    if named != recorded:
        raise RefusedError(f'named SHA {named[:12]}… does not match sidecar {recorded[:12]}…')
    actual = sha256_file(candidate)
    if actual != named:
        raise RefusedError(f'candidate bytes hash to {actual[:12]}…, not the named SHA {named[:12]}…')
    report = preflight.run(ctx.cfg, ctx.project_root, n, named)
    failures = [f for f in report['findings'] if f['level'] == 'fail']
    if failures:
        fixes = [fix for f in failures for fix in f.get('fixes', [])]
        raise RefusedError('. '.join(f"{f['key']}: {f['message']}" for f in failures[:4]),
                           next_hint=(fixes or [f'corner release {n} --preflight'])[0])
    packet.insist(layout, n, named)
    facts = packet.saved(layout, named)
    summary = [f'PASS {named}',
               f"{name} {facts['candidate']['bytes']} bytes match the sidecar and the named SHA",
               f"{len(report['checked'])} release probes and {len(facts['evidence']['passed'])} checks are current, "
               'the card and the notes belong to this movie',
               f'Packet {layout.relative}/checks/{packet.PAGE}',
               'Stop here. Show the owner the movie, this SHA-256 and what is still open. '
               'Only their clear yes to this SHA-256 allows a release.']
    return Result(cmd=NAME, episode=n, summary=summary, data=dict(packet=facts),
                  artifacts={'candidate': str(candidate), 'sidecar': str(sidecar),
                             'packet': str(layout.checks/packet.PAGE)})
