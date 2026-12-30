# Picture comparisons

We drew the same frames twice, first from a private copy of the original film and then from the Lua film in GIA. Each uses its own studio. These comparisons use the clean picture before the encoder and captions. GIA draws through its three geometry workers and three readback slots. Both sides use the saved performance clock.

I examined paired views from all 129 shots. Each was drawn at 360 × 640 with no multisampling, then 720 × 1280 with four samples. Of the 496 pictures, 468 were identical. Of the 857,088,000 colour values, 100 differed. At full size, each difference was only one step. The individual shot tables include the frame numbers so that the same views can be called up again.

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

## Part 31 · Scheduling Conflicts

The 26 shot comparisons include the scooter passing the parked coupe, the striped shadow in the office, the marks on the daily schedule, the pistol on the desk and the writing across both shirts. I could read the four tasks and see the same checks in their boxes. All 110 samples matched exactly.

| Shot | Frames | 360 | 720 | Changed values | Largest change |
|---|---|---:|---:|---:|---:|
| agency | 0, 22 | 0 | 0 | 0 | 0 |
| desk | 59, 75 | 0 | 0 | 0 | 0 |
| denial | 119, 126 | 0 | 0 | 0 | 0 |
| three | 178, 187 | 0 | 0 | 0 | 0 |
| answer | 238, 248 | 0 | 0 | 0 | 0 |
| birthday | 297 | 0 | 0 | 0 | 0 |
| engagement | 340 | 0 | 0 | 0 | 0 |
| even | 357, 383 | 0 | 0 | 0 | 0 |
| private | 416, 454, 476 | 0 | 0 | 0 | 0 |
| file | 522, 535 | 0 | 0 | 0 | 0 |
| across | 578, 595 | 0 | 0 | 0 | 0 |
| hours | 652, 654 | 0 | 0 | 0 | 0 |
| check | 714, 740, 773 | 0 | 0 | 0 | 0 |
| social | 809 | 0 | 0 | 0 | 0 |
| omission | 833, 859 | 0 | 0 | 0 | 0 |
| knew | 892, 906 | 0 | 0 | 0 | 0 |
| entitled | 943, 952 | 0 | 0 | 0 | 0 |
| zero | 987, 1011 | 0 | 0 | 0 | 0 |
| outrage | 1045, 1071 | 0 | 0 | 0 | 0 |
| refuse | 1097 | 0 | 0 | 0 | 0 |
| ordinary | 1130, 1135 | 0 | 0 | 0 | 0 |
| allow | 1178, 1190 | 0 | 0 | 0 | 0 |
| lost | 1229, 1249 | 0 | 0 | 0 | 0 |
| testimony | 1309, 1368, 1391, 1428, 1487 | 0 | 0 | 0 | 0 |
| silence | 1547, 1595, 1606 | 0 | 0 | 0 | 0 |
| irreplaceable | 1666, 1694, 1726 | 0 | 0 | 0 | 0 |

## Part 47 · Wrong Bank

I saw the note, the metal tray, the two bank signs and the eight ticks on the sign-in sheet in both versions. I also compared frame 1464 at its full early-cut size. Five pixels at the top of the car window changed, including one with a difference of 11 in blue. The full-size frame was identical. All 58 full-size samples and the other 57 smaller pictures matched exactly.

