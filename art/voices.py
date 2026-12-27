"""Speaks every line in the game and turns it into the characters' voices.
usage: python voices.py JOE.onnx assets/voice      needs: pip install onnxruntime piper-tts soundfile scipy; apt install libttspico-utils rubberband-cli ffmpeg
JOE.onnx is the public domain (CC0) voice en_US-joe-medium, from the npm package vowel-lab-voices-float."""
import sys, os, subprocess, tempfile, numpy as np, soundfile as sf, onnxruntime as ort
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from piper.phonemize_espeak import EspeakPhonemizer
from piper.phoneme_ids import phonemes_to_ids
OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); SR=22050; tmp=tempfile.mkdtemp(); rng=np.random.default_rng(4); net=ort.InferenceSession(sys.argv[1]); ph=EspeakPhonemizer()
def joe(text,slow=1.,var=.667):
    out=[]
    for s in ph.phonemize('en-us',text):
        i=np.array([phonemes_to_ids(s)],np.int64); out+=[net.run(None,dict(input=i,input_lengths=np.array([i.shape[1]],np.int64),scales=np.array([var,slow,.8],np.float32)))[0].ravel(),np.zeros(int(SR*.12))]
    return norm(np.concatenate(out))
def pico(text): subprocess.run(['pico2wave','-l','en-GB','-w',tmp+'/p.wav',text],check=True); a,r=sf.read(tmp+'/p.wav'); return norm(resample_poly(a,SR//50,r//50))
norm=lambda a,k=.9:a/(np.abs(a).max()+1e-6)*k
def bend(a,semi,speed=1.,formant=True):           # change pitch and pace; formant=False also changes the size of the throat
    sf.write(tmp+'/i.wav',a,SR); subprocess.run(['rubberband','-q','-q','-3','-p',str(semi),'-T',str(speed)]+(['-F'] if formant else [])+[tmp+'/i.wav',tmp+'/o.wav'],check=True); return sf.read(tmp+'/o.wav')[0]
def filt(a,kind,f): return sosfilt(butter(2,f,kind,fs=SR,output='sos'),a)
def layer(*p): n=max(len(a) for a,_ in p); return sum(np.pad(a,(0,n-len(a)))*k for a,k in p)
def room(a,secs,wet,lo=200,hi=4000): n=int(SR*secs); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/n*6.9); ir=filt(filt(ir,'high',lo),'low',hi); w=fftconvolve(np.pad(a,(0,n)),ir)[:len(a)+n]; return np.pad(a,(0,n))+norm(w)*wet
def gravel(a,rate,deep): t=np.arange(len(a))/SR; j=np.interp(np.arange(len(a)),np.arange(0,len(a)+400,400),rng.standard_normal(len(a)//400+2))*.25; return a*(1-deep*(.5+.5*np.sign(np.sin(2*np.pi*(rate*t+j)))*.8))
def masked(text,slip):                            # a rough voice putting on a friendly one; slip = how much of the real one leaks out
    a=joe(text,1.12,.9); nice=filt(bend(a,2.6-1.4*slip,1.),'high',160); real=np.tanh(3.5*gravel(bend(a,-4.5,1.,False),31,.7)); return norm(room(layer((nice,1-.35*slip),(filt(real,'low',2600),.16+.42*slip)),.25,.05))
def butcher(text): a=filt(bend(joe(text,1.22,.6),-3.4),'high',70); b=np.tanh(3*gravel(a,29,.6)); return norm(room(layer((a,.8),(filt(b,'low',4200),.38),(filt(bend(a,-5,1.,False),'low',420),.30)),.5,.07,120,2600))
def clown(text,mean):                              # bright and bouncy on top, something bigger underneath
    a=joe(text,1.04,1.0); t=np.arange(len(a))/SR; a=np.interp(t+.0016*np.sin(2*np.pi*4.3*t),t,a); top=filt(bend(a,4.6-1.6*mean,1.),'high',200); rasp=np.tanh(4*gravel(top,37,.6)); low=np.tanh(3*bend(a,-4,1.,False)); return norm(room(layer((top,.85),(filt(rasp,'low',5200),.22+.14*mean),(filt(low,'low',1500),.10+.38*mean)),.45,.07,250,4200))
def monster(text):
    a=bend(bend(joe(text,1.35,.6),-2.6),-1.3,1.,False); b=np.tanh(3*gravel(a,23,.55)); breath=filt(rng.standard_normal(len(a)),'band',[1200,4500])*np.sqrt(np.maximum(0,filt(np.abs(a),'low',9)))*.25; return norm(room(layer((a,.8),(filt(b,'low',4000),.34),(filt(bend(a,-5,1.,False),'low',420),.3),(breath,.3)),.8,.06,100,2400))
def teacher(text,mad=0):                          # prim, a touch shrill, not quite alive
    a=pico(text); a=bend(a,2.0+1.6*mad,1.04-.04*mad); t=np.arange(len(a))/SR; w=np.interp(t+.0011*np.sin(2*np.pi*5.6*t),t,a); bite=np.tanh((2+3*mad)*filt(w,'high',1700)); air=np.pad(bend(a,.25),(420,0)); g=layer((filt(w,'high',220),.8),(bite,.10+.12*mad),(air,.28)); back=norm(room(g[::-1],.6,.5,500,5000))[::-1]; return norm(layer((room(g,.8,.08,400,5200),1.),(back[int(SR*.45):],.09)))
def host(text,true):                              # a game show voice coming out of a small speaker; true = how much of what is behind it you hear
    a=joe(text,1.05-.02*true+.18*true,.8); top=filt(bend(a,1.8-4.2*true,1.),'high',260-120*true); tin=np.tanh(3.2*filt(top,'band',[380,3200])); under=np.tanh(3.5*gravel(bend(a,-7,1.,False),19,.7)); t=np.arange(len(a))/SR; k=1-.55*(np.sin(2*np.pi*(2.3*t+np.interp(t,np.linspace(0,t[-1]+.1,9),rng.uniform(0,1,9))*2))>.93)
    hiss=filt(rng.standard_normal(len(a)),'band',[1500,6000]); return norm(room(layer((top*k,.55),(tin*k,.42-.2*true),(filt(under,'low',2400),.08+.55*true),(hiss,.018)),.35,.05,300,4200))
def nurse(text):                                  # sweet and slow, whispering over herself through a mask
    subprocess.run(['pico2wave','-l','en-US','-w',tmp+'/p.wav',text],check=True); a,r=sf.read(tmp+'/p.wav'); a=norm(resample_poly(a,SR//50,r//50)); a=bend(a,-1.2,1.22); env=np.sqrt(np.maximum(0,filt(np.abs(a),'low',12))); breath=filt(rng.standard_normal(len(a)),'band',[1500,5200])*env*.5; low=bend(a,-6,1.,False); g=layer((filt(filt(a,'high',180),'low',2600),.8),(breath,.5),(filt(np.tanh(3*low),'low',900),.22)); return norm(room(g,.7,.16,250,3200))
def tucker(text):                                 # a tired whisper with something wet underneath, much too close
    a=bend(joe(text,1.42,.5),-1.6,1.06); env=np.sqrt(np.maximum(0,filt(np.abs(a),'low',14))); breath=filt(rng.standard_normal(len(a)),'band',[900,5200])*env*.75; low=np.tanh(3*gravel(bend(a,-6.5,1.,False),17,.6)); return norm(room(layer((filt(a,'high',140),.42),(breath,.55),(filt(low,'low',1900),.34)),.6,.06,120,3200))
def manager(text):                                # customer service on top, a much bigger man underneath
    a=joe(text,1.10,.8); top=filt(bend(a,-1.2,1.),'high',110); wet=np.tanh(3.2*gravel(bend(a,-5.5,1.,False),27,.6)); tin=np.tanh(3*filt(top,'band',[500,3000])); return norm(room(layer((top,.72),(filt(wet,'low',2400),.36),(tin,.14)),.4,.06,160,3200))
def cracker(text):                                # hollow: every sound knocks about inside a wooden box
    a=bend(joe(text,1.18,.4),-2.2,1.); t=np.arange(len(a))/SR; k=gravel(a,13,.75); box=sum(filt(np.tanh(3*k),'band',[f*.9,f*1.12])*g for f,g in((310,1.),(720,.8),(1450,.6),(2600,.4))); ck=np.zeros(len(a)); e=np.sqrt(np.maximum(0,filt(np.abs(a),'low',9)))
    for i in range(int(t[-1]*13)): o=int(i/13*SR); n=min(260,len(a)-o); ck[o:o+n]+=rng.standard_normal(n)*np.exp(-np.arange(n)/40)*e[o]*1.1
    return norm(room(layer((a,.34),(norm(box),.55),(filt(ck,'band',[700,3800]),.5),(filt(np.tanh(3*bend(a,-6,1.,False)),'low',700),.22)),.5,.09,200,3000))
def angler(text):                                 # under water, with a mouth that does not close
    a=joe(text,1.22,.7); d=gravel(bend(a,-4.2,1.,False),19,.7); wet=np.tanh(3*filt(d,'low',900)); t=np.arange(len(a))/SR; wob=1+.35*np.sin(6.2832*5.3*t+2*np.sin(6.2832*1.7*t)); bub=np.zeros(len(a)); e=np.sqrt(np.maximum(0,filt(np.abs(a),'low',7)))
    for i in range(int(t[-1]*16)): o=int((i+rng.random())/16*SR); n=min(1500,max(0,len(a)-o)); f0=260+500*rng.random(); q=np.arange(n)/SR; bub[o:o+n]+=np.sin(6.2832*(f0*q+f0*9*q*q))*np.exp(-q*55)*(.1+e[o] if o<len(a) else 0)
    return norm(room(layer((norm(d)*wob[:len(d)] if len(d)<=len(wob) else norm(d),.55),(wet,.5),(bub,.5),(filt(a,'high',1800),.10)),.6,.12,140,2600))
def conductor(text):                              # polite, through a steel punch, with the train behind him
    a=bend(joe(text,1.16,.5),-2.8,1.); t=np.arange(len(a))/SR; e=np.sqrt(np.maximum(0,filt(np.abs(a),'low',9))); steel=sum(filt(np.tanh(3*a),'band',[f*.94,f*1.06])*g for f,g in((640,.8),(1580,1.),(2900,.7))); steam=filt(rng.standard_normal(len(a)),'band',[2600,7000])*e*.5; low=np.tanh(3*gravel(bend(a,-5.5,1.,False),12,.5)); return norm(room(layer((a,.62),(norm(steel),.34),(steam,.30),(filt(low,'low',1100),.34)),.5,.08,180,3600))
def order(text,wrong):                            # somebody at the speaker post; wrong = nobody is
    a=bend(joe(text,1.0+.3*wrong,.9),2.4-6*wrong,1.); a=gravel(a,21,.5) if wrong else a; h=filt(rng.standard_normal(len(a)),'band',[900,4200])*.035; return norm(np.tanh(3.2*filt(a,'band',[420,2900]))*.8+h)
def many(text):                                   # the family, all at once
    out=[]
    for semi,sp,late in((5.2,1.02,0),(2.2,1.0,.035),(-1.6,1.05,.02),(7.5,1.0,.06)): out.append((np.pad(bend(joe(text,1.12,.5),semi,sp),(int(SR*late),0)),.4))
    return norm(room(layer(*out),.5,.09,250,4500))
def laugh(n,mean):                                # a studio audience built out of many small laughs
    N=int(SR*3.4); mix_=np.zeros(N)
    for i in range(n):
        a=bend(joe(['Ha ha ha ha ha!','Heh heh heh heh.','Ah ha ha ha!','Ho ho ho ho!'][i%4],.72+.05*(i%5),1.1),rng.uniform(-4,8),1.); o=int(rng.uniform(0,.55)*SR); a=np.tile(np.concatenate([a,np.zeros(900)]),4)[:N-o]; mix_[o:o+len(a)]+=a*rng.uniform(.4,1)
    t=np.arange(N)/SR; e=np.minimum(1,t/.12)*np.clip((3.3-t)/1.6,0,1); r=filt(norm(room(mix_,.9,.35,250,3800)),'low',4200)[:N]*e; return norm(bend(r,-3.5*mean,1+.12*mean,False))
LINES=dict(
 host=dict(sim='It is all, a simulation.',hello='Hello there, little viewer.',closer='Come closer. Closer.',stay='Stay tuned!',on='And, we are live!',wave='Wave to the people.',sit='Sit down.',clap='Clap.',smile='Smile!',still='Now. Do not, move.',good='They love you!',bad='The audience did not like that.',arm='I will take that arm!',face='Let me see your face.',again='Oh, you want to play again?',leave='You cannot turn me off.',end='You only changed the channel.',here='I am in every screen.',real='You were never real.',wrong='Wrong!'),
 manager=dict(late='You are late for your shift.',strike='That is coming out of your pay.',office='I need to see you, in my office.',smile='Smile! The customer is always right.',shift='Your shift is not over.',break_='Did I say you could take a break?',fired='You are fired.',bell='Who. Rang. That bell?',six='Good work everybody. Same time tomorrow.'),
 angler=dict(light='Come closer. It is only a lantern.',help='Help me. I fell in. Take my hand.',up='Who is standing on my pier?',still='I know somebody is up here.',got='Got a bite.',miss='It got away.',key='That is mine. Give it back.',slap='My light!',bye='You will be back. They always bite.',big='You are too small. I will keep you anyway.'),
 conductor=dict(tickets='Tickets, please.',next='All aboard. Next stop, the copy room.',no='You do not have a ticket.',got='Let me punch that for you.',hole='One more hole.',up='That was very rude.',mad='You are delaying, my train!',key='Give me back my key!',see='You there! Sit down!',tunnel='Mind the dark.',where='Nobody gets off this train.',off='You are off my train.',fire='No! Not the fire! The next one will replace me.',last='End of the line.',copy='You look just like the other ones.',tape='Copy thirteen. It thinks it is the first one. They all do. Put it on the train, and make another.'),
 cracker=dict(belt='Toys, belong, on the belt.',broken='You are broken. I will fix you.',see='I see a loose part.',who='Who stopped my machine?',work='Back to work. Back to work.',got='Hold still, little toy.',done='All finished. Next!',all='Nobody leaves the factory!',key='My key! Do not touch my key!',copy='He wants more. He always wants more.'),
 order=dict(a='Hi! Can I get some food please?',b='Hello? Is anybody there?',c='Yeah, I am really hungry.',x='I can see you, through the window.',y='Let me in.',z='I would like, the cook.'),
 tucker=dict(sleep='Go to sleep.',sleep2='Go. To. Sleep.',awake='Who is still awake?',eyes='Close your eyes.',feet='I can see your feet.',pillow='Pillows will not stop me.',tuck='Let me tuck you in.',night='Good night.',hurt='That was not nice.',rise='You woke me up.',sun='No. No! Not the sun.'),
 family=dict(welcome='Welcome home!',dinner='Dinner is ready!',up='You are doing it wrong.',near='Just smile.',no='Do not touch the turkey.'),
 crowd=dict(laugh='x',boo='y'),
 candy=dict(getin='Hey there, friend! Hop in! I have free candy!',hello='Hello, little friend!',welcome='Welcome, to my happy little world!',catch='Catch three candies, and bring them to me!',play='They love to run, and play.',yum='Yum, yum! Thank you!',two='Two more, little helper.',fresh='So sweet. So fresh.',one='Just one more.',all='That is all of them.',wake='Now, wake up.'),
 butcher=dict(thanks='Thank you, for the candy.',back='Come back here!',next='You are next.',dinner='Stay for dinner.',breathe='I can hear you breathing.',got='Got you.',sew='Hold still. Almost done.',friends='There. Best friends, forever.',two='Two for one.',fix='I just want to fix you.',mine='Now, you belong to me.',alone='Your friend left you.'),
 monster=dict(in_='Let me in.',hear='I can hear you.',hide='You cannot hide.',out='Come out, little grub.',found='Found you.',hungry='I am so hungry.',locked='You locked it.',here='I am here.',later='I will be back.',smell='I can smell you.',run='Run.'),
 clown=dict(feed='I am so hungry. Throw it in my mouth!',yum='Mmm. Chewy.',nose='Ow! My nose!',copy='Watch them. Then do what they did.',teeth='Those are my spare teeth. Do not touch them. I am watching.',thief='Thief!',dance='Everybody dance! But when the music stops, do not, move.',seek='Hide and seek! I will count. You, hide.',ready='Ready or not. Here I come!',pops='Pop my red balloons! Leave the black ones alone.',saw='I see you!',safe='Aww. You are no fun.',step='Step right up, step right up! Win three tickets, and you win your way home!',rule='But lose... and I keep a piece of you!',toss='Knock them all down! Five balls. Not one more.',whack='Bop the clowns! Do not bop the grubs.',cups='Keep your eye, on the eye!',win='Winner, winner!',win2='Ooh. You are good at this.',win3='Three tickets? Nobody ever wins three tickets.',lose='Aww! You lose!',ear='I will take that ear!',arm='Now, give me a hand!',head='And now, for the grand prize!',leave='Nobody leaves my carnival!',wait='Come back! I was only joking!',next='Who wants to play next?',game='Pick a game. Any game.',pick='Pick a cup.',laugh='Ha ha ha! Hee hee hee! Ha ha ha ha!',ouch='Hey! That one was me!'),
 nurse=dict(hello='Good evening, everybody. Time for your check up.',cold='Nice, and cold.',pulse='No pulse. Lovely.',good='Good patient.',moved='You moved.',hold='Hold still. This will hurt, a lot.',done='All better.'),
 teacher=dict(game='Everybody listen. Only do it, if I say, teacher says.',sup='Teacher says. Hands up.',sdown='Teacher says. Hands down.',up='Hands up.',down='Hands down.',didnt='I did not say, teacher says.',well='Very good. Back to work.',dark='Who turned off the lights?',move='Nobody move. I can feel you breathing.',light='There. That is better.',apple='Somebody, bring me an apple.',thanks='An apple. For me?',fake='One of you, is not my student.',gone='I knew it.',gift='You may choose one thing. Do not tell the others.',sums='Mathematics. How delightful.',good='Good evening, class. Do sit down.',rules='Five classes tonight. No talking. And absolutely no cheating.',begin='You may begin.',eyes='Eyes on your own paper.',noise='What was that noise?',who='Who threw that?',nothing='Hmm. Nothing there.',right='Correct. How surprising.',right2='Very good.',right3='Clever little grub.',watch='I am watching you.',back='Back to your seat!',cheat='Cheater!',wrong='Wrong answer!',face='Let me see that pretty little face.',gum='Mmm. Gumballs.',more='And the other one.',time='Time is up. Pencils down.',passed='You passed. Class dismissed.'))
if len(sys.argv)>3:                               # plain voices, to compare against
    masked=lambda t,s:joe(t,1.12); butcher=monster=lambda t:joe(t,1.2); clown=lambda t,m:joe(t,1.04); teacher=lambda t,m=0:pico(t)
SLIP=dict(hello=.0,welcome=.05,getin=.12,catch=.12,play=.3,yum=.35,two=.4,fresh=.7,one=.8,all=.95,wake=1.); CRUEL={'teeth','thief','ready','saw','rule','win3','arm','head','leave','ear','next'}; MAD={'didnt','move','back','cheat','wrong','who'}
HTRUE=dict(sim=.45,closer=.7,still=.9,bad=.6,arm=1.,face=1.,leave=.9,end=.8,here=.9,real=1.,wrong=.8)
ONLY=os.environ.get('ONLY'); import json; DUR=json.load(open(OUT+'/list.json')) if ONLY else {}      # ONLY=clown remakes one character
for who,ls in LINES.items():
    if ONLY and not any(o.split('_')[0]==who for o in ONLY.split(',')): continue      # ONLY=clown_whack remakes one line
    for k,text in ls.items():
        if ONLY and who not in ONLY.split(',') and f'{who}_{k.strip("_")}' not in ONLY.split(','): continue
        a=masked(text,SLIP[k]) if who=='candy' else butcher(text) if who=='butcher' else monster(text) if who=='monster' else clown(text,float(k in CRUEL)) if who=='clown' else host(text,HTRUE.get(k,.15)) if who=='host' else tucker(text) if who=='tucker' else manager(text) if who=='manager' else cracker(text) if who=='cracker' else conductor(text) if who=='conductor' else angler(text) if who=='angler' else order(text,k in 'xyz') if who=='order' else many(text) if who=='family' else laugh(26 if k=='laugh' else 18,float(k=='boo')) if who=='crowd' else nurse(text) if who=='nurse' else teacher(text,float(k in MAD))
        on=np.nonzero(np.abs(a)>.02)[0]; a=a[max(0,on[0]-300):on[-1]+1500]; a[-1500:]*=np.linspace(1,0,1500); sf.write(tmp+'/f.wav',a,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp+'/f.wav','-b:a','64k',f'{OUT}/{who}_{k.strip("_")}.mp3'],check=True); DUR[f'{who}_{k.strip("_")}']=round(len(a)/SR,2)
json.dump(DUR,open(OUT+'/list.json','w'))
