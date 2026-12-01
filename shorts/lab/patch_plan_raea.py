import pathlib

# plan.py: smoke profile, raea renderer, ship at 720p
p = pathlib.Path("/workspace/shorts/scripts/plan.py")
s = p.read_text()
s = s.replace('if runtime not in ("fast", "full"):', 'if runtime not in ("smoke", "fast", "full"):')
s = s.replace('    n = 6 if runtime == "full" else 4',
              '    n = 6 if runtime == "full" else (3 if runtime == "smoke" else 4)')
s = s.replace('''        "runtime: %s" % runtime,
        "res: fhd",''',
              '''        "runtime: %s" % runtime,
        "renderer: raea",
        "res: %s" % ("draft" if runtime == "smoke" else "fhd"),''')
p.write_text(s)
print("plan.py: smoke + raea")

# team.py: accept the smoke runtime
p = pathlib.Path("/workspace/shorts/scripts/team.py")
s = p.read_text()
s = s.replace('if runtime not in ("fast", "full"):',
              'if runtime not in ("smoke", "fast", "full"):')
p.write_text(s)
print("team.py: smoke")

# brief role b: ask for the raea stage keys
p = pathlib.Path("/workspace/shorts/scripts/brief_video.md")
s = p.read_text()
old = '''   Build a DIORAMA, not a studio shot. Add these keys and keep model empty:'''
new = '''   Build a DIORAMA, not a studio shot. Keep model empty and add:

     renderer: raea
     rig: studio                  # studio | overcast | night | table
     props:                       # from /workspace/assets/shelf/index.json, ok rows only
       - {id: potted_plant_01, at: [0, 0]}
       - {id: wooden_crate_01, at: [0, -0.75]}

   Each scene takes a shot, one or two marks, and text that the marks can show:

     - shot: macro                # product, macro, top, orbit, wide, detail
       text: "The glaze is not smooth."
       marks:
         - {kind: ring, at: [0, 0], r: 0.3}
         - {kind: bar, from: [-0.6, 0.9], to: [0.6, 0.9]}
         - {kind: arrow, from: [0.4, 0.05, 0], to: [0.4, 1.0, 0]}

   Marks: ring, disc (on the ground), bar, arrow. Never write a word the film
   cannot show: the checker rejects motion, bodies and parts we do not animate.

   The older stage keys still work:'''
assert s.count(old) == 1
s = s.replace(old, new, 1)
p.write_text(s)
print("brief: raea stage keys")
