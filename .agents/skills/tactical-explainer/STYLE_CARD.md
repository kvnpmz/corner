# STYLE CARD — tactical explainer

**This is a vocabulary, not a shot list.** Every film is a new place with a new piece of blocking.
Nothing below describes a room, a route, a beat, a camera move or a script. If you find yourself
copying a layout out of a previous film, you are not using this card.

Read this before planning. Judge every frame against it, and judge every *choice* against the free
list at the bottom.

---

## 1. Fixed — the style

### Palette (exact)

| Role | Hex |
|---|---|
| Grid wall blue | `#1466D8` |
| Grid line cyan | `#5FD3FF` |
| Ground, pale warm | `#D4D2C8` |
| Ground side / step | `#C8C5BA` |
| Perimeter wall, dark grey | `#30343A` |
| Wall top cap | `#3A3F46` |
| Crate, tan | `#B89A5E` |
| Crate lid, lighter tan | `#C4A76A` |
| Sandbag, sand | `#C0A268` |
| Friendly soldier, blue | `#155DFF` |
| Enemy soldier, red | `#E23A36` |
| Line of sight, orange | `#FF6A33` |
| Muzzle flash, warm | `#FFD27A` |
| Rifle / dark metal | `#23262B` |

No other colours. No tint, grade, vignette or gradient. The pale ground and the blue wall carry the
frame; tan is the only warm mid-tone; orange is the only saturated accent besides the two soldiers.

### Arena grammar

- A **bright blue grid wall** as the backdrop: flat `#1466D8`, pale cyan grid lines standing a few
  millimetres proud, strong and regular. It may be one wall or several meeting at a corner; it is
  always the brightest, most saturated thing in the upper part of the frame.
- A **pale warm ground plane**, flat, no texture, no markings, no reflections.
- **Low dark grey perimeter walls**, chest height or lower, matte, with a slightly lighter top cap.
  They frame the play space; they never wall the camera out.
- **Tan crates** (with a thin lighter lid slab) and **sandbag rows** as the only cover props.
- **Hard sun**, high and off to one side, with long crisp shadows. Soft ambient fill only.
- **No textures. No outlines. No vignette. No lens flare. No film grain. No depth-of-field blur.**
  Shading is flat-ish PBR with a little ambient occlusion; edges are clean geometry.

### Actor read

- **Toy soldiers**: blue = friendly, red = enemy. Same model, same rifle, colour is the only difference.
- Both hold the rifle in a two-handed ready pose at all times (the rig's arms never leave the weapon).
- Each soldier reads at **10–16 % of frame height** in every frame — never a speck, never a portrait.
- The rifle is a real object in the hand: near-black, ~1.1 m, its muzzle exactly where the line of
  sight starts and where a flash appears. It must never float or drift off the hand.

### Line of sight

- **One orange rod** (`#FF6A33`, thin cylinder) from the enemy's muzzle to whatever stops it: the
  friendly soldier, or the face of the cover between them. A small bead at the tip is optional.
- It is a diagram, not a laser: no glow, no bloom, no impact sparks.
- It must never pass through a solid, and its tip must never sit inside one.

### Camera language

- **One continuous move** for the whole film. **No cuts. No handheld noise. No shake.**
- **High three-quarter**: above head height, looking down into the space at roughly 30–45°.
- **Vertical FOV 44–47°** on a 1080×1920 frame.
- The move is authored to the blocking: it may crane, truck, arc or settle, but it never loses both
  soldiers and never enters the set. Smooth, damped, no stops that read as a cut.

### Caption treatment

- **White, bold, heavy black stroke** (stroke ≈ 10 % of the type size), centred, lower third
  (baseline around 83 % of frame height), one line or two, never wider than 88 % of the frame.
- **One phrase at a time.** A phrase is a fragment of the spoken line, not a sentence, and it changes
  on the words being said. A caption is present on every frame.
- The caption sits on the ground, clear of the soldiers' heads and of the line of sight.
- No boxes, no shadow panels, no karaoke colour, no emoji.

### Sound

- **One voice**, close and dry, the only narration. No second speaker, no character voices.
- **−14 LUFS integrated**, true peak ≤ −1.5 dBTP, AAC 48 kHz in the delivered file.
- **A room-tone floor** under everything, quiet enough to be felt, never heard as hiss.
- Optional score and effects, but only where they serve the cut; silence is allowed between beats.

### Delivery

- 1080×1920, 30 fps, H.264 yuv420p, CRF 18, AAC 192 kb/s 48 kHz, EXACT length declared in `film.json`.
- The 3D is raea native TSX. No other renderer.

---

## 2. Free — decide per film, and decide differently from the last one

These are **not** the style. They are choices, and every one of them must be authored for this film:

- **The set layout** — where the ground, walls, grid planes and cover stand; the room's size and shape.
- **Crate arrangement** — how many, what sizes, stacked or single, in lines or scattered.
- **Number of actors** — as many blue or red toy soldiers as the lesson needs (1, 2, 3…); every one
  obeys the actor read above.
- **Props** — pillars, steps, a doorway, a low ridge, a vehicle-sized block: anything that obeys the
  palette and the no-texture rule.
- **Blocking and routes** — where each soldier starts, stands, moves, folds, waits and ends.
- **Number of beats** — 4 to 8. Not six by default.
- **Beat lengths** — uneven is better: a short hook, a long demonstration, a short landing. Timing
  follows the argument, not a grid.
- **Camera path and height** — any single continuous move that suits this blocking (arc, crane, truck,
  push, pull, rise, settle), within 44–47° vFOV.
- **Music** — none, or an authored motif; never a pad by default.
- **Effects** — a shot, footsteps, cloth, a shell casing, a breath: whatever the cut needs.
- **Word count and caption segmentation** — as many words as the argument needs, cut into as many
  phrases as read well.
- **Whether a line of sight exists for the whole film**, as long as the enemy is aiming at something
  the film cares about; if the lesson needs the rod to break, break it on screen.

### The test

For anything you are about to copy from an earlier film, look at that film's frames and ask:

> Is this the style, or was it a choice of that one film?

Style: palette, material, light, camera *language*, caption treatment, actor design, audio discipline.
Choice: the room, the route, the beats, the words, the props, the timing.
When in doubt it is a choice — put it on this list and author it.

### The novelty test

Two films are the same film if they share a room silhouette, a cover arrangement, a blocking diagram
or a camera path — however different the caption text. `scripts/novelty.py` compares the authored
scene structure (wall footprint, crate positions, camera keys, actor path) and fails a repeat.
Change the set and the blocking, not the camera.
