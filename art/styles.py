"""One gorilla in four art styles, all on the player's skeleton. usage: python ape.py OUT preview.png tape|toon|real|craft"""
import numpy as np, math, random, bpy
from mathutils import Vector as V, noise
from looks import Look, sm, hx, mix, base, wob, ring, hand

def patch(E,e,rad,off,size,lift,mt,bone,skip=None,n=40):      # a flat shape lying on an egg-shaped eye. skip: a slice left out, in turns
    vs=[];fs=[];R=7
    for i in range(R+1):
        for j in range(n+1):
            a=j/n*math.tau if not skip else (skip[1]+(1-(skip[1]-skip[0]))*j/n)*math.tau
            u=off[0]+size[0]*i/R*math.cos(a); w=off[1]+size[1]*i/R*math.sin(a); k=1-(u/rad[0])**2-(w/rad[2])**2; vs.append(V((e[0]+u,e[1]-rad[1]*math.sqrt(max(0,k))-lift,e[2]+w)))
    for i in range(R):
        for j in range(n): q=i*(n+1)+j; fs.append((q,q+n+1,q+n+2,q+1))
    me=bpy.data.meshes.new('p'); me.from_pydata(vs,[],fs); me.update(); o=bpy.data.objects.new('p',me); bpy.context.scene.collection.objects.link(o); E.add(o,mt,bone)
def near(p):                                                  # which bone a spot on the body follows
    a=abs(p.x); S='L' if p.x>0 else 'R'
    return 'hand'+S if a>.735 else 'fore'+S if a>.475 else 'upper'+S if a>.20 and p.z<-.12 else 'head' if p.z>-.10 else 'spine'
def tufts(E,count,pick,seed=2):                               # locks of hair standing off the body. pick(p,n) -> None or (material, length, width, direction)
    rng=random.Random(seed); me=E.low.data; me.calc_loop_triangles(); T=[t for t in me.loop_triangles]; A=np.cumsum([t.area for t in T]); G={}
    for _ in range(count):
        t=T[int(np.searchsorted(A,rng.random()*A[-1]))]; a,b,c=(me.vertices[i] for i in t.vertices); u,w=rng.random(),rng.random()
        if u+w>1: u,w=1-u,1-w
        p=a.co*(1-u-w)+b.co*u+c.co*w; n=(a.normal*(1-u-w)+b.normal*u+c.normal*w).normalized(); q=pick(p,n,rng)
        if q: G.setdefault((q[0],near(p)),[]).append((p,n,q))
    for (m,bone),L in G.items():
        vs=[];fs=[]
        for p,n,(_,l,wd,d) in L:
            d=(d-n*d.dot(n)); d=(d.normalized() if d.length>1e-4 else n.orthogonal())+n*.55+V((rng.uniform(-.35,.35),rng.uniform(-.35,.35),rng.uniform(-.2,.2))); d.normalize(); s=d.cross(n); s=s.normalized() if s.length>1e-4 else n.orthogonal().normalized(); k=len(vs); b=p-n*.004
            mid=b+d*l*.55+n*wd*.6; vs+=[b-s*wd,b+s*wd,b+n*wd*1.2,mid-s*wd*.75,mid+s*wd*.75,mid+n*wd*.9,b+d*l-n*l*.22]
            fs+=[(k,k+2,k+5,k+3),(k+2,k+1,k+4,k+5),(k+3,k+5,k+6),(k+5,k+4,k+6),(k+1,k,k+3,k+4),(k+4,k+3,k+6)]
        o=bpy.data.meshes.new('t'); o.from_pydata(vs,[],fs); o.update(); o=bpy.data.objects.new('t',o); bpy.context.scene.collection.objects.link(o); E.add(o,m,bone)

