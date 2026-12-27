"""Prizes for beating the big modes, and the stand they are shown on. Modelled around the ape's eyes, facing -Y. usage: python rewards.py OUTDIR"""
import sys; sys.argv=[sys.argv[0],'','','1',sys.argv[1]]
import kit, plush as S; from kit import *
OUTD=sys.argv[4]
def M_(n,c,r=.7,me=0,e=0):
    m=mats[n]=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); l=lambda h:(*[(int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)],1)
    b.inputs['Base Color'].default_value=l(c); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=me
    if e: b.inputs['Emission Color'].default_value=l(c); b.inputs['Emission Strength'].default_value=e
    return n
for a in(('rubber','ffd000',.10),('rubber2','d79a00',.14),('rdark','15181a',.35),('brass','d9a032',.22,1),('apred','b3231c',.8),('apcream','f3e7cd',.85),('tagw','f7f5ee',.35),('moonm','ffe9b0',.6,0,1.5),('moonc','d9b56a',.7,0,.9),('cloud','c9d3ea',.9),('starm','fff2b8',.4,0,2.2),('goldm','f0b83a',.16,1),('stone_','4a4650',.6),('trim','d9a032',.25,1),('eyew','f6f6f2',.1),('eyed','0b0b0c',.1)): M_(*a)
def put(f,lo,hi,n,m,h=.008,xf=None): me=S.mesh(f,lo,hi,n,h); bm=bmesh.new(); bm.from_mesh(me); return finish(bm,m,xf,0,True)
def windkey():                                     # sticks out of your back, and turns
    A=M.Translation((0,.115,-.40))@M.Rotation(-R,4,'X'); lathe([(.052,.0),(.056,.012),(.040,.026),(.022,.032)],'brass',A,24); lathe([(.017,.02),(.017,.17)],'brass',A,14); lathe([(.026,.135),(.030,.150),(.026,.165)],'brass',A,16)
    put(lambda P:np.minimum(np.maximum(S.U(np.sqrt((np.hypot(np.abs(P[...,0])-.082,P[...,2])-.058)**2+P[...,1]**2)-.0165,S.ell(P,(0,0,0),(.045,.020,.034)),.02),-9.),9),(-.17,-.03,-.09),(.17,.03,.09),1500,'brass',.006,M.Translation((0,.325,-.40)))
def moon():                                        # follows you about
    put(lambda P:S.D(S.ell(P,(0,0,0),(.095,.055,.095)),S.ell(P,(.052,0,.022),(.080,.09,.078)),.012),(-.12,-.08,-.12),(.12,.08,.12),1300,'moonm',.007); [blob(p,(r,.010,r),'moonc',.1,1,i) for i,(p,r) in enumerate((((-.060,-.040,.030),.013),((-.050,-.043,-.035),.017),((-.075,-.030,-.005),.008)))]
    [blob((x,.01,z),(r,r*.7,r*.7),'cloud',.12,2,i) for i,(x,z,r) in enumerate(((-.05,-.095,.045),(.0,-.100,.055),(.055,-.095,.040)))]
    for x,z,s in((.115,.075,.020),(.150,-.02,.013),(-.130,.060,.015)):
        bm=bmesh.new(); P=[bm.verts.new((x+s*(1 if k%2==0 else .42)*math.sin(k*math.pi/5),0,z+s*(1 if k%2==0 else .42)*math.cos(k*math.pi/5))) for k in range(10)]; c=[bm.verts.new((x,q*s*.4,z)) for q in(-1,1)]; [bm.faces.new((P[k],P[(k+1)%10],c[0])) for k in range(10)]; [bm.faces.new((P[(k+1)%10],P[k],c[1])) for k in range(10)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'starm')
def apron():                                       # Grub of the Month
    W=lambda P:np.abs(np.hypot(P[...,0]*.93,P[...,1]-.03)-.205)-.0075
    put(lambda P:np.maximum(np.maximum(W(P)+.006*np.sin(np.arctan2(P[...,0],-P[...,1])*13)*np.clip(-(P[...,2]+.42)*4,0,1),P[...,1]-.03*0-.0),np.maximum(P[...,2]+.245,np.maximum(-(P[...,2]+.70),np.abs(P[...,0])-.085-.10*np.clip((-P[...,2]-.27)/.09,0,1)))),(-.22,-.20,-.72),(.22,.02,-.22),2600,'apred',.0072)
    put(lambda P:np.maximum(np.abs(np.hypot(P[...,0]*.93,P[...,1]-.03)-.214)-.005,np.maximum(np.abs(P[...,0])-.088,np.abs(P[...,2]+.555)-.055)),(-.11,-.21,-.63),(.11,-.12,-.49),500,'apcream',.006)
    [tube([(s*.075,-.158,-.25),(s*.105,-.10,-.185),(s*.10,.03,-.150),(s*.05,.12,-.165),(0,.135,-.175)],.0085,'apcream',7) for s in(-1,1)]; tube([(.19*math.sin(a),.03-.205*math.cos(a),-.47) for a in np.linspace(.95,math.tau-.95,18)],.0085,'apcream',7)
    q=M.Translation((-.045,-.180,-.315)); box(-.048,.048,-.007,.004,-.026,.026,'tagw',.006,q); box(-.040,.040,-.0085,-.006,.004,.018,'apred',0,q); [box(-.034,.034-.02*k,-.0085,-.006,-.010-.010*k,-.005-.010*k,'rdark',0,q) for k in(0,1)]
    q=M.Translation((.048,-.182,-.315))@M.Rotation(R,4,'X'); lathe([(.030,0),(.031,.004),(.027,.008)],'brass',q,18); [blob((.048+s*.010,-.194,-.309),(.0065,.004,.008),'eyew',0,2) for s in(-1,1)]; [blob((.048+s*.010,-.198,-.310),(.003,.002,.004),'eyed',0,1) for s in(-1,1)]
