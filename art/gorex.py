"""The wettest pieces: a bone of the back, an eyeball with its nerve, a torn neck, a claw mark, a lump of wall. Colour sits on the corners, no pictures. usage: python gorex.py OUT.glb PREVIEW.png"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sculpt import *
OUT,PREV=sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context; sc=C.scene
def piece(n,c,paint,tris):
    x,y,z=c.done(); col=paint(c,x,y,z); ao=.55+.45*sm(-.004,.004,c.at(gaussian_filter(c.f,3))-c.at(c.f)*0); o=mesh(n,c.v,c.t,np.clip(col*ao[:,None],0,1)); C.view_layer.objects.active=o; o.select_set(True); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,tris/len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier='d'); o.select_set(False); m=mat('wet','ffffff',.28)
    if not m.get('v'): m['v']=1; nt=m.node_tree; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='paint'; nt.links.new(a.outputs[0],next(k for k in nt.nodes if k.type=='BSDF_PRINCIPLED').inputs['Base Color'])
    o.data.materials.append(m); print(n,len(o.data.polygons)); return o
P=lambda v,h:np.tile(hexc(h),(len(v),1)); out=[]
# one bone of the back, 3.4 cm high, with red meat still on it
c=Clay((-.05,-.05,-.03),(.05,.055,.03),.0011,2); c.f=c.cap((0,-.004,-.012),(0,-.004,.012),.0155,.0155); c.f=np.maximum(c.f,np.abs(c.Z)-.0135); c.add(c.cap((.010,.010,.0),(.036,.018,-.004),.006,.0035),.008); c.add(c.cap((0,.010,.001),(0,.044,-.010),.0065,.003),.008); c.add(c.cap((.008,.012,.004),(.012,.018,.016),.004,.003),.005); c.add(c.cap((.016,-.012,-.016),(.013,-.016,.016),.0045,.003),.006); n1=c.noise(.007); c.f=c.f+.0009*n1; 
def pv(c,x,y,z): b=c.at(n1); s=P(x,'e2cfae'); s=mix(s,'8e1a14',sm(-.1,1.1,b)); s=mix(s,'5a0808',sm(.0105,.0135,np.abs(z))*.9); s=mix(s,'b3382c',sm(.8,1.8,-b)*.6); return s
out.append(piece('vert',c,pv,420))
# an eyeball: wet white, veins, a brown ring, and the root of the nerve at the back (front is -Y)
c=Clay((-.04,-.04,-.04),(.04,.05,.04),.0010,3); c.f=c.ell((0,0,0),(.030,.030,.030)); c.add(c.ell((0,-.020,0),(.016,.0135,.016)),.004); c.add(c.cap((0,.026,0),(.002,.046,-.003),.0095,.0062),.012); n2=c.noise(.005)
def pe(c,x,y,z): r=np.hypot(x,z); f=y<0; a=np.arctan2(z,x); s=P(x,'efe6da'); v=sm(.18,.0,np.abs(np.sin(a*5+np.sin(y*160)*1.1+c.at(n2)*.35)))*sm(-.026,.012,y); s=mix(s,'b01c18',v*.85); s=mix(s,'8e1210',sm(.008,.024,y)); s=mix(s,'5d3413',f*sm(.0150,.0142,r)); s=mix(s,'a06a2c',f*sm(.0125,.0085,r)*.8); s=mix(s,'050303',f*sm(.0078,.0070,r)); return s
out.append(piece('ball',c,pe,900))
# what is left of a neck: skin in rags around red meat, with the windpipe. Opens down (-Z)
c=Clay((-.13,-.13,-.12),(.13,.13,.05),.0024,4); a=np.arctan2(c.Y,c.X); r=np.hypot(c.X,c.Y); edge=-.040-.020*np.sin(a*5+1)-.014*np.sin(a*11)-.008*np.sin(a*23+2); wall=np.maximum(np.abs(r-(.088+.10*np.clip(-c.Z,0,1)*.35))-.0055,np.maximum(c.Z-.012,edge-c.Z)); c.f=wall; c.add(c.ell((0,0,.0),(.088,.088,.034)),.01)
for i in range(11): t=i*2.4; q=.058*math.sqrt((i+.5)/11)*1.2; c.add(c.cap((q*math.cos(t),q*math.sin(t),-.012),(q*1.15*math.cos(t+.2),q*1.15*math.sin(t+.2),-.045-.035*random.random()),.0125,.004,True),.006)
c.add(c.cap((0,-.045,-.01),(0,-.050,-.062),.017,.016),.004); c.cut(c.cap((0,-.050,-.045),(0,-.052,-.09),.0115,.0115),.003); n3=c.noise(.010)
def pn(c,x,y,z): b=c.at(n3); rr=np.hypot(x,y); s=P(x,'8e1613'); s=mix(s,'c2443a',sm(.2,1.6,b)*.7); s=mix(s,'3d0505',sm(.3,1.8,-b)*.8); s=mix(s,'d8b0a0',sm(.060,.030,np.hypot(x,(y+.05))*2.2)*(z<-.03)*.7); s=mix(s,'6b3a1c',sm(.088,.093,rr)*.85); return s
out.append(piece('rag',c,pn,1300))
# three claw marks side by side, cut deep: open along X, lying in XY with Z up
c=Clay((-.11,-.05,-.012),(.11,.05,.018),.0014,5); c.f=np.full(c.X.shape,9.,np.float32)
for i in(-1,0,1):
    L=.088-.016*abs(i); y0=i*.027+.10*c.X**2*8*.12; w=np.clip(1-(c.X/L)**2,0,1)**.6; d=np.sqrt(((c.Y-y0)/np.maximum(w,.05))**2+(c.Z*1.5)**2); lip=np.maximum(np.abs(d-.0075)-.0032,np.abs(c.X)-L); c.add(np.maximum(lip,-(c.Z+.004)),.002); c.add(np.maximum(np.maximum(np.abs(c.Y-y0)-.0075*w,np.abs(c.Z+.001)-.002),np.abs(c.X)-L),.001)
n4=c.noise(.006); c.f=c.f+.0006*n4
def pc(c,x,y,z): b=c.at(n4); s=P(x,'7c0f0d'); s=mix(s,'260203',sm(.004,.000,z)); s=mix(s,'c9584a',sm(.0045,.0075,z)*.8); s=mix(s,'4a0707',sm(.4,1.6,b)*.6); return s
out.append(piece('claw',c,pc,1100))
# a lump torn out of a wall: plaster, slats, paper on one side
c=Clay((-.20,-.09,-.20),(.20,.09,.20),.0036,6); n5=c.noise(.030); a=np.arctan2(c.Z,c.X); r=np.hypot(c.X,c.Z); q=.125+.022*np.sin(a*3+.7)+.018*np.sin(a*7+2)+.010*np.sin(a*13); c.f=np.maximum(r-q,np.abs(c.Y)-.030)+.004*n5
for i in(-2,-1,0,1,2): z0=i*.046; c.add(np.maximum(np.maximum(np.abs(c.Z-z0)-.016,np.abs(c.Y)-.012),np.abs(c.X)-(.155+.02*math.sin(i*2.7))),.002)
def pw(c,x,y,z): b=c.at(n5); s=P(x,'cfc6b2'); s=mix(s,'9c907a',sm(-.2,1.5,b)*.7); inn=sm(.017,.013,np.abs(y)); s=mix(s,'6a4526',inn); s=mix(s,'3f2a17',inn*sm(.6,.9,np.abs(np.sin(z*68)))*.6); pp=(y<-.026); s=mix(s,'5a2420',pp*1.); s=mix(s,'8a4a3c',pp*sm(.1,.3,np.sin(x*62)*np.sin(z*62))); return s
out.append(piece('lump',c,pw,900))
for o in out: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_vertex_color='MATERIAL')
for i,o in enumerate(out): o.location=((i-2)*.24,0,0); k=[3.2,2.8,1,1,.6][i]; o.scale=(k,)*3; o.rotation_euler=[(.3,0,.6),(0,0,.5),(-.9,0,0),(1.0,0,0),(0,0,.4)][i]
l=bpy.data.lights.new('l','AREA'); l.energy=14; l.size=.6; lo=bpy.data.objects.new('l',l); lo.location=(-.5,-1,.9); lo.rotation_euler=(V((0,0,0))-lo.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(lo); w=sc.world=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.3,.33,1); ca=bpy.data.cameras.new('c'); ca.lens=50; co=bpy.data.objects.new('c',ca); co.location=(0,-1.75,.25); co.rotation_euler=(V((0,0,0))-co.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(co); sc.camera=co; sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.render.resolution_x,sc.render.resolution_y=1100,360; sc.render.filepath=PREV; bpy.ops.render.render(write_still=True)
