import sys; sys.path.insert(0, '/workspace/test/inkwell/src')
import numpy as np
import mh, character as C
v0, vt, fv_all, ft_all = mh.load_obj(mh.MH / "3dobjs/base.obj")
v = mh.apply_targets(v0, C.SHAPE)
for g in ['helper-l-eye', 'helper-r-eye']:
    idx = np.unique(np.array(fv_all[g]).ravel()); p = v[idx]
    print(g, 'center', np.round((p.min(0)+p.max(0))/2, 3), 'size', np.round(p.max(0)-p.min(0), 3))
body = np.unique(np.array(fv_all['body']).ravel())
pb = v[body]
print('body y range', pb[:,1].min(), pb[:,1].max())
head = pb[pb[:,1] > pb[:,1].max() - 2.6]
print('head top', np.round(head[head[:,1].argmax()],3), 'head x range', head[:,0].min(), head[:,0].max(), 'z range', head[:,2].min(), head[:,2].max())
# nose tip: max z among head
print('nose tip', np.round(head[head[:,2].argmax()],3))
# chin: lowest point near front (z > nose z - 1)