class Tape(Look):                                             # 1. the thing on the old tape: starved, stretched, mouth hanging open
    fur=.0075; rough=.95; tris=12000; lump=2.2
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        f=ell((0,.070,-.34),(.128,.088,.150)); f=U(f,ell((0,.075,-.53),(.082,.066,.120)),.09); f=U(f,ell((0,.070,-.68),(.088,.070,.060)),.06); f=U(f,cap((.02,.085,-.17),(.185,.055,-.225),.050,.050),.07)
        for k in range(6): z=-.285-k*.036; f=U(f,cap((.012,-.012+.006*k,z),(.108-.007*k,.030+.006*k,z-.022),.0085,.0075),.010)          # ribs
        f=U(f,cap((0,.10,-.20),(0,.030,-.075),.056,.052),.06)
        g=ell((0,.030,.055),(.122,.128,.145)); g=U(g,cap((0,.03,.13),(0,.10,.10),.050,.06),.06); g=U(g,ell((0,-.098,-.030),(.066,.056,.046)),.05); g=U(g,cap((.010,-.112,.085),(.090,-.075,.070),.024,.018),.03)
        g=U(g,cap((.080,-.010,-.040),(.048,-.082,-.170),.030,.026),.03); g=U(g,cap((.048,-.084,-.170),(0,-.100,-.178),.026,.027),.03)                 # the jaw hangs far too low
        g=D(g,ell((0,-.115,-.100),(.047,.095,.055)),.018); g=D(g,ell((.050,-.118,.034),(.036,.050,.034)),.014); g=D(g,ell((.014,-.152,-.018),(.010,.020,.009)),.006)
        g=U(g,ell((.128,.040,.045),(.018,.028,.038)),.015); f=U(f,g,.03)
        f=U(f,cap(E.SH,E.EL,.040,.027),.05); f=U(f,ell(E.EL,(.034,.034,.034)),.03); f=U(f,cap(E.EL,E.WR,.030,.026),.03); return hand(E,f,.66,.86,.008,.0145,.03)
    def jaw(s,P): return (P[:,2]<-.105)&(np.abs(P[:,0])<.10)&(P[:,2]>-.215)&(P[:,1]<-.02)
    def paint(s,E,x,y,z):
        ax=np.abs(x); w=wob(x,y,z); w2=wob(x+.2,y,z,2.7); c=base(x,'3b342e'); c=mix(c,'1d1916',w*.8); c=mix(c,'6d6256',sm(.7,1,w2)*.5)
        skin=np.maximum(sm(1.1,.9,np.minimum(ring(ax,z,.045,.035,.060,.052),ring(x,z,0,-.060,.072,.075)))*sm(-.02,-.06,y),sm(.73,.78,ax)); skin=np.maximum(skin,sm(1.05,.8,ring(x,z,0,-.38,.088,.120))*sm(.02,-.01,y)*.7); c=mix(c,'8d8172',skin*(.7+.3*w))
        c=mix(c,'050404',sm(1.12,.86,ring(ax,z,.050,.034,.036,.034))*sm(-.02,-.05,y)); c=mix(c,'070303',sm(1.10,.92,ring(x,z,0,-.100,.050,.058))*sm(.0,-.03,y)); st=sm(-.02,-.06,y)*sm(.040,.018,ax+.012*np.sin(z*70))*sm(-.15,-.19,z)*sm(-.56,-.30,z); c=mix(c,'2a0605',st*.95)
        return c,np.clip(1-.75*skin,0,1)
    def parts(s,E):
        GL,TT=E.smat('ember','f4f6df',.2,5),E.smat('tooth','b8a981',.35)
        for q in(1,-1): E.sph((q*.050,-.083,.032),.0085,GL,'head')
        for k in range(-3,4):
            u=k*.0125; h=E.ray((u,-.6,-.030),(0,1,0)); y0=-.128+u*u*14; E.box((u,y0,-.057),(.0054,.005,.0125-(k%2)*.002),TT,'head'); E.box((u,y0+.034,-.145),(.0052,.005,.0115+(k%2)*.002),TT,'jaw')
        M=E.smat('mat1','1b1714',.95)
        tufts(E,1500,lambda p,n,r:None if abs(p.x)>.72 or(p.y<-.03 and p.z>-.21 and abs(p.x)<.10) else(M,r.uniform(.03,.075),r.uniform(.0022,.0042),V((0,.15,-1)) if abs(p.x)<.24 else V((math.copysign(.5,p.x),0,-1))))

def stretch(s,o,line=None):                                             # hang a drawn-on part between the head and the jaw, the way the skin behind it hangs
    o.vertex_groups.clear(); H,J=o.vertex_groups.new(name='head'),o.vertex_groups.new(name='jaw')
    for v in o.data.vertices: k=s.gape(*v.co) if not line else s.gape(v.co.x,v.co.y,line(v.co.x)); H.add([v.index],1-k,'REPLACE'); J.add([v.index],k,'REPLACE')
class Mouth(Look):                                            # closed: a smile. talking: everything below TOP drops with the jaw
    WIDE=1.
    def jaw(s,P): return np.zeros(len(P),bool)
    def gape(s,x,y,z):
        if abs(x)>=s.MW or y>.02: return 0.
        t=s.TOP(x); f=math.sqrt(1-(x/s.MW)**2); return max(0,min(1,(t-z)/max(1e-5,t-s.LOW(x))))*f*min(1,(.02-y)/.06)*s.WIDE
def sheet(E,rows,mt,bone,lift=.0025,s=None):                         # ink lying flat on the skin: rows of (x,z), dropped onto the front of the body
    vs=[];fs=[];n=len(rows[0]);last=-.12
    for R in rows:
        for u,z in R: h=E.ray((u,-.6,z),(0,1,0)); last=h.y if h else last; vs.append(V((u,last-lift,z)))
    for i in range(len(rows)-1):
        for j in range(n-1): q=i*n+j; fs.append((q,q+n,q+n+1,q+1))
    me=bpy.data.meshes.new('s'); me.from_pydata(vs,[],fs); me.update(); o=bpy.data.objects.new('s',me); bpy.context.scene.collection.objects.link(o)
    if sum(p.normal.y*p.area for p in me.polygons)>0: me.flip_normals()
    E.add(o,mt,bone); s and stretch(s,o)
