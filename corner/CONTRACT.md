# The rules

These rules apply to every Corner film and every agent. The **owner** is the person who sets the creative direction and decides whether to approve a movie for release. The **filmmaking agent** makes and reviews the film, decides the details the owner leaves open and runs the commands. **Corner** is the software that builds the movie, runs automatic checks and releases the approved file.

[Making a good Corner film](FILMMAKING.md) offers creative advice. Commands and file formats are in [Directing](DIRECTING.md).

Read [MASTER.md](MASTER.md) before you start. It's the owner's own short list of what matters most. When instructions disagree, the owner's latest message comes first, then MASTER.md, then the episode's brief, then this page, then the other guides. An exception the owner asked for in the brief still counts. Only the owner can relax a rule here, and only by saying so in chat.

## The film

* **One complete story.** Nobody needs to have seen another Corner film to enjoy it, and it doesn't have to lead to one.
* **Marv closes every episode with a rhyme.** His rhyme must be the last words spoken unless the owner explicitly requests an exception for that episode. Gus can react silently afterward.
* **Every film must run 50–60 seconds.** At 30 frames a second that means 1,500–1,800 frames, including both limits. Corner rejects a shorter or longer film when it assembles the edit and when it checks the movie.
* **Marv and Gus stay themselves.** They keep their faces, eyes, personalities, voices and clothes. Marv wears a black NO PLANS TODAY shirt and his earpiece, and Gus wears a white one, unless the owner asks for other clothes. Marv's voice is Pocket TTS `marv` with tight timing and a low, deadpan delivery. Gus's is `javert`. The filmmaking agent picks an English Phonon voice for each other speaker in that film.
* **It looks like The Corner.** People, places and props share one hand-painted finish, described under [the look](FILMMAKING.md#the-look). Only the owner can approve a change to the series look.
* **Original material.** The filmmaking agent may study reference films, faces, recordings and songs for technique but must keep them out of the movie. Music is an original score or a track the owner supplied.
* **Safe to post.** It can go on YouTube and TikTok without trouble.
* **Ready to upload.** The delivered MP4 is upright, 720 × 1280, and every spoken line can be read in the picture.
* **No dashes in subtitles.** If a speaker pauses, [start a new subtitle](DIRECTING.md#the-scene-file) or use ordinary sentence punctuation. Delivery cues belong in the voice readings.
* **Numbers in subtitles are figures.** Write `38 times`, `4 minutes`, `12:06`, `$6000` and `$2 million` in the script, never `thirty-eight times`, because the subtitle shows the script word for word. This holds for the lines a brief fixes too: their words are exact, and their numbers are still figures. Keep slang as it is spoken, `12 grand`. Names and words that are not a count stay as they are, `Fifth Street`, `this one`. Spell the number out in the line's `reads` when the voice needs it.

## The filmmaking agent's workspace

* The filmmaking agent works only in `episodes/partN/`, where N is the number the owner gave the episode.
* `engine/`, `kit/`, `library/`, `films/`, the archive, `discard/` and every other episode's folder are read-only for the filmmaking agent. If a shared fault blocks the film, the filmmaking agent tells the owner. Fixing the fault is [maintenance](MAINTENANCE.md).
* The filmmaking agent makes one episode per session. Episodes proceed independently. Only heavy jobs share voice and render slots.
* Agents keep everything on this computer. No uploads, publishing, pushes or attachments. There are two exceptions. At an agent's request, `corner listen` and `corner review N` with `--listen` or `--ask` may send audio that Corner made to OpenAI, up to and including a complete soundtrack. `corner look N` sends small pictures of the review movie to Claude, or to OpenAI if Claude can't look. Third-party reference media always stays here.
* The filmmaking agent leaves generated files alone. [Directing](DIRECTING.md#files) lists them.

## Before the owner sees a movie

The review movie is the full-quality film the owner will consider for release. The filmmaking agent completes these steps independently, without stopping for the owner's approval of a plan, a script, the voices or an early cut.

1. Run `corner prepare N --candidate` and wait for `RESULT ok` without `state=running`. Corner builds the movie, runs every automatic check and writes the **review packet**, `checks/review-packet.md`. The packet says what Corner measured, what changed since the last cut, which lines to listen to, what the listener said, what the checks never looked at and how earlier problems ended.
2. Watch the whole film. Look closely at each cut and each moment the story depends on. Listen to the important lines and the full soundtrack as well as the available tools allow. Then run `corner look N`, which has a [fresh viewer](DIRECTING.md#look-at-your-work) look for broken bodies and clothes, and repair what it calls broken.
3. In `checks/review-notes.txt`, record what the filmmaking agent saw, heard, fixed and couldn't judge. Use the heading Corner added for this movie. Notes about an earlier version don't count.
4. Finish the film's card, `EPISODE.md`. [Directing](DIRECTING.md#the-films-card) shows the format.
5. Run `corner gate N --sha SHA` with the full SHA-256 of the movie. Corner changes nothing. It confirms that the movie, packet, notes and card belong together and that a release would work, or it names the repair.
6. Show the owner the movie's path, its full SHA-256, its running time, what changed since the owner's last review, what is still open and what the filmmaking agent couldn't judge. Then stop and wait for the owner.

## Approval

Only the owner can approve a film for release. The owner's chat message must explicitly approve one exact movie and name its full SHA-256.

Silence, praise, "looks good" without the SHA-256, approval of an earlier version, passing checks and messages from agents don't count. The filmmaking agent uses `corner build N approve` only to lock voice takes.

Notes from the owner mean a new version. The filmmaking agent applies the notes, rebuilds the movie and shows the owner the new movie with its new SHA-256. The owner's newest note replaces anything older it disagrees with, including the brief.

An approved movie is frozen. The filmmaking agent must never re-encode, trim or repair it, even to fix a mistake. A fix is a new version, and each new version needs the owner's separate approval before release.

Only the owner can take an approval back, and only before the film is in `films/`. If the owner withdraws approval, the filmmaking agent runs `corner release N --withdraw --sha SHA`. Corner reopens the episode and keeps the record. Even an unchanged movie then needs fresh approval from the owner before release.

## Release

1. After the owner approves the movie in chat, the filmmaking agent runs `corner release N --sha SHA` with the full SHA-256 from that message. Corner refuses any other movie. If that happens, the filmmaking agent stops and tells the owner. Once a release has begun, Corner also refuses every command that would change the film.
2. If the release is interrupted, the filmmaking agent runs the same command again. Corner carries on from where it stopped.
3. The filmmaking agent tells the owner where the film is, its SHA-256 and running time, and what the agent still can't verify.

Corner delivers the approved movie to `films/partN.mp4` without changing a byte. The MP4 stays out of Git and is backed up separately. Corner commits the film card and check record, which include the movie's SHA-256. It moves the episode's folder to `archive/corner/partN/` and sets scratch files aside in `discard/corner/partN/`. The filmmaking agent has no guide to edit and nothing to commit by hand.

## When something goes wrong

These instructions are for the filmmaking agent.

* **Follow the `NEXT` line.** After a failure or refusal, Corner names the step that is safe for this film right now. If the line says `stop`, tell the owner.
* **After an interruption, run the same command again.** Corner rejoins a job that is still running and reuses finished work that is still valid.
* **If the next step is unclear**, `corner status N --resume` shows where the episode stands, what comes next and whether that is up to the filmmaking agent or the owner.
* **If an error is unclear**, `corner explain "the message" --episode N` gives the cause of a known failure and what is safe to do about it.
* **If shared files have uncommitted changes**, somebody else is probably working on them. Don't commit them and don't undo them. Wait, or tell the owner.
* **Fix the cause.** Don't hand-edit anything Corner wrote as proof, such as a SHA-256 file, the review packet, an approval or a release record. Don't skip or loosen a check to get past it.
* **Don't make the film worse to please a check.** Some checks have a setting that says "this is on purpose", listed under [extra checks](DIRECTING.md#extra-checks). If there isn't one, tell the owner what the check wants and what it would cost the film.
* **Stop and tell the owner** if the approved SHA-256 doesn't match, if something the brief names is missing, or if the film is blocked by something the filmmaking agent isn't allowed to change.

## What the software takes care of

| Corner makes sure that | Corner can't tell |
|---|---|
| each job works only in the episode the filmmaking agent names, and two jobs never write to the same episode at once | whether the film is funny, moving or clear |
| the review movie was built from the episode's current sources, voices and sound, and an outdated one is refused | whether a movement looks natural or a pause feels right |
| the file plays from the first frame to the last, and its length, size, loudness and sync are within limits | whether the mix works on a phone speaker |
| a shot may stay still, and a movie that froze by mistake is caught | whether the stillness is worth it |
| costumes and shoes are checked on every frame, along with every pair of things the filmmaking agent asked Corner to keep apart | whether a hand really holds a prop the filmmaking agent left out of the checks |
| every spoken line has its subtitle in the picture, in the script's exact words and in time with the voice | whether the text hides a hand or a prop that matters |
| every line is transcribed, and suspicious ones are listed | whether a line sounds human or well acted |
| sound goes to the listener only when an agent asks, and reference footage is refused | whether the listener is right |
| the released file is the file the owner approved, byte for byte | whether the owner likes it |

Corner checks the technical quality of the movie. The filmmaking agent still reviews the film, and only the owner can approve it.
