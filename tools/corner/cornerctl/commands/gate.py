"""gate command: verify a candidate sidecar, bytes and named SHA read-only."""

from ..config import Layout

import re
import subprocess

from ..contract import Result
from ..errors import RefusedError
from ..util import SHA_RE, sha256_file, sidecar_parts

NAME = 'gate'
HELP = 'sidecar + candidate bytes + named SHA (read-only)'
EXAMPLES = [
    ("corner gate 14 --sha \"$(cut -d' ' -f1 episodes/part14/candidate.sha256)\"", 'Tier 1 SHA gate'),
]


def add_arguments(parser):
    parser.add_argument('episode', type=int, help='episode number')
    parser.add_argument('--sha', required=True, help='expected 64 hex SHA-256')
    return parser


def run(args, ctx):
    n = args.episode
    named = (args.sha or '').strip().lower()
    if not SHA_RE.match(named):
        raise RefusedError('--sha must be exactly 64 hex characters',
                           next_hint=f"corner prompt release {n} --sha <approved sha>")
    sidecar = Layout(ctx.project_root).sidecar
    if not sidecar.is_file():
        raise RefusedError(f'candidate sidecar is missing: episodes/part{n}/candidate.sha256',
                           next_hint=f"corner build {n} candidate")
    recorded, rel = sidecar_parts(sidecar)
    if not recorded or not SHA_RE.match(recorded):
        raise RefusedError(f'candidate sidecar is malformed: episodes/part{n}/candidate.sha256')
    candidate = Layout(ctx.project_root).candidate
    if rel and rel != str(Layout(ctx.project_root).candidate.relative_to(ctx.project_root)):
        raise RefusedError(f'sidecar must name episodes/part{n}/candidate.mp4')
    if not candidate.is_file():
        raise RefusedError(f'candidate file is missing: {rel or candidate}')
    if named != recorded:
        raise RefusedError(
            f'named SHA {named[:12]}… does not match sidecar {recorded[:12]}…')
    actual = sha256_file(candidate)
    if actual != named:
        raise RefusedError(
            f'candidate bytes hash to {actual[:12]}…, not the named SHA {named[:12]}…')
    from ..production import proof
    proof(ctx.project_root)
    from ..durable import editorial
    editorial(Layout(ctx.project_root))
    size = candidate.stat().st_size
    summary = [
        f"PASS {named}",
        f"sidecar episodes/part{n}/candidate.sha256 matches named SHA",
        f"candidate {candidate.relative_to(ctx.project_root)} {size} bytes matches bytes",
    ]
    return Result(cmd=NAME, episode=n, summary=summary,
                  artifacts={'candidate': str(candidate), 'sidecar': str(sidecar)})
