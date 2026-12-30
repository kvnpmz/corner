"""One local model call per distinct input in a batch, keeping the caller's order."""
from contextlib import nullcontext
import os


def distinct(keys):
    """First positions and the index of the answer for every original request."""
    positions, first, order = {}, [], []
    for i, key in enumerate(keys):
        if key not in positions:
            positions[key] = len(first)
            first.append(i)
        order.append(positions[key])
    return first, order


def batch(kind, keys, ask):
    first, order = distinct(keys)
    if not first:
        return []
    admission = nullcontext(())
    if "CORNER_TRANSCRIBE_SLOTS" in os.environ:
        from cornerctl.resources import recognition
        admission = recognition(kind, len(order), len(first))
    with admission as fds:
        answers = ask(first, fds)
    if len(answers) != len(first):
        raise ValueError(f"incomplete {kind} batch")
    return [answers[i] for i in order]
