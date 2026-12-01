import ast
from pathlib import Path

b = Path("/workspace/shorts/scripts/brief_video.md")
t = b.read_text()

OLD = '''   You may draw the picture with raea instead of the three.js scene. Put a raea
   composition at {project}/scene/EDIT.tsx (React + TypeScript, GPU). frames.py
   then renders it to frames/f_%05d.png and the rest of the pipeline is the same.
   Read the skill first: /workspace/tools/raea-dist/raea/share/raea/skills/raea/SKILL.md
   and skills/raea/3d/{scene,lights,materials,post}.md. Keep durationInFrames
   equal to round(look.json format.dur * fps), keep the width and height, and do
   not set "v2" in look.json unless your composition draws the captions.
   Check one frame before the full render:
     raea render scene/EDIT.tsx -o /tmp/f.png --frame 30
   raea runs about 50 ms a frame at 1080x1920 on this machine.'''

NEW = '''   DRAW WITH raea. That is the default now.

   Write {project}/scene/EDIT.tsx (React + TypeScript) and the pipeline renders it
   with the GPU engine. frames.py copies /workspace/shorts/kit into
   {project}/scene/kit before it renders, so import the house style, never raw numbers:

     import { Stage } from "./kit/stage";
     import { Prop, PropMeta } from "./kit/prop";
     import { Ring, Bar, Arrow } from "./kit/marks";
     import { Caption, Kicker, Badge, Callout } from "./kit/type";
     import { Push, Orbit, Top, Macro, Low } from "./kit/rig";
     import { C, distanceFor } from "./kit/theme";

   The shape of the file:

     registerRoot(() => <Composition id="<id>" component={Shot}
       width={720} height={1280} fps={30} durationInFrames={round(dur*fps)} />);

   Rules:
   - Read {project}/scene/spec.json: one entry per beat, with shot, text, words,
     props and marks. One <Stage> per shot, one camera rig per beat, one caption
     per beat, at most two marks.
   - Props come from /workspace/assets/shelf/index.json: only rows with
     "ok": true. Copy the asset folder into {project}/media/<id>/ and give
     <Prop meta={...} at={[x,z]} height={...} />. meta.size_m gives the real size.
   - Model rotation is [x, y, z] in radians, not a quaternion.
   - Captions: pass the beat with its words in frames, the kit colours the word
     being spoken. Keep text above y=980 and inside 44 px margins.
   - Keep durationInFrames equal to round(spec.format.dur * fps), width 720,
     height 1280, fps 30.

   Check one frame before the full render:
     raea render scene/EDIT.tsx -o /tmp/f.png --frame 30
   Then render the whole thing through the pipeline (stage frames). raea costs
   about 25-40 ms a frame at 720p. If a beat looks empty, dark, or the subject
   is under a third of the frame height, fix it and render again. Two fix passes.

   Read the skill when you need more: share/raea/skills/raea/SKILL.md and
   3d/{scene,lights,materials,post,assets}.md under
   /workspace/tools/raea-dist/raea/.
   Set "v2": true in look.json when the composition draws its own captions
   (export.py then skips the subtitle burn).'''

assert t.count(OLD) == 1
t = t.replace(OLD, NEW, 1)
b.write_text(t)
print("brief: role c on raea")
