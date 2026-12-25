"""Story-specific review targets."""
HIDDEN = {
    "start": "Only the hands as Gus starts his watch.",
    "withdraw": "Watch the hand confiscate the manual.",
    "lane": "From behind both men to establish safe positions.",
    "decision": "Only the bench, Gus’s sleeves and the pickup.",
    "practice": "The unobstructed line to the paper is the subject."
}
PRINCIPAL = {"question": "M"}


def check(play):
    """Line of fire at all three reports, on the same clock as the sound."""
    import numpy as np
    from ensemble.perform import heads
    from directions import require, when
    import blocking as b
    import marv_pistol
    import staging

    last = play.events[-1]
    question = last['start']
    end = last['end']
    require(last['text'] == "Gus?" and last['speaker'] == 'M', 'last line', 'Keep the single question.')
    require(when('moment.seal') < question, 'cups', 'Seal both cups before Marv speaks.')
    # The head moves significantly farther forward than the feet on the lean.
    marv = play.curves['M']
    eyes = heads(marv)[0]
    require(np.max(eyes[:,0]) < -.16 and np.max(marv[:,play.columns.index('x')]) < -.6,
            'range', 'Keep Marv behind Gus and the stripe through the lean.')
    bench = b.prop('sidearm', 0)
    for f in (question, end):
        pos, turn = b.prop('sidearm', f)
        require(np.allclose(pos, bench[0]) and np.allclose(turn, bench[1]), 'pickup', 'Wait until after Gus?')
    for delay in b.REPORTS:
        f = end + delay
        gun, rot = b.prop('sidearm', f)
        muzzle = gun + rot @ marv_pistol.MUZZLE
        direction = rot[:,0]
        require(np.allclose(direction,[1,0,0]) and muzzle[0] > .65 and np.allclose(muzzle[1:], b.PAPER[1:]),
                'practice', f'Aim at the paper on frame {f}.')
        p = play.pose('G',f)
        for side, offset in [('L',[-.163,.055,-.03]), ('R',[-.168,-.042,.078])]:
            require(np.linalg.norm(p['P']['wrist.'+side] - gun - rot @ offset) < .005,
                    'practice', f'Keep both hands on the pistol at {f}.')
        for actor in 'MG':
            q = play.pose(actor, f)
            cups = staging.defenders(actor, q)[0]
            require(np.linalg.norm(cups - q['H']) < .025, 'protection', 'Defenders must be on both men.')


def check_stems(events, stems):
    import numpy as np
    from directions import require
    import blocking as b
    from sound import spf

    end = events[-1]['end']
    require(not np.any(stems['music']), 'score', 'Keep music out of this one.')
    require(not np.any(stems['atmosphere'][end*spf:]), 'range', 'Kill the fan before the shots.')
    for delta in b.REPORTS:
        frame = (end+delta)*spf
        require(np.max(np.abs(stems['foley'][frame:frame+spf]))>.2 and not np.any(stems['foley'][frame-480:frame]),
                'shot', 'Align each report with its flash.')