def oval(c,r,a0=0,a1=1,n=48,R=6): return [[(c[0]+r[0]*i/R*math.cos(-(a0+(a1-a0)*j/n)*math.tau),c[1]+r[1]*i/R*math.sin(-(a0+(a1-a0)*j/n)*math.tau)) for j in range(n+1)] for i in range(R+1)][::-1]
class Toon(Mouth):                                             # 2. the cartoon: rubber hose arms, pie eyes, white gloves, straight off an old film reel
    fur=.0001; rough=.9; tris=15000; lump=0; grid=.0034
    MW=.098; TOP=staticmethod(lambda u:-.040+3.6*u*u); LOW=staticmethod(lambda u:-.040+3.6*u*u-.020*max(0,1-(u/.098)**2)**.6)
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        f=ell((0,.045,-.35),(.150,.118,.130)); f=U(f,ell((0,.030,-.53),(.178,.152,.160)),.10); f=U(f,cap((0,.045,-.25),(0,.035,-.04),.058,.058),.04); f=U(f,ell((.092,-.035,-.695),(.074,.112,.052)),.006)
        g=ell((0,.025,.062),(.168,.142,.160)); g=U(g,ell((0,.005,-.030),(.160,.132,.088)),.09); g=U(g,ell((.192,.035,.060),(.056,.022,.060)),.006)
        for a,b,r in(((0,.03,.20),(-.045,.0,.246),.022),((0,.03,.20),(.006,.01,.258),.022),((0,.04,.20),(.054,.02,.242),.020)): g=U(g,cap(a,b,r,.007),.010)
        f=U(f,g,.012); f=U(f,cap((.06,.045,-.262),E.SH,.050,.040),.05); f=U(f,cap(E.SH,E.EL,.038,.036),.02); f=U(f,cap(E.EL,(.70,.03,-.25),.036,.036),.01)
        f=U(f,ell((.716,.03,-.25),(.026,.074,.074)),.004); f=U(f,ell((.795,.02,-.25),(.086,.082,.056)),.004)
        for F in E.FING+[E.THUMB]: f=U(f,cap(F[0],F[1],.034,.034),.012); f=U(f,cap(F[1],F[2],.034,.031),.01)
        return f
    def paint(s,E,x,y,z):
        ax=np.abs(x); h=lambda a,b,q:sm(a,b,q); c=base(x,'ff7417'); SK='ffe6bd'
        face=h(1.012,.992,np.minimum(ring(ax,z,.058,.074,.074,.092),ring(x,z,0,-.030,.148,.082)))*h(.0,-.006,y)*(ax<.150); belly=h(1.012,.992,ring(x,z,0,-.515,.118,.132))*h(.0,-.006,y); ear=h(1.03,.98,ring(ax,z,.198,.062,.034,.038))*h(.034,.030,y)*(ax>.166); sole=h(1.02,.98,ring(ax,z,.092,-.695,.050,.034))*h(-.11,-.116,y)
        for m in(belly,ear,face,sole): c=mix(c,SK,m)
        c=mix(c,'ffffff',h(.694,.697,ax)); c=mix(c,'ffa58c',h(1.03,.97,np.sqrt(((ax-.116)/.019)**2+((z-.020)/.013)**2))*face)
        return c,np.zeros(len(x))
    def parts(s,E):
        MO,TG,IK=E.smat('mouth','5c0f1e',.7),E.smat('tongue','ff5468',.7),E.smat('ink','0d0b0b',.6)
        for q in(1,-1): sheet(E,oval((q*.050,.074),(.030,.056),-.055,.795),E.PU,'head',.0028)      # pie eyes, both slices the same way round
        for q in(1,-1): sheet(E,[[(q*u+0,.150+.014*math.sin((u-.024)/.058*math.pi)+w) for u in np.linspace(.024,.082,10)][::q] for w in(.0045,-.0045)],IK,'head',.0030)
        US=np.linspace(-.098,.098,45); band=lambda us,p,q:[[(u,s.TOP(u)+(s.LOW(u)-s.TOP(u))*k) for u in us] for k in np.linspace(p,q,6)]
        sheet(E,band(US,0,1),IK,'head',.0036,s)
        sheet(E,band(US*.965,.12,.90),MO,'head',.0048,s)      # ink outside, dark red inside, not a tooth in there
        sheet(E,[[(u,s.TOP(u)+(s.LOW(u)-s.TOP(u))*(.90-(1-k)*.46*math.sqrt(max(0,1-(u/.052)**2)))) for u in np.linspace(-.052,.052,25)] for k in np.linspace(0,1,5)],TG,'head',.0060,s)
        for q in(1,-1): sheet(E,[[(q*(.100+.010*math.cos(t)*r)-q*.004,s.TOP(.098)+.013*math.sin(t)*r) for t in np.linspace(-1.35,1.35,12)][::-q] for r in(1.0,.55)],IK,'head',.0030)
        for q in(1,-1):
            for yy in(-.018,.008,.034):                       # the three lines on the back of a glove
                L=[E.ray((q*xx,yy+(yy-.008)*(xx-.765)*3,.2),(0,0,-1)) for xx in np.linspace(.765,.812,5)]; L=[p+V((0,0,.001)) for p in L if p]; len(L)>2 and E.wire(L,.0034,IK,'handL' if q>0 else 'handR')

