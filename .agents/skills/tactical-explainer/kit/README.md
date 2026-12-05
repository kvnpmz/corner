# kit/ — the craft, not the content

Everything in here is reusable because it says nothing about *what the film is about*.
There is no room in this folder. No crate positions, no route, no camera keys, no beat list.

## What is here

| file | what it is | use it for |
|---|---|---|
| `pose.ts` | two-bone arm IK, leg chains (STAND / CROUCH / KNEEL), rifle placement, muzzle point, `actorRig()`, `chestPoint()`, RIG_HEIGHT 1.8231 | posing a soldier at any position and yaw and getting a correct rifle/muzzle from it |
| `vec.ts` | `export type Vec3 = [number, number, number]` | the shared world-space point type |
| `media/blue-soldier.glb` | the toy soldier (md5 `72422ce8…`) | both actors, recoloured by `Refinish` |
| `media/rifle.glb` | the rifle (md5 `ca8f1bba…`) | the floating rifle handed by `pose.ts` |
| `media/shot.wav` | one rifle report (md5 `a5dd8fef…`) | optional single sound effect |
| `components.example.tsx` | a working `Soldier` / `Rifle` / `Beam` / `MuzzleFlash` / `Lighting` set, lifted from a finished film | copy into your `src/scene.tsx` and adapt — it imports your `./set` and `./sceneData`, so it is a reference, not a drop-in module |

## What is *not* here, on purpose

The set (`set.ts`), the per-frame logic (`film.ts`), the story, the beats, the caption
words, the camera path, the blocking keys. Those are authored per film — see
`../START_PROMPT.md` and `../STYLE_CARD.md`.

## Copy it in

```
cp kit/pose.ts kit/vec.ts ../../films/NNN-your-topic/src/
mkdir -p ../../films/NNN-your-topic/media && cp kit/media/* ../../films/NNN-your-topic/media/
```

Then read `components.example.tsx` and write your own `scene.tsx`. Do not carry the example's
names, its crate list or its camera into your film — it is a specimen of the craft, not a template.
