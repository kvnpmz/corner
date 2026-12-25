"""Check the visual turns in addition to the standard shot samples."""
def frames(play):
    return [s['start']+s['duration']//2 for s in play.shots
            if s['id'] in ('entry','hours','standing','pledge','impasse')]

def check_frame(play,f,image):
    if f==play.N-1:
        assert play.cut[f]['id']=='impasse'
        assert set(play.cut[f]['visible'])=={'M','G'}
