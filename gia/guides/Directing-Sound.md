# Building the soundtrack

[Directing](DIRECTING.md) · [Order of work](DIRECTING.md#the-order-of-work) · [Film files](DIRECTING.md#files)

## Sound

GIA places the voices. Add everything else in `sound.lua`. The bench creaks nine frames before Gus answers. The expressions below act on whole sound buffers.

**Sample file** `sound.lua`

```lua
local mix = {gain=0}
local position = {M=-.075,G=.075}

function mix.levels(e)
    return {pan=position[e.speaker] or 0}
end

function mix.design(s)
    s.fx("room",{db=-49})
    s.fx("traffic",{at=30,seconds=4.1,db=-43})
    local t = s.clock(.25)
    local turn = 2*math.pi
    local creak = s.sin(turn*310*t + 6*s.sin(turn*19*t))*s.exp(-14*t)
    s.add("foley",creak,{line="adopted",frame=-9,db=-30,pan=.3})
end

return mix
```

* **House sounds.** `s.fx("cloth",{at="cue.offer.peak-9",db=-43,pan=.1})` follows a cue. Use `room` to the end of the film or `traffic` for atmosphere. The foley choices are `knock`, `cloth`, `paper`, `click` for a switch, `latch` for a catch or a handle and `door` for a car or house door shutting. Set `seconds` or `["until"]` for length. Set `fade` in seconds for edges and `seed` to keep the same texture when you move it.
* **Your own sound.** `s.clock(seconds)` gives time in seconds for each sample. `s.air(rng(416),n,low,high)` gives n samples of filtered noise. `s.raw("media/bell.wav")` reads a recording that belongs to this film. `s.time(x)` gives a clock the length of x. Use `#x` for its length in samples. Keep sample arithmetic on whole buffers. There are 1,600 samples per frame at 48 kHz.
* **Placing it.** `s.add("foley",x,{frame="cue.offer.peak",offset=200,db=-32,pan=.1,fade=.005})` plays mono or stereo 200 samples after that cue. With `line`, use a numeric frame relative to the line’s first sample. Without `line`, count from the start of the movie. `when("cue.offer.peak")` gives the frame. Set `db` on every added clip. A negative pan goes left.
* **Layers.** Only voices in `dialogue`. Put echoes and tails in `atmosphere`, actions in `foley` and music in `music`. The lines are in `s.events`. Each has `id`, `speaker`, `text`, `startSample` and `endSample`. The whole film lasts `s.samples` samples. Use `s.stem("foley")` for the raw stereo layer. The functions `set`, `multiply`, `overlay` and `saturate` can work on a range of samples.
* **The owner’s music.** Name a track in `library/music` without copying it into your film. GIA records which one it uses. `s.radio("music/neon_drive.wav",{at="moment.on",db=-33})` starts a radio in the scene. That level is for silence between lines. `under=.6` keeps six tenths of the sound during speech. `start` chooses a second in the recording. Earlier films start `neon_drive.wav` at the beginning and `skyline_car.mp3` on a downbeat at 19.26 or 20.46 seconds.
* **Distance.** Use `heard="near"` for a small nearby speaker, `"muffled"` behind glass or a wall, `"distant"` far off or down a phone, or `"full"` for the record itself. In that same options table, `["then"]={{"moment.shut","muffled",-40,20}}` takes 20 frames to put the sound behind glass while the song keeps its place. Leave off 20 to change on the cut.
* **Starting the car.** `s.engine({at="moment.catch",key="moment.key",leave="moment.go",db=-27})` strains from `key`, catches at `at` and idles. From `leave` it pulls away. Use `heard` and `["then"]` as for the radio.

**The voices.** GIA treats the dry take. A custom `mix.process(e,x)` replaces that step and must keep its length. Start with `local a=require("house.audio")` in the file and `local y=a.speech(x)` in the function. Work from y and return the result. `mix.levels(e)` can return `{db=-17.5,pan=.075,fade=.002}`. In the example `e.speaker` selects the voice’s position on the bench. Marv is a little left of centre, Gus a little right and the bus speaker in the middle. Use `e.id` to change just one line. Footsteps use `step.actor`. `mix.reflection(s,e,x)` adds the room’s answer to a voice. `gain` sets the level into the final limiter.

**Examples.** The phone in [Part 56](../films/56/sound.lua) uses `filt` for a band, `shelf` for brightness and `peak` with `gaussian` to soften the loudest moments. `interp` makes a volume curve from times and gains. `resample` changes a buffer’s length. For other calls see `./gia help audio` and [the existing designs](Directing-Cast.md#places-to-copy-from).

Measure after `./gia build N prep`. The finished mix must land between −16.5 and −13.8 LUFS with peaks no higher than −1 dBTP. Adjust `gain` and measure again. Check the encoded movie by ear too.
