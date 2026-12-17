import roster
from sound import *
voices={**cast,'Y':('mom','azelma'),'Q':('dad','aldo')}
def record(row,i,delivery):
    k,w,text,d=row
    bank=voices[w][1] if w!='Q' else 'jean'
    alt=f'p13-{k}-{bank}-{i}'
    e=schedule('part13',[row],{k:0},{k:alt},True,voices={w:(w,bank)},deliveries={k:delivery})[0]
    e['delivery']=delivery
    if w!='Q':return [e]
    x=sig.resample_poly(wav(e['path']).astype('d'),11,10)
    def band(f,typ='bandpass'):
        return sig.sosfiltfilt(sig.butter(2,f,btype=typ,fs=rate,output='sos'),x)
    x=band(78,'highpass')
    x=x-.19*band([160,420])+.57*band([1400,4500])+.19*band([4600,8300])
    env=np.sqrt(np.maximum(0,sig.fftconvolve(x*x,sig.windows.hann(4801)/2400,mode='same')))
    x*=np.clip((np.max(env)/np.maximum(env,1e-8))**.20,1,1.52)
    ramp=np.sin(np.linspace(0,np.pi/2,192))**2
    x[:192]*=ramp;x[-192:]*=ramp[::-1]
    y=np.round(x*(.74/np.max(np.abs(x)))*2147483647).astype('<i4')
    key=hashlib.sha256(y.tobytes()+e['sha256'].encode()).hexdigest()
    alt=f'p13-{k}-aldo-{i}-'+key[:20]
    path=takepath('aldo',delivery,alt,'0.1.14')
    if not path.exists():wavfile.write(path,rate,y)
    assert np.array_equal(wavfile.read(path)[1],y)
    q=schedule('part13',[row],{k:0},{k:alt},False,voices=voices,deliveries={k:delivery})[0]
    return [e,dict(q,delivery=delivery,source_takes=[e['take']])]
