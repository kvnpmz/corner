p='kit/cast.py'
s=open(p).read()
anchor='    def assemble(self):'
assert anchor in s
weights='''    def weights(self, V):
        """Rigid per bone, with a narrow blend band at the joints (A3): every vertex follows the
        one bone segment it is nearest to, and only within `band` of a joint does it share
        weight with the joint's partner.  The head is pinned rigidly and each foot belongs to its
        foot bone.  The arithmetic is self_weights (module level) - it was a method once and the
        moved code left the class without it."""
        return self_weights(self.segments, V, self.h)

'''
s=s.replace(anchor, weights+anchor, 1)
open(p,'w').write(s)
import ast; ast.parse(s); print('ok')
