"""Tests for the two orders and for what is in Marv's eyeline."""
from characters import visitors, officers

CAST={'A':officers,'B':officers,'W':visitors}
PRINCIPAL={'ready':'G','dismiss':'G','return':'G'}

# The only woman in the story has green eyes. Test both green irises in review().
# Keep the series' bilateral red test unmodified on every Marv and Gus angle.
def check_eyes(key,opened):
    import numpy as np
    red,blue,contrast,left,right=np.median(opened,axis=0)
    assert len(opened)>=6, (key,len(opened))
    if key=='reveal':
        assert contrast>12, (key,contrast)
    else:
        assert red>2 and min(left,right)>15,(key,red,left,right)
