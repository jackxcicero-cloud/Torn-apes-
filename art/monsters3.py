"""The Stray (a dog that became a man, or the other way round) and the Drowned (an oilskin full of black water). Loaded after monsters2.py, which has the tools.
usage: GAME=1 python monsters2game.py stray|drown OUTDIR, or python monsters3.py stray|drown OUT.png for a picture"""
if 'skeleton' not in globals():
    import sys,os; WHO,PIC=sys.argv[1:3]; sys.argv=[sys.argv[0],'none','none']; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'monsters2.py')).read())
def fur(D,c,r,n,ms,l,bone,low=-.35,down=-1.):
    v={m:([],[]) for m in ms}; big=3.6 if GAME else 1.; n=int(n*.07) if GAME else n
    for i in range(n):
        u=random.uniform(0,math.tau); w=random.uniform(low,1); q=V((math.cos(u)*math.sqrt(1-w*w),math.sin(u)*math.sqrt(1-w*w),w)); p=V(c)+V((q.x*r[0],q.y*r[1],q.z*r[2])); nr=V((q.x/r[0],q.y/r[1],q.z/r[2])).normalized(); d=(nr*.55+V((0,.25,down))+V((random.gauss(0,.22),random.gauss(0,.22),random.gauss(0,.2)))).normalized(); L=l*random.uniform(.6,1.3); sd=d.cross(nr).normalized()*random.uniform(.004,.009)*big; vs,fs=v[random.choice(ms)]; k=len(vs); e=p+d*L*.55+nr*.012; vs+=[p-sd,p+sd,e+sd*.7,e-sd*.7,p+d*L]; fs+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
    for m,(vs,fs) in v.items():
        if fs: me=bpy.data.meshes.new('f'); me.from_pydata([tuple(q) for q in vs],[],fs); o=bpy.data.objects.new('f',me); C.scene.collection.objects.link(o); D.stick(o,bone,m)
