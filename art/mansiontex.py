"""Wall textures for the mansion of Fight Back. Each wallpaper picture is a whole wall: 2 m wide, 3 m high, dark panels below and damask above.
usage: python mansiontex.py TEXDIR"""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'textures.py')).read().split('# plaster wall')[0])          # only the helpers
W,HT=1024,1536; u=np.linspace(0,1,N,endpoint=False)
def put(name,c,h,strength,size=None):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength; n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    for s,im in(('',c),('_n',n*.5+.5)):
        q=(np.clip(im,0,1)[...,::-1]*255).astype(np.uint8); cv2.imwrite(f'{OUT}/{name}{s}.jpg',cv2.resize(q,size,interpolation=cv2.INTER_AREA) if size else q,[1,86])
tall=lambda a:np.concatenate([a,np.roll(a,317,1)[:HT-N]],0)                  # tiles sideways only
yy,xx=np.mgrid[0:HT,0:W]; Zm=3*(1-yy/HT); Xm=2*xx/W                            # metres above the floor, along the wall
def grain(vert=True):
    f=noise(1.7,2,400,.12,1.) if not vert else noise(1.7,2,400,1.,.12); return f
gv,gh=tall(grain()),tall(grain(False)); fine=tall(noise(1.0,30,420)); big=tall(noise(2.4,1,30)); drip=tall(noise(2.0,3,200,1,14)); blot=tall(noise(2.2,2,60))
def ornament(seed):                                  # one mirrored flower shape, repeated in a brick pattern
    r=np.random.default_rng(seed); n=256; Y,X=np.mgrid[-1:1:n*1j,-1:1:n*1j]; X=np.abs(X); s=np.zeros((n,n)); R_=np.hypot(X*1.25,Y*.85); A=np.arctan2(Y*.85,X*1.25)
    s=np.maximum(s,sm(.03,-.03,R_-(.30+.09*np.cos(5*A+.6)))); s=np.minimum(s,1-sm(.02,-.02,np.abs(R_-.20)-.018)); s=np.maximum(s,sm(.02,-.02,R_-.085))
    for a,l,w in((1.35,.86,.13),(.72,.80,.12),(.05,.72,.10),(-.62,.78,.12),(-1.3,.84,.12)):
        dx,dy=math_c(a),math_s(a); t=X*dx/1.25+Y*dy; p=np.abs(-X*dy/1.25+Y*dx+.10*np.sin(t*5+a)); k=np.clip((t-.30)/(l-.30),0,1); leaf=sm(.02,-.02,p-w*np.sin(np.pi*np.clip(k,0.02,1))**.8)*(t>.30)*(t<l); leaf=np.minimum(leaf,1-.8*sm(.012,-.004,p-.008)); s=np.maximum(s,leaf)
    for i in range(7): cx,cy=r.uniform(.45,.95),r.uniform(-.95,.95); s=np.maximum(s,sm(.02,-.02,np.hypot(X-cx,Y-cy)-r.uniform(.02,.05)))
    ring=np.abs(np.abs(X)+np.abs(Y)*.98-.97); return np.maximum(s,sm(.025,.0,ring-.012))