class Real(Look):                                             # 3. a real silverback that has been through something
    fur=.0060; rough=.62; tris=16000; lump=1.4
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        f=ell((0,.085,-.36),(.215,.150,.185)); f=U(f,ell((0,.050,-.585),(.170,.150,.140)),.12); f=U(f,ell((.200,.060,-.235),(.100,.098,.100)),.07); f=U(f,cap((0,.11,-.06),(.15,.09,-.18),.095,.085),.08); f=U(f,ell((.075,-.020,-.330),(.105,.046,.080)),.05)
        g=ell((0,.035,.035),(.128,.138,.122)); g=U(g,cap((0,.015,.120),(0,.115,.095),.052,.078),.07); g=U(g,cap((0,-.110,.062),(.088,-.078,.050),.026,.022),.022)                    # crest and brow
        g=U(g,ell((0,-.110,-.050),(.074,.056,.050)),.05); g=U(g,ell((0,-.098,-.100),(.066,.056,.034)),.03); g=U(g,ell((.092,-.030,-.045),(.052,.060,.056)),.05)
        g=U(g,cap((0,-.125,.040),(0,-.152,-.012),.017,.022),.02); g=U(g,ell((.027,-.158,-.020),(.025,.018,.018)),.012); g=D(g,ell((.024,-.176,-.024),(.0125,.016,.0085)),.006)
        g=D(g,ell((.045,-.128,.026),(.026,.026,.017)),.012); g=U(g,ell((.045,-.104,.0085),(.029,.018,.0095)),.008); g=U(g,ell((.045,-.110,.0405),(.031,.021,.0100)),.008); g=D(g,ell((0,-.160,-.082),(.068,.050,.0065)),.007); g=D(g,ell((0,-.172,-.050),(.004,.010,.016)),.008)
        g=U(g,ell((.132,.045,.010),(.014,.024,.028)),.012); g=D(g,ell((.146,.034,.010),(.009,.014,.017)),.006); f=U(f,g,.05)
        f=U(f,cap(E.SH,E.EL,.078,.060),.05); f=U(f,ell((.355,.030,-.240),(.080,.055,.066)),.04); f=U(f,cap(E.EL,E.WR,.062,.050),.04); f=U(f,ell((.575,.045,-.245),(.095,.070,.072)),.04); f=hand(E,f,1.18,1.18,.010,.0225)
        for F in E.FING: f=U(f,ell(F[1],(.029,.029,.030)),.012)
        return f
    def jaw(s,P): return (P[:,2]<-.083)&(np.abs(P[:,0])<.080)&(P[:,2]>-.150)&(P[:,1]<-.03)
    def paint(s,E,x,y,z):
        ax=np.abs(x); w=wob(x,y,z); w2=wob(x+.4,y,z,3.1); c=base(x,'16130f'); c=mix(c,'2c2621',w*.6); c=mix(c,'56524d',sm(.05,.14,y)*sm(-.19,-.28,z)*sm(.25,.18,ax)*(.55+.45*w2))
        skin=sm(1.06,.92,np.minimum(ring(ax,z,.044,.030,.066,.042),ring(x,z,0,-.065,.088,.070)))*sm(-.02,-.06,y); chest=sm(1.05,.88,ring(x,z,0,-.345,.150,.085))*sm(.01,-.05,y); hnd=sm(.72,.76,ax)
        for m in(skin,chest,hnd): c=mix(c,'2f2928',m)
        c=mix(c,'4b3d3a',np.maximum(skin,hnd)*sm(.5,1,w2)*.6); c=mix(c,'553a38',sm(1.2,.6,ring(x,z,0,-.082,.068,.022))*skin*.8); c=mix(c,'0a0505',sm(1.1,.8,ring(x,z,0,-.082,.068,.0075))*sm(-.10,-.12,y))
        for x0,k,l in((-.045,.35,.075),(-.064,.35,.055),(-.027,.35,.06)): d=np.abs(x-x0-k*(z-.02)); t=sm(l+.01,l-.01,np.abs(z-.02))*sm(-.02,-.05,y); c=mix(c,'5a0d0c',sm(.0085,.003,d)*t); c=mix(c,'b3372c',sm(.0035,.001,d)*t)
        b=ring(x-.12,z,0,-.52,.060,.075)+.12*np.sin(np.arctan2(z+.52,x-.12)*7); o=sm(.02,-.02,y); c=mix(c,'3a0504',sm(1.35,.95,b)*o); c=mix(c,'8a1612',sm(1.,.8,b)*o*(.5+.5*w2)); c=mix(c,'d9c7a4',o*sm(.7,.6,b)*sm(.007,.003,np.abs(((z+.52)*24)%1-.5)/24)*.9)
        c=mix(c,'3a0605',sm(.4,1,wob(x,y,z,1.7))*sm(-.03,-.08,y)*sm(-.50,-.12,z)*sm(.10,.03,ax)*.8); return c,np.clip(1-.85*np.maximum(np.maximum(skin,chest),hnd)-sm(1.3,1,b)*o,0,1)
    def parts(s,E):
        SC,IR,TU=E.smat('eye','2a1712',.05),E.smat('iris','7a3f10',.06),E.smat('tooth','d8c48e',.25); BL,GR=E.smat('hair1','14110e',.5),E.smat('hair2','55524d',.7)
        for q in(1,-1): e=V((q*.045,-.1015,.0245)); E.sph(e,.0195,SC,'head'); E.sph(e+V((-q*.001,-.0085,0)),.0126,IR,'head'); E.sph(e+V((-q*.001,-.0163,0)),.0062,E.PU,'head')
        for q in(1,-1): h=E.ray((q*.038,-.6,-.071),(0,1,0)); h and E.spike(h+V((0,.012,.006)),h+V((q*.002,.000,-.024)),.0060,TU,'head')
        def pick(p,n,r):
            a=abs(p.x)
            if a>.725 or (p.y<-.045 and p.z>-.125 and a<.098) or (p.y<-.02 and -.41<p.z<-.285 and a<.135) or (abs(p.x-.12)<.06 and abs(p.z+.52)<.075 and p.y<0): return None
            g=p.y>.08 and p.z<-.20 and a<.22 and r.random()<.75; d=V((0,.5,-.6)) if p.z>-.10 else V((0,.1,-1)) if a<.24 else V((math.copysign(1.,p.x)*(1 if a<.475 else .35),0,-.9)); return (GR if g else BL,r.uniform(.026,.046)*(1.5 if .30<a<.70 else 1),r.uniform(.0030,.0052),d)
        tufts(E,6500,pick)

