"""Render a private adaptive soundtrack from the player's installed FLACs."""
from pathlib import Path
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',NUMBA_NUM_THREADS='1')
import numpy as np
import scipy.signal as ss
import soundfile as sf
import subprocess, sys
from concurrent.futures import ProcessPoolExecutor

game=Path(os.environ.get('VIC3_GAME','E:/Steam/steamapps/common/Victoria 3/game'))
root=Path(os.environ.get('ITF_SCORE','E:/Victoria3-ITF/ITF_Score'))
dest=root/'music'
sources=sorted((game/'soundtrack/original_game_soundtrack/FLAC').glob('*.flac'))
sr=44100

def filter_audio(x,cut,kind='lowpass'):
    return ss.sosfilt(ss.butter(2,cut,btype=kind,fs=sr,output='sos').astype('f'),x,axis=0)

def delay(x,t):
    j=int(sr*t)
    out=np.zeros_like(x)
    out[j:]=x[:-j]
    return out

def beats(mono):
    # Spectral onset tracking on a downsampled copy, keeping the performance's rubato.
    import librosa
    y=ss.resample_poly(mono,1,4)
    onset=librosa.onset.onset_strength(y=y,sr=11025,hop_length=256,n_fft=1024,n_mels=48)
    tempo,b=librosa.beat.beat_track(onset_envelope=onset,sr=11025,hop_length=256,tightness=65)
    b=b*1024
    if len(b)<8: return np.arange(0,len(mono),sr//2)
    if np.median(np.diff(b))<.36*sr:b=b[::2]
    return b

def drums(n,b,seed):
    rng=np.random.default_rng(seed)
    t=np.arange(int(sr*.32),dtype='f')/sr
    noise=rng.normal(size=len(t)).astype('f')
    kick=np.sin(2*np.pi*(49*t+1.46*(1-np.exp(-56*t))))*np.exp(-14*t)
    hat=filter_audio(noise,7600,'highpass')*np.exp(-52*t)
    snare=(filter_audio(noise,1450,'highpass')*.32+np.sin(2*np.pi*179*t)*.44)*np.exp(-21*t)
    metal=(np.sin(2*np.pi*714*t)+np.sin(2*np.pi*1158*t)+.55*np.sin(2*np.pi*2711*t))*np.exp(-28*t)
    a=np.zeros((n,2),'f')
    def add(i,x,amp):
        a[i:i+len(x)]+=x[:n-i,None]*amp
    for k,(i,j) in enumerate(zip(b,b[1:])):
        if k%32>=28:continue
        add(i,kick,.87 if k%4==0 else .59)
        add((i+j)//2,hat,.28)
        if k%2:add(i,snare,.54)
        if k%8==6:add((i+3*j)//4,metal,.13)
    return a

def granulate(x,b,seed,last):
    rng=np.random.default_rng(seed)
    out=np.zeros_like(x)
    for k,i in enumerate(b[:-1]):
        if k%16 in (0,1,2) and not last:continue
        step=int((b[k+1]-i)//(4 if last else 2))
        for pos in range(i,b[k+1]-step//2,step):
            if rng.random()<.21:continue
            rate=rng.choice([.5,1,1,2] if last else [1,1,.5])
            size=min(int(step*rng.uniform(1.1,3.1)),len(x)-pos)
            if size<=0:continue
            offset=rng.integers(-9,6) if last else 0
            idx=int(np.clip(k+offset,0,len(b)-2))
            start=b[idx]+(pos-i if not last else 0)
            ids=np.minimum((np.arange(size)*rate).astype(int)+start,len(x)-1)
            if rng.random()<(.34 if last else .13):ids=ids[::-1]
            pan=rng.uniform(.16,.84)
            out[pos:pos+size]+=x[ids]*np.hanning(size)[:,None]*[pan*1.6,(1-pan)*1.6]
    return out

def save(y,p):
    # Modest crest control, common integrated level and true-peak headroom.
    y=filter_audio(y,29,'highpass')
    y*=.092/max(.0001,np.sqrt(np.mean(y*y)))
    y=.85*np.tanh(y/.85)
    y[:sr//6]*=np.linspace(0,1,sr//6)[:,None]
    y[-sr:]*=np.linspace(1,0,sr)[:,None]
    tmp=p.with_suffix('.part')
    with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','pipe:0',
                           '-c:a','libvorbis','-q:a','5','-f','ogg',str(tmp)],stdin=subprocess.PIPE) as enc:
        enc.stdin.write(np.ascontiguousarray(y,dtype='f'))
        enc.stdin.close()
        if enc.wait(): raise RuntimeError(str(tmp))
    tmp.replace(p)

def render(i):
    f=sources[i-1]
    paths=[dest/f'itf_{s}_{i:02}.ogg' for s in range(1,5)]
    if all(p.exists() for p in paths):return
    x,r=sf.read(f,dtype='float32',always_2d=True)
    if r!=sr:x=ss.resample_poly(x,sr//300,r//300,axis=0)
    mono=x.mean(axis=1)
    b=beats(mono)
    beat=float(np.median(np.diff(b)))/sr
    rms=np.sqrt(np.mean(x*x))
    env=np.sqrt(np.maximum(0,filter_audio(mono*mono,3)))[:,None]
    pulse=drums(len(x),b,i)*np.minimum(env*2.3,rms*1.3)
    # Parallel 8-bit bus. Quantize and square the input itself, preserving dynamics.
    lead=filter_audio(x,[230,3600],'bandpass')
    bit=np.repeat(lead[::4],4,axis=0)[:len(x)]
    bit=filter_audio(np.round(96*np.tanh(bit/(rms*.43)))/96,4800)*env
    save(x*.75+bit*.38+pulse*.92,paths[0])
    del lead,bit
    bass=filter_audio(x,155)
    band=filter_audio(x,[160,4200],'bandpass')
    pad=filter_audio(np.tanh(band/rms)*env,2400)
    wide=delay(pad[:,::-1],beat*.75)*.32+delay(pad,beat*1.5)*.17
    save(x*.48+bass*.85+np.tanh(bass/rms)*env*.63+pad*.72+wide+pulse*1.58,paths[1])
    del band,pad,pulse,bass
    for s in [3,4]:
        g=granulate(x,b,i,s==4)
        cloud=filter_audio(g+delay(g[:,::-1],beat*.75)*.63+delay(g,beat*1.75)*.42,7200)
        if s==3:
            y=filter_audio(x,3900)*.6+wide*.85+cloud*.76
        else:
            # Original recording reappears for two beats at the end of each phrase.
            v=np.interp(np.arange(len(x)),b,np.isin(np.arange(len(b))%16,[14,15])).astype('f')
            y=cloud+filter_audio(x,1400)*.14+x*(.64*v[:,None])+wide*.6
        save(y,paths[s-1])
        del y,g,cloud
    print(f'{i:02} rendered, beat interval {beat:.3f}',flush=True)

if __name__=='__main__':
    dest.mkdir(parents=True,exist_ok=True)
    assert len(sources)==20
    for key,filename in [('person','i really want to stay at your house.aac'),('crisis','let you down.mp3')]:
        src=Path.home()/'Downloads'/filename
        p=dest/f'itf_{key}.ogg'
        if src.is_file() or not p.exists():
            tmp=p.with_suffix('.tmp.ogg')
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-map','0:a:0','-map_metadata','-1','-c:a','libvorbis','-q:a','6','-af','volume=-8dB',str(tmp)],check=True)
            tmp.replace(p)
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(render,map(int,sys.argv[1:]) if sys.argv[1:] else range(1,21)))
