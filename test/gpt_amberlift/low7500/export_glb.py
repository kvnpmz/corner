"""Export the shot's waist-up character in one pose for inspection."""

from pathlib import Path
import io, sys, struct, json
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent / "src"))
import scene, paint
from model import Mesh, norm, sat


def export(frame=0):
    m = Mesh(compact=True)
    t = frame / 30
    scene.character(m, t, scene.action(t))
    art = paint.make()
    binary = bytearray()
    views = []
    accessors = []
    materials = []
    images = []
    prims = []

    def add(b):
        views.append(dict(buffer=0, byteOffset=len(binary), byteLength=len(b)))
        binary.extend(b)
        binary.extend(bytes(-len(binary) % 4))
        return len(views) - 1

    def attr(a):
        v = dict(
            bufferView=add(a.astype("<f4").tobytes()),
            componentType=5126,
            count=len(a),
            type="VEC" + str(a.shape[1]),
            min=a.min(0).tolist(),
            max=a.max(0).tolist(),
        )
        accessors.append(v)
        return len(accessors) - 1

    for i, (name, v) in enumerate(m.pack().items()):
        # Bake the original tint into the sRGB texture where constant.
        color = v[:, 8:11]
        scale = np.maximum(color.max(0), 0.0001)
        rgb = sat(art[name] * scale)
        im = Image.fromarray(np.uint8(rgb * 255 + 0.5))
        b = io.BytesIO()
        im.save(b, format="PNG")
        images.append(dict(bufferView=add(b.getvalue()), mimeType="image/png"))
        materials.append(
            dict(
                name=name,
                doubleSided=True,
                pbrMetallicRoughness=dict(
                    metallicFactor=0, roughnessFactor=0.92, baseColorTexture=dict(index=i)
                ),
            )
        )
        uv = v[:, 6:8].copy()
        uv[:, 1] = 1 - uv[:, 1]
        normals = norm(v[:, 3:6])
        assert np.all(np.linalg.norm(normals, axis=1) > 0.99)
        attributes = dict(
            POSITION=attr(v[:, :3]),
            NORMAL=attr(normals),
            TEXCOORD_0=attr(uv),
            COLOR_0=attr(sat(color / scale) ** 2.2),
        )
        prims.append(dict(attributes=attributes, material=i))
    gltf = dict(
        asset=dict(version="2.0"),
        buffers=[dict(byteLength=len(binary))],
        bufferViews=views,
        accessors=accessors,
        images=images,
        textures=[dict(source=i) for i in range(len(images))],
        materials=materials,
        meshes=[dict(name="Cedar Pass", primitives=prims)],
        nodes=[dict(mesh=0, name="Diner")],
        scenes=[dict(nodes=[0])],
        scene=0,
    )
    j = json.dumps(gltf, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    blob = (
        struct.pack("<4sIIII", b"glTF", 2, 28 + len(j) + len(binary), len(j), 0x4E4F534A)
        + j
        + struct.pack("<II", len(binary), 0x004E4942)
        + binary
    )
    Path("Diner_7500.glb").write_bytes(blob)


if __name__ == "__main__":
    export(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
