"""Makes the seamless surface textures (colour + normal map) used by the level."""
import numpy as np, cv2, os, sys
ONLY=set(filter(None,os.environ.get('ONLY','').split(','))); OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); N=1024
rng=np.random.default_rng(7)
def noise(beta=2.,lo=1,hi=400,ax=1.,ay=1.):          # tileable: shaped in frequency space
    f=np.fft.fftfreq(N)*N; X,Y=np.meshgrid(f*ax,f*ay); r=np.hypot(X,Y); r[0,0]=1
    a=r**(-beta/2)*(r>=lo)*(r<=hi)
    n=np.fft.ifft2(np.fft.fft2(rng.standard_normal((N,N)))*a).real
    return (n-n.mean())/n.std()
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def col(h): return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
def mix(a,b,m): return a*(1-m[...,None])+b*m[...,None]
def save(name,c,h,strength):
    if ONLY and name not in ONLY: return
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength
    n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    for s,im in (('',c),('_n',n*.5+.5)):
        cv2.imwrite(f'{OUT}/{name}{s}.jpg',(np.clip(im,0,1)[...,::-1]*255).astype(np.uint8),[1,88])
full=lambda h:np.ones((N,N,3))*col(h)
Y,X=np.mgrid[0:N,0:N]/N
def grime(c,amt,h='2a2620',lo=1):
    return mix(c,col(h),np.clip(sm(-.6,3.6,noise(2.0,lo))*amt*1.25,0,1))
def chips(th): return sm(th,th+.12,noise(2.2,5))
# plaster wall
n=noise(1.6,4); ch=chips(2.0); c=full('a9aeb0')*(1+.03*n[...,None]); c=grime(c,.45,'4a4a44')
c=mix(c,col('6d6a63'),ch); st=sm(1.0,2.6,noise(2.2,3,200,1,9)); c=mix(c,col('4d4439'),st*.45)
save('wall',c,n*.10-ch*1.2,.9)
# terrazzo floor, 2x2 tiles
c=full('767b7c'); h=noise(1,30)*.05
for k,(cc,t) in enumerate((('4a4e50',1.5),('a5a8a5',1.7),('5d5248',2.0))): c=mix(c,col(cc),sm(t,t+.25,noise(.9,40,130))*.75)
tv=[.96,1.03,1.05,.95]; c=c*np.array(tv)[(2*X).astype(int)+2*(2*Y).astype(int)][...,None]
g=np.minimum(np.abs((2*X+.5)%1-.5),np.abs((2*Y+.5)%1-.5)); gr=1-sm(.004,.010,g)
c=mix(c,col('23262a'),gr*.85); c=grime(c,.6,'25221e'); save('floor',c,h-gr*1.3,1.1)
# concrete ceiling
n=noise(1.7,3); c=grime(full('7d8080')*(1+.05*n[...,None]),.6); p=sm(2.3,2.6,noise(1,25,90)); c=mix(c,col('3c3d3d'),p)
save('ceil',c,n*.2-p,1.2)
def paint(name,base,rust_th,rust='5a3018',st=.8):
    n=noise(1.2,20); r=sm(rust_th,rust_th+.25,noise(2.1,3)+.25*noise(1,40)); s=sm(2.4,2.7,noise(1,30,400,1,14))
    c=full(base)*(1+.035*n[...,None]); c=grime(c,.5,'1c1814')
    rc=full(rust)*(1+.25*noise(1.3,20)[...,None]); c=c*(1-r[...,None])+rc*r[...,None]; c=mix(c,col('a8a8a4'),s*.35)
    save(name,c,n*.05-r*(.5+.25*noise(1,60))-s*.2,st)
