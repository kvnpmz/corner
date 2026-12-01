import json
from pathlib import Path

p = Path('/workspace/tmp/ref/out/review_answers.json')
a = json.loads(p.read_text())

A = {
 1: ({"screen_capture": .92, "cg_3d": .08},
     "Game-engine capture: tank roof close-up, camera pulls out to a ruined street. Flat game lighting, no sensor noise, cloth/foliage textures repeat. Film-grain + paper overlay added in post.",
     ["hard-edged game geometry", "no photographic noise", "camera move is engine-driven (smooth dolly, no handheld micro-shake)", "repeating foliage/ground textures"]),
 2: ({"screen_capture": .9, "cg_3d": .1},
     "Same game capture, street level: King Tiger '324' parked beside rubble, five crew figures. Slow lateral move; gameplay-scale detail.",
     ["game asset detail level", "uniform lighting", "no noise", "same world as shot 1"]),
 3: ({"screen_capture": .9, "cg_3d": .1},
     "Top-down game capture of a road with a tank, plus a red ring graphic drawn over it (overlay, not in-engine).",
     ["in-engine terrain tiles", "overlay ring has clean vector edges", "camera is an engine free-cam"]),
 4: ({"code_render": .85, "still_motion": .15},
     "Aged paper page (German manual 'Panzer nahbekampfung') with typewriter text and a line-art tank diagram animating on. Scanned texture + motion-graphics text.",
     ["document texture is a still image", "text appears on a fixed baseline (MG typing)", "line diagram is vector, not scanned"]),
 5: ({"screen_capture": .7, "code_render": .3},
     "Long mixed passage: manual page dissolves to game footage of infantry closing on the tank, then a smoke cloud. Likely two or three cuts merged; see split_suggestion.",
     ["two distinct source looks inside one span", "document page is static", "game footage returns"]),
 6: ({"screen_capture": .88, "cg_3d": .12},
     "Game capture over the shoulder as a white smoke plume swallows the tank; camera drifts.",
     ["engine smoke particles", "no photographic grain", "overlay caption only"]),
 7: ({"cg_3d": .85, "ai_video": .15},
     "Studio render: King Tiger on a seamless grey backdrop, turntable-style orbit. Clean product lighting, no environment, no grain until the film overlay.",
     ["seamless studio backdrop", "perfectly even key light", "geometry stable, no texture boiling", "no game terrain"]),
 8: ({"cg_3d": .8, "code_render": .2},
     "Close-up of the roof launcher on the same studio tank, cutaway highlighting the hatch; caption 'around, locked at 50 degrees'.",
     ["studio lighting", "clean geometry", "highlight is an added graphic"]),
 9: ({"cg_3d": .85, "ai_video": .15},
     "Studio tank, wider, firing smoke: white plume from the barrel on the grey backdrop.",
     ["same seamless set", "smoke is a simulation/particle pass", "stable geometry"]),
 10: ({"ai_video": .55, "cg_3d": .45},
     "Large white smoke cloud enveloping the tank, grainy and soft. Reads as generated or a heavy particle composite; no hard edges, no set.",
     ["smoke has no engine particle structure", "edges drift and boil", "no stable geometry visible"]),
 11: ({"cg_3d": .7, "code_render": .3},
     "Black stage: studio tank, red trajectory arc and a white starburst burst drawn on top. Pure diagram shot.",
     ["black seamless stage", "trajectory line is vector", "starburst is a 2D effect"]),
 12: ({"cg_3d": .65, "code_render": .35},
     "Black stage plus '1.0 SEC' type card over the tank and starburst; the burst is the timed beat.",
     ["stage and tank are 3D", "type and burst are graphics", "no camera parallax"]),
 13: ({"screen_capture": .9, "code_render": .1},
     "Top-down game footage with red ring, '18 YD' measurement line and a red paint-highlight over the tank.",
     ["terrain tiles", "vector ring and measurement", "engine shadows"]),
 14: ({"screen_capture": .9, "code_render": .1},
     "Top-down game footage, red disc highlight on the tank on the road.",
     ["engine terrain", "flat game shading", "vector highlight"]),
 15: ({"screen_capture": .85, "cg_3d": .15},
     "Top-down game footage of a tank painted red for emphasis, passing ruined buildings.",
     ["game world assets", "engine lighting", "red tint applied over the tank"]),
 16: ({"cg_3d": .85, "ai_video": .15},
     "Studio shot of an open wooden ammo crate of stick grenades on grey, '10 YARDS' stencilled on the lid. Product-style lighting.",
     ["seamless grey set", "even softbox lighting", "geometry precise", "no game terrain"]),
 17: ({"screen_capture": .8, "code_render": .2},
     "Game footage of a tank under a ruined facade with the warning text 'ONLY FIRE FROM TANKS OR EQUAL COVER' burned in.",
     ["engine geometry", "text is a graphic overlay", "flat light"]),
 18: ({"screen_capture": .75, "code_render": .25},
     "Game footage under a paper/document texture with German warning text 'Achtung! ... Brennzeit 1 Sek.'",
     ["engine world", "paper texture is a still overlay", "typewriter text"]),
}

for s in a['shots']:
    i = s['index'] if 'index' in s else int(s['id'].split('_')[-1])
    if i not in A:
        continue
    probs, desc, ev = A[i]
    s['label_probs'] = probs
    s['description'] = desc
    s['evidence'] = ev
    s['image_source'] = 'agent review of keyframe sheets'

a['by'] = 'goose'

# split suggestion for the long merged shot 5
for s in a['shots']:
    if s['id'] == 'shot_005':
        s['split_suggestion'] = {"cuts": [27.5, 31.0], "labels": ["code_render", "screen_capture", "screen_capture"],
                                 "note": "manual page 25.2-27.5, infantry approach 27.5-31.0, smoke 31.0-36.5"}

p.write_text(json.dumps(a, ensure_ascii=False, indent=1))
print('filled', len(A))
