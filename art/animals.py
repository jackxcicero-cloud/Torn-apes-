"""The animals a parasite turns into when it gets three doses of one kind of DNA. Every animal is a body, a head, a jaw and legs, so a tiger can wear the head of a crocodile.
Sculpted like the parasites (art/parasite.py). usage: python animals.py OUTDIR [NAME...]   Blender space: looks along -Y, feet at z=0, about 1.5 long"""
import sys,os,json
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'parasite.py')).read(); exec(src[:src.index('# ---------- six bodies')])
ONLY=sys.argv[2:]; SPEC={}; N=lambda P,f:.5+.5*np.sin(P[:,0]*f+np.sin(P[:,1]*f*.7)*1.7)*np.sin(P[:,1]*f*1.1+np.sin(P[:,2]*f)*1.4)
def rgb(h): return np.array([((h>>s)&255)/255 for s in(16,8,0)])**2.2
def mix(a,b,t): t=np.clip(t,0,1)[:,None]; return a*(1-t)+b*t
def st(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def e(x,y,z,rx,ry=None,rz=None): return ('e',(x,y,z),(rx,ry or rx,rz or rx))
def c(a,b,ra,rb=None): return ('c',a,b,ra,ra if rb is None else rb)
def two(*L): return [q for p in L for q in(p,(p[0],(-p[1][0],)+tuple(p[1][1:]),p[2] if p[0]=='e' else (-p[2][0],)+tuple(p[2][1:]))+p[3:])]
def sculpt(prims,paint,tris,k=.05,cuts=(),h=None,m='beast',lump=0,ls=.03):
    B=[]
    for p in prims: B+=[np.array(p[1])-p[2],np.array(p[1])+p[2]] if p[0]=='e' else [np.minimum(p[1],p[2])-max(p[3:]),np.maximum(p[1],p[2])+max(p[3:])]
    lo,hi=np.min(B,0)-.05,np.max(B,0)+.05; h=h or max(.0075,((hi-lo).prod()/9e5)**(1/3)); f=F(lo,hi,h)
    for p in prims: f.add(f.ell(p[1],p[2]) if p[0]=='e' else f.cap(p[1],p[2],p[3],p[4]),k)
    if lump: f.lumps(lump,ls)
    for p in cuts: f.cut(f.ell(p[1],p[2]) if p[0]=='e' else f.cap(p[1],p[2],p[3],p[4]),.02)
    o=f.done('a',m,tris); me=o.data; P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); a=me.color_attributes['Color']; C_=np.empty(len(P)*4,np.float32); a.data.foreach_get('color',C_); C_=C_.reshape(-1,4); C_[:,:3]*=paint(P); a.data.foreach_set('color',C_.ravel()); return o
def solid(col): q=rgb(col); return lambda P:np.tile(q,(len(P),1))
def tint(o,col): a=o.data.color_attributes['Color']; n=len(o.data.vertices); a.data.foreach_set('color',np.tile(np.append(rgb(col),1.),(n,1)).astype(np.float32).ravel()); return o
def bl(p,r,col,m='beast',s=(1,1,1),sub=(12,8)): return tint(ball(p,r,m,s,sub),col)
def eyes(x,y,z,r,iris=0x7a4a12,look=(.25,-.95,.15),slit=False):          # white, a coloured ring, a black pupil and a spark
    L=[]
    for s in(-1,1): d=Vector((s*look[0],look[1],look[2])).normalized(); q=Vector((s*x,y,z)); L+=[bl(q,r,0xf0e8d8,'gloss'),bl(q+d*r*.42,r*.72,iris,'gloss'),bl(q+d*r*.80,r*.42,0x050403,'gloss',(.45,1,1.1) if slit else (1,1,1)),bl(q+d*r*1.08+Vector((-r*.14,0,r*.2)),r*.12,0xffffff,'gloss',sub=(6,4))]
    return L
def sp(a,b,r,col,bend=(0,0,0),seg=7,m='gloss'): return tint(spike(a,b,r,m,seg,bend),col)
def tubec(P,r,col,seg=8,m='gloss'):
    V_=[Vector(p) for p in P]; bm=bmesh.new(); R=[]; n=len(V_)
    for i,p in enumerate(V_):
        d=(V_[min(n-1,i+1)]-V_[max(0,i-1)]).normalized(); q=d.to_track_quat('Z','Y'); w=r(i/(n-1)) if callable(r) else r; R.append([bm.verts.new(p+q@Vector((w*C(j*tau/seg),w*S(j*tau/seg),0))) for j in range(seg)])
    [bm.faces.new((A[j],A[(j+1)%seg],B[(j+1)%seg],B[j])) for A,B in zip(R,R[1:]) for j in range(seg)]; bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); me=bpy.data.meshes.new('t'); bm.to_mesh(me); o=bpy.data.objects.new('t',me); sc.collection.objects.link(o); return tint(flat(o,m),col)
def G(p): return [round(p[0],4),round(p[2],4),round(-p[1],4)]
def beast(name,body,head,jaw,neck,jawat,legs=(),**o):
    if ONLY and name not in ONLY: return
    if body: join(name+'_body',body())
    join(name+'_head',head()); 
    if jaw: join(name+'_jaw',jaw())
    for n,f in o.pop('parts',{}).items(): join(f'{name}_{n}',f())
    SPEC[name]=dict(neck=G(neck),jaw=G(jawat),legs=[[*G(p),n,ph] for p,n,ph in legs],**o); print(name,'done',flush=True)