paint('metal','6f7779',1.7); paint('dark','2b2e31',1.9); paint('blue','23507c',1.35); paint('yellow','b98a1c',1.35); paint('red','7e2a20',1.3); paint('green','3a5a45',1.4)
# hazard stripes
s=((X+Y)*4)%1; m=sm(0,.02,s)*(1-sm(.5,.52,s)); c=mix(full('1a1a1a'),col('d2a312'),m); w=chips(1.4)*.8; c=mix(c,col('595650'),w); save('hazard',grime(c,.5),-w+.1*noise(1.5,10),.8)
# planks: 4 boards across, grain runs along X
b=(Y*4).astype(int); g=noise(1.3,2,400,7,1); fib=noise(.8,20,400,12,1)
tone=np.array([.92,1.08,.98,1.12])[b]; c=mix(full('8a6640'),col('4d331c'),sm(-.6,1.9,g))*(1+.07*fib[...,None])*tone[...,None]
e=1-sm(.012,.03,np.abs((4*Y+.5)%1-.5)); c=mix(c,col('1a110a'),e*.9); save('wood',grime(c,.5),g*.12+fib*.08-e*1.5,1.1)
c=full('9a7750')*(1+.05*noise(.8,10,300,1,10)[...,None]); save('card',grime(c,.45),.12*noise(.8,40,400,1,25),.6)
# ---- lobby + house ----
def clean(name,base,amt=.25,st=.5): n=noise(1.2,20); save(name,grime(full(base)*(1+.03*n[...,None]),amt,'2a2018'),n*.04,st)
clean('teal','2f6a63'); clean('cream','d9c9a4')
# stone blocks, staggered
row=(Y*4).astype(int); u=(X*3+.5*(row%2))%1; v=(Y*4)%1; wob=.012*noise(2,4,60); e=np.minimum(np.minimum(u,1-u)/3*4,np.minimum(v,1-v))+wob; m=sm(.02,.10,e)
idx=((X*3+.5*(row%2)).astype(int)%3)+row*3; tone=np.random.default_rng(2).uniform(.75,1.15,12)[idx]; n=noise(1.6,6)
c=mix(full('2b2a26'),col('7f7a6e'),m)*(tone*m+(1-m))[...,None]*(1+.10*n[...,None]); c=mix(c,col('4d6233'),sm(.9,2.2,noise(2.3,2))*.7); save('stone',c,m*2.2+n*.28,1.6)
# bark
g=noise(1.6,3,300,1,6); r=1-np.abs(np.clip(g,-1.4,1.4))/1.4; c=mix(full('3d2a1b'),col('86644a'),sm(.0,.9,1-r)); c=mix(c,col('55702f'),sm(1.2,2.4,noise(2.3,2))*.7); save('bark',c,(1-r)*2+.2*noise(1,40),1.7)
# leaves: scattered overlapping leaf shapes
c=full('1d3314'); h=np.zeros((N,N)); lr=np.random.default_rng(5)
for k in range(900):
    cx,cy,a,L=lr.uniform(0,N),lr.uniform(0,N),lr.uniform(0,6.28),lr.uniform(34,62); s=int(L+2); yy,xx=np.mgrid[-s:s+1,-s:s+1]; p=xx*np.cos(a)+yy*np.sin(a); q=-xx*np.sin(a)+yy*np.cos(a)
    w=.36*L*np.clip(1-(p/L)**2,0,1); M=np.abs(q)<w; I=((yy+int(cy))%N)[M],((xx+int(cx))%N)[M]; t=k/900; base=col('2b4d1c')*(1-t)+col(['6f9a36','5c8a2f','84a83e'][k%3])*t; vein=np.exp(-(q[M]/2)**2)
    c[I]=base*(1+.25*vein[:,None])*(1-.25*np.abs(q[M])/(w[M]+1))[:,None]; h[I]=t*3+.8*(1-(q[M]/(w[M]+1))**2)
save('leaf',c,h,1.1)
# wide floorboards, staggered ends
b=(Y*6).astype(int); off=np.array([.1,.55,.3,.8,.02,.45])[b]; g=noise(1.3,2,400,9,1); tone=np.array([.9,1.1,.97,1.14,.86,1.03])[b]; e=1-sm(.008,.03,np.minimum((6*Y)%1,1-(6*Y)%1)); xo=(X+off)%1; e=np.maximum(e,1-sm(.001,.003,np.minimum(xo,1-xo)))
c=mix(full('9a6a3c'),col('5a3718'),sm(-.4,2,g))*tone[...,None]; c=mix(c,col('1c1009'),e*.9); save('plank',grime(c,.35),g*.1-e*1.5,1)
# floral wallpaper
c=full('d6bd8a')*(1+.02*noise(1,40)[...,None]); st=sm(.46,.48,np.abs((X*8)%1-.5)); c=mix(c,col('c9ab74'),st)
for i in range(4):
    for j in range(4):
        cx,cy=(i+.5*(j%2)+.25)/4%1,(j+.5)/4; dx=((X-cx+.5)%1-.5)*4; dy=((Y-cy+.5)%1-.5)*4; rr=np.hypot(dx,dy); an=np.arctan2(dy,dx)
        c=mix(c,col('4f6a3a'),(np.abs(dx-.05*np.sin(dy*9))<.014)*(dy>.06)*(dy<.36)*1.); 
        for s in(-1,1): c=mix(c,col('5c7a42'),((((dx-s*.085)*np.cos(s*.7)+(dy-.2)*np.sin(s*.7))/.075)**2+((-(dx-s*.085)*np.sin(s*.7)+(dy-.2)*np.cos(s*.7))/.028)**2<1)*1.)
        c=mix(c,col('a43a34'),sm(.012,-.004,rr-.095*(.78+.22*np.cos(5*an)))); c=mix(c,col('d9a23f'),sm(.034,.026,rr))
