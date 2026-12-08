
p='kit/cast.py'
s=open(p).read()
i=s.index('def weights(self, V):')
j=s.index('return W, J', i)
body=s[i:j]
body=body.replace('        band = 0.045\n', '        band = 0.045\n        import sys\n        if not hasattr(self, "_dbg"):\n            self._dbg = 1\n            for _vi in range(0, 6):\n                _p = V[_vi]\n                _d = []\n                for (_a, _b, _nm) in self.segments:\n                    _ab = _b - _a\n                    _t = np.clip(np.dot(_p - _a, _ab) / max(1e-9, np.dot(_ab, _ab)), 0.0, 1.0)\n                    _d.append(np.linalg.norm(_p - (_a + _ab * _t)))\n                print("  seg", _vi, _p.round(2), np.round(_d, 2), self.segments[0][0].round(2), self.segments[0][1].round(2), file=sys.stderr)\n', 1)
open('/tmp/castdbg.py','w').write(s[:i]+body+s[j:])