# ---------- four legs and fur
def hair(P): return .82+.36*N(P,90)[:,None]*.5+.1
def furry(base,belly,extra=None):
    A,B=rgb(base),rgb(belly)
    def f(P):
        q=mix(A,B,st(-P[:,2],-.62,-.40)); q=extra(P,q) if extra else q; return q*hair(P)
    return f
def spots(P,q): n=np.sin(P[:,0]*34+3*np.sin(P[:,1]*9))*np.sin(P[:,1]*30)*np.sin(P[:,2]*32+2*np.sin(P[:,1]*13)); return mix(q,rgb(0x1c0f08),st(np.abs(n),.30,.42)*st(P[:,2],.42,.5))
def stripes(P,q): return mix(q,rgb(0x140a06),st(np.sin(P[:,1]*27+2.4*np.sin(P[:,2]*7+np.abs(P[:,0])*8)+1.2*np.sin(P[:,0]*21)),.25,.5)*st(P[:,2],.34,.5))
def catbody(paint,w=1.,tail=True,mane=None,tl=1.):
    L=[e(0,-.42,.78,.185*w,.30,.225*w),e(0,.0,.76,.165*w,.42,.185*w),e(0,.42,.77,.175*w,.28,.215*w),c((0,-.55,.85),(0,-.76,1.0),.14*w,.115*w)]+two(e(.12*w,-.47,.68,.10*w,.14,.20*w),e(.12*w,.46,.66,.10*w,.17,.21*w))
    if tail: L+=[c((0,.62,.86),(0,.85,.66),.05,.042),c((0,.85,.66),(0,1.02,.42),.042,.038),c((0,1.02,.42),(0,1.22,.38),.038,.045),c((0,1.22,.38),(0,1.34,.46),.045,.04)]
    else: L+=[e(0,.70,.82,.06)]
    if mane: L+=[e(0,-.66,.92,.24,.18,.28),e(0,-.60,.72,.18,.16,.22)]
    return sculpt(L,paint,2600,.07)
def leg4(paint,w=1.,front=True,claw=0x2a221c):
    L=[c((0,0,.05),(0,.02 if front else -.06,-.26),.092*w,.062*w),c((0,.02 if front else -.06,-.26),(0,-.01 if front else .06,-.52),.060*w,.045*w),e(0,-.05 if front else .0,-.62,.058*w,.092*w,.045)]
    if not front: L[1]=c((0,-.06,-.26),(0,.09,-.42),.062*w,.045*w); L.append(c((0,.09,-.42),(0,.03,-.60),.043*w,.04*w))
    y=-.05 if front else .0; L+=[e((i-1)*.036*w,y-.075*w,-.635,.024*w,.040*w,.028) for i in range(3)]; zz=lambda P:paint(P*np.array([1,1,.5])+np.array([0,0,.92]))
    return [sculpt(L,zz,520,.045)]+[sp(((i-1)*.036*w,y-.10*w,-.635),((i-1)*.037*w,y-.145*w,-.652),.010*w,claw,seg=5) for i in range(3)]
def cathead(paint,r=.17,sn=.08,sw=1.,ear='cat',iris=0xc89020,dark=0x140c0a,mane=None,white=0xf0e6d6,cheek=1.):
    def P2(P): q=paint(np.column_stack([P[:,0],P[:,1]*1.0,P[:,2]+.85])); w=rgb(white); t=np.maximum(st(np.exp(-((P[:,0]/(r*.52))**2+((P[:,1]+r*1.35+sn)/(r*.8))**2+((P[:,2]+r*.22)/(r*.42))**2)),.30,.62),.8*st(-P[:,2],r*.45,r*.7)); return mix(q,w,t)
    L=[e(0,-r*.55,r*.28,r*.92,r*1.02,r*.88),e(0,-r*1.2-sn*.4,-r*.06,r*.52*sw,r*.55+sn*.6,r*.36),e(0,-r*1.15,r*.30,r*.36,r*.5,r*.30)]+two(e(r*.46*cheek,-r*.75,r*.02,r*.42,r*.45,r*.42),e(r*.22*sw,-r*1.45-sn*.8,-r*.10,r*.26*sw,r*.26,r*.23),e(r*.40,-r*1.05,r*.62,r*.26,r*.22,r*.15))
    cu=[]
    if ear=='cat': L+=two(c((r*.50,-r*.20,r*.85),(r*.66,-r*.10,r*1.28),r*.24,r*.10)); cu=two(e(r*.63,-r*.33,r*1.12,r*.11,r*.12,r*.20))
    if ear=='round': L+=two(e(r*.70,-r*.05,r*.98,r*.27,r*.13,r*.27)); cu=two(e(r*.70,-r*.19,r*1.0,r*.17,r*.09,r*.17))
    if ear=='point': L+=two(c((r*.48,-r*.15,r*.85),(r*.58,-r*.05,r*1.55),r*.24,r*.045)); cu=two(e(r*.55,-r*.30,r*1.18,r*.11,r*.11,r*.28))
    cu+=two(e(r*.38,-r*1.36,r*.40,r*.17,r*.17,r*.15)); O=[sculpt(L,P2,2200,r*.32,cu)]; yn=-r*1.68-sn*1.35
    O+=eyes(r*.37,-r*1.17,r*.37,r*.175,iris,(.28,-.95,.06),ear!='round'); O+=[bl((0,yn+r*.06,r*.06),r*.16,dark,'gloss',(1.15,.75,.78))]+[sp((s*r*.24,yn+r*.36,-r*.22),(s*r*.25,yn+r*.30,-r*.62),r*.085,0xf3ead2) for s in(-1,1)]+[sp((s*r*.09,yn+r*.26,-r*.26),(s*r*.09,yn+r*.24,-r*.36),r*.04,0xf3ead2,seg=5) for s in(-1,1)]
    O+=[tubec([(s*r*.32,yn+r*.40,-r*(.06+.09*i)),(s*r*.85,yn+r*.30,-r*(.02+.14*i)),(s*r*1.35,yn+r*.5,-r*(.12+.2*i))],.0022,0xe8e0d0,4) for s in(-1,1) for i in range(3)]
    O+=[bl((0,-r*1.0-sn*.5,-r*.28),r*.42,0x5a1518,'gloss',(1,1.5+sn*3,.35))]
    if mane: O+=[sculpt([e(r*.95*C(a),-r*.10+.05*S(a*3),r*.25+r*1.05*S(a),r*.50,r*.42,r*.50) for a in[i*tau/11 for i in range(11)]]+[e(0,.12*r,r*.1,r*1.1,r*.6,r*1.2)],lambda P:np.tile(rgb(mane),(len(P),1))*(.55+.9*N(P*np.array([1,.6,1]),46)[:,None]),1500,r*.2,lump=.008,ls=.02)]
    return O
