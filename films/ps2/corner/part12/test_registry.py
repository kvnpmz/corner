import registry,unittest,types
def dummy():
    return types.SimpleNamespace(__name__='guest',**{k:lambda *a:None for k in registry.operations})
class Contract(unittest.TestCase):
    def test_registration(self):
        module=dummy()
        registry.register("test",module)
        self.addCleanup(registry._registered.pop,"test")
        self.assertIs(registry.lookup("test"),module)
        self.assertIsNone(registry.lookup('M'))
        with self.assertRaisesRegex(ValueError,"Duplicate"):registry.register("test",module)
    def test_all(self):
        with self.assertRaisesRegex(TypeError,"test-bad .*guest.*paint.*cast.*pose.*build.*dress") as e:
            registry.register("test-bad",types.SimpleNamespace(__name__="guest"))
        print(e.exception)
def bad(name):
    def test(self):
        module=dummy()
        for value in (None,1,lambda:0):
            setattr(module,name,value)
            with self.assertRaisesRegex(TypeError,"test-bad .*guest.*"+name):registry.register('test-bad',module)
    return test
for k in registry.operations:setattr(Contract,'test_'+k,bad(k))

class Dispatch(unittest.TestCase):
    def test_live(self):
        import play as p, roster, sys
        from characters import ex,skip
        from unittest.mock import patch
        from contextlib import ExitStack
        self.assertIs(registry,roster.registry)
        self.assertIs(registry.lookup('T'),skip)
        self.assertIs(registry.lookup('X'),ex)
        self.assertNotIn('engine.registry',sys.modules)
        with self.assertRaisesRegex(ValueError,'Duplicate'):registry.register('X',ex)
        with ExitStack() as context:
            ops={k:context.enter_context(patch.object(ex,k,wraps=getattr(ex,k))) for k in registry.operations}
            p.setup(180,0)
            for w in set(p.cast)-set('XTHYQ'):self.assertIsNone(registry.lookup(w))
            self.assertNotIn('X',p.roles)
            for k in ('paint','cast'):ops[k].assert_called_once()
            self.assertIsNot(p.cast['M'].r,p.cast['X'].r)
            p.data()
            f=next(s['start'] for s in p.shots if 'X' in p.drawlist(s['start'],p.lenses[s['start']]))
            p.render(f)
            p.person(p.Batch(),'X',f)
            for k in ('pose','build','dress'):self.assertEqual(ops[k].call_count,2)
            self.assertIs(ops['build'].call_args.args[1],p.cast['X'])
            self.assertIs(ops['build'].call_args.args[2],ops['dress'].call_args.args[2])
if __name__=="__main__":unittest.main()
