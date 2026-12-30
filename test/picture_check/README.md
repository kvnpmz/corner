# The picture check

Can somebody who didn't make a film catch a broken arm before the owner does? Yes. This folder shows how it was tried on 28 December 2026. What came out of it is the command [`corner look`](../../archive/python-corner/tools/corner/README.md#looking-and-listening). [TASK.md](TASK.md) is the job as it was given.

## Why nobody had seen the arm

Gus's sleeve in Part 53 was broken for the whole shot, from 0:03 to 0:05. The logs of the film chats show that none of them opened that shot at more than about a third of its width before the owner complained. At that size it looks fine, and the subtitle hides part of the sleeve.

## What was tried

A fresh chat got one picture for every second of a film, a page of instructions and nothing else.

**First round, 16 chats, pictures at full size.** Claude and GPT both saw the arm. They also complained about small things in the repaired film that the owner had approved.

**Second round, 30 chats, pictures at half size.** The page now says which roughness has always been accepted, and what the owner would send a film back for. Smaller pictures are closer to a phone and cost a third.

| Films, second round | Called broken by Claude | Checked by eye |
|---|---|---|
| Four old versions of Part 53 | all four | the arm the owner complained about |
| Released Part 53, three times | nothing | small gaps at the typing hand and a coat shoulder, all called rough |
| Released Parts 41, 43, 44, 45, 48, 49, 50, 51, 52 | nothing | |
| Released Part 42 | 1 place, 0:04 | the old man's sleeve is an empty tube and his hand hangs beside it |
| Released Part 46 | 4 places, 0:01, 0:09, 0:39 and 0:53 | Gus's cuff is a hollow ring, like in Part 53 |
| Released Part 47 | 1 place, 0:49 | Gus's hand sticks out beside its sleeve at the car door |
| Old version of Part 21 | 1 place, 0:44 | two trouser legs that end at the knee |
| Released Part 21 | nothing | the legs are whole |
| Old version of Part 22, the squat the owner called bizarre | nothing | only rough, so this one was missed |
| Old version of Part 20, clipping | nothing | only rough |

The page was adjusted on Parts 47, 49, 52 and 53. The other films were new to it. In twelve released films it never called something broken that wasn't.

GPT called the arm in Part 53 broken too. It found the faults in Parts 42, 46 and 47 as well, but only called them rough. So it is the substitute.

**The finished tool, 3 chats.** It gives the same answers on the old and the released Part 53, and so does GPT on the old one.

## The first new films

Parts 54, 55 and 56 were finished on the same day, and the tool looked at them as soon as it was installed.

* **Part 54:** nothing broken.
* **Part 56:** Gus's cuff stands open beside the phone for the whole shot, from 0:21.9 to 0:22.9. That is the fault from Part 53 again.
* **Part 55:** the old general's cuff stands open at 0:48 while he salutes. It is there, but only in three frames while the arm comes up. In a batch that would have started a repair for something nobody notices.

So a fault that shows in only one picture now gets a closer look at the frames around it, a tenth of a second apart. Below a third of a second it is only written down. That line was chosen between these three:

| Fault seen in one picture | Counted by eye | Claude, three times | GPT, once |
|---|---|---|---|
| Part 42, 0:04 | 16 frames, the whole shot | 15, 15, 15 | 15 |
| Part 47, 0:49 | about 18 frames | 18, 18, 21 | 15 |
| Part 55, 0:48 | 3 frames | 3, 3, 3 | 3 |

The finished version then looked at four whole films again. The old Part 53 and Part 47 were broken, the released Part 53 was not, and Part 55's salute was only written down. That makes 70 chats in all.

**What became of them.** The owner asked for the cuff in Part 56 to be closed, a film chat closed it, and nothing was called broken afterwards. The chats that finished Parts 54 to 56 had their new versions looked at without being told to, four times in all, and nothing was broken. In the released Part 55 a cuff shows a small gap at 0:49. It lasts about six frames, the closer look counted three, and it was only written down.

## What it showed besides

The same hollow sleeve is in five of the sixteen films from Part 41 to 56, and for a blink in a sixth. Each time the hand bends sharply away from its arm and the open end of the sleeve faces the camera. Nobody has looked into why, or whether the engine could close that gap. That would be a job of its own.

## Files

* `answers/` holds every answer, one line about each picture and all findings. `answers/v3` is from the finished tool and has the findings only.
* `look.py` and `VIEWER.md` are the program and the page of the second round. The tool uses the same page.
