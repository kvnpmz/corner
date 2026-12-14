import registry,unittest,types
def dummy():
    return types.SimpleNamespace(__name__='guest',**{k:lambda *a:None for k in registry.operations})
class Contract(unittest.TestCase):
    def test_registration(self):
        module=dummy()
        registry.register("test",module)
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
if __name__=="__main__":unittest.main()