def catjaw(paint,r=.17,sn=.08,sw=1.,white=0xf0e6d6):
    L=[e(0,-r*.55-sn*.6,-r*.05,r*.40*sw,r*.68+sn*.7,r*.17)]+two(c((r*.42,0,0),(r*.2,-r*.8-sn,-.02),r*.16,r*.13)); y=-r*1.08-sn*1.2
    return [sculpt(L,lambda P:np.tile(rgb(white),(len(P),1))*hair(P),500,.03),bl((0,-r*.62-sn*.6,r*.09),r*.24,0xc85860,'gloss',(1,1.9+sn*2,.32))]+[sp((s*r*.21,y+r*.05,r*.06),(s*r*.22,y,r*.38),r*.075,0xf3ead2) for s in(-1,1)]
def cat(name,base,belly,extra=None,w=1.,r=.17,sn=.08,sw=1.,ear='cat',iris=0xc89020,tail=True,mane=None,white=0xf0e6d6,claw=0x2a221c,cheek=1.,**o):
    p=furry(base,belly,extra); H=.665; beast(name,lambda:[catbody(p,w,tail,mane)]+([sculpt([e(0,-.60,.88,.26,.2,.32),e(0,-.48,.70,.2,.2,.24)],lambda P:np.tile(rgb(mane),(len(P),1))*(.5+N(P,40)[:,None]),1200,.05,lump=.01,ls=.02)] if mane else []),lambda:cathead(p,r,sn,sw,ear,iris,mane=mane,white=white,cheek=cheek),lambda:catjaw(p,r,sn,sw,white),(0,-.78,1.02),(0,-.5*r-.03,-r*.30),
        [((s*.125*w,-.46,H),'legF',(0 if s>0 else .5)) for s in(-1,1)]+[((s*.125*w,.47,H),'legB',(.5 if s>0 else 0)) for s in(-1,1)],parts=dict(legF=lambda:leg4(p,w,True,claw),legB=lambda:leg4(p,w,False,claw)),**o)
def cheet(P,q): return spots(P,q)
cat('cheetah',0xd09a48,0xf0e2c4,cheet,.86,.145,.05,.9,'round',0xb87818)
cat('tiger',0xc8641c,0xf2e8d8,stripes,1.12,.185,.075,1.05,'round',0xb8a020)
cat('panther',0x17161b,0x222127,None,1.05,.175,.07,1.,'round',0xa8c020,white=0x2a2930)
cat('lion',0xc08a4c,0xd8b484,None,1.15,.19,.085,1.05,'round',0xb07818,mane=0x5a2f12)
cat('wolf',0x6a6862,0xc8c0b0,lambda P,q:mix(q,rgb(0x26262a),st(P[:,2]+.06*N(P,30),.86,.98)),.92,.15,.16,.72,'point',0xd0a030,white=0xd8d0c4)
cat('bear',0xe4ddc8,0xf0ead8,None,1.62,.20,.11,.82,'round',0x2a1808,tail=False,white=0xeee6d4,claw=0x141110)
cat('grizzly',0x4a2c17,0x3a2212,None,1.62,.20,.11,.82,'round',0x2a1808,tail=False,white=0x8a6040,claw=0x141110)
# ---------- the big one
ele=lambda P:np.tile(rgb(0x7d766f),(len(P),1))*(.74+.5*N(P,34)[:,None]*.6+.12*np.sin(P[:,2:3]*120))
beast('elephant',lambda:[sculpt([e(0,-.1,.92,.40,.62,.42),e(0,.38,.92,.37,.42,.40),e(0,-.42,.98,.33,.34,.36),c((0,-.55,1.1),(0,-.78,1.16),.24,.22),c((0,.76,1.0),(0,.86,.55),.035,.022),e(0,.87,.50,.035,.03,.07)],ele,2600,.1)],
 lambda:[sculpt([e(0,-.18,.05,.24,.27,.27),c((0,-.36,-.03),(0,-.52,-.30),.135,.10),c((0,-.52,-.30),(0,-.56,-.62),.10,.075),c((0,-.56,-.62),(0,-.66,-.84),.073,.06),c((0,-.66,-.84),(0,-.80,-.88),.06,.05)]+two(e(.12,-.26,.17,.12,.13,.13),e(.36,.04,.02,.24,.045,.32),e(.30,.02,-.16,.15,.04,.18)),ele,2600,.05,[e(0,-.86,-.89,.03,.04,.03)])]+eyes(.205,-.32,.06,.032,0x5a3a18,(.8,-.6,0))+[tubec([(s*(.12+.02*i),-.36-.075*i,-.16-.045*i+.012*i*i) for i in range(6)],lambda t:.034*(1-.75*t),0xf0e4c4,10) for s in(-1,1)],
 lambda:[sculpt([e(0,-.10,-.04,.09,.15,.06)],ele,260)],(0,-.82,1.18),(0,-.24,-.18),[((s*.21,-.42,.62),'leg',.0 if s>0 else .5) for s in(-1,1)]+[((s*.21,.40,.62),'leg',.5 if s>0 else 0) for s in(-1,1)],
 parts=dict(leg=lambda:[sculpt([c((0,0,.14),(0,0,-.30),.165,.125),c((0,0,-.30),(0,0,-.54),.122,.135),e(0,-.02,-.56,.145,.15,.06)],ele,460)]+[bl(((i-1.5)*.06,-.135,-.585),.03,0xb8ac94,s=(1,.6,1)) for i in range(4)]),k=1.15,slow=.7)
