# Picture comparisons

We drew the same frames twice, first from a private copy of the original film and then from the Lua film in GIA. Each uses its own studio. These comparisons use the clean picture before the encoder and captions. GIA draws through its three geometry workers and three readback slots. Both sides use the saved performance clock.

The columns headed 360 and 720 give the **largest mean absolute difference** of the tested frames in that shot. Zero means an exact match at that width. Each red, green and blue value has a scale of 0 to 255. Corner counts a mean below 5 as a match. The count includes individual colour values that changed over both sizes. The last column shows the single largest change.

## Part 56 · House Rules

I inspected one picture from each of the 38 shots. That included the phone, the light along the bottom of the door, the printed card, the plant’s seat belt and the view through the windscreen. I found no visible jump in the sampled views or legibility problem in the small lettering. Of 136 pictures, 134 were identical.

| Shot | Frames | 360 | 720 | Changed values | Largest change |
|---|---|---:|---:|---:|---:|
| shoe | 0, 11 | 0 | 0 | 0 | 0 |
| offer | 39 | 0 | 0 | 0 | 0 |
| terms | 61, 88 | 0 | 0 | 0 | 0 |
| chair | 123, 156, 185 | 0 | 0 | 0 | 0 |
| iron | 216 | 0 | 0 | 0 | 0 |
| safe | 246, 258 | 0 | 0 | 0 | 0 |
| fern | 293, 308 | 0 | 0 | 0 | 0 |
| count | 339 | 0 | 0 | 0 | 0 |
| under | 370, 386 | 0 | 0 | 0 | 0 |
| quiet | 432, 454, 493 | 0 | 0 | 0 | 0 |
| cold | 525 | 0 | 0 | 0 | 0 |
| poised | 555, 556 | 0 | 0 | 0 | 0 |
| look | 574 | 0 | 0 | 0 | 0 |
| strip | 608, 617 | 0 | 0 | 0 | 0 |
| caught | 643 | 0 | 0 | 0 | 0 |
| speaker | 671, 678 | 0 | 0 | 0 | 0 |
| draw | 714, 740 | 0 | 0 | 0 | 0 |
| gun | 767 | 0 | 0 | 0 | 0 |
| orders | 802, 808 | 0 | 0 | 0 | 0 |
| heel | 847, 864 | 0 | 0 | 0 | 0 |
| echo | 897 | 0 | 0 | 0 | 0 |
| twice | 925, 948 | 0 | 0 | 0 | 0 |
| knock | 987, 988 | 0 | 0 | 0 | 0 |
| bell | 1041, 1049 | 0 | 0 | 0 | 0 |
| where | 1091 | 0 | 0 | 0 | 0 |
| busy | 1111, 1122 | 0 | 0 | 0 | 0 |
| pay | 1172, 1175 | 0 | 0 | 0 | 0 |
| man | 1234, 1249 | 0 | 0 | 0 | 0 |
| room | 1296, 1320 | 0 | 0 | 0 | 0 |
| paris | 1357, 1394, 1419 | 0 | 0 | 0 | 0 |
| home | 1467, 1481 | 0 | 0 | 0 | 0 |
| card | 1524, 1543 | 0 | 7.2338e-7 | 2 | 1 |
| lit | 1553 | 0 | 0 | 0 | 0 |
| back | 1575 | 0 | 0 | 0 | 0 |
| drink | 1604, 1614 | 0 | 0 | 0 | 0 |
| lift | 1655, 1666 | 1.4468e-6 | 0 | 1 | 1 |
| belt | 1699 | 0 | 0 | 0 | 0 |
| ride | 1728, 1757, 1790 | 0 | 0 | 0 | 0 |

I also decoded the complete 720 × 1280 test movie beside the finished release. With their subtitles included, 1,772 of 1,791 frames matched pixel for pixel in the encoded colour space. The remaining 19 were frames 1530 to 1548, during the insert of the card. In the two raw images of that shot sampled at 720, only two single-step colour differences were found. The complete encoded comparison measured an average peak signal-to-noise ratio of 78.30 dB and a minimum of 57.81 dB.
