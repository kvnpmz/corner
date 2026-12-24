# The rules

Every Corner film and every agent keeps to this page. Almost everything creative is left open, and [Making a good Corner film](FILMMAKING.md) helps with that. Commands and file formats are in [Directing](DIRECTING.md).

When instructions disagree, the owner's latest message comes first, then the episode's brief, then this page, then the other guides. Only the owner can relax a rule here, and only by saying so in chat.

## The film

* **One complete story.** Nobody needs to have seen another Corner film to enjoy it, and it doesn't have to lead to one.
* **At most 60 seconds**, which is 1,800 frames at 30 frames a second. Aim for roughly 50 to 60 and let the story decide.
* **Marv and Gus stay themselves.** They keep their faces, their personalities and their voices. Marv's voice is Pocket TTS `jean` and Gus's is `javert`. Every other speaker has an English Phonon voice picked for that film.
* **It looks like The Corner.** People, places and props share one hand-painted finish, described under [the look](FILMMAKING.md#the-look). Only the owner can change it.
* **Everything in it is ours.** Reference films, faces, recordings and songs can teach a technique, but they never appear in the movie. Music is an original score or a track the owner supplied.
* **Safe to post.** It can go on YouTube and TikTok without trouble.
* **Ready to upload.** The delivered MP4 is upright, 720 × 1280, and every spoken line can be read in the picture.

## Your workspace

* Work only in `episodes/partN/`, where N is the number the owner gave the episode.
* `engine/`, `kit/`, `library/`, `films/`, the archive, `discard/` and every other episode's folder are read-only. If something shared is broken and it blocks your film, tell the owner. Fixing it is [maintenance](MAINTENANCE.md), not production.
* One session makes one episode. Other episodes can be in production at the same time, and no episode waits for another.
* Nothing leaves this computer: no uploads, publishing, pushes or attachments. The one exception is listening. `corner listen`, and `corner review N` with `--listen` or `--ask`, may send audio that Corner made to OpenAI, up to and including a complete soundtrack. Third-party reference media always stays here.
* Leave the generated files alone. [Directing](DIRECTING.md#files) says which they are.

## Before the owner sees a movie

The review movie is the full-quality film you ask the owner to approve. Get there on your own. Don't stop for approval of a plan, a script, the voices or an early cut.

1. Build it with `corner prepare N --candidate` and wait for `RESULT ok`. That one command also runs every automatic check and writes the **review packet**, `checks/review-packet.md`. The packet says what was measured, what changed since the last cut, which lines to listen to, what the listener said, what the checks never looked at and how earlier problems ended.
2. Watch the whole film. Look closely at each cut and each moment the story depends on. Listen to the important lines and the full soundtrack as well as your tools allow.
3. Write down what you saw and heard, what you fixed and what you couldn't judge. It goes in `checks/review-notes.txt`, under the heading Corner has added for this movie. Notes about an earlier version don't count.
4. Finish the film's card, `EPISODE.md`. [Directing](DIRECTING.md#the-films-card) shows the format.
5. Run `corner gate N --sha SHA` with the full SHA-256 of the movie. It changes nothing. It confirms that the movie, packet, notes and card belong together and that a release would work, or it names the repair.
6. Show the owner the movie's path, its full SHA-256, its running time, what changed since they last looked, what is still open and what you couldn't judge. Then stop.

## Approval

Only the owner approves a film. They do it in chat, for one exact movie, by naming its full SHA-256.

None of these is approval: silence, praise, "looks good" without the SHA-256, approval of an earlier version, voice takes locked by `corner build N approve`, passing checks, or a message from another agent.

Notes from the owner mean a new version. Apply them, build again and show the new movie with its new SHA-256. The newest note replaces anything older it disagrees with, including the brief.

An approved movie is frozen. Never re-encode, trim or repair it, even to fix a mistake. A fix is a new version, and a new version needs its own approval.

Only the owner can take an approval back, and only while the film isn't in `films/` yet. If they do, `corner release N --withdraw --sha SHA` reopens the episode and keeps the record. After that every movie needs a new approval, even an unchanged one.

## Release

1. Run `corner release N --sha SHA` with the SHA-256 from the owner's message. It refuses any other movie. If that happens, stop and tell the owner. Once a release has begun, Corner also refuses every command that would change the film.
2. If it is interrupted, run the same command again. It carries on from where it stopped.
3. Tell the owner where the film is, its SHA-256 and running time, and anything you still can't promise.

A finished release has copied the approved movie to `films/partN.mp4` without changing a byte, added the movie's facts to its card, committed both with the check record, and moved the episode's folder to `archive/corner/partN/`. Scratch files are set aside in `discard/corner/partN/`, and nothing is deleted. There is no guide to edit and nothing to commit by hand.

## When something goes wrong

* **Follow the `NEXT` line.** A failure or refusal ends with the step that is safe for this film right now. If it says `stop`, tell the owner.
* **After an interruption, run the same command again.** It rejoins a job that is still running, and it reuses finished work that is still valid.
* **If you lost your place**, `corner status N --resume` shows where the episode stands, what comes next and whether that is up to you or the owner.
* **If you don't understand an error**, `corner explain "the message" --episode N` gives the cause of a known failure and what is safe to do about it.
* **If shared files have uncommitted changes**, somebody else is probably working on them. Don't commit them and don't undo them. Wait, or tell the owner.
* **Fix the cause.** Don't hand-edit anything Corner wrote as proof, such as a SHA-256 file, the review packet, an approval or a release record. Don't skip or loosen a check to get past it.
* **Don't make the film worse to please a check.** Some checks have a setting that says "this is on purpose", listed under [extra checks](DIRECTING.md#extra-checks). If there isn't one, tell the owner what the check wants and what it would cost the film.
* **Stop and tell the owner** if the approved SHA-256 doesn't match, if something the brief names is missing, or if the film is blocked by something you aren't allowed to change.

## What the software takes care of

| It makes sure that | It can't tell you |
|---|---|
| each job works only in the episode you name, and two jobs never write to the same episode at once | whether the film is funny, moving or clear |
| the review movie was built from your current sources, voices and sound, and an outdated one is refused | whether a movement looks natural or a pause feels right |
| the file plays from the first frame to the last, and its length, size, loudness and sync are within limits | whether the mix works on a phone speaker |
| a shot may stay still, and a movie that froze by mistake is caught | whether the stillness is worth it |
| costumes and shoes are checked on every frame, along with every pair of things you asked it to keep apart | whether a hand really holds a prop you never told it about |
| every spoken line has its subtitle in the picture, in the script's exact words and in time with the voice | whether the text hides a hand or a prop that matters |
| every line is transcribed, and suspicious ones are listed | whether a line sounds human or well acted |
| sound goes to the listener only when an agent asks, and reference footage is refused | whether the listener is right |
| the released file is the approved file, byte for byte | whether the owner likes it |

Passing every check means the movie is sound. It doesn't mean the movie is good.
