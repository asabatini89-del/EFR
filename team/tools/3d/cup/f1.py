exec(open('front.py').read())
CY=-1.15; AM=58; DG=(0,10,21,30,39,46,53,AM)
front=Skin(CY,-1,0,DG,{.56:(.935,.95,.97,1.0,1.02,1.02,1.02,1.015),.52:(1.001,1.018,1.040,1.052,1.055,1.050,1.040,1.03),.50:(1.022,1.037,1.066,1.083,1.086,1.076,1.06,1.045),.461:(1.087,1.097,1.123,1.139,1.139,1.118,1.09,1.068),.418:(1.148,1.156,1.176,1.188,1.185,1.157,1.12,1.09),
 .377:(1.178,1.183,1.197,1.206,1.203,1.172,1.132,1.099),.33:(1.18,1.185,1.197,1.206,1.2,1.168,1.131,1.1),.25:(1.166,1.171,1.185,1.195,1.188,1.157,1.123,1.095),.129:(1.145,1.15,1.165,1.175,1.168,1.142,1.112,1.088),.05:(1.13,1.135,1.15,1.16,1.153,1.127,1.097,1.073)})
U=1.15; f3=lambda u,z,o=0:front.p(u/U,z,o); tr=lambda k,*pts:[(q[0]*U,q[1]) for q in (front.px(k,*p) for p in pts)]
seam=tr('C',(475,714),(380,705),(250,692),(160,680)); print('seam',[(round(math.degrees(a/U)),round(z,3)) for a,z in seam])
mo=tr('C',(147,1000),(156,905),(166,830),(182,806),(212,795),(262,794),(330,811),(376,827),(391,842),(414,886)); mid=tr('C',(600,893),(799,896)); print('mouth',[(round(math.degrees(a/U)),round(z,3)) for a,z in mo+mid])
zb=.118; E_=math.radians(AM)*U; mids=tr('C',(600,719),(799,721)); zt=mids[1][1]; print('mid seam',mids)
top=[(0,zt),mids[0]]+seam+[(math.radians(50)*U,.525),(E_,.525)]
mo[0]=(mo[0][0],zb+.012); mouth=[(0,zb+.012)]+mo+[mid[0],(0,mid[1][1])]
body=[(-E_,zb),(E_,zb)]+top[::-1][:-1]+[(0,zt)]+[(-a,z) for a,z in top[1:]]
panel('shell_bump',body,f3,PAINT,[both(mouth)],d=.016,edge=.008,roll=.005,depth=.03,out=lambda c:V((c.x,c.y-CY,0)))
# base body ends at the seam
za=np.array([a/U for a,_ in top]); zz=np.array([z for _,z in top]); zs=lambda a:float(np.interp(abs(a),za,zz))
th=lambda c:math.atan2(c.x,-(c.y-CY)); inF=lambda c:c.y<-1.3 and c.z<.6
for n in ('paint',): levelcut(SH(n),lambda c:c.z-zs(th(c))-.0015 if abs(th(c))<math.radians(AM+1) else 1,inF,1)
# hood
side=[px(*dp('C',*p)) for p in ((302,372),(345,450),(390,545),(430,640),(458,697))]; print('hood side',[tuple(round(x,3) for x in p) for p in side])
fe=[front.p(a/U,z) for a,z in ((0,zt),mids[0],(seam[0][0]*.55+mids[0][0]*.45,zt),seam[0])]; fe[2].z=fe[3].z; print('front edge',[tuple(round(c,3) for c in p) for p in fe]); 
hp=[(0,fe[0].y),(fe[1].x,fe[1].y),(fe[3].x-.02,fe[3].y),(fe[3].x+.003,fe[3].y+.014)]+[(p.x,p.y) for p in side[::-1]]+[(.70,-.735),(.60,-.775),(.3,-.855),(0,-.875)]
sm=[]
for x in np.arange(-.74,.741,.02):
    for y in np.arange(-2.14,-.9 if abs(x)<.5 else -.72,.02):
        h,_=cast(TP,(x,y,3),(0,0,-1))
        lim=.40+.30*(y+2.14)/1.4+.03
        if h and abs(x)<lim: sm.append((x,y,h.z))
