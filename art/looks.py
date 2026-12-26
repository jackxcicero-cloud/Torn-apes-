"""Different player bodies for ape.py. Each look: shape(E) -> volume, paint(E,x,y,z) -> colour + fur mask, parts(E) -> eyes, teeth..., jaw(P) -> which points move with the mouth.
All share ape.py's skeleton, so any of them drops into the game."""
import numpy as np, math
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
hx=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)])
mix=lambda c,h,m:c*(1-m[:,None])+hx(h)*m[:,None]
base=lambda x,h:np.tile(hx(h),(len(x),1))
wob=lambda x,y,z,k=1:.5+.5*np.sin(x*31*k+np.sin(z*23*k)*2)*np.sin(z*29*k+y*17*k)
ring=lambda x,z,cx,cz,rx,rz:np.sqrt(((x-cx)/rx)**2+((z-cz)/rz)**2)
def hand(E,f,t=1.,palm=1.,blend=.012,tip=0,join=.04):
    U,cap,ell=E.U,E.cap,E.ell; f=U(f,ell(E.PALM,(.070*palm,.060*palm,.036*palm)),join)
    for F in E.FING+[E.THUMB]:
        q=U(cap(F[0],F[1],.0245*t,.0225*t),cap(F[1],F[2],.0225*t,.020*t),.01)
        if tip: q=U(q,ell(F[2],(tip,)*3),.02)
        f=U(f,q,blend)
    return f
class Look:
    fur=.0055; rough=.85; metal=0; tris=11000; lump=1
    def jaw(s,P): return (P[:,2]<-.088+7.5*P[:,0]**2)&(np.abs(P[:,0])<.07)&(P[:,2]>-.15)&(P[:,1]<-.02)

class Tank(Look):                                       # huge silverback: tiny head, giant arms
    tris=12000
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        f=ell((0,.08,-.36),(.245,.165,.20)); f=U(f,ell((0,.06,-.60),(.155,.13,.13)),.10); f=U(f,ell((.225,.06,-.235),(.125,.12,.125)),.06)
        f=U(f,cap((0,.09,-.06),(.19,.075,-.16),.10,.09),.07); f=U(f,ell((.095,-.055,-.33),(.105,.06,.082)),.025)
        for k in range(3): f=U(f,ell((.045,-.045+.012*k,-.47-k*.062),(.044,.028,.030)),.02)
        g=ell((0,.03,.03),(.118,.130,.110)); g=U(g,cap((0,.03,.10),(0,.12,.07),.062,.085),.05); g=U(g,ell((0,-.112,-.062),(.080,.060,.050)),.04); g=U(g,ell((0,-.075,-.112),(.088,.078,.042)),.03)
        g=U(g,cap((0,-.112,.052),(.082,-.085,.042),.028,.022),.02); g=D(g,ell((.045,-.128,.014),(.028,.026,.020)),.012); g=U(g,ell((.026,-.158,-.030),(.026,.016,.017)),.012); g=D(g,ell((.022,-.176,-.031),(.011,.014,.008)),.006)
        g=U(g,ell((.124,.045,.012),(.018,.030,.034)),.015); g=D(g,ell((0,-.150,-.096),(.066,.045,.009)),.006); f=U(f,g,.05)
        f=U(f,cap((.24,.05,-.24),E.EL,.092,.070),.05); f=U(f,ell((.36,.045,-.225),(.09,.06,.075)),.04); f=U(f,cap(E.EL,E.WR,.070,.066),.04); f=U(f,ell((.60,.045,-.25),(.11,.085,.088)),.04)
        return hand(E,f,1.45,1.35)
    def jaw(s,P): return (P[:,2]<-.096)&(np.abs(P[:,0])<.085)&(P[:,2]>-.16)&(P[:,1]<-.02)
    def paint(s,E,x,y,z):
        ax=np.abs(x); w=wob(x,y,z); c=base(x,'25242a'); c=mix(c,'3b3943',w*.5); c=mix(c,'b9bcc4',sm(.06,.15,y)*sm(-.17,-.24,z)*sm(.24,.17,ax)*(.6+.4*w))
        skin=sm(1.08,.94,np.minimum(ring(ax,z,.040,.018,.062,.050),ring(x,z,0,-.085,.092,.078)))*sm(-.01,-.05,y); chest=sm(1.05,.9,ring(ax,z,.092,-.335,.098,.075))*sm(-.02,-.07,y); hnd=sm(.70,.74,ax)
        for m in(skin,chest,hnd): c=mix(c,'57505a',m)
        c=mix(c,'2a0d10',sm(1.1,.9,ring(x,z,0,-.096,.068,.0095))*sm(-.10,-.12,y)); scar=sm(.005,.002,np.abs(x-.045-.25*(z-.02)))*sm(.075,.065,z)*sm(-.05,-.04,z)*sm(-.02,-.06,y); c=mix(c,'c4707a',scar)
        for k in range(3): c=mix(c,'b0606c',sm(.0055,.002,np.abs(z+.33+.5*(x+.09)+k*.028))*sm(.075,.055,np.abs(x+.09))*sm(-.02,-.06,y))
        return c,np.clip(1-.8*np.maximum(np.maximum(skin,chest),hnd),0,1)
    def parts(s,E):
        V=E.V; EYE,IR,TU=E.smat('eye','e8d9b0',.1),E.smat('iris','ff7a12',.15,2),E.smat('tusk','efe2bd',.35)
        for q in(1,-1):
            e=V((q*.045,-.112,.013)); E.sph(e,.021,EYE,'head'); E.sph(e+V((-q*.002,-.0135,0)),.0105,IR,'head'); E.sph(e+V((-q*.002,-.0205,0)),.0048,E.PU,'head')
            E.spike((q*.046,-.128,-.104),(q*.053,-.158,-.045),.0125,TU,'jaw',(q*.008,-.008,0))
            for k in(.012,.030): E.spike((q*k,-.150,-.080),(q*k,-.152,-.100),.0062,TU,'head')
        GO=E.smat('gold','d9a441',.25); E.torus((-.130,.045,-.020),.014,.0032,GO,'head',(math.pi/2,0,0))

