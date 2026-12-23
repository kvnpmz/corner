"""Print where heads, hands and feet are at chosen frames, for placing cameras. Diagnostic only."""
import sys
import numpy as np
import voicebank
import roster
import blocking as b
import staging


def main(frames, actors="MG"):
    events = voicebank.conform()
    for f in frames:
        for k in actors:
            row = np.array(b.base(k, f, events, None), float)
            p = staging.pose_row(k, f, row, events)
            eye = (p["P"]["eye.L"] + p["P"]["eye.R"]) / 2
            print(f, k, "eye", np.round(eye, 3), "wristL", np.round(p["P"]["wrist.L"], 3),
                  "wristR", np.round(p["P"]["wrist.R"], 3), "root", np.round(p["P"]["root"], 3))


if __name__ == "__main__":
    main([int(x) for x in sys.argv[2:]], sys.argv[1])
