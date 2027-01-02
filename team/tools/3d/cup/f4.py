exec(open('front.py').read().replace('base.blend','s3.blend').split('# ---- 1. pull')[0]+'\nB=RY_.J["pts"]\ndef tree'+open('front.py').read().split('\ndef tree',1)[1].split('T0=tree')[0]+'\nTB=tree(["paint","trim","glass","lens"]); TP=tree(["paint"])\ndef cast'+open('front.py').read().split('\ndef cast',1)[1])
yz=lambda k,pts,X:[tuple(RY_.onx(*dp(k,*p),X)[1:]) for p in pts]
def sidex(f_pts,it=2): # smooth x(y,z)
    return fitz(f_pts,.0015,(5,4),it)

CR2=1.05; DG=(0,12,24,34,43,50,56,61)
rear=Skin(CR2,1,0,DG,{.80:(1.09,1.10,1.12,1.09,1.0,.95,.93,.92),.75:(1.087,1.097,1.117,1.093,1.02,.965,.94,.93),.71:(1.087,1.097,1.117,1.095,1.04,.985,.96,.95),.66:(1.148,1.158,1.18,1.155,1.10,1.05,1.02,1.01),.60:(1.222,1.232,1.252,1.229,1.172,1.117,1.08,1.06),
 .56:(1.237,1.247,1.265,1.24,1.185,1.132,1.095,1.075),.50:(1.238,1.247,1.262,1.235,1.184,1.135,1.10,1.08),.40:(1.225,1.235,1.25,1.225,1.172,1.128,1.10,1.082),.28:(1.208,1.217,1.23,1.205,1.153,1.12,1.097,1.081),.13:(1.185,1.195,1.205,1.18,1.13,1.112,1.094,1.08)})
SE=.690
rear.tab=np.load('rear.npy')
U=1.15; r3=lambda u,z,o=0:rear.p(u/U,z,o); Oy=lambda c:V((c.x,c.y-CR2,0))
def tx(x,z):
    lo,hi=-1.3,1.3
    for _ in range(26):
        m=(lo+hi)/2; lo,hi=(m,hi) if rear.p(m,z).x<x else (lo,m)
    return lo
X_=lambda pts:[(tx(x,z)*U,z) for x,z in pts]
AM=math.radians(60.5)*U
ltop=X_([(0,.783),(.20,.782),(.38,.773),(.52,.757),(.62,.742),(.69,.727),(.75,.706)]); ltip=X_([(.776,.692),(.772,.672)]); lbot=X_([(.68,.676),(.52,.690),(.375,.700),(.20,.706),(0,.708)])
lamp=ltop+ltip+lbot
crease=X_([(0,.583),(.25,.582),(.45,.578),(.58,.567),(.68,.540),(.76,.508),(.805,.470)]); vo=X_([(.818,.40),(.812,.30),(.797,.145)])
hole=[(0,.583)]+crease[1:]+vo
seamz=.735
side=[(AM,.145),(AM,.40),(AM,.60),(AM,SE-.002)]; 
body=[(vo[-1][0],.145)]+side+[(ltip[0][0]+.004,SE),(ltip[1][0]+.003,ltip[1][1]-.004)]+[(a,z-.003) for a,z in lbot]+hole[1:-1][:0]
# lid outline from the rear photo
c5=[px(*dp('D1',*p),T=TP) for p in ((1365,500),(1420,540),(1470,585),(1500,625))]; print('lid seam',[tuple(round(v,3) for v in p) for p in c5])
seamL=[(.50,1.50),(.545,1.56),(.60,1.66),(.632,1.74),(.640,1.80)]
le=[rear.p(a/U,z) for a,z in ltop]; print('lamp edge',[tuple(round(v,3) for v in p) for p in le])
xl=.645; ye=lambda x:float(np.interp(abs(x),[p.x for p in le],[p.y for p in le])); ze=lambda x:float(np.interp(abs(x),[p.x for p in le],[p.z for p in le]))
TP=tree(['paint'])
# 2. remove the old tail
thr=lambda c:math.atan2(abs(c.x),c.y-CR2); La=[a/U for a,_ in ltop+[ltip[0]]]+[ltip[0][0]/U+.006,math.radians(61)]; Lz=[z for _,z in ltop+[ltip[0]]]+[SE,SE]
for n in ('paint','trim','inner'): levelcut(SH(n),lambda c:max(c.z-float(np.interp(thr(c),La,Lz))-.002,(thr(c)-math.radians(60.6))*.9),lambda c:c.y>1.40 and c.z<.95 and abs(c.x)<1.0 and thr(c)<math.radians(66),1 if n=='paint' else 0)
lidp=[(0,1.475),(.30,1.480),(.44,1.492)]+seamL+[(xl,ye(xl)+.02),(xl,2.6),(0,2.6)]; lidc=lidp+[(-x,y) for x,y in lidp[::-1] if x>0]; sl=sdf(lidc)
for n in ('paint','trim','glass'): levelcut(SH(n),lambda c:sl(c.x,c.y),lambda c:c.y>1.4 and c.z>.5 and abs(c.x)<.75,1 if n=='paint' else 0)
# 3. lid: smooth field through the rear window line, the fender seam and the lamp edge
pts=[]
for x in np.arange(-.72,.721,.045):
    for y in np.arange(1.40,1.62,.03):
        h,_=cast(TB,(x,y,3),(0,0,-1))
        if h and (y<1.50 or abs(x)>.60): pts.append((x,y,h.z))
