"""Offline Vulkan-only Pocket TTS for GIA batches and standalone readings."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib
import json
import os
from pathlib import Path
import queue
import secrets
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
MODEL = HERE / "model/english-04-F32.gguf"
MODEL_SHA = "26a14eff2cc59a2de6c893a745e505110be8ec588f19a3ff0b219cdbf66217d1"
COMMAND = [HERE / "bin/pocket-vulkan", MODEL, HERE / "voices"]
VERSION = "0faec46 (2026-12-14) Vulkan0 "
sys.path.insert(0, str(HERE))
os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")


def verify():
    hashes = {name: digest for digest, name in
              (line.split() for line in (HERE / "SHA256SUMS").read_text().splitlines())}
    hashes["model/english-04-F32.gguf"] = MODEL_SHA
    for path in (MODEL, HERE / "voices/marv.safetensors", HERE / "voices/javert.safetensors"):
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != hashes[str(path.relative_to(HERE))]:
                raise ValueError(f"Unexpected Pocket TTS asset {path}")


def device(line):
    info = line.decode().strip()
    if not info.startswith(VERSION) or any(s in info.lower() for s in ("llvmpipe", "lavapipe", "swiftshader", "software")):
        raise RuntimeError(f"Expected Pocket TTS {VERSION}on a hardware GPU, got {info!r}")
    return info


def render(rows, count, stage):
    if not rows or not 1 <= count <= 3 or any(stage.iterdir()):
        raise ValueError("Expected a nonempty batch, 1 to 3 workers and an empty staging directory")
    count = min(count, len(rows))
    pending = queue.SimpleQueue()
    for i, row in enumerate(rows):
        if (row["voice"] not in ("marv", "javert") or "\0" in row["text"] or not row["text"].strip()
                or type(row["seed"]) is not int or not 0 <= row["seed"] < 2**32 - 1):
            raise ValueError(f"Invalid Pocket TTS take {i}")
        if i >= count:
            pending.put(i)

    def finish(raw, output, text):
        marv.result().record(raw, output, text)

    def worker(first):
        # Keep a model resident, assign one initial job to each worker, then
        # let whichever finishes first take the next line regardless of role.
        edits = []
        with tempfile.TemporaryFile(dir=stage) as log, subprocess.Popen(
                COMMAND, cwd=raw_dir, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log) as proc:
            try:
                info = device(proc.stdout.readline())
                i = first
                while True:
                    row = rows[i]
                    fields = [str(i), row["voice"], str(row["seed"]), row["text"], ""]
                    proc.stdin.write("\0".join(fields).encode())
                    proc.stdin.flush()
                    if proc.stdout.readline() != f"{i}\n".encode():
                        raise RuntimeError(f"Missing response for take {i}")
                    raw, output = raw_dir / f"{i}.wav", stage / f"{i}.wav"
                    if row["voice"] == "marv":
                        edits.append(post.submit(finish, raw, output, row["text"]))
                    else:
                        raw.rename(output)
                    try:
                        i = pending.get_nowait()
                    except queue.Empty:
                        break
                proc.stdin.close()
                if proc.wait():
                    raise RuntimeError("Vulkan worker exited unsuccessfully")
            except Exception as error:
                proc.kill()
                proc.wait()
                log.seek(max(0, log.tell() - 700))
                raise RuntimeError(f"{error}\n{log.read().decode(errors='replace')}") from error
        for edit in edits:
            edit.result()
        return info

    with tempfile.TemporaryDirectory(dir=stage) as scratch, ThreadPoolExecutor(1) as post:
        raw_dir = Path(scratch)
        if any(row["voice"] == "marv" for row in rows):
            marv = post.submit(importlib.import_module, "marv")
        with ThreadPoolExecutor(count) as workers:
            devices = set(workers.map(worker, range(count)))
    if len(devices) != 1:
        raise RuntimeError("Inconsistent Pocket TTS devices")
    return devices.pop()


def main(args):
    if args == ["--version"]:
        build = subprocess.check_output([COMMAND[0], "--version"], text=True, timeout=10).strip()
        print(f"pockettts.cpp {build} Vulkan0 english_2026-04 F32 v1")
        return
    if args and args[0] == "jean":
        raise ValueError("Jean is retired. Use marv for new Marv readings")
    verify()
    if args == ["--vulkan-check"]:
        probe = subprocess.run(COMMAND, input=b"", capture_output=True, timeout=45)
        if probe.returncode:
            raise RuntimeError(probe.stderr.decode(errors="replace")[-700:])
        print(device(probe.stdout))
    elif len(args) == 3 and args[0] == "--vulkan-batch":
        print(render(json.load(sys.stdin.buffer), int(args[1]), Path(args[2]).resolve()))
    elif len(args) in (3, 4) and args[0] in ("marv", "javert"):
        voice, text, name = args[:3]
        seed = int(args[3]) if len(args) == 4 else secrets.randbelow(2**32 - 1)
        output = Path(name).absolute()
        with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
            stage = Path(tmp)
            info = render([dict(voice=voice, text=text, seed=seed)], 1, stage)
            (stage / "0.wav").replace(output)
        print(info, file=sys.stderr)
    else:
        raise ValueError("usage: say marv|javert TEXT OUT.wav [SEED], --vulkan-check or --vulkan-batch WORKERS STAGE")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exception as error:
        sys.exit(f"Pocket TTS Vulkan failed: {error}")
