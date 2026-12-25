"""The FREE CANDY van and its wheel (front = -Y, about 4.9 m long). Used by lobby.py."""
from kit import *
ST=[(-2.44,.80,.50,.90,.10),(-2.40,.90,.42,1.00,.12),(-2.28,.955,.38,1.09,.13),(-2.05,.975,.36,1.14,.12),(-1.72,.98,.35,1.20,.10),(-1.38,.98,.35,1.60,.10),(-1.04,.98,.35,2.00,.12),(-.90,.98,.35,2.09,.15),(-.70,.98,.35,2.14,.17),(.2,.98,.35,2.18,.18),(1.6,.98,.35,2.18,.18),(2.20,.98,.35,2.16,.18),(2.38,.965,.37,2.10,.17),(2.45,.92,.42,2.02,.14)]
def at(y): 
    for a,b in zip(ST,ST[1:]):
        if y<=b[0]: t=max(0,(y-a[0])/(b[0]-a[0])); return [p+(q-p)*t for p,q in zip(a[1:],b[1:])]
    return list(ST[-1][1:])
lean=lambda z:1-max(0,z-1.15)*.075-max(0,.75-z)*.05+.010*math.exp(-((z-1.06)/.05)**2)
side=lambda y,z:at(y)[0]*lean(z)
def section(y):
    w,zb,zt,r=at(y); P=[(0,zb),(w*.8,zb)]; P+=[(w-.06+.06*math.sin(a),zb+.06-.06*math.cos(a)) for a in(.4,1.1)]; n=9; P+=[(w,zb+.09+(zt-r-zb-.09)*i/n) for i in range(n+1)]; P+=[(w-r+r*math.cos(a),zt-r+r*math.sin(a)) for a in(.3,.6,.9,1.2,1.45)]; P+=[(w*.45,zt+.012),(0,zt+.018)]
    H=[V((x*lean(z),y,z)) for x,z in P]; return H+[V((-q.x,q.y,q.z)) for q in H[-2:0:-1]]
def patch(f,nu,nv,m):                             # a sheet laid over the bodywork
    bm=bmesh.new(); G=[[bm.verts.new(f(i/nu,j/nv)) for j in range(nv+1)] for i in range(nu+1)]
    for i in range(nu):
        for j in range(nv): bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); c=bm.faces[0] if 0 else None; return finish(bm,m,None,0,True)
