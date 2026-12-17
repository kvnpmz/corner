"""Extract study crops from the four primary reference clips and two prior tests.

Study only: nothing here is consumed by the experiment renderer.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "crops"
OUT.mkdir(parents=True, exist_ok=True)

REF = ROOT / "test" / "claude_artdirection" / "refs"
CED = ROOT / "test" / "gpt_amberlift" / "proofs"
VES = ROOT / "test" / "copperline" / "proof"

# (label, source image, box in 720x1280 coords, zoom)
JOBS = [
    ("frag1_wood_wall", REF / "frag1/f_002.jpg", (0, 120, 480, 640), 2),
    ("frag1_fire_kettle", REF / "frag1/f_002.jpg", (420, 420, 720, 960), 2),
    ("frag1_blanket_boots", REF / "frag1/f_002.jpg", (160, 760, 700, 1240), 2),
    ("frag1_arms_hands", REF / "frag1/f_002.jpg", (70, 560, 420, 860), 3),
    ("frag1_window_snow", REF / "frag1/f_002.jpg", (200, 280, 480, 640), 3),

    ("frag2_plaster_window", REF / "frag2/f_008.jpg", (100, 140, 560, 760), 2),
    ("frag2_cobbles", REF / "frag2/f_008.jpg", (240, 860, 720, 1280), 2),
    ("frag2_musicians", REF / "frag2/f_008.jpg", (30, 540, 700, 1060), 2),
    ("frag2_flowers", REF / "frag2/f_008.jpg", (0, 720, 330, 1020), 3),
    ("frag2_lantern_sky", REF / "frag2/f_008.jpg", (400, 120, 720, 460), 3),

    ("pj1_driver_face", REF / "pj1/f_025.jpg", (360, 300, 720, 760), 2),
    ("pj1_driver_arm_mug", REF / "pj1/f_025.jpg", (0, 560, 560, 900), 2),
    ("pj1_car_building", REF / "pj1/f_025.jpg", (0, 0, 720, 420), 2),
    ("pj1_office_woman", REF / "pj1/f_010.jpg", (380, 290, 720, 760), 2),
    ("pj1_suit_group", REF / "pj1/f_002.jpg", (0, 300, 520, 700), 2),

    ("pj2_boy_face", REF / "pj2/f_010.jpg", (170, 250, 480, 590), 3),
    ("pj2_boy_sweater_hands", REF / "pj2/f_010.jpg", (20, 560, 700, 1010), 2),
    ("pj2_teacher", REF / "pj2/f_004.jpg", (250, 180, 700, 720), 2),
    ("pj2_class_backdrop", REF / "pj2/f_010.jpg", (420, 40, 720, 400), 3),
    ("pj2_desk", REF / "pj2/f_010.jpg", (0, 960, 720, 1280), 2),

    ("cedar_face", CED / "0.png", (300, 560, 600, 880), 2),
    ("cedar_jacket_fur", CED / "0.png", (80, 760, 640, 1260), 2),
    ("cedar_hands_mug", CED / "0.png", (460, 1110, 900, 1400), 2),
    ("cedar_lamp_window", CED / "0.png", (500, 60, 1080, 760), 1),
    ("cedar_food_table", CED / "0.png", (60, 1340, 1080, 1900), 1),

    ("vespro_face", VES / "000.png", (180, 250, 420, 540), 3),
    ("vespro_shirt_arm", VES / "000.png", (40, 480, 460, 900), 2),
    ("vespro_cat", VES / "000.png", (360, 520, 720, 960), 2),
    ("vespro_flowers_wall", VES / "000.png", (0, 780, 370, 1140), 2),
    ("vespro_backdrop", VES / "000.png", (360, 140, 720, 620), 2),
]


def main():
    for label, src, box, zoom in JOBS:
        im = Image.open(src).convert("RGB")
        c = im.crop(box)
        c = c.resize((c.width * zoom, c.height * zoom), Image.LANCZOS)
        c.save(OUT / f"{label}.png")
        print(label, c.size)


if __name__ == "__main__":
    main()
