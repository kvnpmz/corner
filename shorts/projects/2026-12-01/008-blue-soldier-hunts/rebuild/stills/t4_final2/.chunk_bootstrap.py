import importlib.util, json, sys
from pathlib import Path
module_path, layout_path, frame, part, engine, settings = sys.argv[-6:]
frame, part, engine, settings = int(frame), Path(part), engine, json.loads(settings)
spec = importlib.util.spec_from_file_location("chunk_scene_module", module_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
import bpy
scene = bpy.context.scene
scene.render.engine = engine
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(part)
if engine == "CYCLES":
    scene.cycles.device = "CPU"
    scene.cycles.samples = settings.get("samples", 16)
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
else:
    scene.eevee.taa_render_samples = settings.get("samples", 16)
mod.build_scene(json.loads(Path(layout_path).read_text()), frame, settings)
bpy.ops.render.render(write_still=True)
