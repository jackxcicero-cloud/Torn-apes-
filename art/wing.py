"""The station corridor of the Parasite Lab: a concrete hallway of steel and tube lights with three test cells on each side.
usage: LM=2048 python wing.py TEXDIR OUTDIR SAMPLES. Corridor x -38..-10, y -16.5..-10.5. Cells are 7.6 wide and 6 deep"""
import kit; from kit import *
kit.SEG=1; random.seed(9); H=3.2; CH=3.9; X=(-15,-24,-33); setup(H,[(-38,-10.3,-16.5,-10.5)],0,[(0,.16,'dark',.02)])
def W(x0,x1,y0,y1,z0,z1,m,b=.012): box(x0,x1,y0,y1,z0,z1,m,b); col(x0,x1,y0,y1,z0,z1)
def tubes(x,y,z,e,c=(.80,.95,1),w=.8):
    box(x-w,x+w,y-.16,y+.16,z-.08,z,'metal',.01); [box(x-w+.05,x+w-.05,y+s-.03,y+s+.03,z-.12,z-.08,'glow',0) for s in(-.08,.08)]; l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=w*2; l.size_y=.25; l.energy=e; l.color=c; o=bpy.data.objects.new('l',l); o.location=(x,y,z-.15); sc.collection.objects.link(o)
sheet((-38,-10.3,-16.5,-10.5),0,'floor'); sheet((-38,-10.3,-16.5,-10.5),H,'ceil',True); W(-38.3,-38,-16.5,-10.5,0,H,'slate')
W(-10.4,-10.3,-16.5,-14.8,0,H,'slate'); W(-10.4,-10.3,-12.2,-10.5,0,H,'slate'); box(-10.4,-10.3,-14.8,-12.2,2.55,H,'slate',0)
box(-37.98,-37.9,-14.8,-12.2,0,2.6,'dark',.01); [box(-37.92,-37.86,-14.7,-12.3,.1+.25*k,.28+.25*k,'metal',.02) for k in range(10)]; [box(-37.94,-37.85,*sorted((-13.5+q*1.3,-13.5+q*1.5)),0,2.7,'hazard',.01) for q in(-1,1)]
for x in(-13,-19.5,-26,-32.5): tubes(x,-13.5,H-.05,52)
for y,r in((-16.35,.07),(-16.15,.045),(-10.68,.07)): pipe((-38,y,H-.22),(-10.4,y,H-.22),r,'metal')
[lathe([(.10,-.03),(.10,.03)],'dark',M.Translation((x,-16.35,H-.22))@M.Rotation(R,4,'Y'),14) for x in range(-36,-11,4)]
for x in(-19.5,-28.5): [ (box(x-.22,x+.22,y-.06,y+.06,0,H,'metal',.02),pcol(place(x,y),-.22,.22,-.06,.06,0,H)) for y in(-16.42,-10.58)]
n=0
for s in(1,-1):                                       # s=1: cells on the +y side
    for cx in X:
        Y=lambda d:(-10.5+d) if s>0 else (-16.5-d)    # d metres into the cell
        def B(x0,x1,d0,d1,z0,z1,m,b=.012,c=False):
            a,e=sorted((Y(d0),Y(d1))); box(x0,x1,a,e,z0,z1,m,b)
            if c: col(x0,x1,a,e,z0,z1)
        x0,x1=cx-3.8,cx+3.8; rect=(x0,x1,*sorted((Y(.3),Y(6.3)))); sheet(rect,0,'padf'); sheet(rect,CH,'tile',True)
        B(x0-.7,x0,.0,6.6,0,CH,'padw',.01,True); B(x1,x1+.7,.0,6.6,0,CH,'padw',.01,True); B(x0-.3,x1+.3,6.3,6.6,0,CH,'padw',.01,True)
        B(x0,x1,0,.3,0,.66,'dark',.012,True); B(x0-.7,x1+.7,0,.3,2.45,CH,'slate',.012,True); B(cx-.06,cx+.06,.02,.28,.66,2.45,'metal',.01,True); B(x0-.72,x0,-.012,.0,0,H,'slate',0); B(x1,x1+.72,-.012,0,0,H,'slate',0)
        B(x0,x1,-.05,.0,.60,.68,'hazard',.004); B(x0,x1,-.05,.0,2.45,2.53,'dark',.004); B(x0,x0+.05,-.03,.32,.66,2.45,'dark',.004); B(x1-.05,x1,-.03,.32,.66,2.45,'dark',.004)
        anchor(f'cglass{n}',place(cx,Y(.15),0 if s>0 else math.pi)); anchor(f'cell{n}',place(cx,Y(3.4),0 if s>0 else math.pi)); tubes(cx-1.8,Y(3.3),CH,58,(.95,1,.94),.65); tubes(cx+1.8,Y(3.3),CH,58,(.95,1,.94),.65)
        # the station: a steel desk under the window with a screen and three buttons
        dx=cx-1.55; B(dx-1.5,dx+1.5,-.78,-.08,.47,.52,'metal',.012); [B(dx+q*1.3-.16,dx+q*1.3+.16,-.74,-.12,0,.47,'metal',.01) for q in(-1,1)]; B(dx-.75,dx+1.42,-.70,-.30,.52,.56,'dark',.015); a,e=sorted((Y(-.78),Y(-.08))); col(dx-1.5,dx+1.5,a,e,0,.52)
        r=0 if s>0 else math.pi; f=lambda u,d,z:place(cx+(u if s>0 else -u),Y(d),r,z) if 0 else place(dx+u,Y(d),r,z)
        p=place(dx-1.12,Y(-.36),r,.52); box(-.29,.29,-.16,.20,0,.46,'dark',.03,p); box(-.25,.25,-.175,-.15,.05,.42,'slate',.012,p); anchor(f'cmon{n}',p@place(0,-.178,0,.235))
        [anchor(f'cbtn{n}_{k}',f(-.45+.62*k,-.50,.56)) for k in range(3)]; [anchor(f'clab{n}_{k}',f(-.45+.62*k,-.26,.565)) for k in range(3)]; anchor(f'csign{n}',place(cx,Y(-.02),r,2.80)); anchor(f'cman{n}',place(dx+.2,Y(-1.25),r)); chair(cx+1.9,Y(-.9),r+2.6,'metal')
        n+=1
for x,y,c in((-37.2,-11.2,'yellow'),(-37.3,-15.7,'blue'),(-11.1,-15.9,'red')): barrel(x,y,c)
for x in(-19.5,-28.5): [alarm(x,y,2.7,q,0,6) if 0 else None for y,q in((-16.3,1),)]
solo('cellglass',lambda:box(-3.75,3.75,-.02,.02,.68,2.45,'glass2',0))
export('labwing')
