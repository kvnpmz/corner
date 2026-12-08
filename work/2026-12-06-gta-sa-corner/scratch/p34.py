import numpy as np
class P(dict):
    pass
prim = P(P=np.array([[0,0,0.]]), JJ=np.array([[5]]), WW=np.array([[1.0]]))
print(type(prim), 'P' in prim, 'WW' in prim)
print(prim["P"])
