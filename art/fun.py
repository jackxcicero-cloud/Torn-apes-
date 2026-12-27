"""Things for the carnival's and the school's newer games: balloons, false teeth, a folded note. usage: python fun.py OUTDIR"""
import sys; sys.argv=[sys.argv[0],'','','1',sys.argv[1]]
import plush as S; from kit import *; import numpy as np
OUTD=sys.argv[4]
def M_(n,c,r=.7,me=0):
    m=mats[n]=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*[(int(c[i:i+2],16)/255)**2.2 for i in(0,2,4)],1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=me
for a in(('balr','d3121a',.12),('balk','141216',.10),('bone','e6ddc4',.18),('string','d8d2c4',.8),('gumf','b8484e',.20),('gumd','6e1c22',.25),('toothm','efe3bd',.16),('toothb','b99a55',.3),('spring_','b9bcc2',.22,1),('noteb','f1ead6',.8),('notel','8fa6c0',.8),('heart','c2182c',.5),('brassf','cf9a3a',.20,1),('leather','5a3320',.6),('lens','9fc7e8',.05),('pink','e88a96',.75),('sleeve','2f5f9e',.6),('shoe','c9302c',.65),('sole','efe9da',.6),('paddle','c08a4e',.55),('inkd','241a16',.7),('clockr','d9483a',.25),('dialf','f4eeda',.5)): M_(*a)
def put(f,lo,hi,n,m,h=.008,xf=None): me=S.mesh(f,lo,hi,n,h); bm=bmesh.new(); bm.from_mesh(me); return finish(bm,m,xf,0,True)
def balloon(m,face):                               # origin at the middle, knot below, curly string
    P=[]; [P.append((.150*math.sin(t)*(1-.20*(1-math.cos(math.pi-t))*.5) if 0 else .150*math.sin(t)*(1-.16*max(0,math.cos(t))),-.185*math.cos(t)*(1.10 if math.cos(t)>0 else .92))) for t in np.linspace(.09,math.pi-.02,26)]
    lathe([(.010,-.232),(.026,-.236),(.024,-.226),(.010,-.214)]+P,m,M(),30); tube([(.014*math.sin(k*.9),.014*math.cos(k*.9),-.23-.052*k) for k in range(15)],.0022,'string',5)
    if face:
        for s in(-1,1): blob((s*.052,-.128,.045),(.031,.020,.040),'bone',.0,2); blob((s*.052,-.146,.040),(.015,.010,.020),'balk',0,2)
        tube([(.095*math.sin(a),-.148*math.cos(a)*.93,-.045-.030*math.cos(a*1.7)) for a in np.linspace(-.72,.72,15)],.006,'bone',7)
        for a in np.linspace(-.6,.6,7): z=-.045-.030*math.cos(a*1.7); tube([(.097*math.sin(a),-.141*math.cos(a),z+.017),(.097*math.sin(a),-.141*math.cos(a),z-.017)],.0032,'bone',5)
def jaw(up):                                       # half a set of false teeth, horseshoe, front at -Y
    s=1 if up else -1; Q_=lambda a:(.047*math.sin(a),.012-.052*math.cos(a)); A=np.linspace(-1.75,1.75,13)
    tube([(*Q_(a),s*.024) for a in np.linspace(-1.95,1.95,26)],.0145,'gumf',10); tube([(Q_(a)[0]*.8,Q_(a)[1]*.8+.002,s*.031) for a in np.linspace(-1.9,1.9,22)],.010,'gumd',8)
    for i,a in enumerate(A):
        x,y=Q_(a); w=.0066+.0022*(abs(i-6)>3); l=.0125+.0035*(abs(i-6)<2)+.005*(abs(i-6)==2); blob((x,y,s*(.021-l*.62)),(w,w*.86,l),'toothb' if i in(3,10) else 'toothm',.06,2,i)
        blob((x*1.10,(y-.012)*1.10+.012,s*.021),(w*.85,w*.7,.007),'gumf',.05,1,i)
def teeth():
    jaw(True); jaw(False); [tube([(x+.0075*math.cos(t),.050+.0075*math.sin(t),-.020+.040*t/(math.tau*5)) for t in np.linspace(0,math.tau*5,50)],.0016,'spring_',5) for x in(-.034,.034)]
def note():
    box(-.055,.055,-.040,.040,-.004,.004,'noteb',.0015); box(-.052,.050,-.037,.039,.004,.0072,'noteb',.001); [box(-.042,.040,y,y+.0018,.0072,.0078,'notel') for y in(.012,.022,.030)]
    [blob((s*.0062,-.010,.0078),(.0085,.0085,.0016),'heart',0,2) for s in(-1,1)]; bm=bmesh.new(); v=[bm.verts.new(p) for p in((-.0142,-.0125,.0084),(.0142,-.0125,.0084),(0,-.029,.0084))]; bm.faces.new(v[::-1]); finish(bm,'heart',None,0,False)
