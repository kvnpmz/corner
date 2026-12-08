import numpy as np
a = np.zeros((3, 20))
a[0, 5] = 1
j = a.argmax(1)
wm = a.max(1)
print('argmax', j, 'max', wm)
Jd = np.array([[0,5],[0,5],[0,5]])
print('Jm', Jd[np.arange(3), j])
