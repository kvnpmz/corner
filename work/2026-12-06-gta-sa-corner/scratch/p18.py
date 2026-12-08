import sys, types
import numpy as np
sys.path.insert(0,'kit')
import cast
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D', trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
print(type(fig.weights), fig.weights.__code__.co_filename, fig.weights.__code__.co_firstlineno)
print(cast.self_weights.__code__.co_filename, cast.self_weights.__code__.co_firstlineno)
print(fig.weights(fig.V[:3]))
import inspect; print(inspect.getsource(fig.weights))