import math; math_c,math_s=math.cos,math.sin
def damask(name,paper,ink,wood,seed):
    o=ornament(seed); cw,ch=W//4,W//4*5//4; tile=cv2.resize(o,(cw,ch),interpolation=cv2.INTER_AREA); D=np.zeros((HT,W))
    for j in range(-1,HT//ch*2+3):
        for i in range(-1,5):
            y0,x0=j*ch//2,i*cw+(cw//2 if j%2 else 0)
            a,b=max(0,y0),min(HT,y0+ch)
            if b>a: xs=(np.arange(cw)+x0)%W; D[a:b,xs]=np.maximum(D[a:b,xs],tile[a-y0:b-y0])
    c=np.ones((HT,W,3))*col(paper)*(1+.05*fine[...,None]*.6); c=mix(c,col(ink),D*.85*(1-.25*sm(.2,1.5,fine))); h=D*.30+fine*.03
    seam=sm(.006,.001,np.abs((Xm+.0)%.5-.004)); c*=1-.35*seam[...,None]; h-=seam*.4
    c=mix(c,c*np.array([.45,.36,.24]),sm(.1,2.4,big)*.75); c=mix(c,col('20140c'),sm(.8,2.6,drip)*.55*sm(.9,2.7,Zm)); c=mix(c,col('0d0a07'),sm(2.35,3.0,Zm)*.6)          # damp from the ceiling
    tear=sm(1.75,1.95,blot)*(Zm>1.1); c=mix(c,col('8f8068')*(1+.06*fine[...,None]),tear); edge=sm(.0,.5,tear*(1-tear)*4); c=mix(c,col('d8cba8'),edge*.6); h-=tear*.8
    # wood panels below
    w=np.ones((HT,W,3))*col(wood); w=mix(w,w*.42,sm(-.8,1.8,gv)*.85); w=mix(w,w*1.7,sm(1.2,2.6,gv)*.35); hw=gv*.05
    px=np.abs((Xm%.5)-.25); pz=np.abs(Zm-.50); d=np.maximum(px-.17,pz-.27); m1=sm(.012,-.012,np.abs(d)-.016); inset=sm(.004,-.004,d); hw=hw+m1*1.3-inset*.6; w*=(1-.55*sm(.02,0,np.abs(d-.03)))[...,None]; w=mix(w,w*1.6,m1*.5)
    low=Zm<.98; c=np.where(low[...,None],w,c); h=np.where(low,hw,h)
    for a,b,k in((.0,.13,1.4),(.93,1.02,1.9),(2.88,3.0,1.7)):
        z=(Zm-a)/(b-a); on=(z>=0)&(z<=1); r_=np.sin(np.clip(z,0,1)*np.pi)**.5+.35*np.sin(np.clip(z,0,1)*np.pi*3); t=np.ones((HT,W,3))*col(wood)*(.75+.35*r_[...,None]); t=mix(t,t*.5,sm(-.5,2,gh)*.7); c=np.where(on[...,None],t,c); h=np.where(on,r_*k+gh*.04,h)
    c=mix(c,col('0a0705'),sm(.6,-.05,Zm)*.45*sm(-1.5,1.5,big)); c=c*(1-.18*sm(.5,2.4,tall(noise(2,1,50))))[...,None]; put(name,c,h,.9)
damask('damr','5a1a1c','8c3a2c','3a2214',3); damask('damg','28402f','5d7a4a','32210f',11); damask('damb','2c3348','66708c','2b1d14',23)
# inside a wall: rough slats with plaster squeezed between them
k=(yy/HT*3/.0625); f=k%1; row=np.floor(k).astype(int); r=np.random.default_rng(4); shade=r.uniform(.65,1.2,row.max()+1)[row]; slat=sm(.86,.80,f)*sm(.0,.06,f); c=np.ones((HT,W,3))*col('7a5a38')*shade[...,None]; c=mix(c,c*.45,sm(-.6,1.8,np.roll(gh,row.max(),1))*.8); c=mix(c,col('15100c'),1-slat); gl=sm(.3,1.4,blot+fine*.3)*(1-slat*.75); c=mix(c,col('b3a68e'),gl*.8); c*=(1-.45*sm(.4,2.4,big))[...,None]; put('lath',c,slat*1.4+gl*1.2+gh*.06,1.0,(683,1024))
# broken plaster: the edge of every hole
n=noise(1.5,3); c=full('b8ac96')*(1+.10*n[...,None]); c=mix(c,col('6e6250'),sm(.4,2.0,noise(2.0,4))*.6); put('crumb',c,n*.35+noise(1.2,20)*.12,1.2,(512,512))
# an old door, 1 m x 2.125 m
hh,ww=1088,512; Y,X=np.mgrid[0:hh,0:ww]; z=2.125*(1-Y/hh); x=X/ww; g=cv2.resize(gv,(ww,hh)); fi=cv2.resize(fine,(ww,hh)); c=np.ones((hh,ww,3))*col('4a2a16'); c=mix(c,c*.40,sm(-.8,1.8,g)*.85); c=mix(c,c*1.7,sm(1.1,2.6,g)*.3); h=g*.05
for x0,x1,z0,z1 in((.12,.46,.18,.92),(.54,.88,.18,.92),(.12,.46,1.12,1.98),(.54,.88,1.12,1.98)):
    d=np.maximum(np.abs(x-(x0+x1)/2)-(x1-x0)/2,np.abs(z-(z0+z1)/2)-(z1-z0)/2); m=sm(.010,-.010,np.abs(d)-.013); h+=m*1.4-sm(.004,-.004,d)*.8+sm(.0,-.05,d+.05)*.7; c*=(1-.6*sm(.022,0,np.abs(d-.026)))[...,None]; c=mix(c,c*1.7,m*.45)
bg=cv2.resize(big,(ww,hh)); c=mix(c,col('0b0806'),sm(.3,2.4,bg)*.6); c=mix(c,col('a58a66'),sm(2.2,2.9,fi+g*.5)*.55); put('olddoor',c,h,.9)