class Bones(Look):                                      # an actual skeleton you can see through
    fur=.0022; rough=.6; tris=16000; lump=.7
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        g=ell((0,.035,.045),(.135,.140,.122)); g=U(g,ell((0,-.100,-.038),(.060,.050,.036)),.035); g=U(g,cap((.055,-.105,-.022),(.122,.0,-.010),.018,.013),.012); g=U(g,cap((0,-.112,.075),(.092,-.085,.070),.019,.016),.025)
        g=D(g,ell((.054,-.125,.026),(.040,.070,.040)),.010); g=D(g,ell((.010,-.160,-.022),(.0100,.045,.018)),.005); g=D(g,ell((.140,-.035,.045),(.022,.05,.045)),.02)
        j=U(cap((.098,.005,-.035),(.084,-.030,-.105),.014,.016),cap((.084,-.030,-.105),(.045,-.115,-.116),.016,.018),.012); j=U(j,cap((.045,-.115,-.116),(0,-.138,-.116),.018,.020),.012); f=np.minimum(g,j)
        for k in range(14): z=-.085-k*.045; yy=.075+.018*math.sin(k*.5); f=U(f,ell((0,yy,z),(.026,.026,.0185)),.010); f=U(f,cap((0,yy+.01,z),(0,yy+.058,z-.018),.010,.006),.008); f=U(f,cap((0,yy,z),(.042,yy+.012,z),.009,.006),.008)
        for k,(a,b) in enumerate(((.105,.075),(.135,.095),(.152,.105),(.158,.108),(.150,.104),(.130,.090))):
            z0=-.255-k*.046; pt=[(a*math.sin(t),.05-b*-math.cos(t) if 0 else .045+b*math.cos(t),z0-.045*(1-math.cos(t))/2) for t in np.linspace(.12,math.pi*(.97 if k<5 else .68),9)]
            for p,q in zip(pt,pt[1:]): f=U(f,cap(p,q,.0118,.0118),.004)
        f=U(f,cap((0,-.048,-.285),(0,-.058,-.500),.018,.011),.012); f=U(f,cap((.012,-.040,-.265),(.205,.035,-.225),.013,.016),.010); f=U(f,ell((.125,.135,-.32),(.058,.013,.085)),.012); f=U(f,cap((.125,.135,-.27),(.205,.05,-.232),.015,.018),.015)
        p=cap((0,.085,-.62),(0,.055,-.765),.036,.010); p=U(p,ell((.092,.075,-.655),(.074,.026,.056),.5),.025); p=U(p,cap((.120,.05,-.695),(.070,-.02,-.735),.020,.015),.02); p=U(p,cap((.070,-.02,-.735),(0,-.045,-.722),.015,.014),.01); f=U(f,p,.02)
        for a,b in((E.SH,E.EL),): f=U(f,cap(a,b,.020,.018),.01); f=U(f,ell(a,(.036,.034,.036)),.015); f=U(f,ell(b,(.030,.032,.028)),.014)
        for o in(-.019,.019): f=U(f,cap((E.EL[0]+.015,E.EL[1]+o,E.EL[2]),(E.WR[0],E.WR[1]+o*.8,E.WR[2]),.0125,.0135),.008)
        for F in E.FING+[E.THUMB]:
            f=U(f,cap((.745,.03+(F[0][1]-.02)*.5,-.25),F[0],.0125,.0115),.010)
            for a,b in zip(F,F[1:]): f=U(f,cap(a,b,.0125,.0110),.006)
            for a in F: f=U(f,ell(a,(.0165,.0165,.0160)),.006)
        return U(f,ell((.750,.030,-.250),(.028,.034,.018)),.012)
    def jaw(s,P): return (P[:,1]<.03)&(P[:,2]<-.078-.35*np.maximum(0,np.abs(P[:,0])-.07)*0)&(P[:,2]>-.145)&(np.abs(P[:,0])<.12)&((P[:,1]<-.0)|(np.abs(P[:,0])>.06))
    def paint(s,E,x,y,z):
        ax=np.abs(x); w=wob(x,y,z); c=base(x,'e6dabb'); c=mix(c,'c4ac7c',w*.45); c=mix(c,'8c7148',sm(.6,.95,wob(x,y,z,2.3))*.5); c=mix(c,'6f8a4a',sm(.72,.9,wob(x+.3,y,z,1.4))*sm(-.02,.10,y)*.8)
        hole=np.maximum(sm(1.02,.86,ring(ax,z,.054,.026,.042,.042)),sm(1.1,.85,ring(ax,z,.010,-.022,.0108,.019)))*sm(-.02,-.05,y); c=mix(c,'0a0708',hole)
        cr=sm(.0036,.001,np.abs(x+.05-.014*np.sin(z*95)))*sm(.065,.08,z)*sm(.17,.15,z)*sm(.02,-.02,y); c=mix(c,'2c2116',cr); return c,np.zeros(len(x))
    def parts(s,E):
        V=E.V; GL,HT,TT=E.smat('ember','39d5ff',.3,7),E.smat('heart','ff1a2c',.3,2.2),E.smat('tooth2','f7f0da',.25)
        for q in(1,-1): E.sph((q*.054,-.082,.026),.0125,GL,'head')
        for k in range(-4,5):
            u=k*.0118; yy=-.150+u*u*11; E.sph((u,yy,-.076),.0064,TT,'head',(.85,.7,1.6)); E.sph((u,yy+.006,-.098),.0060,TT,'jaw',(.85,.7,1.5))
        for q in(1,-1): E.sph((q*.017,.02,-.345),.030,HT,'spine',(1,.85,1))
        E.spike((0,.02,-.350),(0,.02,-.420),.041,HT,'spine')

