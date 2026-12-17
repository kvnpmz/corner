"""Independently check the SRT packet clock against trimmed take boundaries."""
import json
import subprocess as sp
from readings import OUT, V, sound
import play


def check(path):
    play.data()
    entries = path.read_text(encoding="utf-8").strip().split("\n\n")
    packets = json.loads(sp.check_output([
        "ffprobe", "-v", "error", "-show_packets", "-show_entries",
        "packet=pts_time,duration_time", "-of", "json", path]))["packets"]
    errors = []
    previous = 0
    for i, (cue, event, packet) in enumerate(zip(entries, play.events, packets, strict=True), 1):
        number, _, text = cue.splitlines()
        assert int(number) == i and text == event["text"]
        a = round(float(packet["pts_time"])*48000)
        b = a + round(float(packet["duration_time"])*48000)
        assert previous <= a < b <= play.N*1600
        errors.extend([abs(a-event["startSample"]), abs(b-event["endSample"])])
        previous = b
    assert max(errors) <= 24
    return dict(sha256=sound.digest(path), cues=len(entries), maxErrorSamples=max(errors))


if __name__ == "__main__":
    report = check(OUT/"look/table.srt")
    sound.dump(V/"captions.json", report)
    print("PASS captions", report)
