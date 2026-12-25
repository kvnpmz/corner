"""Commit only the selected episode and make its final production inputs."""
import sys

from .. import repository
from ..runner import run_job_command

NAME = "prepare"
HELP = "commit episode sources and prepare the cut"
EXAMPLES = [
    ("corner prepare 26", "commit sources before final prep and commit the conform"),
    ("corner prepare 26 --candidate", "after workprint review, prepare and build in one job"),
    ("corner prepare 26 --candidate --until movie", "return when the movie is written, the checks go on"),
]


def add_arguments(parser):
    parser.add_argument("episode", type=int)
    parser.add_argument("--candidate", action="store_true", help="continue to the checked review movie")
    parser.add_argument("--wait", type=int)
    parser.add_argument("--until", choices=["drawing", "movie"],
                        help="return already when the scene checks have passed, or when the movie is written")
    parser.add_argument("--detach", action="store_true")
    parser.add_argument("--dry-run", action="store_true")


def run(args, ctx):
    n = args.episode
    repository.active(ctx.project_root, n)
    mode = "--candidate" if args.candidate else ""
    command = [sys.executable, "-B", "-P", "-m", "cornerctl.repository", str(n)]
    if mode:
        command.append(mode)
    return run_job_command(ctx, n, NAME, mode, command, args.wait, args.detach, args.dry_run,
                           until=args.until)