FELT=dict(sock='9c6236',sock2='d9a066',cream='f4e6cb',red='cf4a43',teal='4f9a94',navy='46598a',mustard='e8b548',pink='eda3a4')
class Craft(Mouth):                                            # 4. a sock monkey, made by somebody who loves you
    fur=.0014; rough=.95; tris=14000; lump=1.4; weave=1250
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap; Y=E.Y
        f=ell((0,.040,-.51),(.182,.145,.185)); f=U(f,ell((0,.045,-.32),(.155,.110,.115)),.09); f=U(f,ell((.095,-.030,-.700),(.070,.095,.060)),.012); f=U(f,cap((0,.045,-.25),(0,.035,-.05),.088,.088),.03)
        g=ell((0,.030,.055),(.178,.138,.150)); g=U(g,ell((.060,-.035,-.030),(.095,.090,.080)),.05); g=U(g,ell((0,-.090,-.040),(.098,.066,.062)),.014); g=U(g,ell((.192,.040,.045),(.054,.024,.058)),.008); g=D(g,ell((.198,.010,.045),(.032,.014,.036)),.008); f=U(f,g,.018)
        f=U(f,ell((.195,.040,-.245),(.074,.068,.076)),.03); f=U(f,cap(E.SH,(.470,.05,-.248),.060,.062),.012); f=U(f,cap((.495,.055,-.25),(.715,.03,-.25),.063,.066),.008); f=U(f,ell((.800,.02,-.25),(.082,.076,.050)),.010)
        for F in E.FING+[E.THUMB]: f=U(f,cap(F[0],F[1],.031,.032),.010); f=U(f,cap(F[1],tuple(np.array(F[2])*.75+np.array(F[1])*.25),.032,.030),.01)
        f=f-.0050*np.exp(-((Y-.040)/.0050)**2)*(E.AX>.05); q=np.sqrt(E.X**2+((Y-.030)*1.05)**2); return U(f,np.sqrt((q-.094)**2+((E.Z+.158+.25*(Y-.03))*.85)**2)-.034,.004)          # and it has a scarf
    WIDE=.72; MW=.066; TOP=staticmethod(lambda u:-.064+4.*u*u); LOW=staticmethod(lambda u:-.064+4.*u*u-.007*math.sqrt(max(0,1-(u/.066)**2)))
    def paint(s,E,x,y,z):
        ax=np.abs(x); F=FELT; fr=y<.040; c=base(x,F['sock']); c=mix(c,F['sock2'],sm(.35,.75,.5+.5*np.sin(x*420+3*np.sin(z*300))*np.sin(z*380+2*np.sin(x*260+y*310)))*.55)     # heather knit
        def put(m,h): nonlocal c; c=mix(c,F.get(h,h),m*1.)
        a=np.arctan2(y-.045,z+.25)/math.tau
        put((x>.215)&(x<.480)&(z<-.12),'navy'); st=(x>.480)&(x<.725); put(st,'cream'); put(st&(((x*24.5)%1)<.5),'red'); td=(x<-.480)&(x>-.725); put(td,'teal'); row=np.floor(x*21); put(td&(np.hypot(((x*21)%1)-.5,(((a*8+.5*(row%2))%1)-.5)*1.05)<.27),'cream')
        put(x>.725,'pink'); put(x<-.725,'cream')
        put(sm(1.02,.98,ring(x,z,0,-.52,.120,.135))*fr,'cream'); put(sm(1.03,.98,np.sqrt((x/.102)**2+((z+.040)/.066)**2))*sm(-.055,-.062,y),'cream'); put(sm(1.05,.96,ring(ax,z,.196,.045,.036,.040))*(ax>.160)*(y<.030),'pink'); put(sm(1.05,.96,ring(ax,z,.095,-.700,.048,.044))*sm(-.09,-.10,y),'cream')
        put(sm(.024,.014,np.hypot(ax-.082,(z+.030)*1.1))*sm(-.06,-.08,y)*.75,'f0948c')
        q=np.sqrt(x**2+((y-.030)*1.05)**2); sc=np.sqrt((q-.094)**2+((z+.158+.25*(y-.03))*.85)**2)<.0368; an=np.arctan2(x,.03-y)/math.tau; put(sc,'red'); put(sc&(((an*13+.25)%1)<.32),'cream')
        hu=(x-.060)/.034; hv=(z+.505)/.034; put(((hu*hu+hv*hv-1)**3-hu*hu*hv**3<0)&fr&(ax<.12),'red')                        # a heart where it was mended
        return c,np.zeros(len(x))
    def parts(s,E):
        W,BK,YA,YB,NO,RD,CR=E.smat('eye','fffdf6',.7),E.smat('button','4a2413',.16),E.smat('yarn','cf4a43',.9),E.smat('yarn2','3a2219',.9),E.smat('nose','3a2219',.5),E.smat('scarf','cf4a43',.95),E.smat('scarf2','f4e6cb',.95)
        for q in(1,-1):                                       # felt whites with shiny toy eyes on top, both looking at you
            u,z0=q*.058,.056; h=E.ray((u,-.6,z0),(0,1,0)); d=V((q*.26,-1,.10)).normalized(); r=d.to_track_quat('Z','Y'); e=h+d*.002; E.disc(e,.0455,.012,W,'head',r)
            p=e+d*.009+V((-q*.003,0,-.001)); E.disc(p,.0315,.009,BK,'head',r); E.torus(p+d*.0040,.0275,.0048,BK,'head',r)          # a real button: rim, four holes, sewn on with thread
            for a in(-1,1):
                for b in(-1,1): E.disc(p+d*.0046+r@V((a*.0078,b*.0078,0)),.0040,.0012,E.PU,'head',r)
                E.wire([p+d*.0040+r@V((a*.0078,-.0078,0)),p+d*.0075+r@V((a*.0078,-.005,0)),p+d*.0075+r@V((a*.0078,.005,0)),p+d*.0040+r@V((a*.0078,.0078,0))],.0026,CR,'head')
            for k in range(12): a=k/12*math.tau; o=r@V((math.cos(a),math.sin(a),0)); E.wire([e+o*.040+d*.0065,e+o*.0455+d*.0066,e+o*.0505+d*.001],.0016,YB,'head')
        def on(u,z,k=.002): h=E.ray((u,-.6,z),(0,1,0)); return h and h+V((0,-k,0))
        US=np.linspace(-.0655,.0655,31); at=lambda k:[[(u,s.TOP(u)+(s.LOW(u)-s.TOP(u))*q) for u in US] for q in k]
        sheet(E,at(np.linspace(0,1,6)),E.smat('mouth','7a1a22',.95),'head',.0022,s); sheet(E,[[(u,s.TOP(u)+(s.LOW(u)-s.TOP(u))*(.94-(1-k)*.42*math.sqrt(max(0,1-(u/.034)**2)))) for u in np.linspace(-.034,.034,17)] for k in np.linspace(0,1,5)],E.smat('tongue','ee7f86',.95),'head',.0034,s)     # felt mouth, felt tongue
        for f in(s.TOP,s.LOW): L=[on(u,f(u),.003) for u in US]; E.wire([p for p in L if p],.0030,YB,'head'); stretch(s,bpy.context.object,f)       # one line of thread: a smile. it opens when you talk
        for q in(1,-1): L=[on(q*(.058+.008*math.sin(t)),-.0505+.008*t) for t in(-1.2,-.4,.4,1.2)]; E.wire([p for p in L if p],.0034,YB,'head')
        E.sph(on(0,-.012,.001),.0190,NO,'head',(1.25,.62,.80)); E.wire([on(0,-.022),on(0,-.040),on(0,-.062)],.0026,YB,'head')
        rng=random.Random(4)
        for k in range(34):                                   # yarn hair
            a=rng.uniform(0,math.tau); r=rng.uniform(0,.034); b=V((math.cos(a)*r,.030+math.sin(a)*r*.7,.192)); t=V((math.cos(a)*rng.uniform(.02,.055),math.sin(a)*rng.uniform(.02,.05),rng.uniform(.035,.070))); P=[b+t*q+V((0,0,.040*q*(1-q)*2-.020*max(0,q-.8)*5)) for q in(0,.2,.4,.6,.8,1.,1.15)]; E.wire(P,.0056,YA,'head')
        for j in range(9): h=E.ray((-.052-.002*j,-.6,-.200-j*.0165),(0,1,0)); h and E.box(h+V((0,-.004,0)),(.026,.0085,.0084),CR if j%3==1 else RD,'spine')       # the loose end of the scarf
        for j in range(6): h=E.ray((-.090+j*.0086,-.6,-.338),(0,1,0)); h and E.wire([h+V((0,-.006,.006)),h+V((0,-.009,-.020))],.0030,CR if j%2 else RD,'spine')
        def st(x,z,al,ac,b='spine',L=.010): h=E.ray((x,-.6,z),(0,1,0)); h and E.stitch(h,al,ac,(0,-1,0),L,b)
        for k in range(26): a=k/26*math.tau; n=V((math.cos(a),0,math.sin(a))); st(.120*math.cos(a),-.52+.135*math.sin(a),n,V((-n.z,0,n.x)))
        for k in range(22): a=k/22*math.tau; n=V((math.cos(a),0,math.sin(a))); st(.102*math.cos(a),-.040+.066*math.sin(a),n,V((-n.z,0,n.x)),'head',.008)
        for x0,b in((.215,'upperL'),(.500,'foreL'),(.700,'foreL'),(-.500,'foreR'),(-.700,'foreR')):
            for i in range(13):
                a=i/13*math.tau; n=V((0,math.cos(a),math.sin(a))); h=E.ray(V((x0,.045,-.25))+n*.2,-n); h and E.stitch(h,n,(1,0,0),n,.012,b)
