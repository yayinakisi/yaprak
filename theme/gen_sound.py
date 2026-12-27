# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""The sounds: short notes on wooden bars and, now and then, a rustle. Everything is calculated, nothing is recorded.
A rising pair means on or arrived, a falling pair off or gone; one scale (D pentatonic) keeps them in one family.
Needs numpy and either oggenc (vorbis-tools) or ffmpeg."""
import os, shutil, subprocess, sys, tempfile, wave
import numpy as np
R=48000
N={n:440*2**((m-69)/12) for n,m in dict(A3=57,B3=59,C4=60,D4=62,E4=64,F4=65,Fs4=66,A4=69,B4=71,D5=74,E5=76,Fs5=78,A5=81,B5=83,D6=86).items()}
rng=np.random.default_rng(11)
def t(s): return np.arange(int(R*s))/R
def bar(f,vel=1.,long=1.):
    """a struck wooden bar: three partials, the higher ones fade first, plus the touch of the mallet"""
    d=min(1.5,.62*long*(440/f)**.45); x=t(d*1.7); y=np.zeros_like(x)
    for r,a,k in ((1,1,1),(3.98,.20*vel**.7,3.4),(9.1,.05*vel,8)):
        if f*r<16000: y+=a*np.sin(2*np.pi*f*r*x+.3*r)*np.exp(-6.9*k*x/d)
    y+=.10*np.sin(2*np.pi*f*2.0*x)*np.exp(-6.9*1.8*x/d)      # a little warmth
    n=rng.normal(0,1,len(x)); n=np.convolve(n,np.ones(14)/14,'same'); y+=.16*vel*n*np.exp(-x/.0035)
    y*=np.minimum(1,x/.0022); y*=np.minimum(1,(x[-1]-x)/.02+1e-9)
    return y*vel
def band(n,lo,hi):
    F=np.fft.rfft(n); f=np.fft.rfftfreq(len(n),1/R); g=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); return np.fft.irfft(F*g,len(n))
def rustle(d=.4,grains=26,lo=1700,hi=6500,vel=.5,rise=.35):
    """dry leaves: many tiny grains under one soft envelope"""
    x=t(d); y=np.zeros((2,len(x)))
    for _ in range(grains):
        p=rng.beta(1.6,2.2)*d*.9; w=rng.uniform(.004,.022); i=int(p*R); m=min(len(x)-i,int(w*5*R)); g=rng.normal(0,1,m)*np.exp(-t(w*5)[:m]/w)*np.minimum(1,t(w*5)[:m]/.0012)*rng.uniform(.25,1); pan=rng.uniform(.25,.75); y[0,i:i+m]+=g*(1-pan); y[1,i:i+m]+=g*pan
    e=np.sin(np.pi*np.clip(x/d,0,1)**rise)**.8
    return np.stack([band(c,lo,hi)*e for c in y])*vel
def room(y,wet=.16,d=.32):
    x=t(d); out=[]
    for c in y:
        ir=band(rng.normal(0,1,len(x)),250,4200)*np.exp(-6.9*x/d)*np.minimum(1,x/.006); ir/=np.sqrt((ir**2).sum()); n=len(c)+len(ir); out.append(np.pad(c,(0,len(ir)))+wet*np.fft.irfft(np.fft.rfft(c,n)*np.fft.rfft(ir,n),n))
    return np.stack(out)
def play(*notes,leaves=None,wet=.16,tail=.05):
    """notes: (start, name, velocity, length factor)"""
    parts=[(s,bar(N[n],v,l),.5+.12*np.sin(i*2.1)) for i,(s,n,v,l) in enumerate(notes)]; L=max([int(s*R)+len(b) for s,b,_ in parts] or [1]); r=None
    if leaves is not None: at,r=leaves; L=max(L,int(at*R)+r.shape[1])
    y=np.zeros((2,L+int(tail*R)))
    for s,b,p in parts: i=int(s*R); y[0,i:i+len(b)]+=b*np.cos(p*np.pi/2)*1.414; y[1,i:i+len(b)]+=b*np.sin(p*np.pi/2)*1.414
    if r is not None: i=int(at*R); y[:,i:i+r.shape[1]]+=r
    return room(y,wet)
def loop(f,times,gap): one=f(); L=int(gap*R); y=np.zeros((2,L*(times-1)+one.shape[1])); [y.__setitem__((slice(None),slice(i*L,i*L+one.shape[1])),y[:,i*L:i*L+one.shape[1]]+one) for i in range(times)]; return y
def sounds():
    P=play; S={}
    # name: (samples, loudness in dB relative to a normal message)
    S['message-new-instant']=(P((0,'A4',.8,1),(.085,'D5',1,1.2)),0)
    S['message-new-email']=(P((0,'D5',.8,1),(.10,'Fs5',.8,1),(.20,'A5',.7,1.2)),-1)
    S['message-attention']=(P((0,'E5',1,1),(.13,'E5',.8,1.2)),0); S['message-highlight']=(P((0,'B4',.9,1),(.08,'E5',1,1.2)),0)
    S['message-contact-in']=(P((0,'D5',.7,.9),(.09,'A5',.6,1)),-4); S['message-contact-out']=(P((0,'A5',.6,.9),(.09,'D5',.7,1)),-4); S['message-sent-instant']=(P((0,'A5',.55,.7),leaves=(0,rustle(.18,8,vel=.10))),-7)
    S['dialog-information']=(P((0,'A4',.9,1),(.11,'D5',.9,1.2)),-1); S['dialog-question']=(P((0,'A4',.9,.9),(.12,'E5',.9,1.3)),-1)
    S['dialog-warning']=(P((0,'Fs4',1,1),(.15,'Fs4',.9,1.2)),1); S['dialog-warning-auth']=(P((0,'Fs4',1,.9),(.10,'D5',.8,1),(.20,'Fs4',.9,1.1)),1)
    S['dialog-error']=(P((0,'E4',1,1),(.14,'C4',1,1.3)),1); S['dialog-error-serious']=(P((0,'E4',1,1),(.12,'C4',1,1),(.26,'C4',.9,1.4)),2); S['dialog-error-critical']=(P((0,'E4',1,1),(0,'C4',.8,1),(.15,'E4',1,1),(.15,'C4',.8,1),(.33,'A3',1,1.6)),3)
    S['completion-success']=(P((0,'D5',.8,.9),(.08,'Fs5',.8,.9),(.16,'A5',.8,1.4)),-1); S['completion-partial']=(P((0,'D5',.8,.9),(.09,'E5',.8,1.2)),-1); S['completion-fail']=(P((0,'E5',.8,.9),(.11,'C4',.9,1.3)),0); S['completion-rotation']=(P((0,'D5',.6,.7),leaves=(0,rustle(.16,8,vel=.12))),-5)
    S['outcome-success']=(P((0,'A4',.8,.9),(.09,'D5',.9,1),(.18,'Fs5',.8,1.4)),-1); S['outcome-failure']=(P((0,'D5',.8,.9),(.12,'B3',.9,1.3)),0)
    S['device-added']=(P((0,'D4',.9,.9),(.10,'A4',.9,1.1)),-1); S['device-removed']=(P((0,'A4',.9,.9),(.10,'D4',.9,1.1)),-1)
    S['power-plug']=(P((0,'D4',.9,1),(.07,'D5',.8,1.3)),-1); S['power-unplug']=(P((0,'D5',.8,.9),(.07,'D4',.9,1.2)),-1)
    S['battery-full']=(P((0,'A4',.7,1),(.09,'D5',.7,1),(.18,'A5',.6,1.3)),-2); S['battery-caution']=(P((0,'E4',1,1),(.18,'E4',.8,1.2)),1); S['battery-low']=(P((0,'E4',1,1),(.16,'D4',1,1),(.32,'B3',1,1.5)),2)
    S['desktop-login']=(P((0,'D4',.8,1.4),(.13,'A4',.8,1.4),(.26,'D5',.8,1.4),(.41,'Fs5',.8,1.5),(.41,'A5',.45,1.6),leaves=(0,rustle(.75,40,vel=.13)),wet=.24),0)
    S['desktop-logout']=(P((0,'Fs5',.7,1.3),(.14,'D5',.75,1.4),(.28,'A4',.8,1.5),(.42,'D4',.8,1.7),leaves=(.25,rustle(.8,40,vel=.13)),wet=.24),0)
    S['service-login']=(P((0,'A4',.7,1),(.09,'E5',.7,1.1)),-3); S['service-logout']=(P((0,'E5',.7,1),(.09,'A4',.7,1.1)),-3)
    S['trash-empty']=(P((.34,'D4',.35,.8),leaves=(0,rustle(.62,95,1400,7500,1.0,.55))),0)
    S['audio-volume-change']=(P((0,'A5',.6,.45),wet=.06),-6); S['bell']=(P((0,'D5',.9,1)),-2); S['bell-window-system']=(P((0,'D5',.9,1)),-2)
    S['button-pressed']=(P((0,'D6',.35,.25),wet=.04),-12); S['button-pressed-modifier']=(P((0,'A5',.35,.25),wet=.04),-12)
    S['camera-shutter']=(P((.05,'D6',.22,.2),leaves=(0,rustle(.13,16,2200,8500,.9,.5)),wet=.06),-3); S['screen-capture']=S['camera-shutter']
    S['media-insert-request']=(P((0,'A4',.9,.9),(.10,'B4',.9,.9),(.20,'E5',.9,1.3)),-1); S['complete-media-burn']=S['completion-success']; S['complete-media-error']=S['completion-fail']
    S['game-over-winner']=(P((0,'D5',.8,.8),(.09,'Fs5',.8,.8),(.18,'A5',.8,.8),(.27,'D6',.8,1.6)),0); S['game-over-loser']=(P((0,'A4',.9,.9),(.14,'Fs4',.9,.9),(.28,'D4',.9,1.6)),0)
    S['alarm-clock-elapsed']=(loop(lambda:P((0,'D5',1,.8),(.14,'A5',.9,.8),(.28,'Fs5',.9,.8),(.42,'A5',.9,1.2)),3,1.15),2)
    S['phone-incoming-call']=(loop(lambda:P((0,'A4',.9,1),(.16,'D5',.9,1),(.32,'E5',.9,1),(.48,'A5',.9,1),(.72,'E5',.8,1),(.88,'A5',.9,1.5)),2,2.1),2)
    S['theme-demo']=(P((0,'D4',.9,1),(.12,'A4',.9,1),(.24,'D5',.9,1),(.36,'Fs5',.8,1.5),leaves=(.1,rustle(.7,36,vel=.14)),wet=.22),0)
    return S
def loud(y): # energy of the loudest 100 ms, high frequencies count a little more, as for the ear
    m=np.sqrt((np.stack([band(c,300,9000) for c in y])**2).mean(0)); w=int(.1*R); p=np.convolve(m**2,np.ones(w)/w,'valid') if len(m)>w else np.array([(m**2).sum()/w]); return 10*np.log10(p.max()+1e-12)
def encode(y,path):
    with tempfile.TemporaryDirectory() as d:
        f=f'{d}/a.wav'; dither=(rng.random(y.shape)-rng.random(y.shape))/32768
        with wave.open(f,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(y+dither,-1,1)*32767).astype('<i2').T.tobytes())
        if shutil.which('oggenc'): subprocess.run(['oggenc','-Q','-q','6','-s','1','-o',path,f],check=True)
        else: subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',f,'-c:a','libvorbis','-q:a','6','-fflags','+bitexact','-flags:a','+bitexact','-serial_offset','1',path],check=True)
LEVEL=-19.
def write(out):
    r=f'{out}/sounds/yaprak'; shutil.rmtree(r,ignore_errors=True); os.makedirs(f'{r}/stereo')
    for n,(y,db) in sounds().items():
        y=y-y.mean(1,keepdims=True); y*=10**((LEVEL+db-loud(y))/20); pk=np.abs(y).max()
        if pk>.89: y*=.89/pk
        e=np.abs(y).max(0); last=np.nonzero(e>10**(-66/20))[0][-1]+1; y=y[:,:last]; k=min(last,int(.015*R)); y[:,-k:]*=np.linspace(1,0,k); encode(y,f'{r}/stereo/{n}.oga')
    open(f'{r}/index.theme','w').write('[Sound Theme]\nName=Yaprak\nComment=Wooden notes and the rustle of leaves\nComment[tr]=Ahşap notalar ve yaprak hışırtısı\nExample=theme-demo\nInherits=ocean,freedesktop\nDirectories=stereo\n\n[stereo]\nOutputProfile=stereo\n')
if __name__=='__main__': write(os.path.abspath('../dist/share'))