| Shot | Frames | 360 | 720 | Changed values | Largest change |
|---|---|---:|---:|---:|---:|
| lights | 0, 7 | 0 | 0 | 0 | 0 |
| fifty | 22 | 0 | 0 | 0 | 0 |
| regular | 36 | 0 | 0 | 0 | 0 |
| trayback | 56, 58 | 0 | 0 | 0 | 0 |
| news | 86 | 0 | 0 | 0 | 0 |
| arrive | 112, 132 | 0 | 0 | 0 | 0 |
| inside | 169, 197, 225 | 0 | 0 | 0 | 0 |
| show | 251 | 0 | 0 | 0 | 0 |
| national | 281, 290 | 0 | 0 | 0 | 0 |
| recoil | 338, 342 | 0 | 0 | 0 | 0 |
| truth | 394, 407 | 0 | 0 | 0 | 0 |
| ourbank | 450, 457 | 0 | 0 | 0 | 0 |
| perfect | 503, 507 | 0 | 0 | 0 | 0 |
| log | 553, 563 | 0 | 0 | 0 | 0 |
| entries | 599, 619 | 0 | 0 | 0 | 0 |
| correction | 657, 676 | 1.4468e-6 | 0 | 1 | 1 |
| report | 732, 733 | 0 | 0 | 0 | 0 |
| amateurs | 788, 800 | 0 | 0 | 0 | 0 |
| weapon | 845, 859 | 0 | 0 | 0 | 0 |
| busy | 901, 943, 957 | 0 | 0 | 0 | 0 |
| goon | 1014, 1036, 1070 | 0 | 0 | 0 | 0 |
| balance | 1126, 1136, 1183 | 0 | 0 | 0 | 0 |
| cost | 1235, 1239 | 0 | 0 | 0 | 0 |
| speech | 1295, 1345, 1352, 1408 | 0 | 0 | 0 | 0 |
| handle | 1451, 1464 | 4.9190e-5 | 0 | 10 | 11 |
| last | 1521, 1523 | 0 | 0 | 0 | 0 |
| exit | 1575, 1577 | 0 | 0 | 0 | 0 |
| drive | 1612, 1634 | 0 | 0 | 0 | 0 |

## Part 53 · In Your Area

The four distances and arrival on the screens, the mouse pointer, the mark in the close button, the click log and the two portraits were in the same places. The match includes the two figures walking out and the later password box. In the 134 pictures, 109 matched exactly and the other 25 had 87 one-step changes in all.

| Shot | Frames | 360 | 720 | Changed values | Largest change |
|---|---|---:|---:|---:|---:|
| wall | 0, 28 | 0 | 1.4468e-6 | 6 | 1 |
| extent | 61, 79 | 1.4468e-6 | 1.0851e-6 | 6 | 1 |
| charge | 122, 129 | 0 | 0 | 0 | 0 |
| desk | 176, 183 | 0 | 0 | 0 | 0 |
| local | 214 | 0 | 0 | 0 | 0 |
| source | 245, 261 | 0 | 0 | 0 | 0 |
| move | 306, 320 | 0 | 7.2338e-7 | 3 | 1 |
| breach | 367, 374 | 0 | 0 | 0 | 0 |
| identity | 423, 428 | 0 | 0 | 0 | 0 |
| log | 485, 490 | 0 | 3.9786e-6 | 22 | 1 |
| still | 545, 551 | 0 | 0 | 0 | 0 |
| try | 595, 612 | 0 | 0 | 0 | 0 |
| mouse | 630 | 0 | 0 | 0 | 0 |
| button | 651 | 0 | 0 | 0 | 0 |
| draw | 674, 688 | 0 | 0 | 0 | 0 |
| hole | 722 | 0 | 0 | 0 | 0 |
| answer | 735, 749 | 0 | 0 | 0 | 0 |
| two | 796, 807 | 1.4468e-6 | 2.5318e-6 | 15 | 1 |
| size | 857, 868 | 0 | 7.2338e-7 | 3 | 1 |
| one | 905, 919 | 0 | 1.0851e-6 | 5 | 1 |
| reader | 928 | 0 | 0 | 0 | 0 |
| bolts | 948 | 0 | 0 | 0 | 0 |
| unlock | 980, 987 | 0 | 0 | 0 | 0 |
| good | 1041, 1042 | 0 | 0 | 0 | 0 |
| denial | 1102, 1117 | 0 | 0 | 0 | 0 |
| arrived | 1164, 1176 | 0 | 1.4468e-6 | 7 | 1 |
| wave | 1217, 1225 | 0 | 0 | 0 | 0 |
| recognize | 1268, 1286 | 0 | 0 | 0 | 0 |
| remotely | 1317 | 0 | 0 | 0 | 0 |
| escort | 1348, 1375 | 0 | 0 | 0 | 0 |
| follow | 1409, 1420 | 0 | 0 | 0 | 0 |
| passenger | 1456, 1470 | 0 | 0 | 0 | 0 |
| ride | 1514, 1531 | 0 | 0 | 0 | 0 |
| olga | 1570 | 0 | 7.2338e-7 | 2 | 1 |
| check | 1593, 1620 | 0 | 1.0851e-6 | 5 | 1 |
| choose | 1654, 1673 | 0 | 0 | 0 | 0 |
| type | 1715, 1737, 1777 | 1.4468e-6 | 1.8084e-6 | 13 | 1 |

## Watching the two encodes