class Stuffy(Look):                                     # fat toy bear-ape with a zip for a mouth
    fur=.0030; tris=11000
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        f=ell((0,.03,-.48),(.250,.215,.240)); f=U(f,ell((0,.04,-.27),(.165,.135,.12)),.08); f=U(f,cap((0,.045,-.24),(0,.035,-.05),.115,.105),.05); f=U(f,ell((.125,-.05,-.70),(.092,.110,.082)),.02)
        g=ell((0,.025,.025),(.196,.150,.150)); g=U(g,ell((.092,-.052,-.045),(.088,.075,.066)),.05); g=U(g,ell((0,-.125,-.055),(.080,.050,.050)),.025)
        g=U(g,ell((.142,.035,.150),(.068,.034,.068)),.014); g=D(g,ell((.146,-.002,.154),(.044,.020,.044)),.012); Z=E.Z-3.2*E.X*E.X; m=np.sqrt((E.X/.118)**2+((E.Y+.150)/.075)**2+((Z+.092)/.0125)**2); g=D(g,(m-1)*.0125,.006)
        f=U(f,g,.03); f=U(f,cap(E.SH,E.EL,.078,.074),.03); f=U(f,cap(E.EL,E.WR,.074,.078),.05); f=U(f,ell((.795,.02,-.25),(.082,.078,.062)),.04)
        for F in E.FING+[E.THUMB]: f=U(f,cap(F[0],F[1],.033,.034),.018); f=U(f,cap(F[1],tuple(np.array(F[2])*.6+np.array(F[1])*.4),.034,.031),.012)
        return f
    def jaw(s,P): return (P[:,2]<-.092+3.2*P[:,0]**2)&(np.abs(P[:,0])<.115)&(P[:,2]>-.15)&(P[:,1]<-.02)
    def paint(s,E,x,y,z):
        ax=np.abs(x); w=wob(x,y,z); c=base(x,'e58aa8'); c=mix(c,'f3a9c0',w*.5); c=mix(c,'c9688a',sm(.05,.18,y)*.45); snout=sm(1.08,.96,ring(x,z,0,-.055,.080,.052))*sm(-.10,-.12,y); CR='f8ead2'
        belly=sm(1.03,.95,ring(x,z,0,-.50,.160,.160))*sm(.0,-.05,y); ear=sm(1.05,.9,ring(ax,z,.146,.154,.045,.045))*sm(.02,.0,y); paw=sm(1.05,.9,np.sqrt(((ax-.82)/.055)**2+((y-.02)/.05)**2))*sm(-.27,-.285,z)
        for m in(snout,belly,ear,paw): c=mix(c,CR,m)
        sole=sm(1.05,.92,ring(ax,z,.130,-.70,.056,.052))*sm(-.09,-.11,y); c=mix(c,CR,sole); seam=np.maximum(sm(.004,.0015,ax)*(1-belly)*(1-snout),sm(.0045,.0015,np.abs(ax-.30))*(z<-.05)); c=mix(c,'8f3f5f',seam)
        mouth=sm(1.15,.95,np.sqrt((x/.118)**2+((z+.092-3.2*x*x)/.0135)**2))*sm(-.05,-.07,y); c=mix(c,'3a0f1c',mouth)
        pat=(np.maximum(np.abs(x+.105),np.abs(z-.105))<.048)&(y<.02)&(z>-.0); c=mix(c,'5a86c4',pat*1.); c=mix(c,'f1d25a',pat*((np.abs((x*40)%1-.5)<.13)|(np.abs((z*40)%1-.5)<.13)))
        gash=sm(1.15,.85,ring(x+.25*(z+.42),z,.150,-.40,.013,.062))*sm(.0,-.05,y); c=mix(c,'fffaf0',gash); return c,np.clip(.9-mouth-.4*(snout+belly),0,1)
    def parts(s,E):
        V=E.V; BLK,RED,ZIP,NS,FL=E.smat('b1','17141a',.12),E.smat('b2','b5202c',.15),E.smat('zip','c9ced6',.2),E.smat('nose','4a2733',.25),E.smat('fluff','fffaf0',.95)
        for q,R,M in((-1,.030,BLK),(1,.043,RED)):
            d=V((q*.25,-1,.03)).normalized(); hit=E.ray((q*.078,-.6,.030),(0,1,0)); e=(hit or V((q*.078,-.125,.03)))+d*.004; r=d.to_track_quat('Z','Y'); E.disc(e,R,.011,M,'head',r); E.torus(e+d*.0055,R*.86,R*.12,M,'head',r)
            for a in((-1,-1),(1,-1)): u=r@V((a[0]*R*.32,a[1]*R*.32,0)); E.spike(e+d*.009-u,e+d*.009+u,.0034,E.TH,'head',tuple(d*.004))
        E.sph((0,-.176,-.022),.021,NS,'head',(1.25,.7,.8))
        for k in range(-9,10):
            u=k*.0118; zz=-.092+3.2*u*u
            for o,b in((.0125,'head'),(-.0125,'jaw')):
                h=E.ray((u,-.6,zz+o),(0,1,0))
                if h: E.box(h+V((0,-.002,-o*.25)),(.0034,.0042,.0060),ZIP,b)
        E.torus((.122,-.128,-.066),.012,.003,ZIP,'head',(math.pi/2,0,0)); E.box((.124,-.128,-.094),(.007,.002,.016),ZIP,'head')
        for k in range(6): zz=-.352-k*.019; h=E.ray((.150-.25*(zz+.42),-.6,zz),(0,1,0)); h and E.sph(h,.017-.0012*abs(k-2.5),FL,'spine',(1,.9,1))
        for k in range(9): zz=.057+.0; a=[(-.153+k*.012,.057),(-.153+k*.012,.153)]; [ (lambda h:h and E.stitch(h,(1,0,0),(0,0,1),(0,-1,0),.010,'head'))(E.ray((u,-.6,v),(0,1,0))) for u,v in a if v<.12 ]

