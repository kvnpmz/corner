"""Table coverage keyed to the actual takes. Ends are exclusive."""
def compose(events):
    ask, price, light, cake, pattern = events
    end = pattern["end"] + 35
    marks = [
        (0, "table", "MG", "Two cups. Gus turns first, Marv is still looking down."),
        (ask["start"] + 10, "ask", "G", "Lift a brow under the crown, look across."),
        (price["start"] - 11, "price", "M", "A late survey from the suit to the crown."),
        (light["start"] - 6, "light", "G", "A modest shrug, then check the light."),
        (cake["start"] - 7, "cake", "M", "Offer the icing for inspection."),
        (pattern["start"] - 12, "pattern", "G", "Track the lapel and look up."),
        (pattern["end"] - 6, "button", "MG", "Marv inspects the pattern. Hold on the pair."),
    ]
    shots = []
    for (a, key, visible, action), b in zip(marks, [m[0] for m in marks[1:]]+[end]):
        lines = [e for e in events if a < e["end"] and b > e["start"]]
        shots.append(dict(id=key,start=a,end=b,visible=list(visible),action=action,
                          lines=[e["id"] for e in lines], speakers=sorted(set(e["speaker"] for e in lines))))
    return dict(fps=30,rate=48000,frames=end,shots=shots)
