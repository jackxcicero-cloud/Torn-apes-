"""The voice of the Owner of Everything, on Shatterworld, and what Hippo Man makes people say.
usage: python godvoice.py KOKORO.onnx VOICES_DIR assets/voice     needs: pip install onnxruntime soundfile scipy; espeak-ng, rubberband-cli, ffmpeg
KOKORO.onnx is Kokoro-82M (Apache-2.0): the parts in the npm package kokoro-q8-shards joined together. VOICES_DIR is package/voices from the npm package kokoro-js."""
import sys, os, re, json, subprocess, tempfile, numpy as np, soundfile as sf, onnxruntime as ort
from scipy.signal import butter, sosfilt, fftconvolve
SR=24000; OUT=sys.argv[3]; net=ort.InferenceSession(sys.argv[1]); tmp=tempfile.mkdtemp(); rng=np.random.default_rng(7)
LET=" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzɑɐɒæɓʙβɔɕçɗɖðʤəɘɚɛɜɝɞɟʄɡɠɢʛɦɧħɥʜɨɪʝɭɬɫɮʟɱɯɰŋɳɲɴøɵɸθœɶʘɹɺɾɻʀʁɽʂʃʈʧʉʊʋⱱʌɣɤʍχʎʏʑʐʒʔʡʕʢǀǁǂǃˈˌːˑʼʴʰʱʲʷˠˤ˞↓↑→↗↘"
ID={c:16+i for i,c in enumerate(LET)}; ID.update({';':1,':':2,',':3,'.':4,'!':5,'?':6,'—':9,'…':10,'A':24}); load=lambda n:np.fromfile(f'{sys.argv[2]}/{n}.bin',np.float32).reshape(-1,1,256); VO=.55*load('bm_george')+.45*load('am_onyx')
def ipa(t):
    out=''
    for part in re.split(r'([,.!?…])',t):
        if part in ',.!?…': out+=part+(' ' if part else ''); continue
        if part.strip(): out+=subprocess.run(['espeak-ng','-q','--ipa=1','-v','en-us',part],capture_output=True,text=True).stdout.strip().replace('_','').replace('\u200d','')
    for a,b in [('eɪ','A'),('aɪ','I'),('aʊ','W'),('oʊ','O'),('ɔɪ','Y'),('dʒ','ʤ'),('tʃ','ʧ'),('ɚ','əɹ'),('ɝ','ɜɹ'),('r','ɹ'),('ɐ','ə'),('\n',' ')]: out=out.replace(a,b)
    return out
def say(t,speed,VO=VO):
    i=[ID[c] for c in ipa(t) if c in ID]; a=net.run(None,{net.get_inputs()[0].name:np.array([[0,*i,0]],np.int64),'style':VO[min(len(i),len(VO)-1)],'speed':np.array([speed],np.float32)})[0].ravel(); return norm(a)
norm=lambda a,k=.92:a/(np.abs(a).max()+1e-6)*k
def bend(a,semi,speed=1.,formant=True): sf.write(tmp+'/i.wav',a,SR); subprocess.run(['rubberband','-q','-3','-p',str(semi),'-T',str(speed)]+(['-F'] if formant else [])+[tmp+'/i.wav',tmp+'/o.wav'],check=True,stderr=subprocess.DEVNULL); return sf.read(tmp+'/o.wav')[0]
def filt(a,kind,f): return sosfilt(butter(2,f,kind,fs=SR,output='sos'),a)
def layer(*p): n=max(len(a) for a,_ in p); return sum(np.pad(a,(0,n-len(a)))*k for a,k in p)
def god(t,speed):
    a=say(t,speed); front=bend(a,-2.0); big=bend(a,-6.5,1.,False); deep=np.tanh(3*bend(a,-12,1.,False)); n=len(front); T=np.arange(n)/SR
    wide=np.interp(T+.004+.0018*np.sin(2*np.pi*.7*T),T,front); lead=int(SR*.32); e=int(SR*2.2)
    dry=layer((front,.95),(filt(big,'low',2600),.40),(filt(deep,'low',420),.42),(wide,.20)); dry=np.tanh(1.4*dry)
    ir=rng.standard_normal(e)*np.exp(-np.arange(e)/e*5.2); ir=filt(filt(ir,'high',140),'low',3000); x=np.pad(dry,(lead,e)); wet=norm(fftconvolve(x,ir)[:len(x)])
    pre=norm(fftconvolve(x[::-1],ir)[:len(x)][::-1]); w=np.zeros(len(x)); w[:lead+int(SR*.25)]=np.linspace(.2,1,lead+int(SR*.25))**2       # the echo arrives before the voice does
    sub=np.sin(2*np.pi*36*np.arange(len(x))/SR)*np.sqrt(np.maximum(0,filt(np.abs(x),'low',5)))*.5
    return norm(norm(x)*.82+wet*.17+pre*w*.26+sub)
def silly(t,speed): a=say(t,speed,PUP); return norm(layer((bend(a,3.4),.8),(np.tanh(2*filt(bend(a,-5,1.,False),'low',900)),.16)))
PUP=load('am_fenrir')
LINES=dict(s0=('Welcome, to Shatterworld.',.84),s1=('Here, you are nothing.',.80),s2=('I am in control. And I, am in charge.',.82),s3=('You will play along.',.80),s4=('Or I will tear, the rest of you, apart.',.80),
 snap=('Gone.',.72),lift=('Rise.',.70),slam=('Kneel!',.76),freeze=('Stop.',.74),meteor=('Burn.',.70),beast=('Feed, my pet.',.80),back=('Did I say, you could die?',.84),grab=('Come here.',.80),throw=('Fly.',.72),puppet=('Dance for me.',.80),clap=('Enough!',.78),push=('Get back!',.84),grow=('Look up at me.',.80),sky=('Even the sky, is mine.',.80),flick=('Pathetic.',.80),small=('So small.',.76),win=('You may leave. This time.',.82),laugh=('Ha. Ha. Ha. Ha.',.74))
only=os.environ.get('ONLY')
SAY=dict(p0=('I love hippos!',1.),p1=('Hippo Man is the best!',1.),p2=('Why am I hitting myself?',1.),p3=('I am a tiny little baby!',1.),p4=('I smell like old cheese!',1.),p5=('Please rip my heart out!',1.),p6=('My arms are doing stuff!',1.),p7=('I am not in control of my body!',1.),p8=('Everybody look at me!',1.),p9=('Oh no. Oh no. Oh no!',1.))
try: L=json.load(open(OUT+'/hero.json'))
except OSError: L={}; 
for k,(t,s) in {**LINES,**SAY}.items():
    if only and k not in only.split(','): continue
    a=(silly if k in SAY else god)(t,s); on=np.nonzero(np.abs(a)>.012)[0]; a=a[on[0]:on[-1]+1]; f=int(SR*.25); a[-f:]*=np.linspace(1,0,f); sf.write(tmp+'/f.wav',a,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp+'/f.wav','-b:a','64k',f'{OUT}/god_{k}.mp3'],check=True); L['god_'+k]=round(len(a)/SR,2); print(k,L['god_'+k],ipa(t))
json.dump(L,open(OUT+'/hero.json','w'))
