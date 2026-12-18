# S5 — substitution record (implementer's amendment)

The route below replaces parts of C1-C7. Everything here is a route change, not a spec change:
R1-R10 and I1-I7 are untouched.

| item | substitution | why |
|---|---|---|
| C2 | the chamfer is on the **first block north of the junction** (the corner you stand at when you are at the junction), not on the block south of it | a chamfer on the south block's NE corner faces away from all three cameras. The north block's SE corner faces the shot-1/2 cameras, and the man can stand 2.3 m from its door. |
| C3 | the far corner block stays **on the facade line** (no 3-4 m setback); the "lower terrace behind" is the dark far run at y > 95 | a 3 m setback moves the door 3 m further from the man and breaks R10's 3 m; the setback was the *distance* the door had to lose, not gain. R3 is met by the dark far run (brick/corrugated) instead. |
| C5 | shopfront recess is **0.17-0.19 m via piers proud of the wall**, not a 0.30 m carve | sculta's per-material union rejects the coplanar seams a carved ground floor leaves (non-manifold at z 2.6). The glass sits 0.17 m behind the pier faces, which is the property R6 measures. |
| C4 | shot 1 uses a **22 mm** lens (not 24) and stands on the corner pavement | at 24 mm the man was 0.31 of frame height and the sky 40 %; 22 mm at 7.0 m gives 0.29 and 45.9 % sky. |
| —  | `to_sculta(..., with_cards=True)` | the shipped call was `with_cards=False`, so **every door, window and sign card was dropped**: the baseline had no doors at all, only sills. R2's door could not exist until this was fixed. |
| —  | material tints on the existing maps (asphalt, pavement, kerb, stucco, window cards, door, metal) | no new maps (I3). The asphalt under the film's warm grade lands outside the palette measure's saturation class; a neutral tint puts the road *at* the reference's #46423C (dE 2.7 on frame 719). |
