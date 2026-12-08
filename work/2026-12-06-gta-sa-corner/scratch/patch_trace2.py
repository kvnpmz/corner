"""blocking_trace: D2 reads the seat location (x 0.73), and B5b measures the heading over a longer
window (0.33 s) because five frames of a 0.68 m/s walk is 0.11 m - less than one step."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking_trace.py"
s = io.open(p).read()


def sub(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old))
    s = s.replace(old, new)


sub("    driver = d.get(\"driver_seat\") or seat[\"driver\"]\n"
    "    if abs(abs(local_x) - abs(driver[\"x\"])) > 0.08 or local_x * driver[\"x\"] > 0:\n"
    "        die(\"D2\", \"walker at local x %.2f, driver at %.2f: not opposite seats\"\n"
    "            % (local_x, driver[\"x\"]))\n",
    "    driver = seat[\"driver\"]\n"
    "    # the passenger seat's place is published as the car's frame offsets (blocking.SEAT_DX/DZ)\n"
    "    if abs(abs(local_x) - B.SEAT_DX) > 0.05 or local_x * driver[\"x\"] > 0:\n"
    "        die(\"D2\", \"walker at local x %.2f, passenger seat x %.2f, driver at %.2f\"\n"
    "            % (local_x, B.SEAT_DX, driver[\"x\"]))\n")
sub("        if f + 3 >= 870:\n            break\n        c = d[\"man\"][min(f + 3, 869)]",
    "        if f + 10 >= 870:\n            break\n        c = d[\"man\"][min(f + 10, 869)]")
sub("B5b  while he walks, heading vs the direction of his travel <= 45 deg",
    "B5b  while he walks, heading vs the direction of his travel (0.33 s window) <= 45 deg")
io.open(p, "w").write(s)
print("ok")
