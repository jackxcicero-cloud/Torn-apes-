"""The Taxidermist and the Butler, and the hoard. usage: python monsters2.py taxi|butler|hoard|heads OUT.png [SAMPLES]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sculpt import *
WHAT,OUT=sys.argv[1:3]; SPP=int(sys.argv[3]) if len(sys.argv)>3 else 48; H=float(os.environ.get('H','.0085')); GAME='GAME' in os.environ; random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context
sg=lambda p,s:(p[0]*s,p[1],p[2])
def skeleton(spine,head,jaw,SH,EL,WR,PM,HI,KN,AN,TO,F):
    b={'spine':(*spine,None),'head':(*head,'spine'),'jaw':(*jaw,'head')}
    for s,S in((1,'L'),(-1,'R')):
        b['upper'+S]=(sg(SH,s),sg(EL,s),'spine'); b['fore'+S]=(sg(EL,s),sg(WR,s),'upper'+S); b['hand'+S]=(sg(WR,s),sg(PM,s),'fore'+S); b['thigh'+S]=(sg(HI,s),sg(KN,s),'spine'); b['shin'+S]=(sg(KN,s),sg(AN,s),'thigh'+S); b['foot'+S]=(sg(AN,s),sg(TO,s),'shin'+S)
        for i,f in enumerate(F): b[f'f{i}a{S}']=(sg(f[0],s),sg(f[1],s),'hand'+S); b[f'f{i}b{S}']=(sg(f[1],s),sg(f[2],s),f'f{i}a{S}')
    return b
def weigher(neck,chest,wide,hip,palm):
    def w(n,P,r):
        A=np.abs(P[:,0])
        if n=='spine': r=np.where(P[:,2]>neck,9*(P[:,2]>neck+.07)+r,np.maximum(r-chest,.004))
        if n=='head': r=np.where(P[:,2]>neck+.05,np.maximum(r-.15,.004),r)
        if n=='jaw': r=np.full(len(P),9.)
        if n[0]=='f' and n[1].isdigit(): r=np.where(A<palm,9,r*.8)
        if n[-1] in'LR' and len(n)>3: r=np.where((P[:,0]>0)==(n[-1]=='L'),r,9)
        if n.startswith('upper'): r=np.maximum(r-.03,.004)+np.maximum(0,wide-A)*1.6
        if n.startswith('thigh'): r=np.maximum(r-.04,.004)+np.maximum(0,P[:,2]-hip)*1.6
        return r
    return w
def stitches(D,pts,ns,bone,l=.030,m=None,r=.0032,every=.034):          # thread that goes over and under along a line on the skin
    P=[V(p) for p in pts]; K=[V(n).normalized() for n in ns]; d=0
    for a,b,na,nb in zip(P,P[1:],K,K[1:]):
        L=(b-a).length; t=0
        while d<L:
            q=a.lerp(b,d/L); n=na.lerp(nb,d/L).normalized(); s=(b-a).normalized().cross(n).normalized(); j=random.uniform(-.006,.006); D.tube([q-s*l*.5-n*.004,q-s*l*.25+n*.006+(b-a).normalized()*j,q+s*l*.25+n*.006,q+s*l*.5-n*.004],r,m,bone,5,2); d+=every*random.uniform(.8,1.25)
        d-=L

def taxidermist():
    SH,EL,WR,PM=(.300,.06,-.330),(.690,.085,-.345),(1.070,.03,-.330),(1.230,.02,-.330); HI,KN,AN,TO=(.135,.05,-.990),(.175,.0,-1.270),(.165,.075,-1.530),(.185,-.13,-1.585)
    F=[[(1.205,-.052,-.325),(1.320,-.066,-.320),(1.420,-.068,-.355)],[(1.222,.000,-.322),(1.350,.000,-.314),(1.460,.000,-.352)],[(1.215,.052,-.324),(1.330,.062,-.318),(1.430,.066,-.354)],[(1.185,.098,-.328),(1.280,.122,-.326),(1.365,.130,-.360)],[(1.110,-.070,-.345),(1.185,-.145,-.352),(1.255,-.200,-.372)]]
    c=Clay((-1.56,-.42,-1.70),(1.56,.44,.30),H,3); a,b=c.ell,c.cap
    # a barrel with a hump: heavy chest, belly over the belt, neck pushed forward
    c.f=a((0,.05,-.46),(.285,.190,.225)); c.add(a((0,-.030,-.74),(.250,.215,.200)),.10); c.add(a((.055,.21,-.300),(.200,.150,.170)),.10); c.add(a((0,.05,-.93),(.205,.160,.110)),.08); c.add(b((.05,.09,-.235),(.300,.06,-.320),.110,.112),.09); c.add(b((0,.09,-.300),(0,.01,-.080),.105,.082),.08)
    c.add(a((0,.02,.03),(.105,.125,.130)),.05)
    c.add(b(SH,EL,.112,.078),.07); c.add(a((.44,.05,-.315),(.150,.090,.098)),.05); c.add(a(EL,(.080,.080,.076)),.03); c.add(b(EL,WR,.082,.062),.04); c.add(a((.83,.075,-.338),(.150,.092,.088)),.05); c.add(a((1.165,.020,-.330),(.105,.100,.060)),.04)
    for f in F: c.add(b(f[0],f[1],.036,.031),.016); c.add(a(f[1],(.036,.036,.034)),.010); c.add(b(f[1],f[2],.030,.022),.010)
    c.add(b(HI,KN,.125,.092),.07); c.add(b(KN,AN,.090,.076),.04); boot=np.minimum(b((.165,.075,-1.40),(.165,.075,-1.53),.092,.088),b((.168,.05,-1.590),(.190,-.125,-1.606),.078,.072)); c.add(boot,.015); c.add(a((.165,.07,-1.395),(.108,.112,.026)),.01); c.f=np.maximum(c.f,-(c.Z+1.655))
    big,mid,fine=c.noise(.06),c.noise(.022),c.noise(.009); c.f=c.f+mid*.0022; ar=np.clip((c.A-.30)/.05,0,1); c.f=c.f+.004*np.sin(c.Z*80+c.Y*30+big*2)*np.clip((-1.0-c.Z)/.05,0,1)*np.clip((c.Z+1.36)/.05,0,1)+.0065*np.sin(c.X*105+c.Y*22+big*2.4)*np.clip((c.A-.40)/.05,0,1)*np.clip((.76-c.A)/.03,0,1)
    x,y,z=c.done(); A=np.abs(x); B1,B2,B3=c.at(big),c.at(mid),c.at(fine); arm=sm(.27,.33,A)*(z>-.66)
    s=np.tile(hexc('b98c72'),(len(x),1)); s=mix(s,'8c5a48',sm(.0,1.7,B1)*.6); s=mix(s,'d3b295',sm(.2,1.9,-B1+B2*.3)*.6); s=mix(s,'6d3a35',sm(.9,2.2,B2)*.4); rough=np.full(len(x),.55)
    # his forearms are patched together from different hides
    ang=np.arctan2(z+.34,y-.07); seam=lambda n:np.minimum.reduce([np.abs(A-.905-.018*np.sin(ang*2+n)),np.abs(A-1.035)]); s=mix(s,'e0c8a8',arm*sm(.900,.905,A-.018*np.sin(ang*2))*sm(1.036,1.032,A)); s=mix(s,'5a1812',arm*sm(.012,.002,seam(0))*sm(.80,.83,A)*.9)
    # striped shirt, sleeves rolled up over the elbow, and suspenders of rope
    cuff=.775+.012*np.sin(ang*3); shirt=np.maximum(arm*sm(cuff,cuff-.004,A),(1-arm)*sm(-.165,-.180,z+.03*np.clip(-y,0,1))*(z>-1.02)); st=np.where(arm>.5,ang*.09,x); q=np.tile(hexc('9d917a'),(len(x),1)); q=mix(q,'54352a',sm(.30,.36,np.abs((st/.047)%1-.5))*.85); q=mix(q,'4a3822',sm(.2,2.,B1+B2*.3)*.6); q=mix(q,'8a7a5c',sm(.70,.71,A)*arm*.6); s=s*(1-shirt[:,None])+q*shirt[:,None]; rough=np.where(shirt>.5,.92,rough)
    pants=sm(-1.00,-1.02,z); s=s*(1-pants[:,None])+(np.tile(hexc('2e2a24'),(len(x),1))*(1+.25*B2[:,None]*.5))*pants[:,None]; bt=sm(-1.375,-1.385,z); s=s*(1-bt[:,None])+hexc('24150d')*bt[:,None]; s=mix(s,'0c0806',sm(-1.612,-1.618,z)); rough=np.where(bt>.5,.45,np.where(pants>.5,.95,rough))
    gore=sm(.86,1.12,A)*sm(-.6,1.2,B1+.6*B2+1.6*sm(1.1,1.35,A)); s=mix(s,'4c0705',gore*.85); rough=np.where(gore>.5,.22,rough); s=mix(s,'3a0605',shirt*sm(.9,1.6,B1*.7+B2*.5+.5*(z<-.5))*.8)
    D=Doll(skeleton(((0,.07,-.96),(0,.07,-.300)),((0,.05,-.13),(0,.02,.14)),((0,-.05,-.05),(0,-.16,-.13)),SH,EL,WR,PM,HI,KN,AN,TO,F)); D.body(mesh('taxi',c.v,c.t,s,rough,skin()),weigher(-.19,.20,.29,-1.0,1.10))
    leather,bone,boneD,dark,thread,brass,steel,fur1,fur2,rope,glass,pup,gut,wood=mat('leather','4a2c1a',.42),mat('bone','c9b78f',.6),mat('boneD','8c7650',.75),mat('dark','050304',.8),mat('thread','5d0f10',.7),mat('brass','a87932',.3,1),mat('steel','8b8d90',.25,1),mat('fur1','5b3b22',.95),mat('fur2','8b7a66',.95),mat('rope','7d6440',.9),mat('glass','b04a06',.04,0,.9,1),mat('pup','050202',.05,coat=1),mat('gut','c9bfa4',.95),mat('wood','3a2212',.6)
    # the apron: thick leather down to his shins, soaked
    n=mesh_apron(c,D)
    # the mask: a stag's skull, too small for him, sewn on
    k=Clay((-.20,-.44,-.24),(.20,.16,.24),H*.6,7); e,p=k.ell,k.cap; k.f=e((0,-.030,.072),(.112,.120,.100)); k.add(p((0,-.10,.030),(0,-.335,-.080),.078,.042),.05); k.add(p((.030,-.13,-.005),(.028,-.335,-.105),.040,.024),.03); k.add(e((.088,-.085,.052),(.036,.052,.044)),.02); k.add(p((.055,-.095,.122),(.075,-.010,.150),.022,.028),.03); k.cut(e((.086,-.118,.048),(.034,.042,.034)),.008); k.cut(p((.014,-.345,-.060),(.018,-.250,-.028),.015,.012),.008); k.cut(p((.055,-.215,-.012),(.056,-.165,.006),.010,.013),.008); k.cut(p((.0,-.20,-.115),(0,-.05,-.10),.040,.060),.02); k.cut(e((0,.12,.02),(.105,.13,.12)),.02)
    kb=k.noise(.03); kf=k.noise(.008); k.f=k.f+kf*.0008; x,y,z=k.done(); b1,b2=k.at(kb),k.at(kf); P0=np.random.default_rng(2).uniform(k.lo,(.2,.16,.24),(260,3)); from scipy.spatial import cKDTree; d2,_=cKDTree(P0).query(k.v+.006*np.stack([b1,b2,-b1],1),k=2); cr=sm(.0045,.0010,d2[:,1]-d2[:,0])*sm(-1.,.5,b1); s=np.tile(hexc('cdbb92'),(len(x),1)); s=mix(s,'6e5532',sm(-.6,1.4,b1)*.85); s=mix(s,'3a2614',sm(.6,2.,b1+b2*.4)*.6); s=mix(s,'1c0f08',cr*.95); s=mix(s,'4a0a07',np.maximum(sm(.01,-.09,z)*sm(-.9,.6,b1),sm(.4,.8,np.sin(x*75+b1)+.3*b2)*sm(.03,-.02,z)*sm(-.12,-.03,z)*(y<-.08))*.9); eye=sm(1.75,1.05,np.sqrt(((np.abs(x)-.086)/.034)**2+((y+.118)/.042)**2+((z-.048)/.034)**2)); s=mix(s,'120806',eye*.9); D.body(mesh('skull',k.v,k.t,s,np.full(len(x),.6),skin('bonep',.35)),lambda n,P,r:np.where(n=='head',.004,9.)*np.ones(len(P)))
    for s_ in(1,-1):
        D.ball((s_*.078,-.093,.047),.0265,glass,'head'); D.ball((s_*.0865,-.1172,.048),.0065,pup,'head',(.8,.5,2.0))
        for i in range(6): t=i/5; D.tube([(s_*(.040-.012*t),-.200-.115*t,-.058-.030*t),(s_*(.040-.012*t),-.200-.115*t,-.082-.030*t)],[.0085,.006],bone,'head',6,1)
        ran=lambda q:random.uniform(-q,q); m1=[(s_*.062,-.010,.140),(s_*.125,.050,.235),(s_*.235,.045,.330),(s_*.300,-.020,.450),(s_*.285,-.100,.560)]; D.tube(m1,[.024,.021,.018,.013,.004],boneD,'head',9,5)
        for p_,q_,r_ in(((s_*.110,.035,.215),(s_*.105,-.085,.300),.013),((s_*.235,.045,.330),(s_*.345,.075,.420),.012),((s_*.285,.0,.410),(s_*.375,-.055,.500),.011),((s_*.160,.055,.270),(s_*.185,.135,.375),.010)): D.tube([p_,((p_[0]+q_[0])/2+s_*.018,(p_[1]+q_[1])/2,(p_[2]+q_[2])/2-.012),q_],[r_,r_*.8,.002],boneD,'head',7,4)
        stitches(D,[(s_*.120,.030,.090),(s_*.126,.022,.0),(s_*.095,.030,-.090)],[(s_,0,.2),(s_,0,0),(s_,-.2,-.6)],'head',.045,thread,.004,.024)
        for a_ in(.815,): stitches(D,[(s_*(.905),.07+.088*math.sin(t),-.338+.088*math.cos(t)) for t in np.linspace(.0,6.0,15)],[(0,math.sin(t),math.cos(t)) for t in np.linspace(.0,6.0,15)],'fore'+('L' if s_>0 else 'R'),.05,thread,.0042,.040)
        stitches(D,[(s_*1.035,.035+.073*math.sin(t),-.332+.070*math.cos(t)) for t in np.linspace(.0,6.0,15)],[(0,math.sin(t),math.cos(t)) for t in np.linspace(.0,6.0,15)],'fore'+('L' if s_>0 else 'R'),.045,thread,.0042,.036)
        for i,f in enumerate(F):          # a brass thimble with a needle on every finger
            S='L' if s_>0 else 'R'; a_,b_=V(sg(f[1],s_)),V(sg(f[2],s_)); d=(b_-a_).normalized(); D.tube([b_-d*.030,b_+d*.006,b_+d*.016],[.0295,.0265,.016],brass,f'f{i}b{S}',12,2); D.tube([b_+d*.012,b_+d*.040+V((0,0,-.004)),b_+d*.095+V((0,0,-.022))],[.0062,.0050,.0006],steel,f'f{i}b{S}',7,3)
    # pelts over his shoulders: tufts of hair, many of them, in three colours
    def tufts(cx,cy,cz,rx,ry,rz,n,ms,l,bone,lowest=-9):
        v={m:([],[]) for m in ms}; big=1.
        if GAME: n=int(n*.075); big=3.4
        for i in range(n):
            u=random.uniform(0,math.tau); w=random.uniform(-.35,1); q=V((math.cos(u)*math.sqrt(1-w*w),math.sin(u)*math.sqrt(1-w*w),w)); p=V((cx+q.x*rx,cy+q.y*ry,cz+q.z*rz)); nrm=V((q.x/rx,q.y/ry,q.z/rz)).normalized(); d=(nrm*.42+V((0,.05,-1))+V((random.gauss(0,.22),random.gauss(0,.22),random.gauss(0,.18)))).normalized(); L=l*random.uniform(.6,1.25); sd=d.cross(nrm).normalized()*random.uniform(.004,.009)*big; m=ms[int((math.sin(cx*9+q.x*5+q.y*4)+1)*.5*len(ms)*.999)] if random.random()<.75 else random.choice(ms); vs,fs=v[m]; k_=len(vs); vs+=[p-sd,p+sd,p+d*L*.55+nrm*.012+sd*.8,p+d*L*.55+nrm*.012-sd*.8,p+d*L]; fs+=[(k_,k_+1,k_+2,k_+3),(k_+3,k_+2,k_+4)]
        for m,(vs,fs) in v.items():
            if fs: me=bpy.data.meshes.new('f'); me.from_pydata([tuple(q) for q in vs],[],fs); o=bpy.data.objects.new('f',me); C.scene.collection.objects.link(o); D.stick(o,bone,m)
    fr=[mat('hairA','4a2e19',.8),mat('hairB','6b4a2b',.8),mat('hairC','2a1a10',.8)]; tufts(0,.17,-.300,.345,.215,.200,9000,fr,.115,'spine'); tufts(0,.07,-.165,.150,.130,.075,2600,[mat('hairD','8f8170',.85),mat('hairE','b9ad98',.85)],.085,'spine')
    # a fox that is still on the fur, biting its own tail around his neck: a head on his left shoulder
    D.ball((.235,-.115,-.250),.062,mat('fox','6e3312',.95),'spine',(1,1.1,.85)); D.tube([(.235,-.150,-.262),(.232,-.235,-.285)],[.036,.013],mat('fox','9a4a1c'),'spine',10,3); D.ball((.232,-.240,-.284),.010,dark,'spine'); [D.ball((.235+s_*.034,-.162,-.232),.010,glass,'spine') for s_ in(1,-1)]; [D.tube([(.235+s_*.040,-.090,-.215),(.235+s_*.055,-.075,-.150)],[.026,.003],mat('fox','9a4a1c'),'spine',8,2) for s_ in(1,-1)]
    # the needle on his back, as long as an arm, with the thread still in it
    D.tube([(-.52,.33,-.93),(-.25,.40,-.62),(.08,.42,-.26),(.40,.40,.14)],[.0015,.017,.020,.016],steel,'spine',12,6); D.tube([(.395,.40,.13),(.45,.40,.205),(.47,.40,.285),(.42,.40,.300),(.37,.40,.215),(.385,.40,.125)],.011,steel,'spine',8,5); D.tube([(.43,.36,.23),(.44,.44,.22),(.50,.42,.05),(.42,.30,-.20),(.52,.27,-.48),(.44,.24,-.86),(.50,.20,-1.10)],.0065,thread,'spine',7,8)
    # belt: jars of eyes, scissors, spools, and rope over the shoulders
    for s_ in(1,-1): D.tube([(s_*.150,-.232,-.735),(s_*.165,-.185,-.480),(s_*.185,-.06,-.225),(s_*.170,.20,-.150)],.013,rope,'spine',8,6)
    D.tube([(.252*math.sin(t),.028-.222*math.cos(t)*1.0,-.905+.012*math.sin(3*t)) for t in np.linspace(0,math.tau,17)],.024,mat('belt','1d110a',.4),'spine',8,3,1.)
    for i,t in enumerate((-.95,-.55,.95)):          # glass jars with eyes in them
        p=V((.275*math.sin(t),.028-.250*math.cos(t),-.985)); D.tube([p+V((0,0,-.045)),p+V((0,0,.035))],.036,mat('jar','a9b89a',.05,0,0,1),'spine',14,1); D.tube([p+V((0,0,.035)),p+V((0,0,.052))],.038,brass,'spine',14,1)
        for j in range(7): q=p+V((math.sin(j*2.4)*.024,-abs(math.cos(j*2.4))*.022-.010,-.035+.011*j)); D.ball(q,.0135,mat('white','ddd5c4',.1,coat=1),'spine',seg=10); D.ball(q+V((math.sin(t)*.006,-.0100,0)),.0065,[glass,pup,mat('green','3d7a2a',.1)][j%3],'spine',seg=8)
    p=V((.105,-.262,-1.02)); [D.tube([p+V((s_*.004,0,.09)),p+V((s_*.022,-.012,0)),p+V((-s_*.012,-.02,-.17))],[.008,.010,.001],steel,'spine',7,3) for s_ in(1,-1)]
    return D
def mesh_apron(c,D):
    # hangs from the chest over the belly; his body pushes it out
    S=c; xs=np.linspace(-1,1,46); zs=np.linspace(-.44,-1.36,64); v=[];col=[];ro=[]; rng=np.random.default_rng(6)
    n1=gaussian_filter(rng.standard_normal((64,46)),3); n1/=n1.std(); n2=gaussian_filter(rng.standard_normal((64,46)),1.1); n2/=n2.std(); prev=np.zeros(46)
    for j,z in enumerate(zs):
        w=.145+.115*float(sm(-.50,-.66,np.array(z)))+.02*float(sm(-.95,-1.3,np.array(z)))
        for i,u in enumerate(xs):
            x=u*w; iy=None; ix=int((x-S.lo[0])/S.h); iz=int((z-S.lo[2])/S.h); col_=S.f[ix,:,iz]; q=np.nonzero(col_<0)[0]; y=S.lo[1]+q[0]*S.h if len(q) else .1; y=min(y,-.02)-.014
            y=min(y,prev[i]+.004) if z>-.80 else min(y-.0,prev[i]*.985+.0002)
            if z<-.95: y=y-.010*math.sin(u*7+1)*float(sm(-.95,-1.2,np.array(z)))
            prev[i]=y; hem=-.03*abs(math.sin(u*6.1+.7))*(j==63); v.append((x,y+.002*n2[j,i],z+hem))
    v=np.array(v); f=[(j*46+i,j*46+i+1,(j+1)*46+i+1,(j+1)*46+i) for j in range(63) for i in range(45)]; f=[q[::-1] for q in f]; a,b=n1.ravel(),n2.ravel(); x,y,z=v.T; s=np.tile(hexc('5e3a22'),(len(v),1)); s=mix(s,'2c180d',sm(-.2,1.8,a)*.7); s=mix(s,'8a5c38',sm(.4,1.9,-a)*.5); bl=sm(-.15,.55,a*.55+b*.25+1.1*np.exp(-((z+.80)/.20)**2)-.35); s=mix(s,'4e0605',bl*.93); drip=sm(.4,.8,np.sin(x*61+a)+.4*b)*sm(-.80,-.90,z)*sm(-1.33,-1.0,z+.10*np.sin(x*23)); s=mix(s,'4e0605',drip*.9); edge=np.maximum(sm(.93,.96,np.abs(np.tile(xs,64))),0); s=mix(s,'20110a',edge*.8)
    o=mesh('apron',v,f,s,np.where(np.maximum(bl,drip)>.5,.2,.5),skin('apron',.5)); d=o.modifiers.new('k','SOLIDIFY'); d.thickness=.012; C.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='k'); o.select_set(False); D.stick(o,'spine')
    stitches(D,[(-.09,-.225,-.60),(-.02,-.262,-.70),(.06,-.268,-.78),(.10,-.262,-.90)],[(0,-1,0)]*4,'spine',.05,MATS.get('gut') or mat('gut','c9bfa4',.95),.004,.034)

def butler():
    SH,EL,WR,PM=(.190,.045,-.330),(.600,.065,-.340),(1.040,.03,-.330),(1.150,.015,-.330); HI,KN,AN,TO=(.082,.05,-1.020),(.092,.0,-1.560),(.092,.065,-2.080),(.110,-.12,-2.150)
    F=[[(1.140,-.036,-.326),(1.275,-.050,-.320),(1.400,-.052,-.350)],[(1.152,.000,-.324),(1.305,.000,-.314),(1.445,.000,-.348)],[(1.146,.036,-.325),(1.285,.046,-.318),(1.415,.050,-.350)],[(1.125,.066,-.328),(1.235,.090,-.324),(1.340,.100,-.352)],[(1.070,-.036,-.338),(1.135,-.105,-.345),(1.205,-.160,-.360)]]
    c=Clay((-1.54,-.32,-2.26),(1.54,.34,.30),H,9); a,b=c.ell,c.cap
    c.f=a((0,.050,-.46),(.150,.098,.200)); c.add(b((0,.045,-.62),(0,.045,-.93),.094,.098),.08); c.add(a((0,.05,-1.0),(.125,.092,.100)),.06); c.add(b((.03,.06,-.285),(.185,.045,-.325),.062,.066),.06); c.add(b((0,.055,-.300),(0,.018,-.085),.044,.038),.05)
    # a long narrow head with nothing where the eyes were, and ears like a bat's
    c.add(a((0,.030,.075),(.088,.108,.120)),.03); c.add(a((0,-.018,-.035),(.066,.080,.100)),.05); c.add(a((.048,-.052,-.012),(.030,.032,.030)),.03); c.add(a((0,-.066,.050),(.070,.030,.016)),.025); c.add(b((0,-.080,.040),(0,-.132,-.010),.013,.017),.02); c.add(a((0,-.066,-.112),(.030,.030,.022)),.03); c.cut(a((.038,-.098,.020),(.026,.028,.020)),.014); c.add(a((.038,-.066,.018),(.024,.020,.017)),.008)
    ear=np.maximum(a((.140,.062,.075),(.066,.030,.098)),-a((.146,.020,.075),(.048,.034,.074))); c.add(ear,.012); c.add(b((.130,.066,.140),(.185,.080,.215),.024,.006),.03)
    mz=-.052+3.4*np.minimum(c.A,.066)**2+2.2*np.maximum(c.A-.030,0)**2; c.cut(np.maximum(np.maximum(np.abs(c.Z-mz)-(.0155-.12*np.maximum(c.A-.028,0)),c.A-.072),c.Y+.015),.004)
    c.add(b(SH,EL,.062,.046),.05); c.add(b(EL,WR,.045,.040),.03); c.add(b((.985,.032,-.331),(1.045,.03,-.330),.047,.049),.006); c.add(a((1.105,.012,-.330),(.074,.062,.032)),.02)
    for f in F: c.add(b(f[0],f[1],.0185,.0165),.012); c.add(a(f[1],(.0205,.0205,.0195)),.006); c.add(b(f[1],f[2],.0165,.0095),.006)
    c.add(b(HI,KN,.076,.054),.05); c.add(b(KN,AN,.052,.050),.03); c.add(b((.092,.055,-2.125),(.114,-.13,-2.160),.046,.036),.012); c.f=np.maximum(c.f,-(c.Z+2.195))
    big,mid,fine=c.noise(.06),c.noise(.02),c.noise(.008); cl=np.clip((-.21-c.Z)/.02,0,1); c.f=c.f+.0010*fine+cl*(.0045*np.sin(c.X*95+c.Y*30+big*2.6)*np.exp(-((c.A-.60)/.09)**2)+.0045*np.sin(c.Z*80+c.Y*30+big*2.5)*(np.exp(-((c.Z+1.56)/.10)**2)+np.exp(-((c.Z+2.04)/.06)**2)))
    x,y,z=c.done(); A=np.abs(x); B1,B2,B3=c.at(big),c.at(mid),c.at(fine); arm=sm(.19,.23,A)*(z>-.6)*(z<-.2); s=np.tile(hexc('c9bda6'),(len(x),1)); s=mix(s,'8f8f8a',sm(-.2,1.9,B1)*.55); s=mix(s,'a06a5e',np.maximum(sm(.12,.18,A)*(z>-.1),sm(.02,.0,np.hypot(x,z+.012))*(y<-.11))*.55); rough=np.full(len(x),.42)
    vein=sm(.10,.02,np.abs(np.sin(B1*2.6+B2*.9)))*(z>.03); s=mix(s,'6d6b86',vein*.35); hol=sm(.034,.012,np.hypot(A-.038,(z-.018)*1.15))*(y<-.03); s=mix(s,'4a3036',hol*.8)
    mzv=-.052+3.4*np.minimum(A,.066)**2+2.2*np.maximum(A-.030,0)**2; lip=sm(.026,.017,np.abs(z-mzv))*sm(.080,.070,A)*(y<-.03); s=mix(s,'6e1a1c',lip*.75); inn=sm(.0155,.010,np.abs(z-mzv))*sm(.072,.060,A)*(y<-.0); s=mix(s,'120304',inn)
    hair=sm(.095,.115,z+.35*np.clip(y,-.1,.1)+.012*np.sin(x*90)*.4)*sm(-.06,-.02,y); hair=np.maximum(hair,sm(.03,.05,y)*(z>-.05)*(A<.105))*(A<.094); s=mix(s,'0d0b0c',hair); s=s*(1+.35*(np.sin(x*420+B2)*hair)[:,None]*.6); rough=np.where(hair>.5,.22,rough)
    neck=sm(-.150,-.165,z)*(1-arm); shirt=np.clip(neck,0,1)*(z>-.98); s=s*(1-shirt[:,None])+np.tile(hexc('16151a'),(len(x),1))*shirt[:,None]; collar=sm(-.150,-.156,z)*sm(-.245,-.225,z)*(A<.09); s=mix(s,'efeae0',collar); bib=(y<.03)*sm(.030+.062*np.clip((-.26-z)/.0+0,0,0)+.0,.0,np.zeros_like(z)); vee=sm(.004,-.004,A-(.082*np.clip((z+.80)/.55,0,1)))*(y<.04)*(z<-.20)*(z>-.82); s=mix(s,'eeebe4',vee); s=mix(s,'6d675c',vee*sm(.0022,.0006,np.abs((A/.021)%1-.5)*.021)*.6); s=mix(s,'5a0a08',vee*sm(.5,1.2,B2+B1*.6)*.8); wc=sm(.004,-.004,A-(.052+.050*np.clip((-.42-z)/.3,0,1)))*(y<.03)*(z<-.52)*(z>-.90); s=mix(s,'5b1a1e',wc)
    s=np.where((arm>.5)[:,None],np.array(hexc('16151a')),s); cuffw=sm(.975,.980,A)*sm(1.050,1.045,A); s=mix(s,'d9d3c4',cuffw*(z<-.2)); glove=(A>1.045); s=np.where(glove[:,None],hexc('ded9cd'),s); s=mix(s,'8a8272',glove*sm(.2,1.8,B1)*.5); s=mix(s,'5a0b0a',glove*sm(1.24,1.42,A)*sm(-.8,.9,B2+B1*.4)*.9)
    pants=(z<-.98)&(A<.4); s=np.where(pants[:,None],hexc('1b1a1e'),s); s=mix(s,'39373d',pants*sm(.30,.36,np.abs(((x*np.sign(x)-.09)/.022)%1-.5))*.8); shoe=(z<-2.095)&(A<.4); s=np.where(shoe[:,None],hexc('070607'),s); cloth=(z<-.165)&(A<.98)&~shoe; s=mix(s,'5a5040',cloth*sm(1.0,2.4,B1+B2*.4)*.4); rough=np.where(cloth,.85,np.where(shoe,.10,np.where(glove,.8,rough)))
    D=Doll(skeleton(((0,.05,-1.0),(0,.05,-.300)),((0,.035,-.14),(0,.02,.15)),((0,-.02,-.05),(0,-.08,-.11)),SH,EL,WR,PM,HI,KN,AN,TO,F)); D.body(mesh('butler',c.v,c.t,s,rough,skin('butlerp',.25)),weigher(-.21,.10,.19,-1.04,1.06))
    black,satin,white,red,gold,silver,tooth,dark,thread=mat('black','131217',.85),mat('satin','1c1a20',.28),mat('linen','d9d3c4',.8),mat('redv','5b1a1e',.6),mat('gold','c09040',.25,1),mat('silver','c8c9cc',.12,1),mat('tooth','d8cda6',.25,coat=.6),mat('dark','040203',.8),mat('thr','151012',.7)
    # teeth, far too many of them, all the same
    D.ball((0,-.030,-.050),.045,dark,'head',(1.2,.75,.5))
    for i in range(16): u=-1+2*i/15; X=u*.060; zc=-.052+3.4*X*X+2.2*max(abs(X)-.030,0)**2; Y=-.0905+.052*u*u*.9; k=1-.45*abs(u); D.ball((X,Y,zc+.0062*k),.0056,tooth,'head',(.72,.6,1.35*k),8); D.ball((X,Y+.002,zc-.0066*k),.0054,tooth,'head',(.72,.6,1.25*k),8)
    for s_ in(1,-1):          # his eyelids are sewn shut
        S='L' if s_>0 else 'R'; q=[(s_*(.018+.010*i),-.0905+.0034*i*i*.55,.0165-.0015*i) for i in range(5)]; D.tube([(p[0],p[1]-.001,p[2]) for p in q],.0016,dark,'head',5,3); stitches(D,q,[(0,-1,0)]*5,'head',.019,thread,.0014,.0085)
        # lapels, tails, buttons, bow tie
        D.sheet(lambda u,v,s_=s_:V((s_*(.012+.075*(1-v)**.8+.040*u*math.sin(math.pi*min(1,v*1.15+.12))),-.052-.022*math.sin(v*2.6)-.006*u-.004,-.235-.50*v+.03*u*(1-v))),4,14,satin,'spine',.007)
        def tail(u,v,s_=s_): w=.112-.050*v; k=u-.5; return V((s_*(.006+w*u*1.0+.018*v),.128+.055*v-.30*k*k*(1-v)*.35+.012*math.sin(v*7+u*5),-.86-.86*v*(1-.10*abs(k))-(.03*math.sin(u*17+s_)*(v>.95))))
        D.sheet(tail,8,22,black,'spine',.006); D.sheet(lambda u,v,s_=s_:V((s_*(.105+.030*math.sin(v*1.5)),.125-.115*u,-.86-(.16-.10*u)*v)),4,5,black,'spine',.006)
        D.tube([(s_*.004,-.060,-.232),(s_*.028,-.066,-.222),(s_*.052,-.060,-.214)],[.008,.019,.027],mat('bow','0a090c',.35),'spine',10,4,.45)
        for i in range(3): D.ball((s_*.030,-.056-.004*i,-.60-.085*i),.0075,gold,'spine',(1,.5,1),10)
    D.ball((0,-.066,-.226),.013,mat('bow','0a090c'),'spine'); D.tube([(-.046,-.066,-.67),(-.018,-.076,-.735),(.030,-.066,-.70)],.0026,gold,'spine',6,6); D.sheet(lambda u,v:V((.105+.036*u,-.030-.010*math.sin(u*3)+.012*u,-.470+.045*v*(.5+.5*abs(math.sin(u*5))))),6,3,white,'spine',.004)
    # combed strands stuck over the bald part
    for i in range(9): t=-.060+.013*i; D.tube([(-.086,.03+t*.6,.110),(-.050,.022+t,.176-7*t*t),(.030,.026+t,.186-7*t*t),(.084,.035+t*.7,.120)],[.002,.0035,.003,.0008],mat('hairb','09080a',.2),'head',6,6,.5)
    # in his hands: a bell on the right one, a dish with a lid on the left one
    p=V((1.185,.0,-.250)); return D,dict(silver=silver,gold=gold,dark=dark)
def dish(at,mats,what=True):
    sv=mats['silver']; bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.235,depth=.012,location=at); L=[C.object]; bpy.ops.mesh.primitive_torus_add(major_radius=.235,minor_radius=.010,major_segments=64,location=V(at)+V((0,0,.006))); L.append(C.object); bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.180,location=V(at)+V((0,0,.010))); o=C.object; o.scale.z=.95; bm=o.data
    for v in bm.vertices: v.co.z=max(v.co.z,0)
    L.append(o); bpy.ops.mesh.primitive_uv_sphere_add(radius=.022,location=V(at)+V((0,0,.202))); L.append(C.object)
    for q in L: q.data.materials.append(sv); [setattr(p,'use_smooth',True) for p in q.data.polygons]
    return L
def fist(D,S,k,th=.5):          # k: how far every finger is bent
    for i in range(5):
        for j,n in enumerate('ab'):
            b=f'f{i}{n}{S}'; pb=D.rig.pose.bones[b]; hd=D.rig.pose.bones['hand'+S]; R=(hd.matrix.to_3x3()@hd.bone.matrix_local.to_3x3().inverted()); s=1 if S=='L' else -1; d0=(pb.bone.tail_local-pb.bone.head_local).normalized(); a=(k[min(i,3)] if hasattr(k,'__len__') else k)*(1+j*.9); a=th*(1+j*.5) if i==4 else a; d=M.Rotation(a*s,3,'Y')@d0; D.aim(b,R@d)
def pose_taxi(D,lean=.75,reach=False):
    f=V((0,-math.sin(lean),math.cos(lean))); D.aim('spine',f); D.turn('head',M.Rotation(.10,3,'X')@M.Rotation(.24,3,'Y')@M.Rotation(.20,3,'Z'))
    for s,S in((1,'L'),(-1,'R')):
        D.aim('thigh'+S,(s*.45,-.70,-.60)); D.aim('shin'+S,(s*.02,.62,-.80)); D.aim('foot'+S,(s*.25,-1,-.12)); lft=reach and s>0
        if lft: D.aim('upper'+S,(s*1.0,-.45,-.02)); D.aim('fore'+S,(s*.30,-.90,.34)); D.aim('hand'+S,(s*.10,-1,.12),-1.35); fist(D,S,[.10,.16,.12,.2],-.1)
        else: D.aim('upper'+S,(s*.62,-.30,-.72)); D.aim('fore'+S,(s*.08,-.32,-1)); D.aim('hand'+S,(s*.05,-.75,-.62),0 if s>0 else 0); fist(D,S,[.35,.30,.35,.4],.3)
def pose_butler(D):
    D.aim('spine',(.02,-.13,1)); D.turn('head',M.Rotation(-.02,3,'X')@M.Rotation(.20,3,'Y')@M.Rotation(-.25,3,'Z')); D.aim('thighL',(.05,-.10,-1)); D.aim('thighR',(-.07,.04,-1)); D.aim('shinL',(.0,.06,-1)); D.aim('shinR',(0,.12,-1)); [D.aim('foot'+S,(s*.25,-1,-.36)) for s,S in((1,'L'),(-1,'R'))]
    D.aim('upperL',(.45,-.10,-.90)); D.aim('foreL',(.10,-.85,.42)); D.aim('handL',(.10,-1,.10),math.pi); fist(D,'L',.10,.1); D.aim('upperR',(-.62,-.15,-.80)); D.aim('foreR',(-.42,-.62,.52)); D.aim('handR',(.02,-.75,.60),1.2); fist(D,'R',[.12,.05,.45,.75],.4)
def lamp(p,to,e,size,col): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler(); C.collection.objects.link(o); return o
def room(wall='2c1d18',floor='2a1a10',w=3.0,back=1.7):
    me=mat('floor',floor,.45); nt=me.node_tree; B=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); im=lambda f:bpy.data.images.load(os.path.abspath(f)); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(7,7,7); t=nt.nodes.new('ShaderNodeTexImage'); t.image=im('assets/tex/oak.jpg'); nt.links.new(tc.outputs['UV'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],B.inputs['Base Color']); bpy.ops.mesh.primitive_plane_add(size=12); C.object.data.materials.append(me)
    mw=mat('wall',wall,.8); nt=mw.node_tree; B=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(6,1,1); mp.inputs['Location'].default_value=(0,0,0); t=nt.nodes.new('ShaderNodeTexImage'); t.image=im('assets/tex/'+('damg' if WHAT in('taxi','hoard') else 'damr')+'.jpg'); nt.links.new(tc.outputs['UV'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],B.inputs['Base Color']); bpy.ops.mesh.primitive_plane_add(size=1,location=(0,back,1.5),rotation=(math.pi/2,0,0)); o=C.object; o.scale=(12,4,1); o.location.z=2.0; o.data.materials.append(mw)
def shoot(cam,at,lens,res,world=.02):
    w=C.scene.world=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=world; c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); o.location=cam; o.rotation_euler=(V(at)-V(cam)).to_track_quat('-Z','Y').to_euler(); C.collection.objects.link(o); sc=C.scene; sc.camera=o; sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.max_bounces=5; sc.render.resolution_x,sc.render.resolution_y=res; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.5
    try: sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'
    except Exception: sc.cycles.use_denoising=False
    sc.render.filepath=os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    if WHAT=='taxi':
        D=taxidermist(); pose_taxi(D,.72,True); D.place((0,0,0),-.45); room(); lamp((-2.0,-2.6,2.7),(.1,-.4,.8),62,.5,(1,.74,.48)); lamp((2.6,.9,2.2),(0,0,1.0),190,.5,(.40,.62,1)); lamp((1.6,-2.6,.6),(0,-.3,.9),9,1.2,(1,.35,.18)); shoot((-.15,-3.9,1.05),(.08,-.2,.74),50,(900,900))
    if WHAT=='butler':
        D,m=butler(); pose_butler(D); D.place((0,0,0),.22); hd=D.rig.matrix_world@D.rig.pose.bones['f1aL'].matrix.translation; dish(tuple(hd+V((0,0,.050))),m); room(); 
        f=D.rig.matrix_world@D.rig.pose.bones['f0bR'].tail; bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.052,radius2=.022,depth=.075,location=f+V((.0,.0,-.085))); C.object.data.materials.append(m['gold']); [setattr(p,'use_smooth',True) for p in C.object.data.polygons]; bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.009,depth=.09,location=f+V((0,0,-.01))); C.object.data.materials.append(m['dark'])
        lamp((-2.0,-2.6,3.0),(0,-.2,1.5),66,.5,(1,.76,.52)); lamp((2.6,.9,2.6),(0,0,1.4),190,.5,(.40,.62,1)); lamp((1.6,-2.6,.6),(0,-.3,1.2),7,1.2,(1,.35,.18)); shoot((-.10,-4.6,1.30),(.02,-.1,1.19),52,(760,1000))

    if WHAT=='hoard':
        import json; bpy.ops.import_scene.gltf(filepath='assets/animals.glb'); P={o.name:o for o in C.scene.objects if o.type=='MESH'}; J=json.load(open('assets/animals.json')); root=[o for o in C.scene.objects]; hide=[setattr(o,'hide_render',True) for o in root]
        fm=bpy.data.materials.new('fur'); fm.use_nodes=True; nt=fm.node_tree; B=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); a=nt.nodes.new('ShaderNodeVertexColor'); hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.72; hs.inputs['Value'].default_value=.75; nt.links.new(a.outputs[0],hs.inputs['Color']); nt.links.new(hs.outputs[0],B.inputs['Base Color']); B.inputs['Roughness'].default_value=.9; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=90; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.01; nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],B.inputs['Normal'])
        for o in P.values(): [setattr(q,'material',fm) for q in o.material_slots if q.material and q.material.name.startswith('beast')]
        g=lambda p:V((p[0],-p[2],p[1])); wood=mat('wood','3a2212',.6)
        def part(n,m): o=P[n].copy(); o.hide_render=False; C.collection.objects.link(o); o.parent=None; o.matrix_world=m; return o
        def beast(k,at,rot,size=1.,stand=True,head=0):
            j=J[k]; W=M.Translation(V(at))@rot.to_4x4()@M.Scale(size,4); L0=P[k+'_body'].matrix_world.to_3x3().to_4x4(); part(k+'_body',W@L0); h=W@M.Translation(g(j['neck']))@M.Rotation(head,4,'Z'); part(k+'_head',h@L0)
            if k+'_jaw' in P: part(k+'_jaw',h@M.Translation(g(j['jaw']))@M.Rotation(.45,4,'X')@L0)
            for l in j['legs']:
                if k+'_'+l[3]==k+'_'+l[3] and k+'_'+l[3] in P: q=part(k+'_'+l[3],W@M.Translation(g(l))@M.Rotation(random.uniform(-.1,.1),4,'X')@L0)
            if stand: bpy.ops.mesh.primitive_cube_add(size=1,location=V(at)+V((0,0,-.03))); b=C.object; b.scale=(.62*size,1.75*size,.06); b.rotation_euler=rot.to_euler(); b.data.materials.append(wood)
        def trophy(k,at,size=.8,yaw=0):
            bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.27*size,depth=.05,location=at,rotation=(math.pi/2,0,0)); C.object.data.materials.append(wood); L0=P[k+'_head'].matrix_world.to_3x3().to_4x4(); W=M.Translation(V(at)+V((0,-.03,-.05)))@M.Rotation(yaw,4,'Z')@M.Scale(size,4); part(k+'_head',W@L0); k+'_jaw' in P and part(k+'_jaw',W@M.Translation(g(J[k]['jaw']))@M.Rotation(.45,4,'X')@L0)
        Rz=lambda a:M.Rotation(a,3,'Z'); four=[k for k in J if len(J[k].get('legs',[]))==4 and k!='elephant' and J[k].get('neck') and k+'_head' in P]; print('animals',four)
        for i,k in enumerate(['wolf','tiger','bear','panther','lion','cheetah','grizzly']): trophy(k,(-3.0+i*1.0,1.62,2.05+.38*(i%2)),.75,random.uniform(-.25,.25))
        for k,at,y,z in(('bear',(-2.55,.75,.06),.5,1.),('wolf',(2.45,.5,.06),-.6,.95),('tiger',(-1.95,-.95,.06),1.0,.85),('ostrich',(2.95,1.1,.06),-.3,.9),('cheetah',(1.75,-1.35,.06),-1.0,.72),('lion',(-3.3,-.2,.06),.8,.9)):
            if k in J: beast(k,at,Rz(y),z)
        ks=['wolf','cheetah','panther','tiger','bear','lion','frog','turtle','croc','grizzly']          # the pile: thrown on top of each other
        for i in range(58):
            a_=random.uniform(0,math.tau); r_=random.uniform(.15,1.25)**1.0; hh=max(0,1.25*(1-r_/1.6)); k=ks[i%len(ks)]
            if abs(math.sin(a_)*r_+.0)<.45 and math.cos(a_)*r_<.0 and r_<.8: a_+=math.pi*.6
            e=M.Rotation(random.uniform(0,6.3),3,'Z')@M.Rotation(random.uniform(-1.,1.),3,'X')@M.Rotation(random.choice((0,1.5,-1.5,2.8))+random.uniform(-.3,.3),3,'Y'); z_=random.uniform(.38,.62); beast(k,V((.15+math.sin(a_)*r_*1.2,.40+math.cos(a_)*r_*.80,hh*random.uniform(.5,1.)+.12))-e@V((0,0,.55*z_)),e,z_,False,random.uniform(-.5,.5))
        D=taxidermist(); pose_taxi(D,.62,True); D.place((.15,-.05,.40),-.50); room(); lamp((-1.6,-2.8,2.6),(.1,-.3,1.0),75,.4,(1,.74,.48)); lamp((2.8,.6,2.7),(0,0,1.0),120,.5,(.40,.62,1)); lamp((-3.2,-1.2,1.4),(-2.2,.6,.8),26,.5,(1,.6,.35)); lamp((1.4,-2.8,.5),(0,-.2,1.0),9,1.2,(1,.35,.18)); shoot((-.1,-4.5,1.45),(.05,.2,1.12),33,(1300,850),.035)
