"""Wearables. Modelled around the ape's head: eyes at the origin, facing -Y. usage: python cosmetics.py OUTDIR"""
import sys; sys.argv=[sys.argv[0],'','' ,'1',sys.argv[1]]
from kit import *
OUTD=sys.argv[4]
def M_(n,c,r=.7,me=0,e=0):
    if n in mats: return n
    m=mats[n]=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); l=lambda h:(*[(int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)],1)
    b.inputs['Base Color'].default_value=l(c); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=me
    if e: b.inputs['Emission Color'].default_value=l(c); b.inputs['Emission Strength'].default_value=e
    return n
wool,wool2,gold,black,redb,cream,ban,brown,glass,pink,ruby,white=[M_(*a) for a in(('wool','c8443a',.95),('wool2','f0e2c4',.95),('gold','e0a92e',.25,.9),('blk','17171b',.45),('redband','a3252b',.7),('crm','f2e6cc',.8),('ban','f2c832',.55),('brn','5b3a1e',.8),('glass','0b0d14',.06,.3),('pink','e86a9a',.7),('ruby','d3163a',.15,.2),('white','f4f2ec',.6))]
CX,CY,CZ=0,.025,.035                                # head centre; radius about .16
def dome(prof,m,xf=M(),seg=40): return lathe(prof,m,M.Translation((CX,CY,CZ))@M.Rotation(-.12,4,'X')@xf,seg)
def ribs(o,n,d):                                   # knitted ridges
    for v in o.data.vertices: a=math.atan2(v.co.y-CY,v.co.x); k=1+d*math.cos(n*a); v.co.x*=k; v.co.y=CY+(v.co.y-CY)*k
def beanie(): 
    ribs(dome([(.171,.055)]+[(.180*math.cos(t),.055+.165*math.sin(t)) for t in np.linspace(.05,1.5,12)],wool,seg=120),30,.012); ribs(dome([(.178,.035),(.193,.045),(.196,.075),(.190,.105),(.176,.108)],wool2,seg=120),30,.018); blob((0,.0,.285),(.045,.045,.043),wool2,.25,3,1)
def crown():
    dome([(.150,.10),(.158,.10),(.160,.125),(.152,.125)],gold)
    for i in range(8):
        a=i*math.tau/8; xf=M.Translation((CX,CY,CZ))@M.Rotation(-.12,4,'X')@M.Rotation(a,4,'Z'); lathe([(.030,0),(.022,.035),(.004,.085)],gold,xf@M.Translation((.153,0,.118))@M.Diagonal((.28,1.9,1,1)),16); lathe([(.001,-.010),(.010,-.004),(.010,.004),(.001,.010)],ruby if i%2 else white,xf@M.Translation((.156,0,.212)),12); lathe([(.001,-.006),(.012,0),(.001,.006)],ruby,xf@M.Rotation(a*0+.39,4,'Z')@M.Translation((.160,0,.112))@M.Rotation(R,4,'Y'),10)
def tophat(): dome([(.10,.118),(.235,.112),(.24,.120),(.232,.128),(.150,.132),(.140,.15),(.146,.34),(.150,.348),(.14,.355),(.01,.355)],black,seg=48); dome([(.147,.135),(.152,.137),(.150,.185),(.146,.187)],redb,seg=48)
def party():
    dome([(.115,.115),(.112,.118),(.01,.40)],pink)
    for i in range(16): t=i/16; r=.112*(1-t)+.012; a=i*2.4; blob((CX+r*math.cos(a),CY+.03*t*0+r*math.sin(a)+(.115+.28*t)*.12,CZ+.118+.27*t),(.011,.011,.011),(white,ban)[i%2],0,1)
    blob((0,CY+.045,CZ+.405),(.034,.034,.034),ban,.5,2,4)
def banana():
    for k in(-1,0,1): tube([(.06*k+.05*k*math.sin(t*2.6),CY+.02+.035*abs(k)-.10*math.cos(t*3.0),.185+.13*math.sin(t*2.9)+.02*t) for t in np.linspace(0,1,14)],lambda t:.006+.031*math.sin(math.pi*min(1,t*.93+.05))**.55,ban,14)
    tube([(0,CY-.09,.178),(0,CY-.115,.165)],.011,brown,8)
def phones():
    tube([(.182*math.cos(t),CY,CZ+.182*math.sin(t)) for t in np.linspace(-.05,math.pi+.05,30)],.013,black,10)
    for s in(-1,1): xf=M.Translation((s*.186,.012,.018))@M.Rotation(s*R,4,'Y'); lathe([(.045,-.02),(.062,-.012),(.062,.012),(.05,.028),(.01,.030)],black,xf,28); lathe([(.030,.029),(.030,.034),(.005,.036)],M_('neon','39e6c4',.3,0,1.6),xf,24)