# ---------- cold blood
def scaly(a,b,f=70):
    A,B=rgb(a),rgb(b); return lambda P:mix(A,B,st(-P[:,2],-.18,-.06))*(.62+.55*np.abs(np.sin(P[:,0]*f)*np.sin(P[:,1]*f*.9)*np.sin(P[:,2]*f))[:,None]**.4)
cro=scaly(0x46542c,0xb8a878); croh=lambda P:cro(P+np.array([0,0,.24]))
def crobody(): 
    L=[e(0,-.30,.24,.21,.38,.145),e(0,.12,.24,.225,.42,.15),e(0,.48,.23,.17,.30,.13)]+[c((0,.55+.22*i,.22-.02*i),(0,.77+.22*i,.20-.02*i),.125-.024*i,.101-.024*i) for i in range(5)]
    return [sculpt(L,cro,2600,.06)]+[sp((x,-.52+.125*i,.36-abs(x)*.25-.012*max(0,i-6)*1.6),(x,-.47+.125*i,.43-abs(x)*.25-.012*max(0,i-6)*1.6),.030-.0012*i,0x323c20,seg=5,m='beast') for i in range(15) for x in((-.10,0,.10) if i<8 else(-.035,.035))]
beast('croc',crobody,lambda:[sculpt([e(0,-.10,.02,.155,.20,.10),e(0,-.36,-.005,.115,.26,.062),e(0,-.64,-.015,.080,.24,.045),e(0,-.84,-.01,.075,.07,.05)]+two(e(.075,-.19,.095,.05,.06,.045),e(.025,-.86,.028,.022,.025,.02)),croh,1900,.05)]+eyes(.088,-.215,.108,.030,0xc8b030,(.75,-.6,.3),True)+[sp((s*(.112-.045*t+.012*S(i*2.2)),-.28-.58*t,-.045),(s*(.118-.045*t+.012*S(i*2.2)),-.285-.58*t,-.105-.02*(i%3)),.0135,0xefe6cc,seg=5) for s in(-1,1) for i,t in enumerate(np.linspace(0,1,9))]+[bl((0,-.45,-.045),.09,0xc88a80,'gloss',(1,4.2,.25))],
 lambda:[sculpt([e(0,-.20,-.02,.115,.28,.045),e(0,-.52,-.015,.078,.28,.035),e(0,-.72,-.01,.066,.08,.035)],lambda P:np.tile(rgb(0xb0a070),(len(P),1))*(.7+.4*N(P,60)[:,None]),700),bl((0,-.40,.018),.07,0xd08a84,'gloss',(1,4.6,.22))]+[sp((s*(.096-.04*t),-.20-.52*t,.01),(s*(.10-.04*t),-.205-.52*t,.07+.015*(i%2)),.012,0xefe6cc,seg=5) for s in(-1,1) for i,t in enumerate(np.linspace(0,1,8))],
 (0,-.60,.27),(0,-.12,-.05),[((s*.20,-.34,.22),'leg',0 if s>0 else .5) for s in(-1,1)]+[((s*.18,.36,.22),'leg',.5 if s>0 else 0) for s in(-1,1)],parts=dict(leg=lambda:[sculpt([c((0,0,0),(.0,.0,-.12),.062,.045),e(0,-.03,-.185,.05,.075,.03)],croh,320)]+[sp(((i-1)*.035,-.085,-.195),((i-1)*.045,-.15,-.212),.012,0x221e16,seg=5) for i in range(3)]),k=1.25,wide=1)
beast('turtle',lambda:[sculpt([e(0,0,.33,.42,.50,.26)],lambda P:mix(rgb(0x3a4a20),rgb(0x9a8a3c),st(np.maximum.reduce([np.cos(P[:,0]*15),np.cos(P[:,0]*7.5+P[:,1]*13),np.cos(P[:,0]*7.5-P[:,1]*13)]),.55,.95))*(.7+.5*N(P,50)[:,None]),2000,cuts=[e(0,0,.10,.6,.7,.13)]),sculpt([e(0,0,.235,.44,.52,.045)],solid(0x6a5a28),600),sculpt([e(0,0,.20,.37,.44,.06),c((0,.42,.2),(0,.60,.17),.05,.015)],scaly(0xc8b878,0xd8c890,40),500)],
 lambda:[sculpt([c((0,.10,-.03),(0,-.10,.03),.068,.065),e(0,-.17,.05,.082,.105,.075),e(0,-.25,.035,.055,.05,.05)],lambda P:mix(rgb(0x55692c),rgb(0xc8b860),st(np.sin(P[:,1]*60+3*np.sin(P[:,0]*30)),.3,.7))*.95,900,.04)]+eyes(.062,-.20,.082,.024,0x8a5a18,(.7,-.7,.1)),
 lambda:[sculpt([e(0,-.075,-.012,.055,.08,.024)],solid(0xb0a058),220)],(0,-.44,.27),(0,-.14,.0),[((s*.31,-.30,.21),'leg',0 if s>0 else .5) for s in(-1,1)]+[((s*.31,.30,.21),'leg',.5 if s>0 else 0) for s in(-1,1)],parts=dict(leg=lambda:[sculpt([c((0,0,0),(0,0,-.13),.082,.066),e(0,-.02,-.18,.075,.085,.03)],scaly(0x5a6c30,0x5a6c30,60),320)]+[sp(((i-1)*.045,-.08,-.185),((i-1)*.05,-.13,-.20),.014,0x2a2418,seg=5) for i in range(3)]),k=1.0,slow=.5,wide=1)