save('paper',grime(c,.45,'4a3018'),noise(1,40)*.03,.5)
# kitchen check
k=((X*4).astype(int)+(Y*4).astype(int))%2; g=np.minimum(np.abs((4*X+.5)%1-.5),np.abs((4*Y+.5)%1-.5)); gr=1-sm(.008,.02,g); c=mix(full('d8cfae'),col('3f6b52'),k.astype(float)); c=mix(c,col('2a2620'),gr*.8); save('check',grime(c,.45),-gr*1.2,1)
# woven sofa, rug, quilt
wv=np.sin(X*np.pi*2*128)*np.sin(Y*np.pi*2*128); save('sofa',grime(full('a3402f')*(1+.10*wv[...,None]),.35),wv*.25,1)
d=(np.abs(((X*4)%1)-.5)+np.abs(((Y*4)%1)-.5)); c=full('7d2422'); c=mix(c,col('d9a441'),(np.abs(d-.42)<.035)*1.); c=mix(c,col('1f3d4a'),(d<.30)*1.); c=mix(c,col('e4cf9d'),(d<.13)*1.); save('rug',grime(c*(1+.08*wv[...,None]),.35),wv*.25,1)
k=((X*4).astype(int)*3+(Y*4).astype(int)*5)%4; pal=np.array([col(q) for q in('4a6f8c','c98a4b','8c4a4a','d8c79b')]); g=np.minimum((4*X)%1,(4*Y)%1); save('quilt',grime(pal[k]*(1+.06*wv[...,None]),.25),sm(0,.12,np.minimum(g,1-np.maximum((4*X)%1,(4*Y)%1)))*2,1)
n=noise(1.4,6); save('grass',mix(full('1f2f17')*(1+.12*n[...,None]),col('3c4f24'),sm(.2,1.8,noise(1,30)))*1.,n*.4,1.4)
# two little paintings
sky=Y[...,None]; c=col('e8a35a')*sky+col('3e5f8a')*(1-sky); hill=Y>.62+.08*np.sin(X*6.28); c=mix(c,col('3f5a35'),hill*1.); c=mix(c,col('f4e3b0'),(np.hypot(X-.7,Y-.35)<.09)*1.); save('pic1',c,noise(1,60)*.1,.6)
c=full('6b4a5a'); c=mix(c,col('b06a35'),(np.hypot(X-.5,(Y-.52)*.95)<.27)*1.); c=mix(c,col('f3dcb8'),(np.hypot(X-.5,(Y-.62)*1.2)<.18)*1.); 
for s in(-1,1): c=mix(c,col('f3dcb8'),(np.hypot(X-.5-s*.09,Y-.47)<.10)*1.); c=mix(c,col('120c0a'),(np.hypot(X-.5-s*.085,Y-.48)<.045)*1.)
save('pic2',c,noise(1,60)*.1,.6)
# ---- neighborhood house (clean and bright) ----
for n_,c_ in dict(white='ece6d8',sage='b9c4a2',butter='e6cf9a',slate='4a535e',moss='4c8a55',walk='b3aea2',red2='b5402f',blue2='3b6f9e',yellow2='e0ac3a').items(): clean(n_,c_,.08,.35)
def boards(name,k,a,b_,seam,stag=False,amt=.10):
    b=(Y*k).astype(int); g=noise(1.3,2,400,9,1); fib=noise(.8,20,400,12,1); tone=np.random.default_rng(k).uniform(.88,1.12,k)[b]; e=1-sm(.01,.04,np.minimum((k*Y)%1,1-(k*Y)%1))
    if stag: xo=(X+np.random.default_rng(k+1).uniform(0,1,k)[b])%1; e=np.maximum(e,1-sm(.001,.003,np.minimum(xo,1-xo)))
    c=mix(full(a),col(b_),sm(-.4,2,g))*(1+.04*fib[...,None])*tone[...,None]; save(name,grime(mix(c,col(seam),e*.8),amt),g*.08+fib*.04-e*1.2,.8)
