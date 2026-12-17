import roster
from sound import *
voices={**cast,'H':('host','fantine')}
def record(row,i,delivery):
    k,w,text,d=row
    banks=['fantine','cosette'] if w=='H' else [voices[w][1]]
    return [dict(schedule('part14',[row],{k:0},{k:f'p14-{k}-{bank}-{i}'},True,voices={w:(w,bank)},deliveries={k:delivery})[0],delivery=delivery) for bank in banks]
if 'voices' not in __import__('sys').argv:
    rest_edits.update({'javert-11bcfd48c28a967ccfd3b2d9.wav':[(103,136)],'javert-5293f9b339a741544631498e.wav':[(61,215)]})