cham=lambda P:mix(mix(rgb(0x3f9a2c),rgb(0x1f8a8a),st(np.sin(P[:,1]*17+P[:,2]*6),.2,.7)),rgb(0xd8c030),st(np.sin(P[:,1]*17+P[:,2]*6+1.8),.75,.95))*(.75+.4*N(P,80)[:,None])
beast('chameleon',lambda:[sculpt([e(0,-.05,.46,.125,.42,.20),e(0,.05,.54,.07,.36,.18),c((0,.30,.43),(0,.52,.42),.09,.07)]+[c((0,.52+.17*C(a-R_)*(1-i*.055)-.0,.42-.0+.17*(S(a-R_)+1)*(1-i*.055)*-1+.0),(0,.52+.17*C(a2-R_)*(1-(i+1)*.055),.42-.17*(S(a2-R_)+1)*(1-(i+1)*.055)),.068-.0042*i,.064-.0042*i) for R_ in[math.pi/2] for i in range(12) for a,a2 in[(i*.62,(i+1)*.62)]],cham,2400,.05)]+[sp((0,-.38+.075*i,.665-.25*((i-4.5)/5.5)**2*.9),(0,-.35+.075*i,.705-.25*((i-4.5)/5.5)**2*.9),.014,0xd8c840,seg=5) for i in range(10)],
 lambda:[sculpt([e(0,-.10,.02,.10,.16,.105),e(0,-.24,-.01,.062,.10,.055),c((0,-.02,.10),(0,.08,.21),.075,.03)]+two(e(.085,-.15,.055,.055,.055,.055)),cham,1500,.035)]+[bl((s*.128,-.165,.06),.022,0x100c08,'gloss') for s in(-1,1)],lambda:[sculpt([e(0,-.13,-.01,.062,.16,.03)],solid(0x9ac850),260)],(0,-.44,.52),(0,-.05,-.045),[((s*.10,-.28,.36),'leg',0 if s>0 else .5) for s in(-1,1)]+[((s*.10,.24,.36),'leg',.5 if s>0 else 0) for s in(-1,1)],
 parts=dict(leg=lambda:[sculpt([c((0,0,0),(.0,.05,-.17),.042,.030),c((0,.05,-.17),(0,-.02,-.31),.029,.026),e(-.025,-.04,-.335,.028,.05,.024),e(.03,-.03,-.335,.024,.05,.024)],cham,320)]),k=.95,slow=.6)
def frogset(name,a,b,sp_,iris):
    fr=lambda P:mix(mix(rgb(a),rgb(b),st(-P[:,2],-.20,-.10)),rgb(sp_),st(N(P,26),.80,.88)*st(P[:,2],.2,.3)); fh=lambda P:fr(P+np.array([0,0,.32]))
    def lb(): return [sculpt([c((0,0,0),(.20,-.20,.02),.085,.06),c((.20,-.20,.02),(.12,.16,-.10),.052,.036),c((.12,.16,-.10),(.20,-.10,-.17),.034,.028)]+[c((.20,-.10,-.17),(.20+.06*i,-.27+.02*abs(i),-.185),.022,.014) for i in(-1,0,1)]+[e(.20+.06*i,-.275+.02*abs(i),-.183,.024,.024,.012) for i in(-1,0,1)],fh,900,.03,m='wet')]
    def lbm(): o=lb()[0]; o.data.transform(Matrix.Scale(-1,4,(1,0,0))); o.data.flip_normals(); return [o]
    def lf(): return [sculpt([c((0,0,0),(.03,.02,-.12),.045,.034),c((.03,.02,-.12),(.0,-.08,-.20),.032,.026)]+[c((.0,-.08,-.20),(.045*i,-.16,-.215),.018,.012) for i in(-1,0,1)]+[e(.045*i,-.165,-.212,.02,.02,.011) for i in(-1,0,1)],fh,420,.025,m='wet')]
    beast(name,lambda:[sculpt([e(0,.0,.26,.25,.32,.17),e(0,-.20,.29,.23,.20,.16),e(0,.20,.24,.18,.18,.12)],fr,1700,.07,m='wet')],lambda:[sculpt([e(0,-.10,.02,.225,.22,.105),e(0,-.20,.0,.19,.14,.075)]+two(e(.13,-.12,.115,.075,.08,.075)),fh,1300,.045,m='wet')]+eyes(.142,-.155,.135,.060,iris,(.45,-.85,.1))+[bl((0,-.16,-.055),.16,0xc06070,'gloss',(1.05,1,.15))],
     lambda:[sculpt([e(0,-.14,-.01,.205,.20,.038)],solid(b),500,m='wet'),bl((0,-.16,.02),.13,0xd07080,'gloss',(1,1.1,.14))],(0,-.26,.34),(0,-.03,-.055),[((-.17,-.20,.20),'legF',.0),((.17,-.20,.20),'legF',.0),((-.15,.18,.20),'legM',.5),((.15,.18,.20),'legB',.5)],parts=dict(legF=lf,legB=lb,legM=lbm),k=1.05,hop=1)
