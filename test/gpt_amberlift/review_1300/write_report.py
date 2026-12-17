from pathlib import Path
import json,hashlib,re,zipfile,subprocess,shutil,os
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
t={r['name']:r['wall_s'] for r in map(json.loads,Path('timing.jsonl').read_text().splitlines()) if r['exit']==0}
def equivalent(key):
    first=float(re.search(r'^0 ([0-9.]+)$',Path(key+'.log').read_text(),re.M).group(1))
    return t[key]+(t[key]-first)*30/1769
def fmt(sec):return f'{round(sec)//60}m {round(sec)%60:02d}s'
times=['p12full','adapter_full','control_repeat']
control,preview,repeat=map(equivalent,times)
for f in ['review','repeat']:
    assert sha('old/out/part12/'+f+'.mp4')=='e31d30daf2544c8ad260aed9b358e2cad8ff5b9135c7fd5c9400fecd895cf8c9'
assert sha('12x1800.mp4')=='aec85eb79b80d27cc4acce13811c36dc0a2d8b34dcc60e635d2d5fc23627cb28'
for d in ['base','fast']:
    assert sha(d+'/Cedar_Pass_7500.mp4')=='b3e92e2aa782a49afd2cd871d7818e35430b78a05c8aa2069e71d674e1b81e8e'