These numbers compare the released movie and the GIA review movie before making the side-by-side copy. I decoded both with FFmpeg in BT.709, looked at every cut and checked the worst pair for each film. I could see the same fingers, paper, letters, car details and facial expressions in those views. I used sequences of frames and measured the stereo. I could not judge live playback on a phone.

All 6,931 frames have the same timing. The mean is the average of the absolute differences in all red, green and blue values on a scale of 0 to 255. A changed frame has at least one different value. The peak column is the largest single change anywhere in a picture, which can be much larger than the mean after compression.

| Part | Changed frames | Mean | Worst frame | Its mean | Peak | Stereo correlation | Level change in dB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 56 | 19 / 1791 | 0.0013784 | 1534 | 0.16026 | 19 | 0.9999268 | -0.0001203 |
| 31 | 1 / 1727 | 0.0000254 | 25 | 0.04381 | 12 | 1.0000000 | +0.0000000 |
| 47 | 55 / 1635 | 0.0129271 | 1634 | 0.57041 | 34 | 1.0000000 | +0.0000000 |
| 53 | 658 / 1778 | 0.0910589 | 1741 | 0.79860 | 72 | 0.9999054 | -0.0000265 |

After decoding, all other shots were identical. These were the only changes. Frame numbers start at zero.

| Part | Shot | Changed frames | Mean | Worst frame | Its mean |
|---:|---|---:|---:|---:|---:|
| 56 | card | 19 / 49 | 0.0503805 | 1534 | 0.160259 |
| 31 | agency | 1 / 46 | 0.000952329 | 25 | 0.0438071 |
| 47 | exit | 13 / 30 | 0.126439 | 1588 | 0.486448 |
| 47 | drive | 42 / 44 | 0.394149 | 1634 | 0.570407 |
| 53 | wall | 49 / 58 | 0.39716 | 57 | 0.762241 |
| 53 | extent | 44 / 44 | 0.177024 | 101 | 0.236893 |
| 53 | charge | 55 / 55 | 0.313268 | 156 | 0.404869 |
| 53 | desk | 40 / 40 | 0.133211 | 161 | 0.139345 |
| 53 | move | 60 / 60 | 0.170267 | 350 | 0.249296 |
| 53 | breach | 48 / 48 | 0.379404 | 398 | 0.497036 |
| 53 | log | 75 / 75 | 0.388996 | 522 | 0.609644 |
| 53 | two | 81 / 81 | 8.53052e-05 | 768 | 8.57205e-05 |
| 53 | size | 38 / 42 | 0.0105915 | 889 | 0.0232961 |
| 53 | one | 32 / 32 | 0.18538 | 921 | 0.211576 |
| 53 | arrived | 26 / 26 | 0.000506686 | 1166 | 0.000899884 |
| 53 | olga | 41 / 41 | 2.38715e-05 | 1550 | 2.38715e-05 |
| 53 | check | 2 / 59 | 1.97397e-06 | 1618 | 8.82523e-05 |
| 53 | type | 67 / 80 | 0.5565 | 1741 | 0.798602 |

The comparisons have both full 720 × 1280 pictures at 30 frames a second, a strip for the names above them and no crop. The right picture is GIA. The default soundtrack is GIA. The second is The Corner. I decoded each comparison to the end, counted its frames, and checked that each audio stream has the same fingerprint as the stream it came from. The sound in Parts 31 and 47 is identical even in the AAC files. Parts 53 and 56 have tiny differences in the source layers, at most two steps in 24-bit audio. AAC can spread those differences further.

To repeat the measurements here use `.golden/Films/compare.py`, `.golden/Films/decoded.py` and `.golden/Films/sound.py` under the workspace Python. Each takes a list of part numbers. The first writes the playable files. The other two inspect them. Individual logs and measurements are in `.work/Films`.

## The playable comparisons

The extra row of labels and the two pictures together require one more encode. I also checked what that did. I decoded each side of each comparison, cut off the labels and compared it to the source for that side, one frame at a time. All 6,931 frames retained both full-size pictures. Each file starts at zero with one video timestamp every 1/30 second. Both audio streams still have the exact compressed samples from their sources.

For this extra compression test I used the root mean square difference in the original video colour space (YUV). That gives more weight to larger changes than the average in the shot tables. The highest value for any one side on any frame was 1.192 on a scale of 255. The script is `.golden/Films/delivery.py`, with its per-frame results in `.work/Films`.
