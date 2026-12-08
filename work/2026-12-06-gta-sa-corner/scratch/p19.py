import sys
src=open('kit/cast.py').read()
i=src.index('def self_weights')
j=src.index('return W, J', i)
open('/tmp/sw_src.txt','w').write(src[i:j])
import numpy as np
ns=dict(np=np, BONES=[('root',None,(0,0,0)),('head',None,(0,0,0))])
exec(src[i:j+len('return W, J')], ns)
seg=[(np.zeros(3), np.ones(3), 'a')]
v=[np.array([0.0,0.5,0.0]), np.array([1.0,0.5,0.0])]
W,J = ns['self_weights'](seg, np.array(v), 1.8)
print(W.round(2), J[:,0])
