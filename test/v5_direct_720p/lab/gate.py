"""Run one measurement while no other render is active, and say so if one starts meanwhile.

Usage: gate.py RECORD.json -- command...

The command runs in its own session.  If a render from another session appears while it runs,
only this command's own process group is stopped and the exit status is 75, so the caller can
retry it.  The record keeps the wall time, the command's CPU time, and how much CPU and Iris Xe
render time everything else on the machine used meanwhile.
"""

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
RENDERERS = ("python3", "python", "ffmpeg", "blender", "corner", "zig")
TREES = ("/workspace/films", "/workspace/test", "/root/zig-render-lab")
TICKS = os.sysconf("SC_CLK_TCK")


def renders(own=()):
    """Render-like processes that do not belong to this lab."""
    found = []
    for p in Path("/proc").glob("[0-9]*"):
        try:
            pid = int(p.name)
            comm = (p / "comm").read_text().strip()
            if comm not in RENDERERS or os.getsid(pid) in own:
                continue
            cwd = os.readlink(p / "cwd")
        except OSError:
            continue
        if cwd.startswith(str(LAB)):
            continue
        if comm in ("ffmpeg", "blender") or cwd.startswith(TREES):
            found.append([pid, comm, cwd])
    return found


def busy_ticks():
    fields = Path("/proc/stat").read_text().splitlines()[0].split()[1:]
    user, nice, system, idle, iowait, irq, softirq, steal = map(int, fields[:8])
    return user + nice + system + irq + softirq + steal


def gpu(own=()):
    """Render-engine nanoseconds per DRM client outside this command's session."""
    clients = {}
    for p in Path("/proc").glob("[0-9]*"):
        try:
            pid = int(p.name)
            if os.getsid(pid) in own:
                continue
            for fd in (p / "fd").iterdir():
                if not os.readlink(fd).startswith("/dev/dri/"):
                    continue
                text = (p / "fdinfo" / fd.name).read_text()
                if "drm-client-id" not in text:
                    continue
                rows = dict(line.split(":", 1) for line in text.splitlines() if ":" in line)
                clients[int(rows["drm-client-id"])] = int(rows.get("drm-engine-render", "0 ns").split()[0])
        except (OSError, ValueError, KeyError):
            continue
    return clients


GT = Path("/sys/class/drm/card0/gt/gt0")
SENSORS = dict(
    gpu_mhz=GT / "rps_act_freq_mhz",
    gpu_throttled=GT / "throttle_reason_status",
    gpu_pl1=GT / "throttle_reason_pl1",
    gpu_pl2=GT / "throttle_reason_pl2",
    gpu_thermal=GT / "throttle_reason_thermal",
    package_c=Path("/sys/class/thermal/thermal_zone15/temp"),
)
CPUS = sorted(Path("/sys/devices/system/cpu").glob("cpu[0-9]*/cpufreq/scaling_cur_freq"))


def sense():
    """One reading of the card's clock and throttle flags, the package temperature and CPU clocks."""
    row = {}
    for key, path in SENSORS.items():
        try:
            row[key] = int(path.read_text())
        except (OSError, ValueError):
            pass
    try:
        row["cpu_mhz"] = sum(int(c.read_text()) for c in CPUS) / len(CPUS) / 1000
    except (OSError, ValueError, ZeroDivisionError):
        pass
    if "package_c" in row:
        row["package_c"] /= 1000
    return row


def summary(samples):
    keys = sorted({k for row in samples for k in row})
    out = {}
    for k in keys:
        values = [row[k] for row in samples if k in row]
        out[k] = dict(mean=sum(values) / len(values), min=min(values), max=max(values))
    return out


def main():
    record_path, dash, *command = sys.argv[1:]
    assert dash == "--" and command
    waited = time.monotonic()
    quiet = 0
    while quiet < 3:
        quiet = 0 if renders() else quiet + 1
        time.sleep(1)
    waited = time.monotonic() - waited
    ticks, clients = busy_ticks(), gpu()
    usage = os.times()
    start = time.monotonic()
    child = subprocess.Popen(command, start_new_session=True)
    own = (child.pid,)
    overlap = []
    samples = []
    while child.poll() is None:
        samples.append(sense())
        seen = renders(own)
        if seen and not overlap:
            overlap = seen
            try:
                os.killpg(child.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        time.sleep(0.5)
    wall = time.monotonic() - start
    after = os.times()
    own_cpu = (after.children_user - usage.children_user) + (after.children_system - usage.children_system)
    total_cpu = (busy_ticks() - ticks) / TICKS
    later = gpu()
    other_gpu = sum(max(0, ns - clients.get(k, 0)) for k, ns in later.items()) / 1e9
    record = dict(
        command=command,
        status=75 if overlap else child.returncode,
        wall_s=wall,
        waited_for_idle_s=waited,
        own_cpu_s=own_cpu,
        machine_cpu_s=total_cpu,
        other_cpu_s=total_cpu - own_cpu,
        other_gpu_render_s=other_gpu,
        overlap=overlap,
        sensors=summary(samples),
        trace=[[round(row.get(k, -1), 1) for k in ("gpu_mhz", "gpu_pl1", "cpu_mhz", "package_c")] for row in samples],
        load_average=os.getloadavg(),
        finished=time.strftime("%Y-%m-%d %H:%M:%S"),
    )
    Path(record_path).write_text(json.dumps(record, indent=1) + "\n")
    return record["status"]


if __name__ == "__main__":
    sys.exit(main())
