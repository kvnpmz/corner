"""Profile one figure's costume examination and posing on sample frames."""
import cProfile
import pstats
import play
import mesh_checks

play.data()
play.make_cast(reuse_maps=True)
frames = list(range(0, play.N, 40))
people = []
pr = cProfile.Profile()
pr.enable()
for f in frames:
    for k in play.cut[f]["visible"]:
        people.append(play.person(k, f) + (k,))
pr.disable()
pstats.Stats(pr).sort_stats("cumulative").print_stats(12)
pr = cProfile.Profile()
pr.enable()
for pose, mesh, k in people:
    mesh_checks.examine(pose, mesh, play.cast[k].design["maps"])
pr.disable()
pstats.Stats(pr).sort_stats("tottime").print_stats(14)
t = mesh_checks.triangles(people[0][1].pack())
print("triangles per figure", len(t))
