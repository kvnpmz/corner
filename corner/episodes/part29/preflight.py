"""The final cut to black is always exactly seven frames, following the two-second stare."""

def allow_solid(play,f):
    return play.cut[f]['id']=='out' and play.N-7<=f<play.N

def check_frame(play,f,image):
    if play.cut[f]['id']=='out':
        assert allow_solid(play,f)
        assert all(hi<=6 for lo,hi in image.getextrema()[:3]),'Check the cut to black'
    else:
        assert f<play.N-7
