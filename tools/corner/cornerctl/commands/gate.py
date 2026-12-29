"""gate command: verify a candidate sidecar, bytes and named SHA read-only."""

from .. import durable, packet, preflight, recovery, viewing
from ..config import Layout
from ..contract import Result
from ..errors import RefusedError
from ..util import SHA_RE, human_bytes, sha256_file, sidecar_parts

NAME = 'gate'
HELP = 'is this movie ready for the owner'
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

    def refuse(message):
        """Refuse with the advice for the state this film is in."""
        command, stop = recovery.hint(ctx.cfg, ctx.project_root, n, message)
        raise RefusedError(f'{message}. {stop}' if stop else message, next_hint=command or f'corner status {n}')

    if not SHA_RE.match(named):
        refuse('--sha must be exactly 64 hex characters')
    if not sidecar.is_file():
        refuse(f'candidate sidecar is missing: episodes/part{n}/candidate.sha256')
    recorded, rel = sidecar_parts(sidecar)
    if not recorded or not SHA_RE.match(recorded):
        refuse(f'candidate sidecar is malformed: episodes/part{n}/candidate.sha256')
    if rel and rel != name:
        refuse(f'sidecar must name {name}')
    if not candidate.is_file():
        refuse(f'candidate file is missing: {name}')
    if named != recorded:
        refuse(f'named SHA {named[:12]}… does not match sidecar {recorded[:12]}…')
    actual = sha256_file(candidate)
    if actual != named:
        refuse(f'candidate bytes hash to {actual[:12]}…, not the named SHA {named[:12]}…')
    report = preflight.run(ctx.cfg, ctx.project_root, n, named)
    failures = [f for f in report['findings'] if f['level'] == 'fail']
    if failures:
        fixes = [fix for f in (preflight.leading(failures), *failures) for fix in f.get('fixes', [])]
        stop = next((f'Stop, {f["stop"]}' for f in failures if f.get('stop')), None)
        said = [f"{f['key']}: {f['message']}" for f in failures[:4]] + ([stop] if stop else [])
        raise RefusedError('. '.join(line.rstrip('.') for line in said),
                           next_hint=f'corner release {n} --preflight' if stop or not fixes else fixes[0])
    packet.insist(layout, n, named)
    facts = packet.saved(layout, named)
    heavy = durable.bulky(layout, named)
    summary = [f'PASS {named}',
               f"{name} {facts['candidate']['bytes']} bytes match the sidecar and the named SHA",
               f"{len(report['checked'])} release probes and {len(facts['evidence']['passed'])} checks are current, "
               'the card and the notes belong to this movie',
               *viewing.tell(viewing.Film(ctx.project_root, n)),
               f'Packet {layout.relative}/checks/{packet.PAGE}',
               *(['The archive would keep ' + ' and '.join(f'{name} ({human_bytes(size)})' for name, size in heavy)
                  + f'. Trials nobody needs later can move to {layout.relative}/work/ first'] if heavy else []),
               'Stop here. Show the owner the movie, this SHA-256 and what is still open. '
               'Only their clear yes to this SHA-256 allows a release.',
               f'For revisions in a fresh chat, corner prompt iterate {n} --notes @FILE carries the cut and decisions.',
               f'End with the line they can send back: approve part{n} {named}']
    return Result(cmd=NAME, episode=n, summary=summary, data=dict(packet=facts),
                  artifacts={'candidate': str(candidate), 'sidecar': str(sidecar),
                             'packet': str(layout.checks/packet.PAGE)})
