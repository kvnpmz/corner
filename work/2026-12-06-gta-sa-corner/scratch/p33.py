import sys
import numpy as np
sys.path.insert(0,'kit')
import cast
v = [0.1, 0.2]
f = lambda: v
f()[0] = 5
print(v)
a = np.zeros(3)
a = a.copy(); a[1] = 2
print(a)
