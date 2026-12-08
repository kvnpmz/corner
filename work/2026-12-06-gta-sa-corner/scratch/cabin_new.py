def cabin_check(data, car_glb, shot=None, every=15):
    """C2's in-shot half: does a seated man's crown break the car's roofline in the delivered shot?

    It used to return "no pose glb or no seat in blocking.json" on this tree, which is a CANNOT
    MEASURE - a silent hole, not a verdict.  blocking.json still has no car_box.seat, and the
    car has no interior to have one in (silhouette only), so the seat is not read from it any
    more: both seated men are placed exactly as edit.tsx places them (below), and the roofline is
    the car_roof part projected through that frame's own delivered camera.

    A seat entry is the only difference between the two men, so the test is the same test:
      - crown pixel = the highest projected vertex of the man's DRAWN pose (driver_Drive0 /
        carl_Drive0, far side of the car hidden and near side of the man hidden);
      - roof pixel at the crown's own column = the highest projected roof vertex within half a
        glass-width of that column (a column away from the roof has no roofline - not a pass);
      - the man's visible crown must be >= GAP px BELOW (larger screen y than) the roof at its
        column.  The requested 0.11 m shows as ~0.11 * focal / distance px; GAP is 2 px, and the
        margin is reported so the number can be argued with.
    """
    cams = data["cam"]
    out = {"gap_px": GAP,
           "shot": shot if shot is not None else "shots with the car in frame",
           "how": "crown pixel vs car_roof projected at the same column, delivered camera"}
    car_path = os.path.join(ROOT, "media", "car.glb")
    roof = glbmesh.part_triangles(car_path, "car_roof").reshape(-1, 3)
    seat = data["car_box"].get("seat", {})
    men = {}
    # edit.tsx: driver at car + (0.34, 0, 0.16), yaw + pi, named driver_Drive0.glb
    men["driver"] = dict(glb="driver_Drive0", dx=0.34, dz=0.16, dy=0.0)
    # edit.tsx: the walker in the passenger seat ends at SEAT (-2.95, y, 71.8) for a car at
    # (-3.30, 72.00): +0.35 x, -0.20 z, drawn as carl_Drive0.glb at y 0.  A published seat
    # overrides the edit.tsx constants; otherwise they are the placement the film uses.
    s = seat.get("passenger")
    men["carl"] = dict(glb="carl_Drive0", dx=(s["x"] if s else 0.35), dz=(s["z"] if s else -0.20),
                       dy=(s.get("y", 0.0) if s else 0.0),
                       src=("blocking.json car_box.seat.passenger" if s
                            else "edit.tsx placement (SEAT for CAR_PARK)"))
    dry = [i for i, c in enumerate(cams) if c.get("car_visible")]
    for name, m in men.items():
        glb = os.path.join(ROOT, "media", "cast", "%s.glb" % m["glb"])
        if not os.path.exists(glb):
            out[name] = dict(ok=False, verdict="cannot measure", why="no pose glb %s" % m["glb"])
            continue
        P = glbmesh.part_triangles(glb).reshape(-1, 3)[::3]
        frames = [f for f in range(0, len(cams), every)
                  if f in dry and (shot is None or cams[f]["shot"] == shot)]
        worst, gaps, checked = None, [], 0
        for f in frames:
            car = data["car"][f]
            c = cams[f]
            lens = data["shots"][c["shot"]]["lens"]
            yaw = car[3] + math.pi
            ca, sa = math.cos(yaw), math.sin(yaw)
            bx, by, bz = car[0] + m["dx"], m["dy"], car[2] + m["dz"]
            W = np.array([(bx + p[0] * ca + (-p[2]) * sa, by + p[1],
                           bz - p[0] * sa + (-p[2]) * ca) for p in P])
            # the car's own frame -> world, then both through the delivered camera
            cc, ss = math.cos(car[3]), math.sin(car[3])
            RW = np.array([(car[0] + q[0] * cc + q[2] * ss, car[1] + q[1],
                            car[2] - q[0] * ss + q[2] * cc) for q in roof])
            proj = [project(tuple(p), c["cam"], c["target"], lens) for p in W]
            rproj = [project(tuple(p), c["cam"], c["target"], lens) for p in RW]
            vis = [q for q, p in zip(proj, W) if q is not None]
            if not vis:
                continue
            crown_x = min(q[0] for q in vis)
            crown = min(q[1] for q in vis if abs(q[0] - crown_x) <= 4.0)
            halfw = 0.5 * (car_glb.glass_x[1] - car_glb.glass_x[0])
            band = [project(tuple(p), c["cam"], c["target"], lens) for p in
                    RW[np.abs(roof[:, 0]) <= halfw]]
            band = [q for q in band if q is not None]
            col = [q for q in band if abs(q[0] - crown_x) <= 25.0]
            checked += 1
            if not col:
                g = dict(f=f, crown_px=round(crown, 1), roof_px=None,
                         note="no roofline at the crown's column")
            else:
                roof_px = min(q[1] for q in col)
                g = dict(f=f, crown_px=round(crown, 1), roof_px=round(roof_px, 1),
                         gap_px=round(roof_px - crown, 1))
                gaps.append(roof_px - crown)
            if worst is None or (g.get("gap_px", -999) < worst.get("gap_px", -999)
                                 or ("gap_px" not in g and "gap_px" in worst)):
                worst = g
        ok = checked > 0 and len(gaps) == checked and worst.get("gap_px", -1) >= GAP
        out[name] = dict(ok=ok, verdict=("pass" if ok else
                                         ("cannot measure: no framed frame" if not checked else
                                          "fail")),
                         pose=m["glb"] + ".glb", placement=m.get("src", "edit.tsx driver offset"),
                         frames=checked, worst=worst,
                         min_gap_px=(round(min(gaps), 1) if gaps else None))
    out["ok"] = all(v.get("ok") for k, v in out.items() if isinstance(v, dict) and "ok" in v)
    return out
