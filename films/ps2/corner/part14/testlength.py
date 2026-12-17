from edit import *
from readings import *
takes=json.load(open('out/part14/audition.json'))
for (k,w,*_),gap in zip(lines,spaces):
 e=next(e for e in takes if e['id']==k and e['voice']==voices[w][1] and int(e['take'].split('-')[3])==choices[k])
 a=gap if k in ('duck','christ') else z+gap
 z=a+int(np.ceil((e['samples']-480*dict(hang=154,christ=33).get(k,0))/1600))
 print(k,a,z,e['path'] if k in ('hang','christ') else '')
print(z+103)