hz=fitz(sm,.0015); hood=hf(hz); print('hood front z',[round(hood(x,-2.15).z,3) for x in (0,.2,.38)],'seam',round(zt,3))

fx_=[0,fe[1].x,fe[3].x]; fey=lambda a:float(np.interp(a,fx_,[fe[0].y,fe[1].y,fe[3].y])); fdz=lambda a:float(np.interp(a,fx_,[q.z-float(hz.ev(q.x,q.y)) for q in (fe[0],fe[1],fe[3])]))
bump=lambda x,y:.016*math.exp(-((abs(x)-.33)/.22)**2-((y+1.36)/.26)**2)+.005*(1-ss(.325,.337,abs(x)))*ss(-1.34,-1.20,y)
def hood(x,y,o=0):
    z=lambda a,b:float(hz.ev(a,b))+bump(a,b)+fdz(abs(a))*(1-ss(0,.16,b-fey(abs(a)))); p=V((x,y,z(x,y)))
    if not o: return p
    e=.004; return p+V((-(z(x+e,y)-z(x-e,y))/2/e,-(z(x,y+e)-z(x,y-e))/2/e,1)).normalized()*o
TH=None
def hp_(*pts):
    """traced points -> x,y on the hood"""
    r=[]
    for p in pts:
        o,d=RY_.ray(*dp('C',*p)); o,d=V(o),V(d); at=lambda y:o+d*((y-o.y)/d.y); Y=np.linspace(-2.2,-.8,90); b=-.8
        for y0,y1 in zip(Y,Y[1:]):
            q=at(y1)
            if q.z<hood(q.x,q.y).z:
                for _ in range(20): m=(y0+y1)/2; q=at(m); y0,y1=(m,y1) if q.z>hood(q.x,q.y).z else (y0,m)
                b=y1; break
        q=at(b); r.append((abs(q.x),q.y))
    return r
v_=hp_((484,447),(700,446),(728,505),(722,532),(545,532)); v_[1]=(v_[1][0],v_[0][1]); v_[4]=(v_[4][0],v_[3][1]); ven=v_
for i_ in (.2,): ven=[p for a,b,c in zip(v_[-1:]+v_[:-1],v_,v_[1:]+v_[:1]) for p in ((b[0]+(a[0]-b[0])/math.dist(a,b)*.014,b[1]+(a[1]-b[1])/math.dist(a,b)*.014),(b[0]+((a[0]-b[0])/math.dist(a,b)+(c[0]-b[0])/math.dist(c,b))*.0045,b[1]+((a[1]-b[1])/math.dist(a,b)+(c[1]-b[1])/math.dist(c,b))*.0045),(b[0]+(c[0]-b[0])/math.dist(c,b)*.014,b[1]+(c[1]-b[1])/math.dist(c,b)*.014))]; duc=hp_((799,535),(857,535),(855,568),(828,600),(825,635),(799,635)); pad=chaikin(hp_((508,668),(520,655),(560,650),(608,651),(613,668),(595,682),(520,683)),1)
print('vent',[(round(a,2),round(b,2)) for a,b in hp_((487,450),(700,448),(730,500),(727,530),(545,532))]); print('duct',[(round(a,3),round(b,3)) for a,b in duc])
duc=[(0,duc[0][1])]+duc[1:-1]+[(0,duc[-1][1])]; duct=duc+[(-x,y) for x,y in duc[::-1][1:-1]]
neg=lambda q:[(-x,y) for x,y in q]
hpoly=hp+[(-x,y) for x,y in hp[::-1][1:-1]]
inf=lambda q:min(p[1] for p in q)
pads=[pad,neg(pad)]
hin=offset(hpoly,.0022)
panel('shell_hood',hin,hood,PAINT,[ven,neg(ven),duct],d=.02,edge=.01,roll=.004,depth=.02,out=lambda c:V((0,0,1)))
def scoop(h,name,dm,m=BLK,w=.018,e=.006):
    y0,y1=min(p[1] for p in h),max(p[1] for p in h); rs=resample(h,.008); fl=lambda x,y,o=0:hood(x,y,-.012-dm*ss(0,1,max(0,min(1,(y-y0)/(y1-y0))))**.7+o)
    i=offset(rs,w+.006); sheet(name,i,fl,m,shell,d=.015,edge=99)
    L=[[hood(x,y,o) for x,y in (offset(rs,d) if d else rs)] for d,o in ((-.003,.0005),(-.0005,e*.75),(.002,e),(w*.55,e*.8),(w,.0),(w+.002,-.003))]+[[fl(x,y) for x,y in i]]
    w_=wall(name+'r',L,BLK,shell); fix(w_,40); orient(w_,lambda c:V((0,0,1)))