for x,y in seamL:
    h,_=cast(TP,(x+.012,y,3),(0,0,-1))
    if h:
        for s in (1,-1): pts+=[(s*x,y,h.z)]*6
for x in np.linspace(-xl,xl,41): pts+=[(x,ye(x)+d,ze(x)+.006-d*.5) for d in (0,-.02)]*2
for x in np.linspace(-.35,.35,15): pts+=[(x,1.70,.868-.10*x*x*1.6),(x,1.90,.832-.1*x*x)]
from scipy.interpolate import RBFInterpolator
pa=np.unique(np.round(np.array(pts),4),axis=0); _,iu=np.unique(np.round(pa[:,:2]/.012).astype(int),axis=0,return_index=True); pa=pa[iu]; rb=RBFInterpolator(pa[:,:2],pa[:,2],kernel='thin_plate_spline',smoothing=2e-5)
gx=np.linspace(-.75,.75,151); gy=np.linspace(1.38,2.25,121); GZ=rb(np.array([(x,y) for x in gx for y in gy])).reshape(151,121); from scipy.interpolate import RectBivariateSpline
lz=RectBivariateSpline(gx,gy,(GZ+GZ[::-1])/2); lid=lambda x,y:float(lz.ev(x,y)); print('lid centre',[round(lid(0,y),3) for y in (1.48,1.6,1.7,1.8,1.9,2.0,2.1)],'x.6',[round(lid(.6,y),3) for y in (1.6,1.7,1.8,1.9)])
# ducktail: lip line measured from the rear photo
LX=[0,.20,.34,.44,.48,.52,.575,.62,xl]; LZ=[.906,.902,.892,.880,.862,.832,.800,.775,.758]; LY=[2.182,2.180,2.168,2.145,2.125,2.085,2.02,1.95,None]
LY[-1]=ye(xl)-.004; LZ[-1]=ze(xl)+.008; lZ=PchipInterpolator(LX,LZ); lY=PchipInterpolator(LX,LY)
y0=lambda x:1.70+.10*(abs(x)/xl)**2
crest_=lambda x,y:.016*math.exp(-((abs(x)-.20-.05*(1.72-y)/.2)/.014)**2)*ss(1.50,1.56,y)*(1-ss(1.66,1.76,y))*0+.014*(1-ss(.17,.24,abs(x)))*ss(1.49,1.56,y)*(1-ss(1.66,1.80,y))
def top(x,t):
    a=abs(x); yL=float(lY(a)); zL=float(lZ(a)); ya=1.475+.017*(a/.44)**2 if a<.44 else float(np.interp(a,[p[0] for p in seamL]+[xl],[p[1] for p in seamL]+[ye(xl)-.03])); y=ya+(yL-ya)*t; zl=lid(x,min(y,ye(x))); b=y0(x); u=max(0,min(1,(y-b)/max(.02,yL-b)))
    return V((x,y,zl+(zL-lid(x,min(yL,ye(x))))*(u*u*(1.55-.55*u))+crest_(x,y)))
