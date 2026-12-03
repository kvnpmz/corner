#!/usr/bin/env python3
"""Deterministic verifier dispatcher.

Default mode prints commands only. --run starts mapped commands. The dispatcher
writes no files. It does not edit gates, thresholds, profiles, reference frames,
or AgentCraft state.
"""

import argparse
import subprocess
from pathlib import Path
from typing import NamedTuple, Tuple

WORKSPACE = "/workspace"
TIMEOUT_SECONDS = 600
HUMAN_GATED_NOTE = (
    "Human-gated: collect scores and evidence only. Do not decide eye PASS."
)


class CommandSpec(NamedTuple):
    argv: Tuple[str, ...]
    role: str
    human_gated: bool = False


COMMANDS = {
    7879: (
        CommandSpec(
            ("python3", "/workspace/frameloop/gates/run_gate.py"),
            "frameloop gate",
        ),
        CommandSpec(
            ("python3", "/workspace/frameloop/renderers/blender/hero_camera_probe.py"),
            "frameloop probe",
        ),
        CommandSpec(
            ("python3", "/workspace/frameloop/renderers/blender/hero_asset_level_probe.py"),
            "frameloop probe",
        ),
        CommandSpec(
            ("python3", "/workspace/frameloop/renderers/blender/hero_actor_move_probe.py"),
            "frameloop probe",
        ),
        CommandSpec(
            ("python3", "/workspace/frameloop/renderers/blender/hero_graded_stage2_probe.py"),
            "frameloop probe",
        ),
    ),
    7880: (
        CommandSpec(
            ("python3", "/workspace/films/001-first-3d-film/fast-lane-004/tools/verify_t22.py"),
            "film check",
        ),
        CommandSpec(
            ("python3", "/workspace/films/001-first-3d-film/fast-lane-005/tools/g5_pipeline.py"),
            "film check",
        ),
        CommandSpec(
            ("python3", "/workspace/shorts/scripts/picture_gate.py"),
            "visual still check",
            True,
        ),
        CommandSpec(
            ("python3", "/workspace/shorts/scripts/gate_stills.py"),
            "visual still check",
            True,
        ),
    ),
    7881: (
        CommandSpec(
            ("python3", "/workspace/tools/thirdparty/keep-warm/probe_plain_fast_eevee.py"),
            "keepwarm probe",
        ),
        CommandSpec(
            ("python3", "/workspace/tools/thirdparty/keep-warm/probe_plain_fast_cycles.py"),
            "keepwarm probe",
        ),
        CommandSpec(
            ("python3", "/workspace/tools/thirdparty/keep-warm/src/stylegate.py"),
            "keepwarm style check",
        ),
        CommandSpec(
            ("python3", "/workspace/tools/thirdparty/keep-warm/tools/kwm30_driver.py"),
            "keepwarm driver",
        ),
    ),
    7882: (
        CommandSpec(
            ("python3", "/workspace/shorts/scripts/rebuild_preflight.py"),
            "read-only preflight",
        ),
        CommandSpec(
            ("python3", "/workspace/shorts/scripts/visual_contract.py", "check"),
            "contract check",
        ),
        CommandSpec(
            ("python3", "/workspace/shorts/scripts/picture_gate.py"),
            "visual still check",
            True,
        ),
        CommandSpec(
            (
                "python3",
                "/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/render/render_chunks.py",
                "--self-test",
            ),
            "render chunk self-test",
        ),
    ),
}


def format_command(argv):
    return " ".join(argv)


def human_gated_mark(spec):
    if spec.human_gated:
        return " [HUMAN-GATED]"
    return ""


def selected_ports(requested):
    ports = requested if requested else sorted(COMMANDS)
    result = []
    for port in ports:
        if port in COMMANDS and port not in result:
            result.append(port)
    return result


def print_commands(ports):
    print("MODE print-only")
    for port in ports:
        print("PORT {0}".format(port))
        for spec in COMMANDS[port]:
            print("  {0}{1}".format(format_command(spec.argv), human_gated_mark(spec)))
            if spec.human_gated:
                print("    NOTE {0}".format(HUMAN_GATED_NOTE))
    return 0


def run_commands(ports):
    failures = 0
    print("MODE run")
    print("CWD {0}".format(WORKSPACE))
    print("SHELL no")
    print("TIMEOUT_SECONDS {0}".format(TIMEOUT_SECONDS))

    for port in ports:
        print("PORT {0}".format(port))
        for spec in COMMANDS[port]:
            command = format_command(spec.argv)
            print("RUN {0}{1}".format(command, human_gated_mark(spec)))
            if spec.human_gated:
                print("  NOTE {0}".format(HUMAN_GATED_NOTE))
            try:
                result = subprocess.run(
                    tuple(spec.argv),
                    cwd=WORKSPACE,
                    shell=False,
                    timeout=TIMEOUT_SECONDS,
                    check=False,
                )
                code = result.returncode
                print("EXIT {0} {1}".format(code, command))
                if code != 0:
                    failures += 1
            except subprocess.TimeoutExpired:
                print("EXIT TIMEOUT {0}".format(command))
                failures += 1
            except OSError as exc:
                detail = exc.strerror if exc.strerror else str(exc)
                print("EXIT ERROR {0}: {1}".format(command, detail))
                failures += 1

    if failures:
        print("RESULT FAIL failures={0}".format(failures))
        return 1
    print("RESULT OK failures=0")
    return 0


def self_test():
    checked = 0
    missing = []
    for specs in COMMANDS.values():
        for spec in specs:
            for token in spec.argv:
                if token.startswith("/"):
                    path = Path(token)
                    checked += 1
                    if not path.exists():
                        missing.append(str(path))
    if missing:
        print("SELFTEST FAIL checked={0} missing={1}".format(checked, len(missing)))
        for path in missing:
            print("  MISSING {0}".format(path))
        return 1
    print("SELFTEST OK checked={0}".format(checked))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Print or run the static verifier command map."
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--run",
        action="store_true",
        help="Run the mapped commands. Default mode prints them only.",
    )
    mode.add_argument(
        "--self-test",
        action="store_true",
        help="Check mapped paths with pathlib. Do not run verifiers.",
    )
    parser.add_argument(
        "--port",
        action="append",
        type=int,
        choices=sorted(COMMANDS),
        help="Filter by port. Repeat this option for more ports.",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()

    ports = selected_ports(args.port)
    if args.run:
        return run_commands(ports)
    return print_commands(ports)


if __name__ == "__main__":
    raise SystemExit(main())