class Gloop(Look):                                      # melting slime with one giant eye and two on stalks
    fur=.0010; rough=.08; tris=12000; lump=2
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        f=ell((0,.03,-.02),(.150,.140,.140)); f=U(f,ell((0,.04,-.24),(.165,.140,.17)),.10); f=U(f,ell((0,.045,-.50),(.225,.190,.13)),.12); f=U(f,ell((0,.045,-.58),(.262,.215,.055)),.05)
        for a,b,z in((.21,.07,-.80),(.13,-.09,-.76),(.03,-.13,-.83),(.12,.19,-.78),(.0,.05,-.74),(.235,.0,-.70)): f=U(f,cap((a,b,-.57),(a,b,z+.02),.040,.012),.05); f=U(f,ell((a,b,z),(.024,.024,.030)),.025)
        f=U(f,cap((.060,.02,.09),(.120,-.005,.215),.030,.021),.04); f=U(f,ell((.124,-.008,.232),(.036,)*3),.015); f=D(f,ell((0,-.125,.030),(.072,.045,.070)),.012); f=U(f,cap((.02,-.105,.108),(.085,-.085,.075),.020,.016),.03)
        Z=E.Z-3.*E.X*E.X; f=D(f,(np.sqrt((E.X/.112)**2+((E.Y+.135)/.085)**2+((Z+.098)/.032)**2)-1)*.032,.012)
        f=U(f,cap(E.SH,E.EL,.058,.036),.08); f=U(f,cap(E.EL,E.WR,.036,.050),.04); f=U(f,ell(E.EL,(.05,.046,.048)),.04)
        for a,b,z,r in((.34,.045,-.40,.018),(.42,.05,-.345,.014),(.56,.045,-.42,.018),(.66,.035,-.36,.015)): f=U(f,cap((a,b,-.26),(a,b,z),.022,.008),.035); f=U(f,ell((a,b,z),(r,r,r*1.3)),.015)
        return hand(E,f,.80,1.1,.02,.031)
    def jaw(s,P): return (P[:,2]<-.098+3*P[:,0]**2)&(np.abs(P[:,0])<.115)&(P[:,2]>-.19)&(P[:,1]<-.03)
    def paint(s,E,x,y,z):
        ax=np.abs(x); w=wob(x,y,z,.7); c=base(x,'5fd11f'); c=mix(c,'b8f43a',w*.6); c=mix(c,'1f7a2a',sm(-.45,-.72,z)*.75); c=mix(c,'2f9a25',sm(.03,.17,y)*.6); c=mix(c,'e4ff7a',sm(.70,.95,ax)*.7)
        rng=np.random.default_rng(5); P=np.stack([x,y,z],1)
        for q in P[rng.integers(0,len(P),120)]: d=np.linalg.norm(P-q,axis=1); r=rng.uniform(.006,.018); c=mix(c,'eaffa0',sm(r,r*.8,d)*sm(r*.45,r*.72,d)*.85)
        mouth=sm(1.06,.92,np.sqrt((x/.112)**2+((z+.098-3*x*x)/.032)**2))*sm(-.03,-.06,y); c=mix(c,'0f3316',mouth); return c,np.zeros(len(x))
    def parts(s,E):
        V=E.V; W,IR,TG=E.smat('eye','fdfcf2',.05),E.smat('iris','8a2be2',.12),E.smat('tongue','d83a7c',.15); e=V((0,-.098,.032)); E.sph(e,.066,W,'head'); E.sph(e+V((0,-.0275,0)),.0425,IR,'head',(1,1,1.05)); E.sph(e+V((0,-.0535,0)),.0205,E.PU,'head',(.75,1,1.35)); E.sph(e+V((-.016,-.069,.018)),.0075,E.CL,'head')
        for q in(1,-1): h=V((q*.124,-.024,.234)); E.sph(h,.030,W,'head'); E.sph(h+V((q*.006,-.0215,.0)),.0135,E.PU,'head'); E.sph(h+V((q*.002,-.034,.006)),.0035,E.CL,'head')
        E.sph((0,-.100,-.112),.036,TG,'jaw',(1.3,1.3,.42))
        for k,l in((-.074,.020),(-.040,.030),(.018,.024),(.060,.028)): t=3*k*k; E.spike((k,-.122+k*k*6,-.066+t),(k,-.128+k*k*6,-.066+t-l),.0088,W,'head')
        BO=E.smat('swallowed','e9dfc2',.4); E.sph((.09,-.105,-.40),.012,BO,'spine'); E.sph((.075,-.107,-.392),.012,BO,'spine'); E.spike((.085,-.110,-.397),(.02,-.118,-.352),.0085,BO,'spine')