boards('honey',4,'c08a4e','9a6630','5a3718'); boards('oak',6,'c4935a','a06e3a','5f3d1f',True)
def siding(name,base): s=(Y*8)%1; save(name,grime(full(base)*(.72+.28*sm(0,.16,s))[...,None]*(1+.02*noise(1,40)[...,None]),.12),s*2,1.2)
siding('siding','e9e3d3'); siding('sidb','7f9fb5'); siding('sidy','dfc27e'); siding('sidr','b5705c')
r=(Y*8).astype(int); u=(X*4+.5*(r%2))%1; v=(Y*8)%1; e=np.minimum(np.minimum(u,1-u)*2,np.minimum(v,1-v)); m=sm(.05,.14,e); t=np.random.default_rng(3).uniform(.8,1.15,(8,4))[r,(X*4+.5*(r%2)).astype(int)%4]
save('brick',grime(mix(full('c9bda8'),col('a5533c'),m)*(t*m+1-m)[...,None],.15),m*1.6+noise(1.5,20)*.15,1.2)
m=sm(.0,.10,np.minimum(u,1-u))*sm(0,.12,v); save('shingle',full('55504f')*(.5+.5*m*t)[...,None]*(1+.10*noise(1,80)[...,None]),m+v,1.2)
n=noise(1,60); save('road',full('55575a')*(1+.08*n[...,None]),n*.3,.8); save('lawn',mix(full('5a7a3c')*(1+.10*noise(1.4,6)[...,None]),col('7f9a4e'),sm(.0,1.8,noise(1,50))),noise(1,50)*.4,1)
save('navy',full('3f5f7d')*(1+.10*wv[...,None]),wv*.25,1)
# ---- the van, candy world and the basement ----
save('vanw',grime(mix(full('e4e0d6'),col('7a4526'),sm(1.7,2.3,noise(1.8,4)+.4*Y*2-.4)*.8),.45,'5a5145'),noise(1,30)*.05,.4); clean('glass2','141a20',.05,.1)
def dots(c,h,n,cols,r0,r1,seed,ln=3.2):               # sprinkles
    q=np.random.default_rng(seed)
    for k in range(n):
        cx,cy,a,r=q.uniform(0,N),q.uniform(0,N),q.uniform(0,3.14),q.uniform(r0,r1); s=int(r*ln+3); yy,xx=np.mgrid[-s:s+1,-s:s+1]; p=np.abs(xx*np.cos(a)+yy*np.sin(a)); o=-xx*np.sin(a)+yy*np.cos(a); M=np.hypot(np.maximum(p-r*(ln-1),0),o)<r; I=((yy+int(cy))%N)[M],((xx+int(cx))%N)[M]; c[I]=col(cols[k%len(cols)])*(1.1-.3*np.abs(o[M])/r)[:,None]; h[I]=1.5
    return c,h
