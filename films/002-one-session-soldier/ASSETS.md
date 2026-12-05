# ASSETS.md — locked asset set (one-session soldier film)

Working directory: `/workspace/films/002-one-session-soldier`. All paths below are relative to it.
No network fetch, no install, no copied reference frame. Source files are local, already-free PolyFork GLBs
(CC BY 4.0 with attribution: `https://polyfork.dev/licensing`). Each SHA-256 is of the exact file used by the render.

| # | Use | Exact path used | Source (local, offline) | SHA-256 | Size / notes |
|---:|---|---|---|---|---|
| 1 | **blue soldier rig** | `media/blue-soldier.glb` | PolyFork id `infantry-rifleman-c1c0a5`, local copy `/workspace/assets/film-kit/kit_parts/infantry-rifleman-c1c0a5.glb`; page `https://polyfork.dev/asset/infantry-rifleman-c1c0a5` | `f3eb218f992f2e37c976b84e6220bdd21a66ede2208e57583f592e0a4781b624` | 805,196 B; 1.823 m tall, pivot at floor, clips `Idle`, `Walk`, `Run`; refinished blue in the render |
| 2 | **red soldier / hologram rig** | `media/red-soldier.glb` | Same PolyFork id `infantry-rifleman-c1c0a5`, same local source as #1; a distinct instance file, not a second model family | `f3eb218f992f2e37c976b84e6220bdd21a66ede2208e57583f592e0a4781b624` | 805,196 B; same rig, refinished red/emissive and held still for the hologram |
| 3 | **bunker kit shell/doorway** | `media/bunker.glb` | PolyFork id `concrete-pillbox-ea855a`, local copy `/workspace/frameloop/assets/polyfork/concrete-pillbox-ea855a.glb`; page `https://polyfork.dev/asset/concrete-pillbox-ea855a` | `5664cea5c9f15cb3c4579d5968634bb6344d0765f57b45b092c79c8de57ef5a2` | 91,512 B; 4 × 4 × 2.17 m, pivot at floor, one doorway mesh; reused as entrance, corridor end and final doorway |
| 4 | **crate / cover** | `media/crate.glb` | PolyFork id `ammo-crate-ee3ec0`, local copy `/workspace/assets/film-kit/polyfork/ammo-crate-ee3ec0.glb`; page `https://polyfork.dev/asset/ammo-crate-ee3ec0` | `298d74669f5c026163b71facbb46d00abfe5d6b16eb0a311f53bad8249589b4d` | 101,216 B; 0.878 × 0.464 × 0.30 m, pivot at floor; instanced as the room's cover |
| 5 | **rifle** | `media/blue-soldier.glb#mesh[7]` (embedded; also in `media/red-soldier.glb#mesh[7]`) | Same PolyFork id `infantry-rifleman-c1c0a5` as #1; the rifle is the soldier kit's seventh glTF mesh primitive group, not a separate download | `f3eb218f992f2e37c976b84e6220bdd21a66ede2208e57583f592e0a4781b624` (containing GLB) | Rifle geometry carried by both rigs; no extra asset file; `aim`/`fire` use the rig's own rifle |
| 6 | **wall panel** | `media/panel.glb` | PolyFork id `public-notice-board-d21c89`, local copy `/workspace/assets/film-kit/kit_parts/public-notice-board-d21c89.glb`; page `https://polyfork.dev/asset/public-notice-board-d21c89` | `c4bd6c8f6863974ef914010e13a68e30255115699f35559bbb4dc24d5ada739a` | 54,780 B; 1.46 × 1.60 m board, pivot at floor; `SIMULATION 47 — FAILED` is raea 3D text on its face |

Total distinct GLB files: 5. Total listed assets including the embedded rifle: 6 (limit 10).
Bunker walls, floor and ceiling are raea-native `Cuboid` scene surfaces authored in `src/scene.tsx`, not additional acquired assets.
Verification command: `sha256sum media/*.glb` — SHA-256s above matched at lock time and are re-checked before delivery.
