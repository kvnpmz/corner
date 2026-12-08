
p='kit/cast.py'
s=open(p).read()
i=s.index('def weights(self, V):')
j=s.index('        n = len(V)', i)
new_fn = '''def weights(self, V):
        """Rigid per bone, with a narrow blend band at the joints (A3).  Every vertex follows the
        one bone segment it is nearest to; only within `band` metres of a joint - where two
        segments meet or one continues into the next - does it share weight between the two,
        so a bend creases where it should and a limb cannot smear along its length.  The head is
        pinned rigidly (the face must not smear), and each foot belongs to its foot bone."""
        W, J = self_weights(self.segments, V, self.h)
        return W, J

    @staticmethod
    def _unused_weights(V):
'''
s = s[:i] + new_fn + s[j:]
open(p,'w').write(s)
print('ok')
