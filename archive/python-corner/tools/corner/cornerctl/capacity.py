"""Size optional mesh work. Keep host observations separate from policy."""
from collections.abc import Callable, Iterable
from dataclasses import dataclass
import os
from pathlib import Path
import re


def quota(text: str) -> int | None:
    """Whole CPUs available from cpu.max. Even a fractional CPU needs one process."""
    parts = text.split()
    if len(parts) != 2 or not all(re.fullmatch(r'[0-9]{1,20}', x) for x in parts):
        return None
    amount, period = map(int, parts)
    if amount > 0 and period > 0:
        return max(1, amount // period)


def cpus(text: str) -> int | None:
    """Size of a kernel CPU list such as 0-3,6,9-10."""
    end, count = -1, 0
    for part in text.strip().split(','):
        match = re.fullmatch(r'([0-9]{1,9})(?:-([0-9]{1,9}))?', part)
        if not match:
            return None
        a, b = int(match[1]), int(match[2] or match[1])
        if not end < a <= b:
            return None
        count += b - a + 1
        end = b
    return count


@dataclass(frozen=True)
class Capacity:
    visible: int
    budget: int


def capacity(visible: int | None, constraints: Iterable[int | None], ceiling: int = 0) -> Capacity:
    available = visible or 1
    return Capacity(available, min([available, *(n for n in (*constraints, ceiling) if n and n > 0)]))


SIZING: dict[str, Callable[[Capacity], int]] = {
    'current': lambda c: c.visible // 2,
    'quota': lambda c: c.budget // 2,
}


def workers(c: Capacity, policy: str, override: int = 0, useful: int = 6) -> int:
    return max(1, min(6, useful, c.budget, override or SIZING[policy](c)))


def _read(path):
    try:
        return path.read_text()
    except OSError:
        return ''


def cgroups(membership, mounts):
    """Walk every accessible cgroup v2 mount from this process back to its mount root."""
    group = next((Path(s[3:]) for s in membership.splitlines() if s.startswith('0::/')), Path('/'))
    if '..' in group.parts:
        return
    for line in mounts.splitlines():
        fields = line.split()
        if ' - cgroup2 ' not in line or len(fields) < 6:
            continue
        root, mount = (Path(s.replace(r'\040', ' ')) for s in fields[3:5])
        if group.is_relative_to(root):
            path = mount / group.relative_to(root)
            while path != mount:
                yield path
                path = path.parent
            yield mount


def detect(ceiling=0):
    try:
        limits = [len(os.sched_getaffinity(0))]
    except (AttributeError, OSError):
        limits = []
    for path in cgroups(_read(Path('/proc/self/cgroup')), _read(Path('/proc/self/mountinfo'))):
        limits.extend((quota(_read(path/'cpu.max')), cpus(_read(path/'cpuset.cpus.effective'))))
    return capacity(os.cpu_count(), limits, ceiling)