def seam(pts,s,r=.0045,m='dark'): tube([(s*(side(y,z)+.001),y,z) for y,z in pts],r,m,6)
def van():
    B=lambda *a,m='metal',b=.01,xf=None:box(*a,m,b,xf)
    ys=[]; 
    for a,b in zip(ST,ST[1:]): n=max(1,round((b[0]-a[0])/.16)); ys+=[a[0]+(b[0]-a[0])*i/n for i in range(n)]
    bm=bmesh.new(); L=[[bm.verts.new(p) for p in section(y)] for y in ys+[ST[-1][0]]]; N=len(L[0]); bm.faces.new(L[0]); bm.faces.new(L[-1][::-1])
    for A,C_ in zip(L,L[1:]): [bm.faces.new((A[i],C_[i],C_[(i+1)%N],A[(i+1)%N])) for i in range(N)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('b',me); sc.collection.objects.link(o); cut=[]
    for y in(-1.55,1.5):                          # real wheel wells
        for s in(-1,1): bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.445,depth=.62,location=(s*.93,y,.40),rotation=(0,R,0)); c=bpy.context.object; cut.append(c); q=o.modifiers.new('w','BOOLEAN'); q.object=c; q.operation='DIFFERENCE'
    dg=bpy.context.evaluated_depsgraph_get(); src=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); [bpy.data.objects.remove(c) for c in cut+[o]]
    well=lambda f:any((c.y+1.55)**2+(c.z-.40)**2<.44**2 or (c.y-1.5)**2+(c.z-.40)**2<.44**2 for c in[f.calc_center_median()])
    kind=lambda f:'dark' if well(f) else 'vanr' if f.calc_center_median().z<.62 else 'vanw'
    for m in('vanw','vanr','dark'):
        bm=bmesh.new(); bm.from_mesh(src); bmesh.ops.delete(bm,geom=[f for f in bm.faces if kind(f)!=m],context='FACES')
        ob=finish(bm,m,None,0,m!='dark'); e=ob.modifiers.new('e','EDGE_SPLIT'); e.split_angle=.62
    for s in(-1,1):
        for y in(-1.55,1.5): tube([(s*(side(y,.6)+.004),y+.46*math.cos(a),.40+.46*math.sin(a)) for a in[math.pi*(-.10+1.2*i/22) for i in range(23)]],.022,'dark',8)
        # cab window, its rubber, door seams, handle, mirror
        win=[(-1.50,1.25),(-.46,1.25),(-.46,1.93),(-1.02,1.93)]; f=lambda u,v:(lambda y0,y1:V((s*(side(0,1.25+.68*v)+.004),y0+(y1-y0)*u,1.25+.68*v)))(-1.50+.48*v,-.46)
        patch(f,6,6,'glass2'); loop=[(-1.50,1.25),(-.98,1.25),(-.46,1.25),(-.46,1.6),(-.46,1.93),(-.75,1.93),(-1.02,1.93),(-1.26,1.59),(-1.50,1.25)]; seam(loop,s,.015); seam([(-1.18,1.25),(-1.18,1.70)],s,.010)
        seam([(-1.02,1.99),(-.37,1.99),(-.37,1.2),(-.37,.46),(-.98,.46)],s); seam([(-1.62,1.2),(-1.20,1.0),(-1.12,.80)],s); seam([(-.30,1.99),(-.30,1.2),(-.30,.46)],s); seam([(.92,1.99),(.92,1.2),(.92,.62)],s); seam([(-.30,1.99),(.3,1.99),(.92,1.99)],s)
        x=side(0,1.06); B(*sorted((s*(x+.005),s*(x+.030))),-.58,-.43,1.10,1.125,b=.008); B(*sorted((s*(x+.005),s*(x+.028))),-.24,-.10,1.10,1.125,b=.008); seam([(-1.0,1.03),(0,1.03),(.98,1.03)],s,.008,'metal'); seam([(.92,1.12),(1.6,1.12),(2.30,1.12)],s,.012,'dark')
        seam([(-.95,2.02),(0,2.045),(1.2,2.045),(2.3,2.02)],s,.014,'vanw')
        tube([(s*.96,-1.42,1.30),(s*1.10,-1.47,1.36),(s*1.12,-1.47,1.52)],.010,'metal',7); B(*sorted((s*1.035,s*1.215)),-1.50,-1.45,1.36,1.66,m='dark',b=.022); B(*sorted((s*1.05,s*1.20)),-1.452,-1.444,1.38,1.64,m='glass2',b=.004)
        # nose: round lamps in chrome, orange indicators
        p=M.Translation((s*.66,-2.40,.82))@M.Rotation(R,4,'X'); lathe([(.128,-.03),(.140,.02),(.128,.052),(.105,.045),(.100,.02)],'metal',p,32); lathe([(.101,.0),(.101,.03),(.075,.058),(.035,.070)],'glowlamp',p,28)
        B(*sorted((s*.55,s*.78)),-2.455,-2.41,.575,.635,m='yellow2',b=.012); B(*sorted((s*.88,s*.955)),2.40,2.475,.78,1.12,m='red2',b=.02); B(*sorted((s*.885,s*.95)),2.44,2.48,.70,.77,m='white',b=.01)
        # back doors
        B(*sorted((s*.12,s*.74)),2.448,2.462,1.38,1.86,m='glass2',b=.004); q=[(s*.12,1.38),(s*.74,1.38),(s*.74,1.86),(s*.12,1.86),(s*.12,1.38)]; tube([(a,2.462,b_) for a,b_ in q],.014,'dark',6); [B(*sorted((s*.80,s*.87)),2.44,2.475,z,z+.09,b=.008) for z in(.62,1.2,1.75)]
        tube([(s*.86*.6,2.50,.40),(s*.93,2.49,.42),(s*1.0,2.38,.43),(s*1.0,2.1,.43)],.045,'metal',10); tube([(s*.45,-2.52,.44),(s*.85,-2.49,.44),(s*1.0,-2.38,.45),(s*1.015,-2.12,.46)],.050,'metal',10); B(*sorted((s*.36,s*.42)),-2.565,-2.5,.36,.55,m='dark',b=.012)
    # windscreen with a wiper each side
    zt=lambda y:at(y)[2]; g=lambda u,v:(lambda y:V(((u-.5)*2*(.83-.05*v)*lean(zt(y)),y-.006,zt(y)+.012-.030*abs(u*2-1)**6)))(-1.66+.60*v); patch(g,16,8,'glass2'); tube([g(u,v)+V((0,-.004,.003)) for u,v in[(i/10,0) for i in range(11)]+[(1,i/6) for i in range(1,7)]+[(1-i/10,1) for i in range(1,11)]+[(0,1-i/6) for i in range(1,7)]],.016,'dark',7); tube([g(.5,0),g(.5,1)],.007,'dark',5)
    for u in(.18,.58): tube([g(u,-.03)+V((0,-.01,.02)),g(u+.14,.28)+V((0,-.02,.025))],.006,'dark',5); tube([g(u+.02,.18)+V((0,-.012,.014)),g(u+.30,.34)+V((0,-.012,.014))],.008,'dark',5)
    B(-.49,.49,-2.445,-2.40,.68,.98,m='dark',b=.02); [B(-.48,.48,-2.468,-2.435,.705+k*.052,.722+k*.052,b=.006) for k in range(5)]; tube([(-.50,-2.455,.67),(.50,-2.455,.67),(.52,-2.455,.83),(.50,-2.45,.99),(-.50,-2.45,.99),(-.52,-2.455,.83),(-.50,-2.455,.67)],.013,'metal',8)
    tube([(-.55,-2.52,.44),(0,-2.53,.44),(.55,-2.52,.44)],.050,'metal',10); tube([(-.6,2.50,.40),(.6,2.50,.40)],.045,'metal',10); B(-.17,.17,-2.592,-2.578,.375,.505,m='white',b=.006); B(-.17,.17,2.545,2.555,.50,.62,m='white',b=.006); B(-.008,.008,2.45,2.47,.45,2.0,m='dark',b=.003); B(.02,.05,2.455,2.50,1.02,1.22,b=.008); B(-.95,.95,-2.2,2.3,.28,.37,m='dark',b=.03)
    for s in(.44,.80): tube([(s,2.50,.66),(s,2.53,1.3),(s,2.52,2.02),(s*.98,2.40,2.24),(s*.97,2.15,2.235)],.013,'metal',7)
    for z in(.78,1.05,1.32,1.59,1.86): tube([(.44,2.53,z),(.80,2.53,z)],.011,'metal',6)
    tube([(-.62,2.0,.33),(-.66,2.4,.33),(-.66,2.62,.30)],.032,'metal',10); tube([(.82,-1.84,1.18),(.84,-1.80,2.05)],.004,'metal',5)
    # roof: a giant wrapped candy and an old loudspeaker
    p=M.Translation((0,.75,2.53))@M.Rotation(R,4,'Y'); lathe([(.05,-.40),(.17,-.36),(.27,-.25),(.32,-.10),(.33,0),(.32,.10),(.27,.25),(.17,.36),(.05,.40)],'red2',p,40)
    for k in range(6): a=k*math.tau/6; tube([p@V((r*math.cos(a+t*1.0),r*math.sin(a+t*1.0),z)) for t,r,z in((0,.10,-.385),(.2,.215,-.32),(.4,.300,-.18),(.6,.336,0),(.8,.300,.18),(1.0,.215,.32),(1.2,.10,.385))],.032,'white',6)
    for s in(-1,1):
        bm=bmesh.new(); A=[[bm.verts.new(p@V((r*math.cos(a)*(1+.10*math.cos(a*9)*q),r*math.sin(a)*(1+.10*math.cos(a*9)*q),s*z))) for a in[i*math.tau/54 for i in range(54)]] for r,z,q in((.045,.39,0),(.11,.47,.6),(.21,.58,1),(.27,.66,1.2),(.262,.665,1.2),(.10,.50,.6),(.03,.43,0))]
        for a,b in zip(A,A[1:]): [bm.faces.new((a[i],b[i],b[(i+1)%54],a[(i+1)%54])) for i in range(54)]
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'red2',None,0,True); B(*sorted((s*.20,s*.26)),.70,.80,2.17,2.28,m='dark',b=.01)
    p=M.Translation((0,-.55,2.33))@M.Rotation(R,4,'X'); lathe([(.035,-.22),(.05,-.12),(.06,-.02),(.10,.10),(.19,.20),(.20,.21),(.185,.205),(.09,.09),(.03,-.02)],'metal',p,28); B(-.03,.03,-.50,-.42,2.13,2.30,m='dark')
def wheel():
    x=M.Rotation(R,4,'Y'); lathe([(.235,-.095),(.30,-.115),(.345,-.110),(.368,-.085),(.371,-.045),(.362,-.040),(.362,-.030),(.371,-.025),(.372,.025),(.362,.030),(.362,.040),(.371,.045),(.368,.085),(.345,.110),(.30,.115),(.235,.095)],'dark',x,44)
    for s in(-1,1): q=x@M.Diagonal((1,1,s,1)); lathe([(.242,.090),(.246,.112),(.232,.116),(.222,.070),(.195,.055),(.150,.085),(.120,.092)],'vanr',q,36); lathe([(.125,.086),(.118,.112),(.080,.132),(.030,.142)],'metal',q,28); [lathe([(.012,.088),(.012,.104)],'dark',q@M.Rotation(k*math.tau/8,4,'Z')@M.Translation((.172,0,-.012)),8) for k in range(8)]
