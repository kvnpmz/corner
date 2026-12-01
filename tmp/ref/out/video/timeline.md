---
videomd: 1
part: timeline
shots: 18
tokens: 1486
---

# Timeline

One shot per line: `#<n> start-end (s) | key value | …`. A key ending in `~` is the tools' inference; keys without it are visible on screen or measured directly.
`story` job in the story and the point · `seen` what is on screen · `act` acting (emotion, strength, face) · `camera` camera move · `overlay` overlays · `made~` how it was made (inferred) · `material~` where the material came from (inferred) · `remake` remake route · `flag` needs a second look
Full detail for a shot is in `video/shots/<n>.md` (e.g. `video/shots/07.md`).

```videomd-timeline
#01 0.0-9.0 | seen Game-engine capture: tank roof close-up, camera pulls out to… | camera smooth move | made~ screen recording / screenshot 38% · runner-up 3D render 25% | material~ the user's real material: screen recordi… | remake screen recording · Part 1 | flag low confidence
#02 9.0-17.9 | seen Same game capture, street level: King Tiger '324' parked bes… | camera smooth move | transition dissolve 2.3s | made~ screen recording / screenshot 37% · runner-up 3D render 27% | material~ the user's real material: screen recordi… | remake screen recording · Part 1 | flag low confidence
#03 17.9-21.3 | seen Top-down game capture of a road with a tank, plus a red ring… | camera smooth move | transition dissolve 0.2s | overlay subtitle | made~ live action 44% · runner-up 3D render 27% | material~ the user's real material: live footage | remake reshoot · S1 | flag low confidence,disputed
#04 21.3-25.2 | seen Aged paper page (German manual 'Panzer nahbekampfung') with … | camera smooth move | transition dissolve 0.4s | made~ code / template render 90% · runner-up 3D render 9% | material~ rendered by the creator | remake code render · Part 2
#05 25.2-36.5 | seen Long mixed passage: manual page dissolves to game footage of… | camera smooth move | transition dissolve 0.3s | overlay subtitle, styled text | made~ AI-generated video 33% · runner-up live action 27% | material~ AI-generated | remake AI generation · G1 | flag low confidence,to confirm,disputed
#06 36.5-44.8 | seen Game capture over the shoulder as a white smoke plume swallo… | camera smooth move | transition dissolve 0.3s | made~ screen recording / screenshot 36% · runner-up 3D render 28% | material~ the user's real material: screen recordi… | remake screen recording · Part 3 | flag low confidence
#07 44.8-50.3 | seen Studio render: King Tiger on a seamless grey backdrop, turnt… | camera smooth move | transition dissolve 0.3s | overlay subtitle | made~ 3D render 73% · runner-up AI-generated video 17% | material~ rendered by the creator | remake AI generation / 3D render · G2
#08 50.3-52.2 | seen Close-up of the roof launcher on the same studio tank, cutaw… | camera smooth move | transition wipe 0.4s | overlay subtitle | made~ 3D render 91% · runner-up code / template render 11% | material~ rendered by the creator | remake AI generation / 3D render · G2
#09 52.2-53.3 | seen Studio tank, wider, firing smoke: white plume from the barre… | camera smooth move | transition dissolve 0.2s | overlay subtitle, text | made~ 3D render 69% · runner-up AI-generated video 16% | material~ rendered by the creator | remake AI generation / 3D render · G3
#10 53.3-55.7 | seen Large white smoke cloud enveloping the tank, grainy and soft… | camera smooth move | overlay subtitle, text | made~ 3D render 50% · runner-up AI-generated video 40% | material~ rendered by the creator | remake AI generation / 3D render · G3 | flag low confidence,disputed
#11 55.7-63.9 | seen Black stage: studio tank, red trajectory arc and a white sta… | camera smooth move | overlay subtitle, title | made~ 3D render 88% · runner-up code / template render 15% | material~ rendered by the creator | remake AI generation / 3D render · G4
#12 63.9-66.8 | seen Black stage plus '1.0 SEC' type card over the tank and starb… | camera static | overlay subtitle | made~ 3D render 90% · runner-up code / template render 37% | material~ rendered by the creator | remake AI generation / 3D render · G5
#13 66.8-72.5 | seen Top-down game footage with red ring, '18 YD' measurement lin… | camera smooth move | transition dissolve 0.3s | overlay subtitle, text | made~ AI-generated video 32% · runner-up 3D render 28% | material~ AI-generated | remake AI generation · G5 | flag low confidence,to confirm,disputed
#14 72.5-73.6 | seen Top-down game footage, red disc highlight on the tank on the… | camera smooth move | made~ screen recording / screenshot 37% · runner-up code / template render 12% | material~ the user's real material: screen recordi… | remake screen recording · Part 4 | flag low confidence
#15 73.6-81.8 | seen Top-down game footage of a tank painted red for emphasis, pa… | camera smooth move | transition dissolve 1.9s | overlay subtitle | made~ live action 42% · runner-up 3D render 25% | material~ the user's real material: live footage | remake reshoot · S1 | flag low confidence,disputed
#16 81.8-85.9 | seen Studio shot of an open wooden ammo crate of stick grenades o… | camera smooth move | transition dissolve 0.2s | overlay subtitle | made~ 3D render 67% · runner-up AI-generated video 21% | material~ rendered by the creator | remake AI generation / 3D render · G6
#17 85.9-90.9 | seen Game footage of a tank under a ruined facade with the warnin… | camera smooth move | transition dissolve 0.4s | overlay subtitle, title | made~ 3D render 69% · runner-up code / template render 17% | material~ rendered by the creator | remake AI generation / 3D render · G6
#18 90.9-93.9 | seen Game footage under a paper/document texture with German warn… | camera smooth move | transition dissolve 0.3s | overlay subtitle | made~ AI-generated video 35% · runner-up live action 28% | material~ AI-generated | remake AI generation · G7 | flag low confidence,to confirm,disputed
```