frogset('frog',0x3f8a2a,0xdcd8a0,0x1f4a18,0xd8a020); frogset('dartfrog',0x1848c8,0x2a70e0,0x06060a,0x100c10)
# ---------- the bird that cannot fly
fe=lambda P:np.tile(rgb(0x15130f),(len(P),1))*(.5+1.5*N(P*np.array([1,.5,1]),60)[:,None]); pk=lambda P:mix(rgb(0xc89a88),rgb(0xa87868),N(P,60))
beast('ostrich',lambda:[sculpt([e(0,0,1.12,.27,.42,.27),e(0,-.25,1.12,.19,.2,.2),e(0,.36,1.18,.17,.2,.17)]+two(e(.24,.05,1.14,.075,.34,.17)),fe,1900,.05,lump=.012,ls=.02),sculpt([e(.055*(i-2),.55+.05*(i%2),1.26+.03*(i%3),.06,.17,.09) for i in range(5)]+two(e(.27,.34,1.05,.05,.16,.09)),lambda P:np.tile(rgb(0xe8e0d0),(len(P),1))*(.6+.7*N(P,50)[:,None]),900,.03,lump=.008,ls=.015)],
 lambda:[sculpt([c((0,.04,-.06),(0,-.16,.12),.085,.058),c((0,-.16,.12),(0,-.20,.42),.055,.043),c((0,-.20,.42),(0,-.13,.70),.043,.043),e(0,-.17,.775,.066,.085,.062)],lambda P:pk(P)*(.85+.4*N(P,130)[:,None]),1300,.04)]+eyes(.055,-.195,.80,.030,0x4a2a10,(.8,-.55,.05))+[tint(ball((0,-.27,.755),.045,'gloss',(1.05,1.75,.42)),0xc89a60)]+[tubec([(s*.03,-.13+.02*i,.83),(s*.04,-.10+.03*i,.88+.01*i)],.003,0x1a1612,4) for s in(-1,1) for i in range(4)],
 lambda:[tint(ball((0,-.09,-.012),.040,'gloss',(1,1.9,.34)),0xb88850)],(0,-.40,1.16),(0,-.19,.745),[((s*.13,.02,.98),'leg',0 if s>0 else .5) for s in(-1,1)],parts=dict(leg=lambda:[sculpt([c((0,0,0),(0,-.10,-.36),.115,.055),c((0,-.10,-.36),(0,.05,-.50),.045,.035),c((0,.05,-.50),(0,-.03,-.90),.033,.027),c((0,-.03,-.92),(-.01,-.24,-.955),.034,.022),c((0,-.03,-.92),(.07,-.14,-.96),.022,.014)],pk,900,.03),sp((-.01,-.25,-.95),(-.01,-.33,-.965),.018,0x2a2018,seg=6)]),k=.95,fast=1)
# ---------- no legs at all
def snakeset(name,A,B,pat,iris,m,fin=False):
    sk=lambda P:pat(P)*(.7+.5*np.abs(np.sin(P[:,0]*110)*np.sin(P[:,1]*90))[:,None]**.5); hd=lambda:[sculpt([c((0,.12,0),(0,-.02,.01),.072,.075),e(0,-.13,.012,.098,.13,.058),e(0,-.24,.0,.068,.08,.042)]+two(e(.052,-.15,.045,.035,.05,.024)),sk,1200,.035,m=m)]+eyes(.070,-.175,.045,.021,iris,(.75,-.65,.1),True)+[bl((0,-.16,-.032),.075,0xc87880,'gloss',(1,1.6,.2))]+([] if fin else [sp((s*.03,-.265,-.02),(s*.028,-.250,-.10),.0085,0xf4eeda,(0,.015,0)) for s in(-1,1)])
    beast(name,None,hd,lambda:[sculpt([e(0,-.11,-.008,.074,.145,.026)],solid(B),380,m=m),bl((0,-.12,.012),.05,0xd88890,'gloss',(1,2.0,.2))]+([] if fin else [tubec([(0,-.20,.02),(0,-.30,.03),(s*.018,-.37,.035)],.004,0x9a1420,5) for s in(-1,1)]),(0,0,0),(0,-.02,-.03),
      parts=dict(seg=lambda:[sculpt([c((0,-.13,0),(0,.13,0),.085)],sk,300,m=m)]+([sculpt([e(0,0,.10,.012,.17,.075)],solid(A),200,m=m)] if fin else []),),k=1.1,snake=1,fin=int(fin))