class Hippo(Mouth):                                            # the one who made the game: a fleece puppet of a hippo, all snout, with ping-pong ball eyes
    fur=.0052; rough=1.; tris=15000; lump=1.; grid=.0040
    MW=.150; TOP=staticmethod(lambda u:-.058+1.7*u*u); LOW=staticmethod(lambda u:-.058+1.7*u*u-.007*max(0,1-(u/.150)**2)**.6)
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        f=ell((0,.040,-.50),(.232,.190,.205)); f=U(f,ell((0,.055,-.30),(.195,.145,.135)),.10); f=U(f,ell((.110,-.030,-.700),(.084,.100,.060)),.02); f=U(f,ell((0,.070,-.150),(.150,.120,.110)),.08)          # no neck to speak of
        g=ell((0,.050,.075),(.134,.140,.112)); g=U(g,ell((0,-.020,.020),(.128,.120,.100)),.06); g=U(g,ell((0,-.105,-.030),(.150,.098,.076)),.06); g=U(g,ell((.088,-.120,-.020),(.082,.080,.076)),.035); g=U(g,ell((0,-.080,-.082),(.135,.092,.042)),.03)          # the snout is wider than the head
        g=U(g,ell((.074,-.150,.044),(.034,.032,.024)),.030); g=D(g,ell((.076,-.176,.064),(.0125,.020,.0085)),.008)
        g=U(g,cap((.095,.055,.130),(.128,.055,.170),.024,.020),.014); g=U(g,ell((.142,.052,.186),(.034,.021,.036)),.010); g=D(g,ell((.144,.030,.190),(.020,.012,.023)),.008); f=U(f,g,.05)
        f=U(f,ell((.205,.045,-.240),(.092,.088,.090)),.07); f=U(f,cap(E.SH,E.EL,.078,.070),.05); f=U(f,cap(E.EL,(.725,.03,-.25),.070,.070),.04); f=U(f,ell((.800,.02,-.25),(.086,.082,.056)),.02)
        for F in E.FING+[E.THUMB]: f=U(f,cap(F[0],F[1],.036,.036),.016); f=U(f,cap(F[1],tuple(np.array(F[2])*.7+np.array(F[1])*.3),.036,.034),.012)
        return f
    def paint(s,E,x,y,z):
        ax=np.abs(x); w=wob(x,y,z); w2=wob(x+.3,y,z,2.6); c=base(x,'84707f'); c=mix(c,'665462',sm(.0,.16,y)*.7); c=mix(c,'97838f',sm(.4,1,w)*.4); c=mix(c,'6d5a68',sm(.55,1,w2)*.35); PK='d99c98'
        soft=sm(1.15,.62,ring(x,z,0,-.53,.165,.180))*sm(.02,-.06,y); snout=sm(-.030,-.105,z)*sm(-.02,-.10,y)*(z>-.17); lip=sm(1.25,.75,ring(ax,z,.080,-.040,.085,.060))*sm(-.13,-.18,y)*.55; ear=sm(1.1,.85,ring(ax,z,.144,.190,.021,.024))*sm(.052,.044,y); eye=sm(1.35,.9,ring(ax,z,.058,.112,.05,.055))*0
        for m in(soft*.85,snout*.9,lip,ear,eye): c=mix(c,PK,m)
        c=mix(c,'3a2b34',sm(1.2,.9,ring(ax,z,.076,.062,.0125,.0085))*sm(-.13,-.15,y)); c=mix(c,PK,sm(.700,.725,ax)*sm(-.246,-.264,z)*.9)
        seam=sm(.0022,.0008,ax)*(z>-.02)*sm(.0,.02,z)+sm(.0022,.0008,np.abs(ax-.700))*.8; c=mix(c,'5a4756',np.clip(seam,0,1)*.7)          # sewn together
        return c,np.ones(len(x))*.55
    def parts(s,E):
        W,IR,NA,MO,TG,LI=E.smat('eye','d9d0ce',.55),E.smat('iris','120608',.60),E.smat('nail','efe0c8',.40),E.smat('mouth','6b1f30',.6),E.smat('tongue','e0808a',.5),E.smat('ink','3a2730',.7)
        for q in(1,-1):
            e=V((q*.0525,-.052,.172)); R=.0520; E.sph(e,R,W,'head'); patch(E,e,(R,R,R),(-q*.07*R,-.27*R),(.525*R,.525*R),.0012,IR,'head')          # two balls on top of the head, a flat black dot on each, low and a little inward
        US=np.linspace(-.150,.150,53); band=lambda us,p,q:[[(u,s.TOP(u)+(s.LOW(u)-s.TOP(u))*k) for u in us] for k in np.linspace(p,q,6)]
        sheet(E,band(US,0,1),LI,'head',.0026,s); sheet(E,band(US*.97,.12,.94),MO,'head',.0036,s)
        sheet(E,[[(u,s.TOP(u)+(s.LOW(u)-s.TOP(u))*(.94-(1-k)*.45*math.sqrt(max(0,1-(u/.085)**2)))) for u in np.linspace(-.085,.085,25)] for k in np.linspace(0,1,5)],TG,'head',.0048,s)
        for q in(1,-1):
            h=E.ray((q*.098,-.6,s.LOW(.098)-.002),(0,1,0)); E.sph(h+V((0,.001,.004)),.0115,NA,'jaw',(1,.8,1.5))
            S='L' if q>0 else 'R'
            for i,F in enumerate(E.FING): p=np.array(F[2])*.7+np.array(F[1])*.3; E.sph(V((q*(p[0]+.022),p[1],p[2]+.014)),.018,NA,f'f{i}b{S}',(1.0,1.1,.75))
            for k in(-1,0,1): h=E.ray((q*(.110+k*.044),-.6,-.735),(0,1,0)); h and E.sph(h+V((0,.004,0)),.0165,NA,'spine',(1.05,.6,.85))
