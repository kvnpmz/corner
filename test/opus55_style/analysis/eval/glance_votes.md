# Forced-choice style votes (glance, deepseek-v4.1-flash)

Prompt: image 1 = reference style; images 2 and 3 = candidates. "Ignore subject
matter and composition; judge only rendering style (texture resolution and
pixelation, lighting quality, colour grading and contrast, remastered PS2-era
cutscene feel). Which candidate matches the reference more closely?"
Each pair was asked in both orders to expose position bias.

mine = final settings still (`mine_f1.png`, frame 1, 75% render + post.py v4 grade)

| reference | candidate 2 | candidate 3 | vote |
|---|---|---|---|
| fragtoons A f_003 | mine | Corner Part 12 | mine |
| fragtoons A f_003 | Corner Part 12 | mine | Corner ("image 3 has smoother modern lighting, bloom, crisper textures") |
| fragtoons B f_003 | mine | Corner Part 12 | mine |
| fragtoons B f_003 | Corner Part 12 | mine | mine |
| fragtoons A f_006 | mine | Corner Part 11 | mine |
| fragtoons A f_006 | Corner Part 11 | mine | mine |
| fragtoons B f_006 | mine | Corner Part 11 | mine |
| fragtoons B f_006 | Corner Part 11 | mine | mine |

7 / 8 for this experiment over the current Corner look. The one dissent came from the
second-position slot for fragtoons A and names the remaining gap: the cabin
reference is crisper and harsher than my smoother lighting and bloom.
A flash VLM is a noisy judge; this backs up the numbers in look_stats rather
than replacing them.