def stray():
    SH,EL,WR,PM=(.235,.05,-.330),(.630,.085,-.345),(1.020,.03,-.330),(1.180,.02,-.330); HI,KN,AN,TO=(.115,.06,-.960),(.150,-.02,-1.250),(.140,.100,-1.500),(.155,-.09,-1.565)
    F=[[(a-.05,b*.92,c_),(d-.05,e*.92,f),(g-.03,h*.92,i)] for (a,b,c_),(d,e,f),(g,h,i) in([(1.205,-.052,-.325),(1.320,-.066,-.320),(1.420,-.068,-.355)],[(1.222,.000,-.322),(1.350,.000,-.314),(1.460,.000,-.352)],[(1.215,.052,-.324),(1.330,.062,-.318),(1.430,.066,-.354)],[(1.185,.098,-.328),(1.280,.122,-.326),(1.365,.130,-.360)],[(1.110,-.070,-.345),(1.185,-.145,-.352),(1.255,-.200,-.372)])]
    c=Clay((-1.56,-.50,-1.68),(1.56,.44,.34),H,11); a,b=c.ell,c.cap
    # a greyhound's chest on a starving man: deep ribs, no belly, hips that stick out
    c.f=a((0,.035,-.45),(.200,.195,.210)); c.add(a((0,-.02,-.58),(.135,.140,.130)),.08); c.add(a((0,.075,-.77),(.098,.085,.150)),.09); c.add(a((.055,.06,-.935),(.095,.110,.085)),.06); c.add(a((.095,.205,-.345),(.085,.060,.095)),.05); c.add(b((.04,.08,-.270),(.235,.05,-.325),.082,.086),.07); c.add(b((0,.09,-.290),(0,.035,-.060),.088,.080),.07)
    for k in range(9): c.add(a((0,.232-.0034*(k-2)**2,-.300-.066*k),(.026,.034,.026)),.022)
    # the head: a dog's, with a man's jaw muscles and a man's row of teeth
    c.add(a((0,.045,.040),(.098,.118,.096)),.04); c.add(a((.062,.020,-.045),(.052,.072,.062)),.04); c.add(b((0,-.045,-.005),(0,-.318,-.058),.072,.043),.05); c.add(b((0,-.03,-.085),(0,-.285,-.118),.050,.028),.03); c.add(a((0,-.345,-.040),(.034,.026,.024)),.014); c.add(a((.050,-.075,.062),(.036,.036,.022)),.025)
    c.cut(a((.056,-.104,.030),(.027,.030,.024)),.010); c.cut(a((.014,-.368,-.040),(.009,.014,.008)),.004)
    mz=-.078-.10*np.clip(c.Y+.34,0,.3)+.10*np.clip(c.Y+.09,0,.2); c.cut(np.maximum(np.maximum(np.abs(c.Z-mz)-(.011+.030*np.clip((-.06-c.Y)/.25,0,1)),c.A-.088),c.Y-.0),.005)
    ear=np.maximum(a((.118,.060,.150),(.046,.026,.105)),-a((.124,.030,.150),(.030,.026,.080))); c.add(ear,.018); c.cut(a((.165,.05,.205),(.030,.06,.026)),.004)
    c.add(b(SH,EL,.078,.056),.06); c.add(a((.40,.045,-.318),(.120,.062,.066)),.04); c.add(a(EL,(.060,.062,.058)),.025); c.add(b(EL,WR,.058,.044),.03); c.add(a((.76,.07,-.338),(.120,.060,.058)),.04); c.add(a((1.110,.020,-.330),(.100,.088,.048)),.035)
    for f in F: c.add(b(f[0],f[1],.030,.026),.014); c.add(a(f[1],(.032,.032,.030)),.009); c.add(b(f[1],f[2],.026,.018),.008)
    c.add(b(HI,KN,.098,.062),.05); c.add(b(KN,AN,.058,.040),.03); c.add(b((.140,.090,-1.52),(.158,-.110,-1.585),.046,.052),.025)
    for k in(-1,0,1): c.add(a((.158+k*.032,-.150,-1.592),(.022,.040,.022)),.010)
    big,mid,fine=c.noise(.06),c.noise(.022),c.noise(.009); rib=np.clip((-.33-c.Z)/.05,0,1)*np.clip((c.Z+.66)/.05,0,1)*np.clip((.26-c.A)/.03,0,1); c.f=c.f+mid*.0016+.0085*rib*np.sin((c.Z+.35*c.A+.10*c.Y)*118)*np.clip((c.A-.03)/.05,0,1)
    x,y,z=c.done(); A=np.abs(x); B1,B2,B3=c.at(big),c.at(mid),c.at(fine); s=np.tile(hexc('b08d7e'),(len(x),1)); s=mix(s,'7c5650',sm(-.2,1.6,B1)*.6); s=mix(s,'d8bfae',sm(.3,1.8,-B1+B2*.3)*.5); s=mix(s,'7d2b26',sm(1.0,2.2,B2+B1*.3)*.7); rough=np.full(len(x),.6)
    hide=np.maximum.reduce([sm(.02,.14,y)*sm(-1.05,-.85,z)*(A<.30),sm(.32,.22,np.abs(A-.72))*sm(.0,.10,y+.02),sm(.02,.09,z)*sm(-.06,.02,y),sm(.00,.06,z+.02)*sm(-.10,-.03,y)*.7]); pat=sm(-.15,.25,hide*1.35-.72+.30*B1+.14*B2+.05*B3); s=mix(s,'2c211b',pat); s=mix(s,'57402f',pat*sm(.2,1.4,B3+B2*.4)*.7); rough=np.where(pat>.5,.95,rough)
    muz=sm(-.10,-.20,y)*(z>-.2); s=mix(s,'4b3934',muz*.55); s=mix(s,'0e0a0a',sm(-.325,-.335,y)*(z>-.075)); rough=np.where((y<-.33)&(z>-.075),.15,rough)
    mzv=-.078-.10*np.clip(y+.34,0,.3)+.10*np.clip(y+.09,0,.2); op=.011+.030*np.clip((-.06-y)/.25,0,1); inn=sm(.006,-.004,np.abs(z-mzv)-op)*(y<-.01)*(A<.088); s=mix(s,'1a0304',inn); lip=sm(.030,.008,np.abs(z-mzv)-op)*(y<.01)*(A<.11)*(1-inn); s=mix(s,'5d1115',lip*sm(-1.2,.6,B2)); eye=sm(.045,.022,np.sqrt((A-.056)**2+(y+.100)**2+(z-.030)**2)); s=mix(s,'20100e',eye*.95)
    gore=np.maximum(sm(.98,1.25,A)*sm(-.5,1.1,B1+.6*B2+1.4*sm(1.05,1.3,A)),sm(-.07,-.16,z)*sm(-.02,-.20,y)*sm(-1.,.6,B2)*(z>-.2)); gore=np.maximum(gore,(y<-.05)*(z<-.28)*(z>-.8)*(A<.16)*sm(.2,1.1,B2*.6+B1*.5)*.9); s=mix(s,'4a0604',gore*.9); rough=np.where(gore>.5,.2,rough)
    col_=sm(-.155,-.160,z)*sm(-.235,-.230,z)*(A<.16); s=mix(s,'6b2a22',col_*.6)
    D=Doll(skeleton(((0,.07,-.95),(0,.07,-.300)),((0,.05,-.13),(0,.02,.14)),((0,-.03,-.06),(0,-.20,-.12)),SH,EL,WR,PM,HI,KN,AN,TO,F)); D.body(mesh('stray',c.v,c.t,s,rough,skin('strayp')),weigher(-.19,.17,.24,-.98,1.06))
    leather,brass,steel,glow,pup,tooth,claw,tongue=mat('collar','7a1512',.45),mat('brassy','b58a34',.3,1),mat('steely','7f8184',.35,1),mat('glowd','ffd27a',.2,0,2.),mat('pupd','050202',.05),mat('toothd','d6c69a',.35),mat('clawd','2a1c14',.4),mat('tongued','8a2f35',.3)
    for s_ in(1,-1):
        D.ball((s_*.0545,-.102,.030),.0215,glow,'head'); D.ball((s_*.0580,-.1215,.031),.0062,pup,'head')
        for i in range(8):          # people's teeth, too many of them
            t=i/7; yy=-.300+.235*t; xx=(.030+.030*t); m_=-.078-.10*(yy+.34); o_=.011+.030*min(1,max(0,(-.06-yy)/.25)); D.tube([(s_*xx,yy,m_+o_+.010),(s_*xx,yy-.002,m_+o_-.016)],[.0115,.0085],tooth,'head',6,1); D.tube([(s_*xx*.92,yy+.008,m_-o_-.010),(s_*xx*.92,yy+.008,m_-o_+.013)],[.0105,.0078],tooth,'head',6,1)
        D.tube([(s_*.026,-.312,-.070),(s_*.028,-.318,-.112),(s_*.027,-.314,-.128)],[.012,.008,.002],tooth,'head',7,2)
        for i,f in enumerate(F): S='L' if s_>0 else 'R'; a_,b_=V(sg(f[1],s_)),V(sg(f[2],s_)); d=(b_-a_).normalized(); D.tube([b_-d*.012,b_+d*.030+V((0,0,-.006)),b_+d*.072+V((0,0,-.034))],[.0165,.012,.0012],claw,f'f{i}b{S}',8,3)
        for k in(-1,0,1): D.tube([(s_*.158+k*.032,-.178,-1.590),(s_*.158+k*.034,-.215,-1.606)],[.013,.002],claw,'foot'+('L' if s_>0 else 'R'),7,2)
    D.tube([(0,-.10,-.098),(0,-.24,-.108),(.02,-.33,-.135),(.045,-.345,-.195)],[.026,.028,.022,.010],tongue,'head',9,5,.45)
    # the collar he never got off, a broken chain, and his name
    D.tube([(.108*math.sin(t),.070-.112*math.cos(t),-.205+.020*math.cos(t)) for t in np.linspace(0,math.tau,17)],.021,leather,'spine',8,3,1.)
    for t in np.linspace(0,math.tau,13)[:-1]: p=V((.128*math.sin(t),.070-.132*math.cos(t),-.205+.020*math.cos(t))); D.ball(p,.0085,brass,'spine',seg=8)
    D.ball((0,-.085,-.262),.036,brass,'spine',(1,.16,1)); P=V((.03,-.075,-.215))
    for k in range(9): q=P+V((.012*k,-.006*k-.004*(k%2),-.034*k)); D.tube([q+V((.014*math.cos(t)*(1 if k%2 else .3),.014*math.cos(t)*(.3 if k%2 else 1),.024*math.sin(t))) for t in np.linspace(0,math.tau,9)],.0052,steel,'spine',5,2)
    hs=[mat('hairS1','2a1f19',.9),mat('hairS2','4b382a',.9),mat('hairS3','18110e',.9)]; fur(D,(0,.13,-.265),(.215,.130,.150),6200,hs,.11,'spine'); fur(D,(0,.19,-.55),(.085,.075,.300),3600,hs,.085,'spine',0); fur(D,(0,.07,.060),(.070,.080,.075),1100,hs,.060,'head',.2)
    D.tube([(0,.150,-.93),(.01,.27,-.97),(.03,.38,-1.10),(.0,.43,-1.27)],[.030,.022,.015,.004],mat('tail','3a2b22',.9),'spine',8,5)
    return D
