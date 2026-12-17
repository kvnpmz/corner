"""Package the two encoded films and eight matched frames into an offline viewer."""

from pathlib import Path
from PIL import Image
from base64 import b64encode
from io import BytesIO
import re

root = Path(__file__).resolve().parents[1]


def package(m):
    key = m[1]
    if key in ("wide", "tight"):
        movie = "Stella.mp4" if key == "wide" else "Stella_Close.mp4"
        return "data:video/mp4;base64," + b64encode((root / movie).read_bytes()).decode()
    path = root / "Stella_Close.png" if key == "portrait" else root / "matched" / (key + ".png")
    buf = BytesIO()
    Image.open(path).save(buf, format="JPEG", quality=97, subsampling=0)
    return "data:image/jpeg;base64," + b64encode(buf.getvalue()).decode()


if __name__ == "__main__":
    template = Path(__file__).with_name("viewer.html").read_text()
    (root / "Stella_Review.html").write_text(
        re.sub(r"\{\{(\w+)\}\}", package, template), encoding="utf8"
    )