snakeset('snake',0x4a5a20,0xd8c880,lambda P:mix(mix(rgb(0x6a6a28),rgb(0x2a2410),st(np.sin(P[:,1]*24),.1,.4)),rgb(0xd8c880),st(-P[:,2],.03,.06)),0xd8a018,'wet'); snakeset('eel',0x18304a,0x8090a0,lambda P:mix(mix(rgb(0x16283a),rgb(0x2a5a78),N(P,30)),rgb(0x90a0a0),st(-P[:,2],.04,.07)),0x60d0ff,'wet',True)
shk=lambda P:mix(rgb(0x4e5c68),rgb(0xe0e0da),st(-P[:,2]+.01*np.sin(P[:,1]*20),-.30,-.27))*(.9+.15*N(P,60)[:,None]); shh=lambda P:shk(P+np.array([0,0,.32]))
def fin(p,t,w,l,col=0x4a5862): return [sculpt([c(p,t,w,.015),c(tuple(np.array(p)+(0,l,0)),t,w*.8,.012)],shk,300,.04,m='wet')]
beast('shark',lambda:[sculpt([e(0,-.25,.32,.23,.45,.23),e(0,.15,.33,.19,.50,.19),c((0,.45,.34),(0,.95,.36),.12,.05)],shk,1900,.08,m='wet')]+fin((0,-.05,.48),(0,.20,.80),.035,.16)+fin((0,.92,.38),(0,1.22,.72),.035,.06)+fin((0,.92,.34),(0,1.10,.12),.03,.04)+fin((.16,-.18,.26),(.50,.08,.10),.035,.14)+fin((-.16,-.18,.26),(-.50,.08,.10),.035,.14),
 lambda:[sculpt([e(0,-.02,.0,.215,.26,.20),e(0,-.26,.03,.16,.24,.115),e(0,-.42,.04,.085,.10,.06)],shh,1300,.06,[e(0,-.24,-.13,.17,.18,.09)],m='wet')]+[bl((s*.165,-.24,.06),.026,0x060606,'gloss') for s in(-1,1)]+[sp((.15*S(a),-.17-.17*C(a),-.055-.03*j),(.142*S(a),-.17-.16*C(a),-.115-.03*j),.018,0xf4f0e6,seg=4) for j in(0,1) for a in np.linspace(-1.5,1.5,13-3*j)]+[bl((0,-.18,-.06),.13,0x8a2a30,'gloss',(1,1.1,.2))],
 lambda:[sculpt([e(0,-.17,-.02,.155,.19,.045)],solid(0xd8d8d0),400,m='wet'),bl((0,-.17,.02),.12,0x8a2a30,'gloss',(1,1.2,.16))]+[sp((.135*S(a),-.18-.155*C(a),.01),(.13*S(a),-.18-.15*C(a),.07),.016,0xf4f0e6,seg=4) for a in np.linspace(-1.4,1.4,11)],(0,-.58,.32),(0,-.0,-.12),k=1.35,flop=1)
# ---------- legs that bend like the parasites' own: 1 unit along +X, upper and lower half
def ikleg(paint,r0,r1,r2,m='beast',hairs=0,claw=None):
    def P(a,b,n): return [sculpt([c((0,0,0),(1,0,0),a,b),e(0,0,0,a*1.15)],paint,240,m=m)]+[sp((random_.uniform(.05,.95),a*.7*C(q),a*.7*S(q)),(random_.uniform(.05,1.),a*2.4*C(q),a*2.4*S(q)),.008,0x1a120c,seg=3,m='beast') for q in[random_.uniform(0,tau) for _ in range(hairs)]]
    return dict(legA=lambda:P(r0,r1,0),legB=lambda:P(r1,r2,0)+([sp((.96,0,0),(1.08,0,0),r2*1.1,claw)] if claw else []))
random_=__import__('random').Random(3)
tar=lambda P:mix(rgb(0x3a2214),rgb(0x120a06),st(N(P,30),.4,.7))*(.6+.9*N(P,120)[:,None]); T_=lambda f:lambda P:f(P)
beast('spider',lambda:[sculpt([e(0,.42,.10,.33,.42,.30),e(0,-.10,.0,.22,.25,.14),c((0,.05,.02),(0,.18,.03),.06,.06)],tar,2200,.04,lump=.004,ls=.012)]+[sp((.33*S(a)*C(b)*.93,.42+.42*C(a)*C(b)*.93,.10+.30*S(b)*.93),(.33*S(a)*C(b)*1.22,.46+.42*C(a)*C(b)*1.2,.10+.30*S(b)*1.25),.007,0x4a2c18,seg=3,m='beast') for a,b in[(random_.uniform(0,tau),random_.uniform(-.2,1.4)) for _ in range(90)]],
 lambda:[sculpt([e(0,-.02,.02,.13,.10,.10)]+two(c((.055,-.07,-.02),(.06,-.16,-.10),.055,.045)),tar,800,.03)]+[bl((s*x,y,z),r,0x060406,'gloss') for s in(-1,1) for x,y,z,r in((.030,-.105,.075,.028),(.075,-.085,.085,.018),(.035,-.080,.115,.018),(.090,-.055,.115,.016))]+[sp((s*.06,-.17,-.12),(s*.035,-.16,-.27),.026,0x2a0c08,(0,-.05,0)) for s in(-1,1)],None,(0,-.32,.02),(0,0,0),parts=ikleg(tar,.055,.045,.018,hairs=9,claw=0x0c0806),k=.95,ik=[4,.92,.42,.16,.9])
sco=lambda P:mix(rgb(0x2a1a10),rgb(0x6a4018),N(P,18)*.8)*(.8+.3*N(P,70)[:,None])
beast('scorpion',lambda:[sculpt([e(0,-.18,.0,.20,.24,.11)]+[e(0,.02+.11*i,.0,.19-.012*i,.085,.105-.006*i) for i in range(5)],sco,1500,.02,m='wet')]+[sculpt([e(0,*q,.075-.004*i) for i,q in enumerate([(.62,.06),(.76,.18),(.84,.34),(.84,.51),(.74,.66),(.60,.74)])]+[c((0,*a),(0,*b),.052) for a,b in zip([(.50,.02),(.62,.06),(.76,.18),(.84,.34),(.84,.51),(.74,.66),(.60,.74)],[(.62,.06),(.76,.18),(.84,.34),(.84,.51),(.74,.66),(.60,.74),(.46,.76)])],sco,1200,.02,m='wet'),sculpt([e(0,.46,.76,.075,.10,.075)],sco,300,m='wet'),sp((0,.38,.77),(0,.20,.62),.035,0x180a06,(0,-.05,.04))],
 lambda:[sculpt([e(0,.02,.0,.13,.10,.075)],sco,400,m='wet')]+[bl((s*.04,-.06,.055),.022,0x050404,'gloss') for s in(-1,1)]+[q for s in(-1,1) for q in(sculpt([c((s*.10,-.02,0),(s*.32,-.14,.03),.05,.045),c((s*.32,-.14,.03),(s*.30,-.32,.02),.045,.05),e(s*.29,-.45,.02,.095,.14,.07)],sco,700,.03,m='wet'),sp((s*.35,-.52,.02),(s*.27,-.78,.02),.042,0x2a1408,(s*.06,0,0)),sp((s*.23,-.52,.02),(s*.24,-.75,.02),.036,0x2a1408,(-s*.05,0,0)))],None,(0,-.40,.0),(0,0,0),parts=ikleg(sco,.058,.046,.020,'wet',claw=0x140a06),k=1.05,ik=[4,.66,.26,.15,.8])