def drowned():
    SH,EL,WR,PM=(.205,.05,-.345),(.620,.07,-.350),(1.040,.03,-.340),(1.155,.015,-.340); HI,KN,AN,TO=(.100,.05,-1.060),(.112,.0,-1.560),(.112,.065,-2.050),(.125,-.13,-2.120)
    F=[[(1.140,-.036,-.336),(1.285,-.052,-.330),(1.425,-.054,-.362)],[(1.152,.000,-.334),(1.315,.000,-.324),(1.470,.000,-.360)],[(1.146,.036,-.335),(1.295,.048,-.328),(1.440,.052,-.362)],[(1.125,.066,-.338),(1.245,.092,-.334),(1.365,.102,-.364)],[(1.070,-.036,-.348),(1.140,-.108,-.355),(1.215,-.168,-.372)]]
    c=Clay((-1.56,-.40,-2.24),(1.56,.44,.36),H,21); a,b=c.ell,c.cap
    # the coat: a hood that is too big, a cape, sleeves like bells, hanging wet to the knees
    c.f=np.maximum(a((0,.045,.020),(.172,.190,.205)),-a((0,.010,.000),(.140,.165,.172))); c.cut(a((0,-.175,-.015),(.118,.150,.158)),.012); c.add(b((0,.130,.165),(0,.270,.090),.045,.008),.06); c.add(b((.128,-.055,-.150),(.030,-.075,-.215),.030,.026),.03); c.add(b((0,.06,-.170),(0,.06,-.260),.105,.130),.05)
    c.add(a((0,.05,-.430),(.215,.150,.190)),.07); c.add(b((.03,.06,-.300),(.205,.05,-.345),.098,.098),.07); r=.165+.155*np.clip((-.62-c.Z)/.92,0,1)+.012*np.sin(np.arctan2(c.X,c.Y)*9+1)*np.clip((-.80-c.Z)/.5,0,1); rad=np.sqrt(c.X**2+((c.Y-.045)*1.28)**2); hem=-1.545+.035*np.sin(np.arctan2(c.X,c.Y)*5)+.02*np.sin(np.arctan2(c.X,c.Y)*13)
    coat=np.maximum(np.maximum(rad-r,c.Z+.46),hem-c.Z); coat=np.maximum(coat,-np.maximum(rad-r+.044,c.Z+1.02)); c.add(coat*.85,.05)
    c.add(b(SH,EL,.100,.088),.06); tx=np.clip((c.A-.62)/.36,0,1); sl=np.sqrt((c.Y-.05)**2+(c.Z+.345+.018*tx)**2); sleeve=np.maximum(np.maximum(sl-(.086+.040*tx),.60-c.A),c.A-.985-.012*np.sin(np.arctan2(c.Z+.345,c.Y-.05)*4)); sleeve=np.maximum(sleeve,-np.maximum(sl-(.050+.040*tx),.80-c.A)); c.add(sleeve,.03)
    c.add(b((.66,.06,-.348),WR,.040,.037),.004); c.add(a((1.105,.012,-.340),(.078,.066,.034)),.02)
    for f in F: c.add(b(f[0],f[1],.0205,.0180),.014); c.add(a(f[1],(.0235,.0235,.0220)),.007); c.add(b(f[1],f[2],.0180,.0105),.006)
    c.add(b(HI,KN,.085,.066),.02); c.add(b(KN,AN,.070,.064),.03); c.add(a((.112,.045,-1.66),(.088,.092,.022)),.008); c.add(b((.112,.055,-2.075),(.132,-.13,-2.115),.066,.060),.02); c.f=np.maximum(c.f,-(c.Z+2.165))
    big,mid,fine=c.noise(.07),c.noise(.022),c.noise(.009); inC=np.clip((c.Z+1.56)/.03,0,1)*np.clip((.97-c.A)/.02,0,1); c.f=c.f+inC*(.0038*np.sin(c.X*60+c.Z*26+big*2.8)+.0016*mid)+.0055*inC*np.sin(c.A*92+c.Y*20+big*2.5)*np.exp(-((c.A-.60)/.10)**2)*(c.Z>-.6)
    x,y,z=c.done(); A=np.abs(x); B1,B2,B3=c.at(big),c.at(mid),c.at(fine); th=np.arctan2(x,y)
    oil=(z>-1.60)&(A<.995)&~((z<-1.02)&(np.sqrt(x**2+((y-.045)*1.28)**2)<.20)); inside=((A>.80)&(np.sqrt((y-.05)**2+(z+.363)**2)<.075)&(A<.985)); s=np.tile(hexc('d6a313'),(len(x),1)); s=mix(s,'a8740c',sm(-.2,1.7,B1)*.7); s=mix(s,'ecc44a',sm(.4,1.8,-B1+B2*.4)*.45); s=mix(s,'5d3f0c',sm(.9,1.9,B2+.4*B1)*.55)
    tide=sm(-.95,-1.5,z+.10*B1); s=mix(s,'39401c',tide*.85); s=mix(s,'1c2413',tide*sm(.0,1.1,B2+B1*.4)*.7); run=sm(.55,.95,np.sin(th*17+B1*1.4)*.6+.35*B2)*sm(-.35,-.6,z); s=mix(s,'46400f',run*.6); rough=np.full(len(x),.26)
    plac=sm(.0085,.0045,np.abs(x-.02))*(y<0)*(z<-.24)*(z>-1.5); s=mix(s,'3a2507',plac*.9); s=mix(s,'120b04',sm(.022,.012,np.abs(A-.985))*.0)
    flesh=~oil; s=np.where(flesh[:,None],hexc('9fb0a4'),s); s=mix(s,'5f7a78',flesh*sm(-.3,1.5,B1)*.7); s=mix(s,'4a4f63',flesh*sm(.5,1.6,B2)*.6); s=mix(s,'3b2230',flesh*sm(1.30,1.45,A)*.8); rough=np.where(flesh,.22,rough)
    boot=(z<-1.60)&(A<.5); s=np.where(boot[:,None],hexc('10130f'),s); s=mix(s,'39422a',boot*sm(.2,1.6,B1+.4*B2)*.6); leg=(z<-1.02)&(z>=-1.60)&~oil&(A<.5); s=np.where(leg[:,None],hexc('14181a'),s); hoodin=(z>-.22)&(np.sqrt((x/.150)**2+((y-.010)/.172)**2+((z)/.180)**2)<1.03); s=np.where((hoodin|inside)[:,None],hexc('0a0c0b'),s)
    bl=(y<0)*(z<-.25)*(z>-1.2)*sm(.7,1.5,B1*.6+B2*.6)*(A<.3); s=mix(s,'4a0806',bl*.8); s=mix(s,'4a0806',sm(1.15,1.40,A)*sm(-.2,1.2,B1+B2*.5)*.8)
    D=Doll(skeleton(((0,.05,-1.02),(0,.05,-.300)),((0,.035,-.15),(0,.02,.15)),((0,-.02,-.06),(0,-.10,-.12)),SH,EL,WR,PM,HI,KN,AN,TO,F)); D.body(mesh('drown',c.v,c.t,s,rough,skin('drownp',.2)),weigher(-.215,.15,.205,-1.10,1.065))
    black,glow,pup,tooth,weed,weed2,barn,brass,star,rope=mat('tar','060908',.06,coat=1),mat('glowk','dff5ff',.2,0,2.4),mat('pupk','02040a',.05),mat('toothk','c9cdb4',.3),mat('weed','2c4a1e',.35),mat('weed2','51631f',.4),mat('barn','a59f8c',.9),mat('brassk','a88638',.3,1),mat('star','c4512a',.7),mat('ropek','6d6348',.95)
    # what is in the hood: black water with a face in it
    D.ball((0,.005,-.010),.120,black,'head',(1.02,1.0,1.28),28); D.ball((0,-.030,-.100),.075,black,'head',(1,1,.9),20)
    for s_ in(1,-1):
        D.ball((s_*.050,-.103,.026),.0265,glow,'head'); D.ball((s_*.0515,-.1275,.025),.0068,pup,'head')
        for k in range(7):          # a smile that goes too far round
            t=(k+.5)/7; an=t*1.02; q=V((s_*.108*math.sin(an),.002-.118*math.cos(an),-.062+.052*t*t)); n=V((s_*math.sin(an),-math.cos(an),0)); L_=.030*(1-.55*t); D.tube([q+n*.006+V((0,0,.004)),q+n*.010+V((0,0,-L_))],[.0078,.0014],tooth,'head',6,1); D.tube([q+n*.004+V((0,0,-.050+.028*t)),q+n*.010+V((0,0,-.050+.028*t+L_*.85))],[.0072,.0014],tooth,'head',6,1)
        for k in range(7 if GAME else 16):          # wet hair
            a_=random.uniform(.2,1.25); p=V((s_*.118*math.sin(a_),-.108*math.cos(a_),.085-random.random()*.06)); w=random.uniform(.25,.55); D.tube([p,p+V((s_*.006,-.022,-.10)),p+V((s_*random.uniform(-.01,.02),-.045,-.24)),p+V((s_*random.uniform(-.02,.03),-.070-.02*random.random(),-.24-w*.6))],[.010,.011,.008,.002],black,'head',5,4,.6)
        D.tube([(s_*.985,.05+.128*math.cos(t),-.363+.128*math.sin(t)) for t in np.linspace(0,math.tau,13)],.0095,mat('hemk','8a6410',.3),'fore'+('L' if s_>0 else 'R'),6,2)
    for k in range(5): z_=-.34-.20*k; D.ball((.048,-.165-.020*k,z_),.0165,brass,'spine',(1,.5,1),12)
    rn=random.Random(4)
    for k in range(7): t=rn.uniform(-2.6,2.6); z0=rn.uniform(-.34,-.60); rr=.215; p=V((rr*math.sin(t),.05-.150*math.cos(t),z0)); q=[p]; [q.append(q[-1]+V((rn.uniform(-.025,.025)+.016*math.sin(t),-.016*math.cos(t)*1.0,-rn.uniform(.09,.16)))) for _ in range(5)]; D.tube(q,[.010,.019,.022,.020,.016,.004],weed if k%2 else weed2,'spine',6,3,.28)
    for (cx,cy,cz),bn in(((.205,.03,-.235),'spine'),((-.10,.215,-.42),'spine'),((.12,-.262,-1.30),'spine')):
        for k in range(7): u=rn.uniform(0,6.3); e=rn.uniform(0,.055); p=V((cx+e*math.cos(u),cy,cz+e*math.sin(u)*(.3 if bn=='spine' and cz>-.3 else 1))); n=V((0,-1,0)) if cy<0 else V((0,1,0)) if cy>.1 else V((.2,0,1)); D.tube([p-n*.008,p+n*.012,p+n*.020],[.015,.011,.005],barn,bn,7,1)
    for k in range(5): t=k*math.tau/5+.3; o=V((-.165,-.075,-.255)); D.tube([o,o+V((.030*math.cos(t),-.004,.030*math.sin(t))),o+V((.060*math.cos(t),.004,.056*math.sin(t)))],[.019,.015,.004],star,'spine',6,2,.6)
    D.tube([(.222*math.sin(t),.045-.176*math.cos(t),-.735+.012*math.sin(2*t)) for t in np.linspace(0,math.tau,17)],.015,rope,'spine',6,3); D.tube([(-.07,-.145,-.74),(-.10,-.20,-.90),(-.085,-.215,-1.06)],.013,rope,'spine',6,4); D.tube([(-.085,-.215,-1.05),(-.085,-.222,-1.16),(-.060,-.226,-1.215),(-.020,-.226,-1.20),(-.012,-.224,-1.15)],[.012,.012,.012,.010,.001],mat('hookk','6e7073',.3,1),'spine',8,4)
    return D
