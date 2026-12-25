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