crb=lambda P:mix(rgb(0xc03a18),rgb(0xe8a070),st(-P[:,2],.02,.08))*(.75+.4*N(P,34)[:,None])
beast('crab',lambda:[sculpt([e(0,.05,.0,.42,.30,.15)],crb,1400,lump=.004,ls=.02,m='wet')]+[sp((.40*S(a),.05-.28*C(a),.02),(.47*S(a),.05-.34*C(a),.04),.022,0xe8b080,seg=5) for a in np.linspace(-1.9,1.9,14)],
 lambda:[sculpt([e(0,.04,.0,.12,.08,.06)],crb,300,m='wet')]+[q for s in(-1,1) for q in(tubec([(s*.07,-.02,.04),(s*.085,-.05,.17)],.013,0xc84a20,6),bl((s*.087,-.055,.19),.032,0x080606,'gloss'),sculpt([c((s*.16,.02,0),(s*.40,-.12,.02),.055,.055),c((s*.40,-.12,.02),(s*.30,-.32,.02),.05,.06),e(s*.27,-.46,.03,.13,.17,.10)],crb,800,.03,m='wet'),sp((s*.36,-.54,.03),(s*.22,-.84,.03),.062,0xf0c8a0,(s*.09,0,0)),sp((s*.19,-.55,.03),(s*.19,-.80,.03),.050,0xf0c8a0,(-s*.05,0,0)))],None,(0,-.24,.0),(0,0,0),parts=ikleg(crb,.085,.066,.026,'wet',claw=0xf0c8a0),k=1.05,ik=[3,.70,.34,.18,.7],side=1)
octo=lambda P:mix(rgb(0xa03a2a),rgb(0xd88060),st(N(P,22),.5,.8))*(.8+.35*N(P,60)[:,None])
def octleg(a,b):
    def f(P): return mix(octo(P),rgb(0xe8c0a8),st(-P[:,2],a*.2,a*.7))
    return [sculpt([c((0,0,0),(1,0,0),a,b),e(0,0,0,a),e(1,0,0,b)],f,300,m='wet')]+[bl((.08+.105*i,s*a*.35,-(a+(b-a)*(.08+.105*i))*.93),(a+(b-a)*(.08+.105*i))*.32,0xf0d0bc,'gloss',(1,1,.5),(7,4)) for i in range(9) for s in(-1,1)]
beast('octopus',lambda:[sculpt([e(0,0,.02,.24,.24,.15)]+[c((0,0,.0),(.36*C(a),.36*S(a),-.06),.10,.07) for a in[tau/16+i*tau/8 for i in range(8)]],octo,1300,.07,m='wet')],
 lambda:[sculpt([e(0,.06,.10,.19,.20,.18),e(0,.24,.30,.25,.33,.25),e(0,.40,.38,.20,.24,.19)]+two(e(.135,-.05,.17,.075,.075,.075)),octo,1900,.07,lump=.004,ls=.02,m='wet')]+[q for s in(-1,1) for q in(bl((s*.165,-.085,.19),.050,0xd8b040,'gloss'),bl((s*.185,-.125,.195),.022,0x080606,'gloss',(1.5,.6,.55)))],None,(0,-.02,.10),(0,0,0),parts=dict(legA=lambda:octleg(.085,.058),legB=lambda:octleg(.058,.016)),k=1.0,ik=[4,.85,.30,.20,1.])
def drop(p,r,s): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=r,location=p); o=bpy.context.object; o.scale=s; return tint(flat(o,'drop'),0xffffff)
if not ONLY:                                          # what falls from the ceiling, and the wet that sits on the window
    b=F((-.6,)*3,(.6,)*3,.05); b.add(b.ell((0,0,0),(.42,.42,.42))).lumps(.05,.09); join('hail',[b.done('h','drop',90)])
    q=np.random.default_rng(8); L=[]
    for i in range(230):
        r=q.uniform(.008,.030)**1.0; x,z=q.uniform(-6.2,6.2),q.uniform(1.0,3.5); L.append(drop((x,0,z),r,(1,.28,1.15+q.random()*.3)))
        if i%5==0: L+=[drop((x+q.uniform(-.004,.004)*j,0,z+r+.028*j),r*(.75-.12*j),(.8,.25,1.4)) for j in range(1,6)]
    join('drops',L)
T_=sum(len(p.vertices)-2 for o in keep for p in o.data.polygons); print('pieces',len(keep),'tris',T_); act(*keep); bpy.ops.export_scene.gltf(filepath=f'{OUT}/animals.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_vertex_color='ACTIVE',export_all_vertex_colors=True); json.dump(SPEC,open(f'{OUT}/animals.json','w'))