PAL=['ff5f7e','ffd447','57c7f2','8fe06a','ffffff','b98cff']
c=mix(full('ffc3dc'),col('ffe3ef'),sm(-.5,1.6,noise(1.8,3))); c,h=dots(c,noise(1.6,6)*.3,260,PAL,4,6,9); save('frost',c,h,1)
c=mix(full('d59a55'),col('b87637'),sm(-.6,1.6,noise(1.4,6))); c,h=dots(c,noise(1.3,14)*.5,46,['4a2614','5b301a'],16,28,4,1.3); g=np.minimum(np.abs((2*X+.5)%1-.5),np.abs((2*Y+.5)%1-.5)); e=1-sm(.006,.03,g); save('cookie',c,h,1.1)
s=((X+Y)*2)%1; m=sm(0,.02,s)*(1-sm(.5,.52,s)); save('cane',mix(full('fff8f2'),col('e5283c'),m),m*.2,.3); save('choc',full('6a3a20')*(1+.10*noise(1.8,3)[...,None]),noise(1.8,4)*.5,1)
for n_,c_ in dict(gump='ff7fb8',gumb='66c8f5',gumy='ffd84d',gumg='8fe07a').items(): sp=sm(1.0,1.8,noise(.5,150)); save(n_,mix(full(c_)*(1+.05*noise(1,8)[...,None]),col('ffffff'),sp*.6),sp*.8,1)
rr=np.hypot(X-.5,Y-.5); s=(np.arctan2(Y-.5,X-.5)/6.2832*3+rr*7)%1; c=full('ffffff'); c=mix(c,col('ff5fa2'),(s<.34)*1.); c=mix(c,col('ffd84d'),((s>=.34)*(s<.67))*1.); save('lolly',c,noise(1,20)*.1,.3)
g=np.minimum(np.abs((4*X+.5)%1-.5),np.abs((4*Y+.5)%1-.5)); e=1-sm(.05,.12,g); save('wafer',mix(full('d9a35c'),col('f0c988'),e),e*1.5,1.2)
b=noise(1.9,4)+.35*noise(1,40); save('blood',mix(full('3a0705'),col('140302'),sm(-.5,1.5,b)),b*.3,.8)
g=np.minimum(np.abs((6*X+.5)%1-.5),np.abs((6*Y+.5)%1-.5)); gr=1-sm(.02,.05,g); t=np.random.default_rng(8).uniform(.8,1.1,(6,6))[(Y*6).astype(int)%6,(X*6).astype(int)%6]; c=mix(full('9aa08c')*t[...,None],col('1c1a15'),gr*.9); c=grime(c,1.,'2a2114'); c=mix(c,col('3f0a07'),sm(1.5,2.0,noise(2,5))*.85); save('grime',c,-gr*1.4,1.1); save('flesh',mix(full('7a2620'),col('c98a7a'),sm(.6,1.6,noise(1.5,8))),noise(1.5,12)*.6,1.2)

# the van is white paint under the dirt, not cream
_p=os.path.join(sys.argv[1],'vanw.jpg'); _i=cv2.imread(_p).astype(float); _g=_i.mean(2,keepdims=True); _i=(_g+(_i-_g)*.35)*226/np.percentile(_g,60); cv2.imwrite(_p,np.clip(_i,0,248).astype('uint8'),[1,90])
save('vanr',grime(mix(mix(full('cfccc6'),col('8a4a22'),sm(.1,.9,noise(1.7,4))*.85),col('3c1c0e'),sm(.9,1.6,noise(1.6,6))*.9),.9,'2a2018'),noise(1,30)*.12+sm(.1,.9,noise(1.7,4))*.1,.8)
save('schw',grime(mix(full('7f8b72'),col('5c6a58'),sm(-.6,1.4,noise(1.8,3))*.6),1.1,'2c2a1c'),noise(1,30)*.05+noise(2,4)*.03,.6)