class Pygmy(Mouth):                                            # a baby pygmy hippo: wet, round, mostly head
    fur=.0006; rough=.24; tris=14000; lump=.6; grid=.0038
    MW=.098; TOP=staticmethod(lambda u:-.050+3.4*u*u); LOW=staticmethod(lambda u:-.050+3.4*u*u-.014*max(0,1-(u/.098)**2)**.6)
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        f=ell((0,.040,-.400),(.200,.172,.170)); f=U(f,ell((0,.050,-.250),(.160,.125,.105)),.10); f=U(f,ell((0,.050,-.140),(.140,.115,.090)),.07); f=U(f,ell((.098,-.045,-.545),(.072,.092,.054)),.012)          # a short little barrel
        g=ell((0,.040,.070),(.186,.170,.158)); g=U(g,ell((.075,-.050,-.030),(.090,.092,.076)),.05); g=U(g,ell((0,-.110,-.028),(.104,.082,.068)),.04)          # big round head, puffy cheeks, small snout
        g=U(g,ell((.034,-.180,.012),(.018,.014,.013)),.012); g=D(g,ell((.036,-.198,.014),(.0085,.012,.0065)),.003)
        g=U(g,ell((.150,.045,.196),(.032,.020,.034)),.014); g=D(g,ell((.152,.025,.200),(.019,.012,.021)),.006); f=U(f,g,.03)
        f=U(f,ell((.190,.045,-.235),(.080,.076,.076)),.05); f=U(f,cap(E.SH,E.EL,.066,.060),.03); f=U(f,cap(E.EL,(.725,.03,-.25),.060,.064),.03); f=U(f,ell((.800,.02,-.25),(.084,.080,.056)),.010)
        for F in E.FING+[E.THUMB]: f=U(f,cap(F[0],F[1],.034,.034),.014); f=U(f,cap(F[1],tuple(np.array(F[2])*.7+np.array(F[1])*.3),.034,.032),.01)
        return f
    def paint(s,E,x,y,z):
        ax=np.abs(x); w=wob(x,y,z); c=base(x,'5b5166'); c=mix(c,'453c50',sm(.0,.16,y)*.7); c=mix(c,'6d6279',sm(.4,1,w)*.35); PK='e0a0a4'
        belly=sm(1.10,.70,ring(x,z,0,-.42,.135,.140))*sm(.0,-.05,y); chin=sm(-.028,-.075,z)*sm(-.05,-.10,y)*(z>-.15); ear=sm(1.08,.9,ring(ax,z,.152,.200,.020,.022))*sm(.047,.039,y); cheek=sm(1.2,.5,np.sqrt(((ax-.118)/.036)**2+((z+.004)/.026)**2))*sm(-.02,-.06,y); sole=sm(1.05,.9,ring(ax,z,.098,-.545,.044,.034))*sm(-.10,-.115,y)
        for m in(belly*.9,chin*.85,ear,sole): c=mix(c,PK,m)
        c=mix(c,'ea8795',cheek*.75); c=mix(c,'2a222f',sm(1.15,.9,ring(ax,z,.036,.014,.0085,.0065))*sm(-.16,-.175,y)); c=mix(c,PK,sm(.700,.725,ax)*sm(-.246,-.264,z)*.9)
        return c,np.zeros(len(x))
    def parts(s,E):
        W,IR,NA,MO,TG,LI=E.smat('eye','fffaf4',.12),E.smat('iris','2b1712',.05),E.smat('nail','efe0c8',.35),E.smat('mouth','7a2036',.6),E.smat('tongue','f0808f',.5),E.smat('ink','2a222f',.7)
        for q in(1,-1):                                       # big wet baby eyes
            e=V((q*.078,-.104,.074)); R=.0400; E.sph(e,R,W,'head'); d=V((q*.10,-1,.02)).normalized(); E.sph(e+d*.0130,.0320,IR,'head',(1,1,1.08)); E.sph(e+d*.0400+V((-.008,0,.013)),.0085,E.CL,'head',(1,.6,1)); E.sph(e+d*.0400+V((.009,.001,-.011)),.0040,E.CL,'head',(1,.6,1))
        US=np.linspace(-.098,.098,45); band=lambda us,p,q:[[(u,s.TOP(u)+(s.LOW(u)-s.TOP(u))*k) for u in us] for k in np.linspace(p,q,6)]
        sheet(E,band(US,0,1),LI,'head',.0026,s); sheet(E,band(US*.97,.12,.92),MO,'head',.0036,s)
        sheet(E,[[(u,s.TOP(u)+(s.LOW(u)-s.TOP(u))*(.92-(1-k)*.5*math.sqrt(max(0,1-(u/.052)**2)))) for u in np.linspace(-.052,.052,25)] for k in np.linspace(0,1,5)],TG,'head',.0048,s)
        for q in(1,-1):
            S='L' if q>0 else 'R'
            for i,F in enumerate(E.FING): p=np.array(F[2])*.7+np.array(F[1])*.3; E.sph(V((q*(p[0]+.022),p[1],p[2]+.013)),.0165,NA,f'f{i}b{S}',(1.0,1.1,.75))
            for k in(-1,0,1): h=E.ray((q*(.098+k*.038),-.6,-.580),(0,1,0)); h and E.sph(h+V((0,.004,0)),.0145,NA,'spine',(1.05,.6,.85))
