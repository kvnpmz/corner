import json, pathlib,statistics,collections
a,b=[json.loads(pathlib.Path(f+'-geometry.json').read_text()) for f in ['base','fast']]
print(len(a),'hashes')
bad=[k for k in a if a[k]!=b[k]]
print('differences',len(bad),bad[:20])
z=json.load(open('old/part12/animation.json'))['show']
s=json.load(open('old/part12/shots.json'))['shots']
print(len(s),'shots',len(z),'frames',len(set(k for x in z for k in x)),'unique actors')
print('draws per frame',collections.Counter(map(len,z)))
print('mean drawn',statistics.mean(map(len,z)))
print('mean main',sum(len(v['visible'])*v['duration'] for v in s)/len(z))