if 'PIC' in globals():
    D=stray() if WHO=='stray' else drowned(); sc=C.scene
    for s_,S in((1,'L'),(-1,'R')): D.aim('upper'+S,(s_*.55,-.25,-.8)); D.aim('fore'+S,(s_*.18,-.75,-.55) if WHO=='drown' else (s_*.10,-.45,-.9)); D.aim('hand'+S,(0,-.5,-.85))
    D.place((0,0,0),.35)
    sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.render.resolution_x,sc.render.resolution_y=640,900; sc.render.filepath=PIC; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.055,.07,1)
    def L(p,e,c,z): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=c; l.size=z; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(V((0,0,1.2))-V(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    L((-2,-3,3),210,(1,.85,.7),1.2); L((2.5,-1,1.6),60,(.6,.75,1),1); L((1,3,3),190,(.7,.85,1),1); bpy.ops.mesh.primitive_plane_add(size=12); C.object.data.materials.append(mat('fl','3a3630',.8)); cm=bpy.data.cameras.new('c'); cm.lens=52; o=bpy.data.objects.new('c',cm); T_=V((0,0,1.18 if WHO=='drown' else .88)); o.location=(0,-4.6 if WHO=='drown' else -3.7,1.5 if WHO=='drown' else 1.15); o.rotation_euler=(T_-o.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o; bpy.ops.render.render(write_still=True)
