# GIA idea index

A searchable index of the 157 videos in the folder above, for an AI writer looking for new premises for
GIA (Marv and Gus, formerly The Corner). 86 are memes or jokes, 71 are not.
Built on 2026-12-28 and corrected the same day after a second review. The original videos were not changed.

## Files

| File | What it holds |
|---|---|
| `MEME_CONCEPTS.md` | Start here. 25 ranked concepts, grouped by type of joke. |
| `concepts.json` | One record for each of the 86 memes: premise, twist, why it works, tags, joke type, `corner_fit`, adaptation idea, warnings, notes. |
| `index.csv` | One row for each of the 157 videos: id, filename, meme or not, tags, summary, warnings, notes. UTF-8. |

`id` is the Instagram post code at the end of each filename.

## How to use it (for the writer)

1. Start with the [owner’s rules](../../../gia/guides/MASTER.md) and [writing guide](../../../gia/guides/WRITING.md). They outrank anything here.
2. Read `MEME_CONCEPTS.md`. For more, filter `concepts.json` by `corner_fit` of 4 or 3, or by `joke_type`.
3. Take the **mechanism** of a joke, never its wording, footage, music or performer. The show needs original material.
4. Treat each adaptation line as a seed. It has no script and no rhyme yet.
5. From the `gia/` folder, run `./gia batch stories` to check for similar premises. Use `./gia index film N` for an earlier release or `./gia index film N --local` for a GIA release. See [release history](../../../gia/guides/history/README.md) for scripts and cards. The “Close to Part N” notes only cover the original review.
6. Skip anything marked `Do not adapt` or `Already a film`.

## Scores

`corner_fit` is a judgement call, not a measurement.

| Score | Meaning | Memes |
|---|---|---|
| 5 | Maps straight onto a Marv/Gus two-hander, with room to escalate and turn | 3 |
| 4 | Strong engine that needs some building | 22 |
| 3 | A usable beat, not a whole film | 32 |
| 2 | Weak transfer: leans on a face, sound, edit or fandom | 23 |
| 1 | Nothing to use, or unsuitable | 6 |

A video is a **meme** when its main point is to be funny. Tutorials, explainers, adverts, motivation and lifestyle
clips are **not_meme**, even with a joke in them.

## Content warnings

These describe the source video. All of it is reference only, warning or not.

| Warning | Videos |
|---|---|
| third-party music | 132 |
| identifiable private person | 98 |
| third-party footage | 44 |
| ad or promo | 44 |
| suggestive | 31 |
| health or money claim | 24 |
| sensitive topic | 24 |
| public figure | 19 |
| profanity | 14 |
| minor visible | 14 |
| violence or weapons | 6 |
| offensive stereotype or slur | 5 |
| body or appearance mockery | 5 |
| explicit | 5 |
| drugs or alcohol | 4 |
| unsafe stunt | 3 |
| ai likeness of real person | 2 |

- **Idea only:** `DaIMBggRiEv`, `DdIl_dBqLHW`, `DYGe5tLNTJt`, `DfNiNc9KD3b`, `DfOrpuIRSs9`, `DbMtH39xkBY`, `DcCv6YutCp8`, `DgpW453xxr-`.
  People in these may be under 18, so the source is not described here. Never use the footage, likeness, voice or
  wording. Their Marv/Gus lines are about adults and are fine to use; two have none.
- **Minor visible** means someone shown is, or may be, under 18. Age was judged from appearance, so it is uncertain.
- `DhTClOGtZUt` includes film footage of a child. Its idea is on the shortlist; never reuse that footage.
- **Third-party music** means music was found or suspected on the soundtrack; 25 of the notes say "music uncertain".
  Nobody listened, no track was identified and no licence was checked, so assume all of it is copyrighted.
- **Identifiable private person** covers ordinary creators too. Nobody was identified from their face.

## How it was made

- Each video was sampled at 6 to 20 timestamped frames, first second to last, and the frames were looked at.
- Speech was transcribed on this computer with Parakeet, so no audio or video file left it. The still frames and
  spectrograms were read by the AI model doing the indexing, which runs in the cloud, so those images did.
- The project's `watch-skill` could not start on this machine, so frames and transcripts stood in for it.
- Music was judged from audio spectrograms, with a second, zoomed pass over videos first marked as having none.
- Five agents each took about 31 videos under one rubric. The shortlist was then checked again against its frames.
- A second review sorted every video again before seeing these answers, sampled each video then on the shortlist at 23
  frames, and compared the ideas with earlier episodes. Its corrections are included.

## Limits

- **Outside the shortlist, most descriptions had one pass**, with only spot checks. Watch the video before relying on one.
- Only the shortlist and the ideas changed in the second review were compared with earlier episodes.
- Frames are samples, so a quick cut or a briefly shown caption can be missed.
- Transcripts can be wrong or empty, especially over songs or languages Parakeet doesn't cover.
- Jokes that depend on tone of voice or a particular sound may be scored too low.
- Tags and scores were given by different agents and may not be perfectly even.
