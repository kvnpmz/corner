"""feasibility.py - can R10 (head >= 110 px) coexist with G-FRAME's 0.45 subject ceiling?

R10 asks for a close shot. G-FRAME caps the subject at 45 % of frame height. Both are ratios of
the FRAME, and the head is 1/7 of the figure, so the two are linked and the answer can be computed
without a render:

    subject = figure / frame_h
    head    = figure / 7

So head_px = subject * frame_h / 7, and with frame_h = 1280:

    subject 0.45 -> head 82 px
    subject 0.22 -> head 40 px

A head of 110 px needs subject = 110*7/1280 = 0.60, which is OUTSIDE G-FRAME's 0.22-0.45 band.

This script states that arithmetic so the conflict is recorded, and computes the head size at the
band's ceiling. It reads nothing and writes nothing.

Conclusion: R10 and G-FRAME's ceiling are mutually exclusive at 1/7 head proportion on a 1280-tall
frame. R10 must be met either by (a) amending G-FRAME's ceiling for a close shot, or (b) lowering
R10's target to the 80-82 px the gate permits.
"""
FRAME_H = 1280
HEAD_FRAC = 1.0 / 7.0
print("frame height %d px; head is 1/%.1f of the figure" % (FRAME_H, 1 / HEAD_FRAC))
print()
print("  %-9s %-12s %-10s" % ("subject", "figure px", "head px"))
for s in (0.22, 0.30, 0.36, 0.40, 0.45, 0.50, 0.60):
    fig = s * FRAME_H
    print("  %-9.2f %-12.0f %-10.1f   %s"
          % (s, fig, fig * HEAD_FRAC,
             "" if 0.22 <= s <= 0.45 else "<-- outside G-FRAME 0.22-0.45"))
print()
need = 110 * 7 / FRAME_H
print("a 110 px head needs subject %.3f" % need)
print("the gate's ceiling (0.45) permits a head of %.1f px" % (0.45 * FRAME_H * HEAD_FRAC))
print()
print("=> R10 as written (>=110 px) and G-FRAME (<=0.45) cannot both hold.")
print("   Options: amend the gate for this shot, or set R10 to <=80 px.")