class Bolt(Look):                                       # rusty wind-up tin toy
    fur=.0005; rough=.34; metal=.55; tris=14000; lump=0
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap; X,Y,Z,AX=E.X,E.Y,E.Z,E.AX
        def rb(c,b,r): q=[np.abs(v-o)-(h_-r) for v,o,h_ in zip((AX if c[0] else X,Y,Z),c,b)]; return np.sqrt(sum(np.maximum(v,0)**2 for v in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-r
        def cyl(axis,c,R,h,r):
            v=dict(x=(AX if c[0] else X)-c[0],y=Y-c[1],z=Z-c[2]); a=v.pop(axis); p,q=v.values(); d0=np.sqrt(p*p+q*q)-(R-r); d1=np.abs(a)-(h-r); return np.sqrt(np.maximum(d0,0)**2+np.maximum(d1,0)**2)+np.minimum(np.maximum(d0,d1),0)-r
        N=np.minimum; g=rb((0,.02,.045),(.128,.112,.108),.030); g=N(g,cyl('z',(0,.02,.155),.075,.022,.010)); g=N(g,cyl('z',(0,.02,.185),.022,.020,.006)); g=N(g,ell((0,.02,.215),(.024,)*3)); g=N(g,cyl('x',(.150,.02,.045),.056,.018,.006)); g=N(g,cyl('x',(.172,.02,.045),.030,.012,.005))
        g=U(g,rb((0,-.105,-.038),(.082,.052,.030),.018),.006); g=N(g,rb((0,-.095,.106),(.108,.030,.012),.006)); j=rb((0,-.085,-.108),(.078,.066,.026),.012); f=N(g,j)
        for k in range(5): f=N(f,(lambda q:np.sqrt(q*q+(Z+.150+k*.017)**2)-.0072)(np.sqrt(X*X+(Y-.045)**2)-.045))
        f=N(f,cyl('z',(0,.045,-.17),.026,.09,.004)); f=N(f,cyl('z',(0,.045,-.250),.120,.030,.012)); f=N(f,cyl('z',(0,.045,-.470),.172,.205,.028))
        for z in(-.295,-.60): f=N(f,cyl('z',(0,.045,z),.180,.013,.006))
        f=N(f,cyl('z',(0,.045,-.690),.125,.030,.012)); f=N(f,ell((.205,.04,-.240),(.062,)*3))
        r=.040+.0075*np.sin(AX*165); f=N(f,np.maximum(np.maximum(np.sqrt((Y-.047)**2+(Z+.244)**2)-r,.24-AX),AX-.45)*.8); f=N(f,cyl('x',(.475,.055,-.25),.056,.030,.010)); f=N(f,rb((.610,.045,-.25),(.115,.052,.050),.014)); f=N(f,cyl('x',(.728,.032,-.25),.040,.014,.005))
        f=N(f,rb((.800,.022,-.25),(.052,.062,.026),.012))
        for F in E.FING+[E.THUMB]:
            for a,b in zip(F,F[1:]): f=N(f,cap(a,b,.0185,.0175))
            for a in F[:2]: f=N(f,ell(a,(.0225,)*3))
        return f
    def jaw(s,P): return (P[:,2]<-.079)&(P[:,2]>-.137)&(np.abs(P[:,0])<.085)&(P[:,1]<-.012)
    def paint(s,E,x,y,z):
        ax=np.abs(x); c=base(x,'c02a22'); body=(z<-.27)&(z>-.67)&(ax<.185); c=mix(c,'1f5f9e',body*1.); st=body&(z<-.612)|(body&(z>-.285)); band=body&(z<-.50)&(z>-.58); c=mix(c,'f2c230',band*(np.abs(((np.arctan2(x,.045-y)*4/np.pi)%1)-.5)*2>np.abs((z+.54)/.04)))
        c=mix(c,'f2c230',((z>.135)|((ax>.133)&(z>-.06)&(ax<.2)))*1.); face=(y<-.05)&(z>-.075)&(z<.150)&(ax<.108); c=mix(c,'f4e6c4',(face&(z<.092))*1.); c=mix(c,'f4e6c4',((z<-.079)&(z>-.14)&(ax<.08)&(y<.0))*1.)
        c=mix(c,'e0453a',sm(.026,.023,np.sqrt((ax-.092)**2+(z+.028)**2))*(y<-.05)); arm=(ax>.235)&(z<-.17); c=mix(c,'9aa0a6',(arm&(ax<.46))*1.); c=mix(c,'c02a22',(arm&(ax>=.46)&(ax<.735))*1.); c=mix(c,'f2c230',(arm&(ax>=.735))*1.); c=mix(c,'8d9298',((z>-.24)&(z<-.142)&(ax<.06))*1.)
        c=mix(c,'fff6dc',((np.abs(ax-.605)<.03)&(np.abs(ax-.605)>.018))*1.)
        n=np.sin(x*61+3*np.sin(z*47))*np.sin(z*53+2*np.sin(y*59))*np.sin(y*49+2.5*np.sin(x*41)); n2=np.sin(x*190+z*70)*np.sin(z*170+y*90)*.18; chip=sm(.40,.44,n+n2); edge=sm(.33,.41,n+n2); c=mix(c,'3b2015',edge*.9); c=mix(c,'8a4a22',chip); return c,np.zeros(len(x))
    def parts(s,E):
        V=E.V; W,ST,BR=E.smat('eye','fbf6e2',.08),E.smat('steel','9aa1a8',.2),E.smat('brass','d6a02c',.22); TT=E.smat('tooth3','fbf3da',.3)
        for m in(ST,BR): E.metal(m)
        e=V((-.052,-.098,.035)); E.sph(e,.041,W,'head'); E.torus(e+V((0,-.012,0)),.043,.007,BR,'head',(math.pi/2,0,0)); E.sph(e+V((0,-.031,0)),.0165,E.PU,'head'); E.sph(e+V((-.007,-.0445,.008)),.004,E.CL,'head')
        o=V((.052,-.094,.035)); E.torus(o+V((0,-.002,0)),.040,.008,BR,'head',(math.pi/2,0,0)); E.disc(o+V((0,.0,0)),.036,.012,E.PU,'head',V((0,-1,0)).to_track_quat('Z','Y'))
        t=V((.082,-.190,-.012)); pts=[]                  # the other eye has popped out on its spring
        for i in range(73): k=i/72; a=k*math.tau*6; q=o.lerp(t,k)+V((0,0,-.022*math.sin(k*math.pi))); pts.append(q+V((math.cos(a),.0,math.sin(a)))*(.016-.004*k))
        E.wire(pts,.0024,ST,'head'); E.sph(t+V((.002,-.026,0)),.036,W,'head'); E.sph(t+V((.012,-.052,-.006)),.0145,E.PU,'head'); E.sph(t+V((.007,-.0655,.001)),.0036,E.CL,'head')
        for k in range(-3,4): E.box((k*.0205,-.1555,-.066),(.0088,.004,.011),TT,'head'); E.box((k*.0205,-.1515,-.0885),(.0088,.004,.009),TT,'jaw')
        E.disc((0,.300,-.42),.014,.190,BR,'spine',V((0,1,0)).to_track_quat('Z','Y'))
        for q in(1,-1): E.torus((q*.066,.385,-.42),.050,.015,BR,'spine',(math.pi/2,0,0))
        for z in(-.295,-.60):
            for k in range(14): a=k/14*math.tau; E.sph((math.sin(a)*.181,.045+math.cos(a)*.181,z),.0066,BR,'spine')
class Fused(Look):                                      # the orange ape and the teddy in one
    fur=.0045; tris=12500
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        f=ell((0,.05,-.33),(.172,.140,.15)); f=U(f,ell((0,.025,-.51),(.212,.188,.190)),.12); f=U(f,cap((.02,.05,-.16),(.17,.045,-.235),.088,.076),.09); f=U(f,cap((0,.04,-.22),(0,.02,-.06),.105,.105),.07); f=U(f,ell((.105,-.045,-.685),(.080,.100,.074)),.02)
        g=ell((0,.025,.035),(.170,.150,.150)); g=U(g,ell((.086,-.058,-.045),(.074,.066,.060)),.06); g=U(g,ell((0,-.112,-.052),(.086,.060,.052)),.04); g=U(g,ell((0,-.085,-.098),(.070,.064,.036)),.04)
        g=U(g,cap((.030,-.118,.082),(.084,-.098,.086),.016,.013),.035); g=U(g,ell((.180,.030,.045),(.034,.064,.066)),.018); g=D(g,ell((.212,.004,.045),(.024,.042,.044)),.014)
        g=D(g,ell((.058,-.128,.026),(.038,.030,.040)),.012); g=D(g,ell((.014,-.174,-.030),(.007,.012,.005)),.006)
        Z=E.Z-4.5*E.X*E.X; g=D(g,(np.sqrt((E.X/.098)**2+((E.Y+.150)/.070)**2+((Z+.090)/.0125)**2)-1)*.0125,.006)
        for a,b,r in (((0,.0,.17),(0,-.045,.240),.028),((.012,.03,.17),(.044,.015,.234),.024),((0,.06,.165),(0,.07,.228),.024)): g=U(g,cap(a,b,r,.005),.02)
        f=U(f,g,.045); f=U(f,ell((.21,.04,-.235),(.080,.076,.080)),.05); f=U(f,cap(E.SH,E.EL,.064,.056),.05); f=U(f,cap(E.EL,E.WR,.058,.056),.04)
        return hand(E,f,1.2,1.18,.014)
    def jaw(s,P): return (P[:,2]<-.090+4.5*P[:,0]**2)&(np.abs(P[:,0])<.095)&(P[:,2]>-.15)&(P[:,1]<-.02)
    def paint(s,E,x,y,z):
        ax=np.abs(x); w=wob(x,y,z); CR='f3dcb8'; c=base(x,'b86c34'); c=mix(c,'8a4a22',sm(.03,.16,y)*.6); c=mix(c,'d18c4a',w*.3)
        belly=sm(1.03,.94,ring(x,z,0,-.51,.140,.150))*sm(.0,-.05,y); heart=np.minimum(ring(ax,z,.058,.034,.070,.074),ring(x,z,0,-.055,.118,.078)); face=sm(1.05,.97,heart)*sm(-.02,-.06,y); ear=sm(1.05,.9,np.sqrt(((y-.004)/.042)**2+((z-.045)/.045)**2))*sm(.186,.190,ax)*(ax<.25)*(z>-.06); bare=sm(.715,.735,ax+.006*np.sin(z*90+y*60)); sole=sm(1.05,.92,ring(ax,z,.112,-.685,.050,.047))*sm(-.09,-.11,y)
        for m in(belly,face,bare,sole): c=mix(c,CR,m)
        c=mix(c,'f0b49a',ear); c=mix(c,'f08f86',sm(.030,.010,np.sqrt((ax-.112)**2+(z+.018)**2))*face*.7); c=mix(c,'a8795a',sm(.052,.040,np.sqrt((ax-.058)**2+(z-.026)**2))*face*.6)
        seam=np.maximum(sm(.004,.0015,ax)*(1-face)*(z<.15),sm(.0045,.0015,np.abs(ax-.285))*(z<-.05)*(y>-.2)); c=mix(c,'5a2c14',seam*.9)
        mouth=sm(1.15,.95,np.sqrt((x/.098)**2+((z+.090-4.5*x*x)/.0135)**2))*sm(-.05,-.07,y); c=mix(c,'3a0f1c',mouth)
        arm=sm(-.004,.004,(x-.385)+.012*np.sin(z*60))*sm(.004,-.004,(x-.60)+.01*np.sin(y*70)); c=mix(c,'4f86a8',arm)
        pat=(np.abs(x+.118)<.040)&(np.abs(z+.345)<.044)&(y<.02); plaid=(np.abs((x*46)%1-.5)<.13)|(np.abs((z*46)%1-.5)<.13); c=mix(c,'c8433c',pat*1.); c=mix(c,'f1d25a',(pat&plaid)*1.)
        c=mix(c,'fffaf0',sm(1.15,.85,ring(x+.25*(z+.42),z,.152,-.42,.013,.060))*sm(.0,-.05,y)); return c,np.clip(1-mouth-.6*np.maximum(np.maximum(face,belly),bare)-pat*.5,0,1)
    def parts(s,E):
        V=E.V; RED,ZIP,NS,FL,WH=E.smat('b2','b5202c',.15),E.smat('zip','c9ced6',.2),E.smat('nose','4a2733',.25),E.smat('fluff','fffaf0',.95),E.smat('eye','fbf8f0',.1)
        e=V((-.058,-.108,.026)); d=V((.10,-1,0)).normalized(); E.sph(e,.0425,WH,'head',(1,1,1.08)); E.sph(e+d*.022,.0290,E.PU,'head',(1,1,1.1)); E.sph(e+d*.047+V((-.0095,-.001,.012)),.0068,E.CL,'head'); E.sph(e+d*.047+V((.009,0,-.010)),.0032,E.CL,'head')
        d=V((.20,-1,.03)).normalized(); e=V((.061,-.146,.026)); R=.041; r=d.to_track_quat('Z','Y'); E.disc(e,R,.011,RED,'head',r); E.torus(e+d*.0055,R*.86,R*.12,RED,'head',r)
        for a in((-1,-1),(1,-1)): u=r@V((a[0]*R*.32,a[1]*R*.32,0)); E.spike(e+d*.009-u,e+d*.009+u,.0034,E.TH,'head',tuple(d*.004)); E.spike(e+d*.009+u,e+d*.009-u,.0034,E.TH,'head',tuple(d*.004))
        for k in range(-7,8):
            u=k*.0118; zz=-.090+4.5*u*u
            for o,b in((.0125,'head'),(-.0125,'jaw')):
                h=E.ray((u,-.6,zz+o),(0,1,0))
                if h: E.box(h+V((0,-.002,-o*.25)),(.0034,.0042,.0060),ZIP,b)
        h=E.ray((.098,-.6,-.052),(0,1,0)); h and (E.torus(h+V((0,-.006,0)),.011,.0028,ZIP,'head',(math.pi/2,0,0)),E.box(h+V((.001,-.007,-.026)),(.0065,.002,.015),ZIP,'head'))
        for k in range(6): zz=-.372-k*.019; h=E.ray((.152-.25*(zz+.42),-.6,zz),(0,1,0)); h and E.sph(h,.016-.0012*abs(k-2.5),FL,'spine',(1,.9,1))
        def st(x,z,al,ac,b='spine'): h=E.ray((x,-.6,z),(0,1,0)); h and E.stitch(h,al,ac,(0,-1,0),.010,b)
        for k in range(7): u=-.155+k*.0123; st(u,-.301,(1,0,0),(0,0,1)); st(u,-.389,(1,0,0),(0,0,1))
        for k in range(6): zz=-.312-k*.013; st(-.078,zz,(0,0,1),(1,0,0)); st(-.158,zz,(0,0,1),(1,0,0))
        for xx,b in((.385,'upperL'),(.60,'foreL')):
            for i in range(14):
                a=i/14*math.tau; n=V((0,math.cos(a),math.sin(a))); h=E.ray(V((xx,.05,-.25))+n*.2,-n)
                if h: h.x=xx-(.012*math.sin(h.z*60) if xx<.5 else .01*math.sin(h.y*70)); E.stitch(h,n,(1,0,0),n,.013,b)
class Cast(Look):                                       # the TV family: plastic, delighted, no eyelids
    fur=.0012; rough=.38; tris=9000; lump=.3
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        f=ell((0,.05,-.33),(.150,.120,.14)); f=U(f,ell((0,.03,-.52),(.165,.140,.165)),.12); f=U(f,cap((.02,.05,-.15),(.16,.045,-.235),.070,.062),.08); f=U(f,cap((0,.04,-.22),(0,.02,-.06),.062,.060),.05)
        g=ell((0,.025,.040),(.158,.148,.150)); g=U(g,ell((.080,-.058,-.055),(.070,.062,.056)),.05); g=U(g,ell((0,-.108,-.062),(.092,.056,.052)),.04); g=U(g,ell((0,-.080,-.108),(.060,.058,.030)),.03); g=U(g,ell((.166,.030,.025),(.024,.044,.048)),.012); g=D(g,ell((.190,.012,.025),(.016,.028,.032)),.01)
        g=U(g,cap((0,.03,.180),(.10,-.02,.165),.030,.020),.03); g=D(g,ell((.056,-.132,.034),(.042,.032,.044)),.010); g=U(g,ell((0,-.160,-.022),(.014,.012,.011)),.008)
        Z=E.Z-6.5*E.X*E.X; g=D(g,(np.sqrt((E.X/.098)**2+((E.Y+.135)/.070)**2+((Z+.088)/.026)**2)-1)*.026,.005); f=U(f,g,.03)
        f=U(f,cap(E.SH,E.EL,.050,.044),.05); f=U(f,cap(E.EL,E.WR,.045,.040),.03); return hand(E,f,1.,1.)
    def jaw(s,P): return (P[:,2]<-.088+6.5*P[:,0]**2)&(np.abs(P[:,0])<.10)&(P[:,2]>-.16)&(P[:,1]<-.02)
    def paint(s,E,x,y,z):
        ax=np.abs(x); c=base(x,'a9713c'); c=mix(c,'c08a50',wob(x,y,z)*.35); SK='f2c9a4'; face=sm(1.05,.98,np.minimum(ring(ax,z,.056,.036,.074,.074),ring(x,z,0,-.060,.130,.090)))*sm(-.01,-.05,y); bare=sm(.715,.725,ax)
        c=mix(c,SK,np.maximum(face,bare)); c=mix(c,'2a1a12',sm(.145,.160,z+.4*np.maximum(0,-y-.06))); shirt=(z<-.205)&(ax<.70); c=mix(c,'f2ead8',shirt*1.); c=mix(c,'c9402f',shirt*(np.abs(((z*13)%1)-.5)<.16)); c=mix(c,'ef8a86',face*sm(.034,.026,np.sqrt((ax-.108)**2+(z+.020)**2))*.8)
        mouth=sm(1.10,.98,np.sqrt((x/.098)**2+((z+.088-6.5*x*x)/.026)**2))*sm(-.04,-.06,y); c=mix(c,'2a0a10',mouth); lip=face*sm(1.32,1.16,np.sqrt((x/.098)**2+((z+.088-6.5*x*x)/.026)**2))*(1-mouth); c=mix(c,'b8323a',lip*.8); seam=sm(.004,.002,np.abs(ax-.052))*(z<-.09)*(z>-.17)*(y<-.02); c=mix(c,'5a2a1c',seam); return c,np.zeros(len(x))
    def parts(s,E):
        V=E.V; W,IR,TT=E.smat('eye','ffffff',.05),E.smat('iris','3a78b8',.12),E.smat('tooth','ffffff',.15)
        for q in(1,-1): e=V((q*.056,-.104,.034)); E.sph(e,.046,W,'head'); E.sph(e+V((0,-.0265,0)),.0225,IR,'head'); E.sph(e+V((0,-.0385,0)),.0115,E.PU,'head')
        for k in range(-6,7):
            u=k*.0132; t=6.5*u*u; yy=-.146+u*u*7.5; E.box((u,yy,-.0755+t),(.0060,.0045,.0115),TT,'head'); E.box((u,yy+.002,-.1010+t),(.0060,.0045,.0115),TT,'jaw')
class Faceless(Look):                                   # somebody from a missing poster, after he was done with the face
    fur=.006; rough=.5; tris=11000; lump=1.3
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap; f=E.base
        f=D(f,ell((0,-.185,-.012),(.128,.098,.132)),.010)                                    # the face is simply not there any more
        k=ell((0,-.060,.000),(.104,.078,.112)); k=U(k,cap((.040,-.118,.060),(.086,-.090,.052),.017,.013),.02); k=U(k,cap((.040,-.112,-.030),(.092,-.070,-.012),.015,.013),.018); k=U(k,ell((0,-.108,-.066),(.052,.034,.030)),.02)
        k=D(k,ell((.047,-.140,.022),(.032,.050,.029)),.008); k=D(k,ell((.009,-.150,-.020),(.0085,.028,.015)),.005); f=U(f,k,.012)
        for a,b in(((.020,-.118,.082),(.070,-.108,-.050)),((.075,-.098,.040),(.060,-.108,-.080)),((.095,-.075,.055),(.092,-.075,-.055))): f=U(f,cap(a,b,.0060,.0045),.006)      # strings of muscle
        return D(f,ell((0,-.150,-.088),(.056,.060,.0110)),.006)
    def jaw(s,P): return (P[:,2]<-.088)&(np.abs(P[:,0])<.088)&(P[:,2]>-.17)&(P[:,1]<-.015)
    def paint(s,E,x,y,z):
        ax=np.abs(x); w=wob(x,y,z); c=base(x,'5d4a3a'); c=mix(c,'3a2d25',w*.7); r=ring(x,z,0,-.012,.121,.126)+.05*np.sin(np.arctan2(z+.012,x)*9)+.035*np.sin(np.arctan2(z+.012,x)*23)
        hurt=sm(1.05,.97,r)*sm(-.02,-.05,y); drip=.5+.5*np.sin(x*61+2*np.sin(x*23)); soak=sm(-.62,-.10,z+.16*drip-.10)*sm(.20,.10,ax)*sm(.05,-.02,y); c=mix(c,'3a0605',soak*.95); c=mix(c,'6e0d0a',soak*sm(.45,.9,w)*.8)
        c=mix(c,'2a0303',sm(1.30,1.02,r)*sm(-.0,-.04,y)*.95); hnd=sm(.70,.78,ax); c=mix(c,'6b5a4e',hnd); c=mix(c,'470706',sm(.76,.90,ax)*(.6+.4*w))
        st=np.abs(np.sin(ax*150+np.sin(z*60)*2.5+z*40)); m=mix(base(x,'8e1512'),'c23a2c',st*.6); m=mix(m,'e0b7a0',sm(.93,1.,st)*.55); m=mix(m,'4c0605',sm(.5,1,np.sin(x*47+z*31)*np.sin(z*53))*.7); bone=sm(.022,.004,np.abs(z-.063))*sm(.095,.05,ax)+sm(.02,.002,np.hypot(ax-.082,z+.018)); m=mix(m,'d8c3a2',np.clip(bone,0,1)*.65)
        m=mix(m,'120102',sm(.036,.024,np.hypot(ax-.047,(z-.022)*1.1))); m=mix(m,'120102',sm(.013,.008,np.hypot(ax-.009,z+.020))); m=mix(m,'1a0203',sm(.014,.009,np.abs(z+.088))*sm(.062,.054,ax)); c=c*(1-hurt[:,None])+m*hurt[:,None]
        return c,np.clip(1-hurt-.8*hnd-.5*soak,0,1)
    def parts(s,E):
        T=E.smat('tooth','d9c79a',.2)
        for k in range(-4,5):
            u=k*.0118; yy=-.128+u*u*9; E.box((u,yy,-.0745),(.0050,.0045,.0105),T,'head'); E.box((u,yy+.002,-.1010),(.0048,.0045,.0095),T,'jaw')
LOOKS=dict(faceless=Faceless,cast=Cast,fused=Fused,tank=Tank,bones=Bones,stuffy=Stuffy,gloop=Gloop,bolt=Bolt)
