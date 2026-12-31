"""Paints the sheet every hero effect is made of: 8x8 pictures. White on black; the game gives them their colours.
usage: python herofx.py assets/hero_fx.jpg      needs: pip install numpy scipy pillow
rows 0-1 a fireball in 16 steps, 2-3 smoke in 16 steps, 4 lightning x4 and flame tongues x4, 5 glow, star, shock ring, cracks, web, rune circle, slash, hexagons, 6-7 rock dust, spark, swirl, dissolve, beam, streak, bubble, splat ..."""
import sys, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image, ImageDraw
S=256; N=8; out=np.zeros((N*S,N*S)); rng=np.random.default_rng(3); y,x=np.mgrid[0:S,0:S]; u=(x+.5)/S*2-1; v=(y+.5)/S*2-1; r=np.hypot(u,v); an=np.arctan2(v,u); ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
def noise(freq,seed,z=0.):                              # soft 3D noise, so that it can boil from one step to the next
    g=np.random.default_rng(seed).random((24,24,24)); c=[np.full((S,S),(z*2)%24),(v+1)*freq/2+3,(u+1)*freq/2+3]; return map_coordinates(g,[q%24 for q in c],order=3,mode='wrap')
def fbm(f,seed,z=0.): return sum(noise(f*2**i,seed+i,z*(1+i*.6))*.5**i for i in range(5))/1.94
edge=ss(1.,.86,r); put=lambda i,a:out.__setitem__((slice(i//N*S,(i//N+1)*S),slice(i%N*S,(i%N+1)*S)),np.clip(a,0,1))
for i in range(16):                                     # fireball: a hard bright ball that boils, opens and burns out from inside
    t=i/15; R=.30+.62*(1-(1-t)**2.2); n=fbm(5,10,t*1.3); w=r/(R*(.72+.62*n)+1e-3); body=ss(1.05,.55,w); ridg=1-np.abs(fbm(7,30,t*1.6)*2-1)*2.6; hot=np.clip(ridg,0,1)*.45+.78-.38*w; eat=ss(t*1.05-.42,t*1.05-.12,fbm(6,50,t*.8)*.9+.25*w); put(i,body*np.clip(hot*(1.25-.55*t),0,1)*eat*(1-max(0,t-.75)*3.4)*edge)
for i in range(16):                                     # smoke: round lumps with light from above
    t=i/15; R=.34+.52*(1-(1-t)**1.8); L=np.zeros((S,S)); H=np.zeros((S,S)); q=np.random.default_rng(77)
    for k in range(26):
        a=k*2.39996+t*.5*(1 if k%2 else -1); d=R*np.sqrt((k+.5)/26)*.80; c=(np.cos(a)*d,np.sin(a)*d-.05*t); s=R*q.uniform(.26,.44); e=np.hypot(u-c[0],v-c[1])/s; h=np.sqrt(np.clip(1-e*e,0,1))*s; H=np.maximum(H,h)
    H=gaussian_filter(H,3)+(fbm(9,60,t)-.5)*.16*(H>.01); gy,gx=np.gradient(gaussian_filter(H,1.6)*S/2); lit=np.clip(.62-.40*(-gy)*-1-.15*gx,.12,1); lit=np.clip(.60+.42*(-gy)*-1*-1,.15,1); a=ss(.02,.16,H)*ss(t*.95-.35,t*.95+.12,fbm(6,90,t)*.9+.12); put(16+i,a*lit*edge*(1-t*.35))
def crackle(seed,n=9,amp=.30):                          # one long bolt with twigs
    im=Image.new('L',(S*2,S*2)); d=ImageDraw.Draw(im); q=np.random.default_rng(seed)
    def go(p,e,w,dep):
        L=[p]; m=14
        for k in range(1,m): f=k/m; L.append((p[0]+(e[0]-p[0])*f+q.normal()*amp*S*.12*(1 if dep else 1.3)*np.sin(f*np.pi)**.4,p[1]+(e[1]-p[1])*f+q.normal()*3))
        L.append(e); d.line(L,fill=255,width=w,joint='curve')
        if dep<2:
            for k in q.choice(m-3,4-dep*2,replace=False)+1: a=L[k]; go(a,(a[0]+q.uniform(-1,1)*S*.55,a[1]+q.uniform(.12,.3)*S),max(1,w//2),dep+1)
    go((S,0),(S,S*2),9,0); a=np.asarray(im.resize((S,S),Image.LANCZOS))/255.; return np.clip(a+gaussian_filter(a,4)*1.1+gaussian_filter(a,14)*1.2,0,1)*ss(1.,.82,np.abs(u))
for k in range(4): put(32+k,crackle(k+5))
for k in range(4):                                      # a tongue of flame, foot at the bottom
    t=k/4; yy=(1-v)/2; w=(.62*np.sin(np.clip(yy*1.08,0,1)**.62*np.pi)**.9)*(1-yy*.25)+.02; sx=u+(noise(3,20,t*3+0)-.5)*.75*yy; b=ss(1.,.25,np.abs(sx)/w); tear=fbm(5,44,t*4); put(36+k,b*np.clip(1.25-yy*.9,0,1)*ss(yy*.62-.06,yy*.62+.22,tear)*ss(1.,.9,np.abs(v)))
put(40,np.exp(-r*r*7)*.75+np.exp(-r*r*60)*.5-.001*0)
star=np.exp(-np.abs(u)*26)*np.exp(-np.abs(v)*3.2)+np.exp(-np.abs(v)*26)*np.exp(-np.abs(u)*3.2); d1=(u+v)/1.414; d2=(u-v)/1.414; put(41,(star+.45*(np.exp(-np.abs(d1)*40)*np.exp(-np.abs(d2)*6)+np.exp(-np.abs(d2)*40)*np.exp(-np.abs(d1)*6))+np.exp(-r*r*50))*edge)
rr=r+(fbm(8,7)-.5)*.05; put(42,(ss(.55,.90,rr)*ss(.955,.90,rr))*1.0+ss(.2,.86,rr)*ss(.93,.86,rr)*.22*fbm(12,3))
im=Image.new('L',(S*2,S*2)); d=ImageDraw.Draw(im); q=np.random.default_rng(12)                            # cracks in the ground
for k in range(11):
    a=k/11*6.283+q.uniform(-.2,.2); p=(S,S); w=13
    while w>1 and np.hypot(p[0]-S,p[1]-S)<S*.93: a+=q.normal()*.34; n=(p[0]+np.cos(a)*S*.12,p[1]+np.sin(a)*S*.12); d.line([p,n],fill=255,width=int(w)); (q.random()<.5) and d.line([p,(p[0]+np.cos(a+.8)*S*.15,p[1]+np.sin(a+.8)*S*.15)],fill=200,width=max(1,int(w/2))); p=n; w*=.80
a=np.asarray(im.resize((S,S),Image.LANCZOS))/255.; put(43,np.clip(a+gaussian_filter(a,5)*.8,0,1)*edge)
im=Image.new('L',(S*2,S*2)); d=ImageDraw.Draw(im)                                                        # a web
P=lambda a,R:(S+np.cos(a)*R*S,S+np.sin(a)*R*S); A=[k/11*6.283+q.uniform(-.1,.1) for k in range(11)]
for a in A: d.line([P(a,0),P(a,.97)],fill=255,width=5)
for R in(.18,.34,.52,.72,.9):
    for k in range(11):
        a,b=A[k],A[(k+1)%11]+(6.283 if k==10 else 0); L=[P(a+(b-a)*f,R*(1-.16*np.sin(f*np.pi))) for f in np.linspace(0,1,7)]; d.line(L,fill=235,width=4)
a=np.asarray(im.resize((S,S),Image.LANCZOS))/255.; put(44,np.clip(a+gaussian_filter(a,3)*.4,0,1))
im=Image.new('L',(S*2,S*2)); d=ImageDraw.Draw(im)                                                        # a circle of signs
for R,w in((.96,7),(.88,3),(.62,4),(.40,4)): d.ellipse([S-R*S,S-R*S,S+R*S,S+R*S],outline=255,width=w)
for n,R,o in((3,.62,0),(3,.62,np.pi),(4,.88,.4),(4,.88,.4+np.pi/4)): L=[P(o+k/n*6.283,R) for k in range(n+1)]; d.line(L,fill=230,width=4)
for k in range(24):
    a=k/24*6.283; c=P(a,.75); s=q.integers(0,4); w=11
    if s==0: d.ellipse([c[0]-w,c[1]-w,c[0]+w,c[1]+w],outline=255,width=4)
    elif s==1: d.line([(c[0]-w,c[1]-w),(c[0]+w,c[1]+w)],fill=255,width=4); d.line([(c[0]-w,c[1]+w),(c[0]+w,c[1])],fill=255,width=4)
    elif s==2: d.line([(c[0],c[1]-w-4),(c[0],c[1]+w+4)],fill=255,width=4); d.line([(c[0]-w,c[1]),(c[0]+w,c[1]-5)],fill=255,width=4)
    else: d.polygon([(c[0],c[1]-w),(c[0]+w,c[1]+w),(c[0]-w,c[1]+w)],outline=255,width=4)
a=np.asarray(im.resize((S,S),Image.LANCZOS))/255.; put(45,np.clip(a+gaussian_filter(a,4)*.9,0,1))
c1=np.hypot(u,v+.0)/.95; c2=np.hypot(u+.0,v-.42)/1.03; put(46,ss(1.,.93,c1)*ss(.94,1.10,c2)*(.55+.45*fbm(14,9))*ss(-.98,-.5,-np.abs(u)))       # a cut
h=np.stack([(u*7)*1.0,(v*7)*1.1547+0*u]); 
def hexd(px,py): px=px*1.; q2=np.array([1.7320508,1.]); a=np.stack([(px+0)%1.7320508-.8660254,(py+0)%1.-.5]); b=np.stack([(px+.8660254)%1.7320508-.8660254,(py+.5)%1.-.5]); m=np.hypot(*a)<np.hypot(*b); g=np.where(m,a,b); return .5-np.maximum(np.abs(g[1]),np.abs(g[0])*.8660254+np.abs(g[1])*.5)
put(47,ss(.075,.02,hexd(u*3.4,v*3.4))*(.35+.65*ss(.2,.95,r))*edge+.35*ss(.7,.98,r)*edge)
R4=fbm(10,71); put(48,ss(.9,.3,r+(R4-.5)*1.1)*(.45+.55*fbm(20,5)))                                         # rock dust
put(49,np.exp(-np.abs(v)*np.where(u>0,16,26)*(1.1-np.abs(u)*.2))*ss(-1,.55,u)*ss(1,.72,u))                # a spark: head to the right
sw=.5+.5*np.sin(an*3+r*13+(fbm(6,8)-.5)*3); put(50,sw**2.2*ss(.02,.3,r)*ss(1.,.7,r))                      # swirl
sp=(rng.random((S,S))>.985).astype(float); put(51,np.clip(gaussian_filter(sp,1.1)*9,0,1)*ss(1,.3,r))      # dust that used to be somebody
yy=np.abs(v); fl=fbm(9,33); put(52,np.clip(np.exp(-yy*yy*160)*1.1+np.exp(-yy*5.5)*.42*(.5+fl),0,1)*ss(1.,.7,yy))                                        # a beam, along x
put(53,np.exp(-yy*yy*34)*ss(-1,1,u)**1.4*ss(1,.9,u))                                                       # a trail: bright end right
put(54,ss(.55,.95,r)*edge*.8+ss(.5,.0,np.hypot(u+.35,v+.42)/.5)*.6)                                         # bubble
sb=np.zeros((S,S)); q=np.random.default_rng(8)
for k in range(22): a=q.uniform(0,6.28); d_=q.uniform(.0,.75)**1; s=.30*(1-d_)+.03; sb=np.maximum(sb,ss(1.1,.8,np.hypot(u-np.cos(a)*d_,v-np.sin(a)*d_)/s))
put(55,sb)
for k in range(4): n=fbm(8,120+k,k*1.); put(56+k,ss(.80,.97,1-np.abs(n*2-1)*1.0)*ss(1,.5,r)*1.2)                 # wisps, four of them
sp=np.maximum(0,np.cos(an*6))**6; put(60,(np.exp(-np.abs(np.sin(an*4))*(3+22*r))*ss(1.,.15,r)+np.exp(-r*r*18))*edge)                 # impact star
put(61,(np.exp(-((r-.78)/.035)**2)+np.exp(-((r-.78)/.12)**2)*.45*(.4+fbm(10,15))))                          # thin ring
q=np.random.default_rng(21); sp=np.zeros((S,S))
for k in range(130): a=q.uniform(0,6.28); d_=.80+q.normal()*.05; ln=q.uniform(.05,.22); e=np.stack([u-np.cos(a)*d_,v-np.sin(a)*d_]); tx,ty=-np.sin(a),np.cos(a); al=e[0]*tx+e[1]*ty; ac=e[0]*np.cos(a)+e[1]*np.sin(a)-al*al*.5; sp+=np.exp(-(ac/.012)**2)*ss(0,ln*.3,al)*ss(ln,ln*.4,al)*q.uniform(.5,1)
put(62,np.clip(sp+gaussian_filter(sp,4)*.7,0,1))                                                             # a ring of flying sparks
put(63,np.ones((S,S)))
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8),'L').save(sys.argv[1]); print('ok')