class Marshal(Mouth):                                          # drawn by a friend: blue, light face, eyes looking in, orange overalls. Nothing that is not in the drawing
    fur=.0035; rough=.9; tris=13000; lump=.5; grid=.0038
    MW=.074; TOP=staticmethod(lambda u:-.066+.10*u); LOW=staticmethod(lambda u:-.080+.10*u)
    def shape(s,E):
        U,D,ell,cap=E.U,E.D,E.ell,E.cap
        f=ell((0,.05,-.34),(.165,.125,.14)); f=U(f,ell((0,.03,-.50),(.180,.150,.165)),.12); f=U(f,ell((0,.035,-.64),(.165,.135,.105)),.10); f=U(f,cap((.02,.05,-.16),(.16,.045,-.235),.080,.068),.09); f=U(f,cap((0,.04,-.24),(0,.025,-.06),.095,.105),.07)
        t=f-.013; a=np.maximum(np.maximum(.066-E.AX,E.AX-.158),np.maximum(E.Z+.10,-.72-E.Z)); f=U(f,np.maximum(t,a),.006)
        g=ell((0,.025,.050),(.172,.150,.165)); g=U(g,ell((0,-.045,-.010),(.125,.100,.110)),.06); g=U(g,ell((0,-.055,-.075),(.085,.080,.055)),.05); f=U(f,g,.045)
        f=U(f,ell((.188,.035,.030),(.050,.024,.066)),.012); f=D(f,ell((.196,.008,.030),(.030,.012,.045)),.010)
        f=U(f,ell((.205,.04,-.235),(.070,.068,.070)),.05); f=U(f,cap(E.SH,E.EL,.056,.050),.05); f=U(f,cap(E.EL,E.WR,.050,.044),.04); return hand(E,f,1.12,1.05)
    def paint(s,E,x,y,z):
        ax=np.abs(x); w=wob(x,y,z); c=mix(base(x,'2b54cf'),'3f6be6',w*.45); SK='f3e3dc'; IK='100d12'
        rf=np.minimum(ring(ax,z,.052,.058,.082,.074),np.sqrt((x/np.clip(.128+.62*(z+.03),.05,.14))**2+((z+.030)/.088)**2)); rf=np.minimum(rf,ring(x,z,0,-.062,.070,.052)); on=sm(.02,-.02,y); face=sm(1.03,.98,rf)*on; c=mix(c,IK,sm(1.15,1.09,rf)*on*(ax<.17)); c=mix(c,SK,face)
        er=ring(ax,z,.196,.030,.036,.052); ea=(ax>.172)*(z>-.07)*(z<.13); c=mix(c,IK,ea*1.); c=mix(c,SK,ea*sm(1.12,1.04,er)); hnd=sm(.716,.724,ax); c=mix(c,IK,sm(.704,.710,ax)); c=mix(c,SK,hnd)
        inn=(z<-.12)*(z>-.73)*(ax<.170); ed=sm(.060,.064,ax)*sm(.166,.162,ax); c=mix(c,IK,inn*ed); c=mix(c,'ee9a2e',(z<-.12)*(z>-.72)*sm(.071,.075,ax)*sm(.155,.151,ax))
        return c,np.clip(1-face-hnd-inn*ed-ea,0,1)
    def parts(s,E):
        WH,IK=E.smat('eye','ffffff',.25),E.smat('ink','0d0b0b',.6)
        for q in(1,-1):                                       # big round eyes, both looking in
            e=V((q*.057,0,.062)); h=E.ray((e.x,-.6,e.z),(0,1,0)); e=V((e.x,h.y+.026,e.z)); E.sph(e,.0540,WH,'head'); d=V((-q*.42,-1,-.10 if q<0 else .12)).normalized(); E.sph(e+d*.0300,.0305,E.PU,'head')
            r=V((0,-1,0)).to_track_quat('Z','Y'); E.torus(e+V((0,-.020,0)),.0512,.0055,IK,'head',r)
            n=E.ray((q*.022,-.6,-.022),(0,1,0)); E.sph(n+V((0,.002,0)),.0072,IK,'head')
        US=np.linspace(-.074,.074,31); sheet(E,[[(u,s.TOP(u)+(s.LOW(u)-s.TOP(u))*k) for u in US] for k in np.linspace(0,1,6)],IK,'head',.0036,s)
STYLES=dict(marshal=Marshal,tape=Tape,toon=Toon,real=Real,craft=Craft,hippo=Hippo,pygmy=Pygmy)