def scope():                                       # a brass spyglass, looking down -Y
    q=M.Rotation(R,4,'X'); lathe([(.020,-.13),(.026,-.128),(.026,-.112),(.021,-.108),(.021,-.02),(.025,-.018),(.025,-.004),(.022,0)],'brassf',q,24); lathe([(.0245,-.002),(.0245,.085)],'leather',q,24); lathe([(.026,.080),(.026,.094),(.031,.098),(.031,.150),(.035,.154),(.035,.168),(.029,.170),(.027,.160)],'brassf',q,24); lathe([(.001,.160),(.027,.161)],'lens',q,24); lathe([(.001,-.127),(.018,-.127)],'inkd',q,20)
def rubber_():
    put(lambda P:S.ell(P,(0,0,0),(9,9,9)) if 0 else np.maximum(np.maximum(np.abs(P[...,0]+.25*P[...,2])-.075,np.abs(P[...,1])-.030),np.abs(P[...,2])-.020)-.006*np.sin(P[...,0]*0+1),(-.11,-.06,-.05),(.11,.06,.05),900,'pink',.006); box(-.028,.045,-.0385,.0385,-.0275,.0275,'sleeve',.003); [box(x,x+.004,-.0390,.0390,-.0280,.0280,'sole',.0) for x in(-.022,.036)]
def shoe():
    for s in(-1,1):
        X=M.Translation((s*.058,.0,0))@M.Rotation(s*.12,4,'Z')
        put(lambda P:S.D(S.U(S.ell(P,(0,-.045,.030),(.040,.075,.034)),S.ell(P,(0,.040,.048),(.036,.050,.048)),.03),S.ell(P,(0,.048,.098),(.024,.034,.045)),.008),(-.06,-.14,-.01),(.06,.11,.12),1500,'shoe',.006,X)
        put(lambda P:np.maximum(np.minimum(S.ell(P,(0,-.045,.006),(.045,.082,.05)),S.ell(P,(0,.040,.006),(.041,.057,.05))),np.abs(P[...,2]-.004)-.010),(-.06,-.14,-.02),(.06,.11,.03),500,'sole',.006,X); [tube([tuple(X@V((-.018,y,z))),tuple(X@V((0,y-.004,z+.008))),tuple(X@V((.018,y,z)))],.0032,'sole',6) for y,z in((-.050,.060),(-.032,.066),(-.014,.074))]
def hallpass():
    box(-.055,.055,-.008,.008,-.02,.13,'paddle',.006); box(-.018,.018,-.008,.008,-.10,-.015,'paddle',.006); [tube([(math.cos(a)*.007,-.0,-.088+math.sin(a)*.007) for a in np.linspace(0,math.tau,12)],.002,'brassf',5)]; tube([(0,0,-.095),(.012,-.01,-.13),(-.006,0,-.15),(0,.008,-.12),(0,0,-.095)],.003,'heart',6)
    for r,w in enumerate(('1111,1001,1111,1001','1111,1001,1111,1001')): pass
    box(-.040,.040,-.0095,-.008,.085,.092,'inkd'); box(-.040,.040,-.0095,-.008,.018,.025,'inkd'); tube([(-.022,-.009,.052),(-.006,-.009,.036),(.026,-.009,.074)],.0045,'heart',7)
def alarm():
    q=M.Rotation(R,4,'X'); lathe([(.001,-.022),(.060,-.022),(.066,-.014),(.066,.014),(.060,.022),(.055,.020),(.001,.018)],'clockr',q,30); lathe([(.001,.0195),(.054,.0195)],'dialf',q,28); [blob((s*.034,0,.074),(.024,.022,.017),'brassf',0,3) for s in(-1,1)]; tube([(-.026,0,.088),(0,0,.108),(.026,0,.088)],.0035,'brassf',7); blob((0,0,.084),(.007,.007,.010),'inkd',0,2); [tube([(s*.036,0,-.050),(s*.052,0,-.080)],.006,'brassf',7) for s in(-1,1)]
    tube([(0,-.022,0),(0,-.022,.036)],.0028,'inkd',5); tube([(0,-.022,0),(.022,-.022,.012)],.0036,'inkd',5); [box(-.002,.002,-.0212,-.0200,.043,.050,'inkd',0,M.Rotation(k*math.pi/6,4,'Y')) for k in range(12)]
for n,f in dict(scope=scope,rubber=rubber_,shoes=shoe,hallpass=hallpass,clock=alarm,balred=lambda:balloon('balr',0),balblack=lambda:balloon('balk',1),teeth=teeth,note=note).items(): solo('f_'+n,f)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in solos]; print({o.name:len(o.data.polygons) for o in solos})
for m in mats.values(): [m.node_tree.nodes.remove(n) for n in[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE']]
bpy.ops.export_scene.gltf(filepath=f'{OUTD}/fun.glb',export_format='GLB',use_selection=True,export_yup=True)