nx,ny=97,56; XS=np.linspace(-xl,xl,nx); G=[[top(x,t) for t in np.linspace(0,1,ny)] for x in XS]
# lip: rounded edge and underside; inside the opening the underside runs forward
def lipr(x):
    p=top(x,1.); a=abs(x); th_=.016*(1-ss(.50,.62,a))+.003; fl=V((x,ye(x)-.002,ze(x)+.004)); k=1-ss(.44,.50,a)
    q=[p+V((0,.004,-.001)),p+V((0,.0055,-.005)),p+V((0,.003,-.011))]
    if k>0: e=p+V((0,-.012,-.018)); q+=[e,e.lerp(V((x,2.02,p.z-.030)),.35),e.lerp(V((x,1.985,p.z-.040)),1)]
    else: m=q[-1]; q+=[m.lerp(fl,.33)+V((0,-.006*(1-ss(.5,.6,a)),0)),m.lerp(fl,.66)+V((0,-.008*(1-ss(.5,.6,a)),0)),fl]
    return q
GG=[g+lipr(x) for g,x in zip(G,XS)]; k=len(GG[0]); ix=[i for i in range(nx)]
fa=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(nx-1) for j in range(k-1)]
o=obj('shell_lid',[p for r in GG for p in r],fa,PAINT,shell); fix(o,38); orient(o,lambda c:V((0,.3,1)))
# seam gap edge
for s in (0,-1):
    E0=[GG[s][j] for j in range(ny)]; wall('lidedge',[E0,[p+V((0,0,-.02)) for p in E0]],PAINT,shell,False)
E0=[g[0] for g in G]; wall('lidedge',[E0,[p+V((0,0,-.02)) for p in E0]],BLK,shell,False)
# opening under the lip: floor, back wall, mesh, two uprights, two round ducts
xo=.475; fz=lambda x:ze(x)+.006; XO=np.linspace(-xo,xo,49)
fl=[[V((x,ye(x)-.002,ze(x)+.002)) for x in XO],[V((x,ye(x)-.006,fz(x)+.002)) for x in XO],[V((x,1.985+.02*(abs(x)/xo)**2,fz(x)+.006)) for x in XO]]; o=wall('lidfl',fl,PAINT,shell,False); fix(o,40); orient(o,lambda c:V((0,.3,1)))
bw=lambda x,t:V((x,1.99-.06*t*0+.02*(abs(x)/xo)**2,fz(x)+.006+(top(x,1.).z-.036-fz(x)-.006)*t)); o=wall('lidbk',[[bw(x,t)+V((0,0,0)) for x in XO] for t in (0,.5,1)],PAINT,shell,False); orient(o,lambda c:V((0,1,0)))
mq=[(-.235,.14),(.235,.14),(.235,.90),(-.235,.90)]
sheet('lmesh',mq,lambda x,t:bw(x,t)+V((0,.006,0)),BLK,shell,d=.05)
for i in range(50):
    for j in range(8):
        x=-.228+i*.0093; t=.19+j*.095+(i%2)*.0475
        if t<.87: q=bw(x,t)+V((0,.0065,0)); tube('lh',[q+V((.0045*math.cos(a),0,.0045*math.sin(a))) for a in np.linspace(0,2*pi,7)],.0008,ALD,shell,seg=3,sub=1)
for s in (1,-1):
    def up(x,t,d): return V((x,ye(x)-.012-d+ -.02*t,bw(x,t).z))
    for a,b in ((.243,.268),): 
        q=[V((s*a,1.99,bw(a,0).z)),V((s*a,ye(a)-.030,bw(a,0).z)),V((s*a,2.135,bw(a,1).z+.006)),V((s*a,1.99,bw(a,1).z+.006))]; r_=[V((s*(b+.012*(i in(1,2))),p.y,p.z)) for i,p in enumerate(q)]; L=4
        fix(obj('lup',q+r_,[(0,1,2,3),(7,6,5,4)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],PAINT,shell),30,bev=.003)
    ov=[(s*(.385+.052*math.copysign(abs(math.cos(a))**.8,math.cos(a))),.50+.36*math.copysign(abs(math.sin(a))**.9,math.sin(a))) for a in np.linspace(0,2*pi,33)[:-1]]
    sheet('ldu',ov,lambda x,t:bw(x,t)+V((0,.005,0)),BLK,shell,d=.03); L0=[bw(x,t)+V((0,.005,0)) for x,t in ov]; L1=[bw(.385*s+(x-.385*s)*1.1,.5+(t-.5)*1.1)+V((0,.001,0)) for x,t in ov]; fix(wall('ldr',[L0,[a.lerp(b,.5)+V((0,.005,0)) for a,b in zip(L0,L1)],L1],PAINT,shell),60)
    # side closure of the opening
    q=[V((s*xo,y,z)) for y,z in ((1.99,fz(xo)),(ye(xo)-.002,ze(xo)+.002),(float(lY(xo))-.005,float(lZ(xo))-.012),(1.99,float(lZ(xo))-.03))]; obj('lsi',q,[(0,1,2,3)],PAINT,shell)