for h in (ven,neg(ven)): scoop(h,'nos',.075)
scoop(duct,'sco',.05,w=.009,e=.004)
for h in pads:
    o=panel('pin',h,lambda x,y,o=0:hood(x,y,.004+o),BLK,d=.02,roll=.003,depth=.006,out=lambda c:V((0,0,1)))
# base inside the hood goes, a dark tray stays below the gap
hs_=sdf(hpoly); levelcut(P,lambda c:hs_(c.x,c.y),lambda c:c.y<-.6 and c.z>.45 and abs(c.x)<.74,1)
sheet('tray',offset(hpoly,-.02),lambda x,y:hood(x,y,-.03),BLK,shell,d=.06,edge=.05)
# lip: three part splitter
def lipr(a,z,o): r=front.g(a,.13)+o; return V((math.sin(a)*r,CY-math.cos(a)*r,z))
aa=np.radians(np.linspace(-58,58,81)); ext=lambda a:.062-.018*ss(.55,1.0,abs(a)) 
def lipsec(a):
    e=ext(a); step=.010*(1-ss(.30,.36,abs(a))); return [lipr(a,.134,-.012),lipr(a,.130,.004),lipr(a,.112,.014),lipr(a,.092,e*.72),lipr(a,.083,e),lipr(a,.076,e+.003),lipr(a,.070-step,e-.002),lipr(a,.060-step,e-.02),lipr(a,.058,-.10)]
G_=[lipsec(a) for a in aa]; side_=lambda s,y:[V((s*x,y,z)) for x,z in ((.910,.134),(.922,.130),(.930,.112),(.942,.092),(.953,.083),(.956,.076),(.954,.070),(.936,.060),(.84,.058))]
G_=[side_(-1,-1.655),side_(-1,-1.70)]+G_+[side_(1,-1.70),side_(1,-1.655)]
aero=empty('splitter',parent=root); k=len(G_[0]); o=obj('splitter_carbon',[p for r in G_ for p in r],[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(len(G_)-1) for j in range(k-1)]+[tuple(range(k)),tuple((len(G_)-1)*k+j for j in range(k))[::-1]],BLK,aero); fix(o,35); orient(o,lambda c:V((c.x,c.y-CY,0)))
# mouth: black side panels, radiator mesh
pan=tr('C',(147,1000),(156,905),(166,830),(182,806),(212,795),(262,794),(330,811),(376,827),(391,842),(405,890),(300,1018)); pan[0]=(pan[0][0],zb+.012); pan[-1]=(pan[-1][0],zb+.012)
inn=tr('C',(172,985),(176,872),(188,866),(376,905),(296,1000))
f4=lambda u,z,o=0:front.p(u/U,z,-.022+o)
for s in (1,-1):
    Q=[(s*a,z) for a,z in offset(pan,-.008)]; I=[(s*a,z) for a,z in inn]
    panel('mpan',Q,f4,BLK,[I],d=.02,edge=.01,roll=.006,depth=.03,out=lambda c:V((c.x,c.y-CY,0)))
    e1=front.p(s*inn[3][0]/U,.25); 
    panel('mpin',offset(I,.002),lambda u,z,o=0:front.p(u/U,z,-.030-.030*ss(.20,.38,z)+o),BLK,d=.02,roll=.003,depth=.01,out=lambda c:V((c.x,c.y-CY,0)))
    # shelf line in the upper part
    a0,a1=inn[1][0],inn[3][0]; L=[front.p(s*(a0+(a1-a0)*i/20)/U,inn[1][1]+(inn[3][1]-inn[1][1])*i/20+.018,-.018) for i in range(21)]; tube('mrib',L,.005,BLK,shell,seg=8,sub=1)
    # inner side of the panel falls back to the radiator
    L0=[front.p(s*(pan[9][0]+(pan[10][0]-pan[9][0])*t)/U,pan[9][1]+(pan[10][1]-pan[9][1])*t,-.03) for t in np.linspace(0,1,10)]; wall('mside',[L0,[p+V((-s*.06,.10,0)) for p in L0]],BLK,shell,False)