print('verified ratios',control,preview,repeat,preview/repeat)
summary=f'''# Cedar Pass optimization review

## Measured prints

All timings use wall time in the shared project container on Intel Iris Xe graphics. The output is 720 by 1280 at 30 frames per second. The full film prints include motion preparation, rendering, grading where applicable, FFmpeg, audio encoding from the existing mix and finalization. Scripting, recording and editorial work are outside this measurement.

| Print | Duration | Measured wall time | Equivalent for 60 seconds |
| --- | ---: | ---: | ---: |
| Part 12, initial busier run | 59 s | {t['p12full']:.2f} s | {fmt(control)} |
| Part 12, Cedar style preview | 59 s | {t['adapter_full']:.2f} s | {fmt(preview)} |
| Part 12, standard renderer immediately after preview | 59 s | {t['control_repeat']:.2f} s | {fmt(repeat)} |
| Cedar Pass, original optimization session crowd scene rerendered | 60 s | {t['12x1800']:.2f} s | {fmt(t['12x1800'])} |

For the 59 second film, the estimate adds 30 times the average incremental frame cost after the first frame. Full film prints ran in sequence. Other work on the host varied. The two stock prints reproduce the approved file byte for byte. Historical verification logs also show 174.2 and 369.7 seconds for the same film.

The back to back comparison gives {preview/repeat:.2f} times the stock render time, or about {fmt(preview-repeat)} extra for a 60 second episode. The standard and adapted startup milestones were 44.64 and 47.49 seconds. The earlier busier run took 77.19 seconds to reach the first frame. For planning on this machine, allow about 6 minutes for a similar episode under light load and about 8 to 9 minutes if performance follows the busier run. Only the lighter full preview time was measured. The busier estimate applies the matched frame cost ratio to the busier stock run with one startup.

Both finished prints decoded to 1,770 frames, and their encoded audio hashes agree. All 29 shot boundaries have a matching change in the corresponding frame. No black frames or adjacent identical thumbnails were detected. The production draw lists matched the preview for all 1,770 frames. I inspected samples of all 30 shots. The warm bulbs, deeper blue sky and grounding of the characters are the strongest changes. The close views still depend on the original skin and clothing maps. Some shadowed faces and dark suits would benefit from more fill.

## Same frames and same encoder

The paired benchmark drew the same 180 distinct production frames through each path, covering all 30 shots. It averaged 8.33 actors compared with 8.14 across the film. It used the same five warmed EGL workers and the same encoder settings. Two 90 frame blocks per path included encoder startup and flush. The control ran first on one block and second on the other. The matched images and export settings give the clearest measure of the extra work introduced by this adapter.

| Path | First selection | Second selection | Total |
| --- | ---: | ---: | ---: |
| Part 12 | 8.868 s | 7.941 s | 16.809 s |
| Cedar adapter | 14.355 s | 14.665 s | 29.020 s |

The adapter took 1.73 times as long in that test. Between the first and last frame writes the average was 146.57 ms per frame versus 86.63 ms, a factor of 1.69. The final preview has minor changes to skin fill, the sky and foot contacts. It recomputes the production motion as in the original print. Its audio stream matches the original. The preview uses Part 12 characters and surfaces, so it does not establish the performance of future character art.

## Optimization checks

* Rendering the unchanged five second scene took {t['base']:.2f} s before optimization and {t['fast']:.2f} s after it on this shared host. A competing CPU job overlapped the earlier implementation's run. That ratio is unsuitable as a controlled comparison. Both MP4s match the original five second source video byte for byte. Every submitted character pose retained 7,500 triangles, including 3,468 for head and neck.
* All 184 geometry hashes match between Cedar versions. These cover the fixed set, 150 animated frames and 33 extra actor placements. The live optimized implementation reuses rigid meshes and dynamic GPU buffers, vectorizes deformations and overlaps image processing with drawing. The five second result showed no encoding or geometry drift.
* The separately verified 60 second stress clip matches the previous benchmark MP4 byte for byte. The harness in `low7500_opt/experiments/bench60.py` draws 1,800 frames of a repeated five second motion, 12 waist up copies, a fixed camera and no snowfall. It uses x264 slow. Its internal timer reported 417.561 seconds in this run and omits initialization and final encoder shutdown. The earlier 4.9 times figure compared against an extrapolated unoptimized Cedar scene. A direct comparison with Part 12 requires the matched test above.
* The optimized folder's original source ZIP is stale. It has the same SHA256 as the earlier source archive and lacks `src/fast.py`. Use the live source or the separately verified optimized archive. All 27 input files in that replacement archive passed checksum verification. I rendered frames 0, 65 and 149 from an unpacked copy and verified that each PNG matched the earlier renderer exactly.

## Why the style needs adaptation

The original Cedar shader treats world positions beyond a fixed plane as exterior and adds bounce and contact accents at specific diner coordinates. None of the 14,412 recorded Part 12 actor collar positions lie in the original lamp's shadow projection. The window rule would classify 9,523 of them as exterior. The camera and steam trajectory are also tied to a specific five second performance. The adapter keeps Part 12's animation and camera interface and replaces the drawing and grading stages.

The current single scene is repeatable in a fresh process. Calling `paint.make()` twice in one process produced a different grain map in both Cedar versions. Give each scene its own deterministic random state before supporting repeated builds. Keep mutable grading caches private to each worker. See README.md for the implementation and limits of the preview.
'''
Path('REVIEW.md').write_text(summary)
name='Cedar_Part12_review.zip'
with zipfile.ZipFile(name,'w',zipfile.ZIP_DEFLATED) as z:
    def add(f,n=None):
        z.write(f,'Cedar_Part12_review/'+str(n or f))
    for f in ['preview.sh','run_paired.py','pair_stats.py','REVIEW.md','lamp_check.py','inspect_movies.py']:
        add(f)
    add('ADAPTER.md','README.md')
    for folder in ['pilot','paired']:
        for p in Path(folder).iterdir():
            if p.suffix in ('.py','.glsl') and str(p)!='paired/print_test.py':
                add(p)
    for f in ['shots_preview.jpg','Part_12_lighting_test.jpg','ziptest.log','zipchecks.log']:
        add(f,'results/'+f)
    for f in ['adapter_full.log','control_repeat.log','p12full.log','12x1800.log','fast.log','base.log','timing.jsonl','pair.log','pair_summary.txt','paired/result.json','lamp.log','geobase.log','geofast.log','movie_check.log','base-geometry.json','fast-geometry.json']:
        add(f,'results/'+f)
with zipfile.ZipFile(name) as z:assert z.testzip() is None
print('review bundle',Path(name).stat().st_size)