# the carnival: trodden mud, faded canvas stripes, toy plush
_s=lambda a,b,n: mix(full(a),col(b),sm(0,.03,(X*n)%1)*(1-sm(.5,.53,(X*n)%1)))
for _n,_a,_b in(('tentr','d8ccb0','9a1d1a'),('tentg','d8ccb0','1f6a5a'),('tentp','d2c4a8','5a2a6a')): save(_n,grime(_s(_a,_b,4),1.15,'2a2015'),noise(1.6,6)*.25+noise(1,120)*.06,.7)
save('mud',mix(mix(full('4a3a2a'),col('2a2019'),sm(-.6,1.2,noise(1.8,3))),col('5f6a3a'),sm(1.0,1.9,noise(1.4,8))*.6),noise(1.7,4)*.7+noise(1,40)*.25,1.3)
save('plush',grime(full('b0673a')*(1+.12*noise(1,60)[...,None]),.7,'2a1a10'),noise(1,50)*.5,1.)
# the simulation: cork boards, a fifties living room, stage curtains
c=mix(full('b07f4a'),col('6f4622'),sm(.4,1.5,noise(.6,60))); c=mix(c,col('d8ad76'),sm(1.0,1.9,noise(.7,50))); save('corkb',grime(c,.5),noise(.6,60)*.35,1.)
c=full('e9c874')*(1+.02*noise(1,40)[...,None]); _q=np.random.default_rng(12)
for k in range(26):
    cx,cy,rr_=(k%5+.5+.25*((k//5)%2))/5,(k//5+.5)/5,_q.uniform(.045,.065); dx,dy=(X-cx+.5)%1-.5,(Y-cy+.5)%1-.5; d=np.hypot(dx,dy); a=np.arctan2(dy,dx); ray=np.abs(np.sin(a*4+k))<.10; c=mix(c,col(['2f7f7a','d9622f','8a4a2a'][k%3]),(ray&(d<rr_))*1.); c=mix(c,col(['d9622f','2f7f7a','fff3d0'][k%3]),(d<.012)*1.+((d>rr_-.004)&(d<rr_+.006)&(np.abs(np.sin(a*4+k))<.25)))
save('atomic',grime(c,.12),noise(1,60)*.05,.4)
_f=.5+.5*np.sin(X*6.2832*8+.6*np.sin(X*6.2832*3)); save('velvet',full('8f1418')*(.35+.75*_f)[...,None]*(1+.05*noise(1,100)[...,None]),_f*6,1.); save('shag',mix(full('2f8a86'),col('4fb0a4'),sm(-.8,1.6,noise(.6,90))),noise(.5,90)*.8,1.2)
save('crust',mix(mix(full('b8662a'),col('6e3212'),sm(-.4,1.6,noise(1.6,5))),col('d9924a'),sm(.8,2.0,noise(1.2,12))),noise(1.4,14)*.5+noise(1,80)*.15,1.1)
c=mix(full('8fc9ea'),col('d8edf7'),Y); c=mix(c,col('ffffff'),sm(.5,1.4,noise(2.2,3))*.8); save('sky',c,noise(1,60)*.03,.2)
# the play place: wipe-clean foam in more colors, puzzle mats, arcade carpet and the top of a ball pit
for _n,_c in(('foamg','4f9a45'),('foamp','7a4a9c')): save(_n,grime(full(_c)*(1+.03*noise(1.2,20)[...,None]),.5,'241c14'),noise(1.6,6)*.10+noise(1,150)*.03,.6)
_i,_j=(X*2).astype(int),(Y*2).astype(int); _u,_v=(X*2)%1,(Y*2)%1; _e=np.minimum(np.minimum(_u,1-_u)+.012*np.sign(np.sin(_v*6.2832*6)),np.minimum(_v,1-_v)+.012*np.sign(np.sin(_u*6.2832*6))); _k=_i+2*_j; c=np.zeros((N,N,3))
for k,h in enumerate(('2f6f9f','c8a02c','a33a2c','3f8a4a')): c[_k==k]=col(h)
c=c*(1+.05*noise(1,60)[...,None]); _g=1-sm(.010,.020,_e); c=mix(c,col('14110e'),_g*.8); save('mats',grime(c,1.,'1c150e'),noise(1,90)*.10-_g*1.4,1.)
c=full('17142a')*(1+.12*noise(.8,80)[...,None]); _q=np.random.default_rng(31)
for k in range(46):
    cx,cy,rr_,a0=_q.random(),_q.random(),_q.uniform(.03,.07),_q.uniform(0,6.28); dx,dy=(X-cx+.5)%1-.5,(Y-cy+.5)%1-.5; d=np.hypot(dx,dy); a=(np.arctan2(dy,dx)-a0)%6.2832; w=np.abs(d-rr_*(1+.25*np.sin(a*3)))<.0045 if k%3 else np.abs(np.abs(dx*np.cos(a0)+dy*np.sin(a0))-.012-.010*np.sin((dy*np.cos(a0)-dx*np.sin(a0))*120))<.004
    c=mix(c,col(['e0388a','2fb8c8','e8c53a','6fd04a'][k%4]),(w&(d<.085)&((a<4.6)|(k%3==0)))*.9)
save('carpet',grime(c,.8,'0c0a08'),noise(.6,90)*.5,1.)
c=full('15110f'); _h=np.zeros((N,N)); _r=.043
for k in range(620):
    cx,cy=_q.random(),_q.random(); dx,dy=(X-cx+.5)%1-.5,(Y-cy+.5)%1-.5; d=np.hypot(dx,dy); z=k/620*.05+np.sqrt(np.maximum(0,1-(d/_r)**2)); m=(d<_r)&(z>_h); _h[m]=z[m]; s=(.45+.55*np.sqrt(np.maximum(0,1-(d/_r)**2)))[...,None]; c=np.where(m[...,None],col(['c23a2e','2f74b4','e0b23a','49964a','8a4fa8'][k%5])*s,c)
save('balls',grime(c,.5,'1a120c'),_h*5,1.)
# toy fur in more colours: short pile lying in clumps, worn thin and dirty in places
for _n,_c in(('plushr','a92f26'),('plushb','2f5f9c'),('plushg','3f7a45'),('plushy','cf9a2c'),('plushn','6b4527'),('plushc','d9c6a0')):
    _p=noise(.7,60,260); _k=noise(1.1,14,60); _w=sm(1.1,2.2,noise(1.9,2,30)); c=full(_c)*(1+.13*_p[...,None]+.09*_k[...,None]); c=mix(c,col('8a7a62'),_w*.45); save(_n,grime(c,.75,'1e140c'),(_p*.22+_k*.45)*(1-.6*_w),1.6)
# the lake: only the ripples matter
save('lake',full('0b1412'),noise(2.6,2,60,1,1.9)*1.5+noise(1.6,20,120)*.16,1.5)
c=full('8a5a34')*(1+.05*noise(1,40)[...,None]); _f=noise(1.7,3,200,1,.12); c=mix(c,col('2c1c12'),sm(.2,1.8,_f)*.7); c=mix(c,col('54603a'),sm(1.1,2.1,noise(1.8,3))*.55); save('drift',c,_f*.5+noise(1,60)*.1,1.3)
_s=np.maximum(np.abs(((X*22+.5*(np.floor(Y*30)%2))%1)-.5),0); _v=(Y*30)%1; _sc=np.sqrt(np.clip(1-(2*_s)**2-(_v-.1)**2*.9,0,1)); c=mix(full('3c5a5c'),col('b9c4b0'),_sc*.6); c=mix(c,col('7a4a3a'),sm(.6,1.7,noise(1.9,2))*.5); save('scale',c,_sc*2.4,1.)
# the backrooms: old yellow wallpaper, damp carpet, office ceiling tiles
c=full('c9ae52'); s=(X*12)%1; v=(Y*8+.5*((X*12).astype(int)%2))%1; m=sm(.10,.06,np.abs(s-.5)+np.abs(v-.5)*.55); c=mix(c,col('b2953d'),m*.55); c=mix(c,col('bda047'),sm(.06,.02,np.minimum(s,1-s))*.5); c=c*(1+.03*noise(1.3,8)[...,None]); c=mix(c,col('7d6328'),sm(.9,2.6,noise(2.2,2,200,1,3))*.45); save('wallp',grime(c,.30,'5a4418'),m*.05+noise(1,60)*.05,.5)
c=full('8a6c34')*(1+.16*noise(.7,40)[...,None]); c=mix(c,col('4f3b1a'),sm(.6,2.4,noise(2.2,2))*.6); save('carp',c,noise(.6,90)*.5,1.)
g=np.minimum(np.abs((2*X+.5)%1-.5),np.abs((2*Y+.5)%1-.5)); gr=1-sm(.006,.014,g); p=sm(1.5,1.9,noise(.8,50,300)); c=mix(full('cfc7b0'),col('8d8468'),p*.6); c=mix(c,col('8a7a5a'),gr*.7); c=mix(c,col('9a7f48'),sm(1.3,2.6,noise(2.3,2))*.5); save('tile',c,-gr*.9-p*.35,1.)
# the test chamber: white padding, buttoned down, with stains
u=np.abs(X*2%1-.5)*2; v=np.abs(Y*2%1-.5)*2; pil=np.sqrt(np.clip(1-u**5,0,1))*np.sqrt(np.clip(1-v**5,0,1)); n=noise(1.7,3); c=full('c9c8bb')*(.72+.28*np.clip(pil*1.25,0,1))[...,None]*(1+.03*n[...,None]); c=mix(c,col('8d8466'),sm(.7,2.4,noise(2.2,2,200,1,4))*.45); c=mix(c,col('5c2a20'),sm(2.1,2.9,noise(2.0,4))*.5); save('padw',c,pil*9+noise(1.3,30)*.12,.9)
e=np.minimum(np.minimum(X*2%1,1-X*2%1),np.minimum(Y*2%1,1-Y*2%1)); g=sm(.006,.02,e); c=full('c4c3b8')*(.45+.55*g)[...,None]*(1+.03*noise(1.6,4)[...,None]); c=mix(c,col('85795c'),sm(.5,2.2,noise(2.2,2))*.45); c=mix(c,col('4a1712'),sm(1.9,2.6,noise(2.1,2))*.6); scr=sm(2.3,2.7,noise(1,30,400,1,14)); c=mix(c,col('77736a'),scr*.5); save('padf',c,g*1.2-scr*.3,.9)
