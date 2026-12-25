"""Makes the seamless surface textures (colour + normal map) used by the level."""
import numpy as np, cv2, os, sys
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); N=1024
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
