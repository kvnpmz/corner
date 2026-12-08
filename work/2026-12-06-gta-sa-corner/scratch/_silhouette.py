"""_silhouette.py - compare the figure's silhouette (non-background pixels) between raea's
playback of a patched rig and the CPU-skin oracle, frame for frame.  IoU 1.0 means raea put the
vertices where the glTF spec says they go."""
import sys
import numpy as np
from PIL import Image

BG = np.array([138, 146, 152], np.int16)   # #8a9298, the compositions' background


def mask(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    return (np.abs(a - BG).sum(axis=2) > 12)


def iou(m1, m2):
    u = (m1 | m2).sum()
    return 1.0 if u == 0 else float((m1 & m2).sum()) / u


def main(case, pairs):
    for frame, oracle in pairs:
        m1 = mask("out/%s/frame-%05d.png" % (case, frame))
        m2 = mask("out/%s/frame-00000.png" % oracle)
        print("  %-18s f%-2d vs %-11s  fig px %6d / %6d   IoU %.4f"
              % (case, frame, oracle, m1.sum(), m2.sum(), iou(m1, m2)))


if __name__ == "__main__":
    print("raea's clip playback vs the CPU-skin oracle (silhouette IoU):")
    main(sys.argv[1], [(int(a), b) for a, b in (p.split(":") for p in sys.argv[2:])])
