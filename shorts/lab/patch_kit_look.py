import pathlib

# 1. darker studio so white type has something to sit on
p = pathlib.Path("/workspace/shorts/kit/stage.tsx")
s = p.read_text()
old = 'studio:   { ambient: 85,  key: 24000, fill: 4000,  back: 9000,  sky: "#232A33", floor: "#8A9099", exposure: 1.0, fog: [9, 26] },'
new = 'studio:   { ambient: 55,  key: 15000, fill: 2500,  back: 6000,  sky: "#20262E", floor: "#6E747C", exposure: 0.85, fog: [9, 26] },'
assert s.count(old) == 1
s = s.replace(old, new, 1)
p.write_text(s)

# 2. caption scrim: a dark band under the words
p = pathlib.Path("/workspace/shorts/kit/type.tsx")
s = p.read_text()
old = '''  return (
    <div style={{
      position: "absolute", left: Math.round(width * F.pad),'''
new = '''  return (
    <>
      <div style={{
        position: "absolute", left: 0, top: Math.round(height * (F.captionY - 0.10)),
        width, height: Math.round(height * 0.30),
        background: "linear-gradient(to bottom, rgba(6,10,16,0), rgba(6,10,16,0.55))",
      }} />
    <div style={{
      position: "absolute", left: Math.round(width * F.pad),'''
assert s.count(old) == 1
s = s.replace(old, new, 1)

old2 = '''      })}
    </div>
  );
}

export function Kicker'''
new2 = '''      })}
    </div>
    </>
  );
}

export function Kicker'''
assert s.count(old2) == 1
s = s.replace(old2, new2, 1)
p.write_text(s)
print("kit: darker studio + caption scrim")