# ---- wing: swan neck, measured on the side and rear photos
wing=empty('wing',parent=root)
foil_=lambda c,n=26:[(t*c,(.5*.055*2.2*(1.4845*math.sqrt(t)-.63*t-1.758*t*t+1.4215*t**3-.5075*t**4)*2-.30*t*(1-t)*.55)*c) for t in [(i/n)**1.5 for i in range(n+1)]]+[(t*c,(-.5*.045*2.0*(1.4845*math.sqrt(t)-.63*t-1.758*t*t+1.4215*t**3-.5075*t**4)*2-.30*t*(1-t)*.62)*c) for t in [(i/n)**1.5 for i in range(n,0,-1)][1:]]
WH_=.872; an=math.radians(6.5); pr=foil_(.335)
def wp(x,q): y,z=q; return V((x,1.915+y*math.cos(an)-z*math.sin(an),1.185+y*math.sin(an)+z*math.cos(an)))
xs=np.linspace(-WH_,WH_,25); k=len(pr); w=[fix(obj('w',[wp(x,q) for x in xs for q in pr],[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(24) for j in range(k)]+[tuple(range(k)),tuple(24*k+j for j in range(k))[::-1]],CARB),45)]
def plate(n,poly,x,t,m,bev=.0025):
    a=[V((x-t/2,y,z)) for y,z in poly]; b=[V((x+t/2,y,z)) for y,z in poly]; L=len(poly)
    return fix(obj(n,a+b,[tuple(range(L)),tuple(range(L,2*L))[::-1]]+[(i,(i+1)%L,L+(i+1)%L,L+i) for i in range(L)],m),30,bev=bev,seg=2)
a2=lambda pts,X:[tuple(RY_.onx(*dp('A2',*p),X)[1:]) for p in pts]
ep=a2([(1372,82),(1588,72),(1597,80),(1596,110),(1560,140),(1510,172),(1345,213),(1322,209),(1318,200),(1336,150),(1352,100)],WH_); 0 and print('endplate',[(round(a,2),round(b,2)) for a,b in ep])
ep=chaikin(resample(ep,.05),1)
neck=a2([(1060,232),(1098,180),(1140,120),(1170,75),(1195,50),(1225,42),(1330,42),(1440,46),(1452,58),(1475,80),(1440,82),(1380,85),(1300,92),(1272,100),(1250,130),(1235,170),(1215,220),(1195,262),(1188,302),(1140,292),(1095,272)],.44)
neck=[(y,lid(.432,y)-.008 if z<.99 and y<1.76 and i>16 else (z if i else lid(.432,y)+.02)) for i,(y,z) in enumerate(neck)]; nk=chaikin(neck,1); 0 and print('neck',[(round(a,2),round(b,2)) for a,b in neck])
for s in (1,-1):
    w.append(plate('ep',ep,s*(WH_+.005),.010,BLK)); w.append(plate('sn',nk,s*.432,.014,BLK))
    for y,z in ((2.02,1.19),(2.16,1.20)): w.append(cyl('wb',(s*(WH_+.008),y,z),(s*(WH_+.013),y,z),.008,STEEL,seg=12))
    for y in (2.03,2.09): w.append(cyl('wb',(s*.420,y,1.232),(s*.444,y,1.232),.008,STEEL,seg=12))
    w.append(box('foot',(s*.432,1.655,lid(.432,1.655)+.006),(.05,.20,.018),BLK,bev=.005,rot=Matrix.Rotation(math.atan((lid(.432,1.72)-lid(.432,1.59))/.13),3,'X').to_euler()))
join(w,'wing',wing)
bpy.ops.wm.save_as_mainfile(filepath='s4.blend')
