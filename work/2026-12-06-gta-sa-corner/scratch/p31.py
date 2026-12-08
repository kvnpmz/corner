import sys
p='kit/seat_margin.py'
s=open(p).read()
s=s.replace('    fig.assemble()\n    prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)', '    fig.assemble()\n    import cast as _c\n    print("    [dbg] module", _c.__file__, "line379", open(_c.__file__).read().splitlines()[378][:80])\n    prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)')
open('/tmp/sm_dbg.py','w').write(s)
