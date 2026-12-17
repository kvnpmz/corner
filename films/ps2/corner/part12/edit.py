choices=dict(kiss=2,patience=1,stop=1,toast=1,sit=0,dance=1,mentioned=1,what=1,marry=2,first=0,grinding=0,info=0,father=1,know=1,driving=1,wish=1,trade=3,weigh=1,knees=1,toes=0,got=1,son=1,called=0,cake=0,quote=1,short=0,smiling=0,car=5)
spaces=[0,68,26,2,3,23,25,2,3,3,24,3,23,-4,3,26,3,27,25,8,47,17,3,2,32,2,22,3]
if __name__=='__main__':
 import json
 from readings import voices
 a=json.load(open('out/part12/audition.json'))
 n=0
 for (key,i),gap in zip(choices.items(),spaces):
    r=next(e for e in a if e['id']==key and e['voice']==voices[e['speaker']][1] and e['take'].split('-')[3]==str(i))
    n=n+gap if key!='patience' else gap
    print(key,n,n+r['end'],round(n/30,2))
    n+=r['end']
 print('length',n+14)