yr=-2.20
sheet('mmesh',[(-.60,.10),(.60,.10),(.60,.37),(-.60,.37)],lambda x,z:V((x,yr+.06*(x/.5)**2,z)),MESH,shell,d=.05)
for i in range(-60,61): x=i*.0095; cyl('mv',V((x,yr+.06*(x/.5)**2-.004,.11)),V((x,yr+.06*(x/.5)**2-.004,.36)),.0011,BLK,shell,seg=4)
for i in range(26): z=.11+i*.0095; tube('mh',[V((x,yr+.06*(x/.5)**2-.004,z)) for x in np.linspace(-.57,.57,16)],.0011,BLK,shell,seg=4,sub=1)
for X in (415,673): 
    x=abs(RY_.ony(*dp('C',X,960),-2.2)[0]); 
    for s in (1,-1): y=yr+.06*(x/.5)**2; box('mdiv',(s*x,y-.008,.235),(.006,.016,.25),ALD,shell,bev=.001)
# ceiling between mouth edge and radiator
L0=[front.p(a,z+.003,-.02) for a,z in ((u/U,np.interp(abs(u),[0,mo[-1][0]],[mid[1][1],mo[-1][1]])) for u in np.linspace(-mo[-1][0],mo[-1][0],40))]; wall('mceil',[L0,[V((p.x,yr+.08,p.z+.03)) for p in L0]],BLK,shell,False)
for n in ('trim','inner','lamp','led'): 
    o=SH(n); levelcut(o,lambda c:(c.z-.46 if c.y<-1.9 else 1) if math.hypot(c.x,c.y-CY)>.80 and abs(th(c))<1.05 else 1,lambda c:c.y<-1.4,0)
STR=mat('m_strap',(.55,.01,.008),0,.6); tq=tr('C',(528,826))[0]; 
for sg in (-1,):
    u0,z0=sg*tq[0],tq[1]; ov=[(u0-sg*.012+.040*math.cos(t),z0+.017*math.sin(t)) for t in np.linspace(0,2*pi,25)[:-1]]; panel('tws',ov,lambda u,z,o=0:f3(u,z,.0015+o),GBLK,d=.02,roll=.002,depth=.006,out=lambda c:V((c.x,c.y-CY,0)))
    tube('strap',[f3(u0+.012,z0,-.004),f3(u0+.010,z0,.016),f3(u0-.012,z0-.002,.030),f3(u0-.045,z0-.006,.030),f3(u0-.062,z0-.010,.020)],.013,STR,shell,seg=10)
bpy.ops.wm.save_as_mainfile(filepath='s1.blend')
