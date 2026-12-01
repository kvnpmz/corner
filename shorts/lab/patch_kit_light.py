import pathlib

# light levels: 15000 was blowing the floor out
p = pathlib.Path("/workspace/shorts/kit/stage.tsx")
s = p.read_text()
pairs = [
    ('studio:   { ambient: 55,  key: 15000, fill: 2500,  back: 6000',
     'studio:   { ambient: 18,  key: 3200,  fill: 700,   back: 1600'),
    ('overcast: { ambient: 220, key: 9000,  fill: 6000,  back: 3000',
     'overcast: { ambient: 60,  key: 2600,  fill: 900,   back: 900'),
    ('night:    { ambient: 22,  key: 3000,  fill: 400,   back: 14000',
     'night:    { ambient: 8,   key: 700,   fill: 120,   back: 2400'),
    ('table:    { ambient: 120, key: 16000, fill: 3000,  back: 5000',
     'table:    { ambient: 30,  key: 3400,  fill: 800,   back: 1400'),
]
for old, new in pairs:
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)
p.write_text(s)

# caption scrim
p = pathlib.Path("/workspace/shorts/kit/type.tsx")
s = p.read_text()
old = '''  return (
    <div style={{
      position: "absolute", left: Math.round(width * F.pad),'''
new = '''  return (
    <>
      <div style={{
        position: "absolute", left: 0, top: Math.round(height * (F.captionY - 0.12)),
        width, height: Math.round(height * 0.34),
        background: "linear-gradient(to bottom, rgba(6,10,16,0), rgba(6,10,16,0.62))",
      }} />
      <div style={{
        position: "absolute", left: Math.round(width * F.pad),'''
assert s.count(old) == 1, "caption anchor"
s = s.replace(old, new, 1)
old2 = '''      })}
  );
}

export function Kicker'''
new2 = '''      })}
      </div>
    </>
  );
}

export function Kicker'''
assert s.count(old2) == 1, "caption close"
s = s.replace(old2, new2, 1)
p.write_text(s)
print("kit: light levels + caption scrim")
