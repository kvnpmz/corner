import sys
import numpy as np
src=open('kit/cast.py').read()
i=src.index('def self_weights')
j=src.index('return W, J', i) + len('return W, J')
fn = src[i:j]
fn = fn.replace('def self_weights(seg, V, h):', 'def self_weights(seg, V, h, trace=None):')
fn = fn.replace('    n = len(V)\n', '    trace = [] if trace is None else trace\n    n = len(V)\n', 1)
fn = fn.replace('        if p[1] < 0.13', '        trace.append((vi, i0, p.round(3).tolist(), "foot", p[1] < 0.13 * h / 1.80))\n        if p[1] < 0.13')
open('/tmp/sw_traced.txt','w').write(fn)