def shades():
    for s in(-1,1): blob((s*.060,-.152,.026),(.056,.014,.044),glass,0,3); tube([(s*.112,-.140,.04),(s*.165,-.06,.04),(s*.180,.02,.03)],.007,black,8)
    tube([(-.02,-.163,.036),(0,-.168,.042),(.02,-.163,.036)],.007,black,8)
def bowtie():                                      # sits on the chest
    for s in(-1,1): blob((s*.058,-.118,-.205),(.050,.020,.036),redb,.12,3,s)
    blob((0,-.126,-.205),(.017,.017,.020),ruby,0,2)
def milk(low):                                     # a whole body: carton from the hips to over the head; the photo and lettering are added by the game
    w,d,cy=.27,.235,.03; paper,blue=M_('milkw','f3f5f4',.45),M_('milkb','2f7fd0',.45); top=-.235 if low else .205
    box(-w,w,cy-d,cy+d,-.70,top,paper,.012); box(-w-.002,w+.002,cy-d-.002,cy+d+.002,-.702,-.56,blue,.012)
    if low: return
    bm=bmesh.new(); v=[bm.verts.new(c) for c in((-w,cy-d,.20),(w,cy-d,.20),(w,cy+d,.20),(-w,cy+d,.20),(-w+.01,cy-.012,.40),(w-.01,cy-.012,.40),(w-.01,cy+.012,.40),(-w+.01,cy+.012,.40),(-w+.13,cy,.36),(w-.13,cy,.36))]
    for f in((0,1,5,4),(2,3,7,6),(4,5,6,7)): bm.faces.new([v[i] for i in f])
    for a,b,c_,e_,m in((0,3,4,7,8),(2,1,6,5,9)): bm.faces.new((v[b],v[a],v[m])); bm.faces.new((v[a],v[c_],v[m])); bm.faces.new((v[e_],v[b],v[m]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,blue); box(-w+.005,w-.005,cy-.016,cy+.016,.385,.475,paper,.006); box(-w+.004,w-.004,cy-.017,cy+.017,.40,.42,blue,.004)
def computer():                                    # an old monitor jammed over your head; the game draws the face on the screen
    b1,b2,dk=M_('pcbeige','cfc5a5',.55),M_('pcbeige2','a89c7a',.6),M_('blk','17171b',.45); xf=M.Translation((0,-.05,.03))
    for x0,x1,z0,z1 in((-.235,-.165,-.205,.225),(.165,.235,-.205,.225),(-.235,.235,.165,.225),(-.235,.235,-.205,-.125)): box(x0,x1,-.235,-.15,z0,z1,b1,.012,xf)
    box(-.225,.225,-.16,.05,-.195,.215,b1,.02,xf); box(-.18,.18,.04,.21,-.15,.165,b2,.035,xf); box(-.172,.172,-.178,-.158,-.132,.172,dk,0,xf)
    [box(-.12+i*.034,-.10+i*.034,.205,.214,-.08,.10,dk,.002,xf) for i in range(8)]; [lathe([(.010,0),(.010,.012),(.007,.014)],b2,xf@M.Translation((.13+.03*i,-.235,-.168))@M.Rotation(R,4,'X'),14) for i in range(3)]; box(-.205,-.12,-.2385,-.234,-.178,-.158,M_('neon','39e6c4',.3,0,1.6),0,xf)
    tube([(-.15,.10,.20),(-.17,.13,.34),(-.26,.12,.47)],.006,M_('steel','a0a4a8',.25,.9),6); tube([(.11,.10,.20),(.14,.12,.36),(.10,.16,.42)],.006,'steel',6); blob((-.26,.12,.475),(.012,.012,.012),'steel',0,1); blob((.10,.16,.425),(.012,.012,.012),'steel',0,1)
    tube([(.12,.20,-.10),(.17,.30,-.16),(.10,.33,-.28),(.13,.30,-.42)],.010,dk,8); box(.105,.155,.275,.325,-.47,-.41,dk,.006)
for n,f in dict(computer=computer,milk=lambda:milk(False),milklow=lambda:milk(True),beanie=beanie,crown=crown,tophat=tophat,party=party,banana=banana,headphones=phones,shades=shades,bowtie=bowtie).items(): solo(n,f)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in solos]
print({o.name:len(o.data.polygons) for o in solos})
bpy.ops.export_scene.gltf(filepath=f'{OUTD}/cosmetics.glb',export_format='GLB',use_selection=True,export_yup=True)
