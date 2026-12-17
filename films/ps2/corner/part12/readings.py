"""The reception cast and a separately keyed father with a measured cadence."""
import sound,roster
voices={**sound.cast,'T':('skip','marius'),'X':('tanner','tanner'),'S':('girlfriend','fantine')}
voices.update(Y=('mom','azelma'),Q=('dad','aldo'))

def pickups(rows):
    import numpy as np
    from scipy import signal
    from sound import schedule,takepath,wav,rate,norm,wavfile,hashlib,os,json
    roles={r[0]:r for r in rows if r[1]=='Q'}
    sources={
        'driving': (102,'I was, driving.'),
        'wish': (120,"I've always wanted... to do that."),
        'knees': (101,'Bend your knees!'),
        'son': (101,'I know... son.'),
        'quote': (121,"She said... Mom? Why don't you... marry Marv?")}
    def record(k,i,text,bank='jean'):
        alt=f'p12-{k}-{bank}-{i}'
        e=schedule('part12',[roles[k]],{k:0},{k:alt},True,voices={'Q':('dad',bank)},deliveries={k:text})[0]
        return dict(e,delivery=text)
    originals={k:record(k,*source)for k,source in sources.items()}
    takes=list(originals.values())
    for k,i,s in [('driving',100,'I was driving.'),('wish',100,"I've always wanted to do that."),('knees',100,'Bend your knees.'),('son',100,'I know, son.'),('quote',103,"She said... Mom, why don't you marry Marv?")]:
        takes.append(record(k,i,s,'javert'))
    for k,i,s in [('knees',102,'Bend, your knees.'), ('wish',103,"I've always wanted to do... that."), ('quote',103,"She said... Mom, why don't you marry Marv?")]:
        takes.append(record(k,i,s))
    def soften(x,ms=4):
        ramp=np.sin(np.linspace(0,np.pi/2,48*ms))**2
        y=x.copy()
        y[:len(ramp)]*=ramp
        y[-len(ramp):]*=ramp[::-1]
        return y
    def timing(k):
        x=wav(originals[k]['path']).astype('d')
        if k=='driving':
            return np.r_[soften(x[:520*48]),np.zeros(270*48),soften(x[520*48:])]
        if k in ['wish','son']:
            a,b={'wish':(1030,1840),'son':(665,1115)}[k]
            assert abs(x[a*48:b*48]).max()<.03*abs(x).max()
            return np.r_[x[:a*48],x[b*48:]]
        if k=='quote':
            x=sound.raw(originals[k]['path']).astype('d')
            assert len(x)>=5875*48
            for a,b in [(1350,2205),(3410,4110)]:
                assert abs(x[a*48:b*48]).max()<.035*abs(x).max()
            x=np.r_[x[520*48:1350*48],x[2205*48:3410*48],x[4110*48:5875*48]]
            t=np.arange(len(x))/rate
            x*=10**(np.interp(t,[0,.09,.135],[5,5,0])/20)
            return x
        return x
    def voice(k):
        x=signal.resample_poly(timing(k),11,10)
        def band(f,typ='bandpass'):
            return signal.sosfiltfilt(signal.butter(2,f,btype=typ,fs=rate,output='sos'),x)
        x=band(78,'highpass')
        x=x-.19*band([160,420])+.57*band([1400,4500])+.19*band([4600,8300])
        env=np.sqrt(np.maximum(0,signal.fftconvolve(x*x,signal.windows.hann(4801)/2400,mode='same')))
        x*=np.clip((np.max(env)/np.maximum(env,1e-8))**.20,1,1.52)
        return soften(x)
    for k,row in roles.items():
        text=row[2]
        x=voice(k)
        y=np.round(x*(.74/np.max(np.abs(x)))*2147483647).astype('<i4')
        key=hashlib.sha256(y.tobytes()+originals[k]['sha256'].encode()).hexdigest()
        alt=f'p12-{k}-aldo-1-'+key[:20]
        path=takepath('aldo',text,alt,'0.1.14')
        if not path.exists():
            tmp=path.with_suffix(f'.{os.getpid()}.tmp.wav')
            wavfile.write(tmp,rate,y)
            os.link(tmp,path)
            tmp.unlink()
        hz,data=wavfile.read(path)
        assert hz==rate and np.array_equal(data,y)
        e=schedule('part12',[row],{k:0},{k:alt},False,voices=voices)[0]
        takes.append(dict(e,delivery=text,source_takes=[originals[k]['take']]))
    return takes