def poncho():                                      # one size, shiny, dripping
    r0=lambda P:.128+.225*np.clip((-P[...,2]-.165)/.46,0,1.1)**.62; th=lambda P:np.arctan2(P[...,0],-(P[...,1]-.03)); fold=lambda P:(.020*np.cos(th(P)*7+1.2*np.sin(P[...,2]*9))+.010*np.cos(th(P)*13+2))*np.clip((-P[...,2]-.24)/.32,0,1)
    f=lambda P:np.maximum(np.abs(np.hypot(P[...,0],(P[...,1]-.03)*1.10)-r0(P)-fold(P))*.8-.0075,np.maximum(P[...,2]+.165,-(P[...,2]+.615+.018*np.cos(th(P)*7))))
    put(f,(-.42,-.36,-.66),(.42,.42,-.14),9000,'rubber',.0085); lathe([(.118,-.18),(.142,-.172),(.150,-.150),(.138,-.118),(.128,-.120),(.136,-.150),(.124,-.165)],'rubber2',M.Translation((0,.03,0)),30)
    for k in range(3): z=-.235-.095*k; y=.03-(.128+.225*((-z-.165)/.46)**.62+.022)/1.10; tube([(-.030,y,z),(.030,y,z)],.0075,'rdark',8); [lathe([(.008,-.004),(.010,0),(.008,.004)],'brass',M.Translation((s*.036,y+.004,z))@M.Rotation(R,4,'X'),9) for s in(-1,1)]
def rainhat():                                     # the sou'wester that goes with it: short in front, long down the neck
    X=M.Translation((0,.025,.035)); a=lambda P:np.arctan2(P[...,0],-P[...,1]); rim=lambda P:.215+.075*np.clip(-np.cos(a(P)),0,1)+.006*np.sin(a(P)*9)
    dome_=lambda P:np.maximum(np.abs(S.ell(P,(0,0,.075),(.192,.196,.150)))-.0075,-(P[...,2]-.070)); br=lambda P:np.maximum(np.maximum(np.hypot(P[...,0],P[...,1])-rim(P),-(np.hypot(P[...,0],P[...,1])-.183)),np.abs(P[...,2]-.078+.42*np.clip(np.hypot(P[...,0],P[...,1])-.185,0,1)+.010*np.cos(a(P)*5))-.0075)
    put(lambda P:S.U(dome_(P),br(P),.014),(-.33,-.33,-.06),(.33,.33,.26),7000,'rubber',.0085,X); [tube([(r*math.sin(t),z*0-.0+r*-math.cos(t),z) for t in np.linspace(0,math.tau,40)],.0045,'rubber2',5) for r,z in()]
    for k in range(4): t=k*math.pi/2+math.pi/4; tube([(.197*math.cos(u)*math.sin(t),.025-.201*math.cos(u)*math.cos(t),.112+.156*math.sin(u)) for u in np.linspace(.08,1.52,14)],.0045,'rubber2',6)
    blob((0,.025,.268),(.016,.016,.008),'rubber2',0,2)
def trophy():                                      # something to stand a prize on
    lathe([(.30,0),(.30,.05),(.23,.10),(.19,.16),(.17,.46),(.21,.54),(.26,.57),(.26,.62)],'stone_',M(),32); [lathe([(r,z-.012),(r+.012,z),(r,z+.012)],'trim',M(),32) for r,z in((.295,.045),(.255,.595),(.175,.44))]; box(-.13,.13,-.205,-.165,.22,.36,'trim',.008)
import numpy as np
for n,f in dict(windkey=windkey,moon=moon,apron=apron,poncho=poncho,rainhat=rainhat,trophy=trophy).items(): solo('r_'+n,f)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in solos]; print({o.name:len(o.data.polygons) for o in solos})
for m in mats.values(): [m.node_tree.nodes.remove(n) for n in[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE']]
bpy.ops.export_scene.gltf(filepath=f'{OUTD}/rewards.glb',export_format='GLB',use_selection=True,export_yup=True)
