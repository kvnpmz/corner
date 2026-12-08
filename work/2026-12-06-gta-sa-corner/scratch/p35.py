p='kit/seat_margin.py'
s=open(p).read()
s=s.replace('    fig.assemble()\n    prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)', '    fig.assemble()\n    import cast_export as _CE\n    import inspect as _i\n    print("    [dbg] CE", _CE.__file__, "skin", _CE.skin_world.__code__.co_firstlineno)\n    prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)')
open('/tmp/sm_dbg.py','w').write(s)
