exec(open('front.py').read().replace('base.blend','s2.blend').split('# ---- 1. pull')[0]+'\nB=RY_.J["pts"]\ndef tree'+open('front.py').read().split('\ndef tree',1)[1].split('T0=tree')[0]+'\nTB=tree(["paint","trim","glass","lens"]); TP=tree(["paint"])\ndef cast'+open('front.py').read().split('\ndef cast',1)[1])
yz=lambda k,pts,X:[tuple(RY_.onx(*dp(k,*p),X)[1:]) for p in pts]
def sidex(f_pts,it=2): # smooth x(y,z)
    return fitz(f_pts,.0015,(5,4),it)

CR2=1.05; DG=(0,12,24,34,43,50,56,61)
rear=Skin(CR2,1,0,DG,{.80:(1.09,1.10,1.12,1.09,1.0,.95,.93,.92),.75:(1.087,1.097,1.117,1.093,1.02,.965,.94,.93),.71:(1.087,1.097,1.117,1.095,1.04,.985,.96,.95),.66:(1.148,1.158,1.18,1.155,1.10,1.05,1.02,1.01),.60:(1.222,1.232,1.252,1.229,1.172,1.117,1.08,1.06),
 .56:(1.237,1.247,1.265,1.24,1.185,1.132,1.095,1.075),.50:(1.238,1.247,1.262,1.235,1.184,1.135,1.10,1.08),.40:(1.225,1.235,1.25,1.225,1.172,1.128,1.10,1.082),.28:(1.208,1.217,1.23,1.205,1.153,1.12,1.097,1.081),.13:(1.185,1.195,1.205,1.18,1.13,1.112,1.094,1.08)})
SE=.690
def jtree():
    vs=[];fs=[]
    for o in bpy.data.objects:
        if o.name=='shell_paint' or o.name.split('.')[0]=='flare':
            b=len(vs); vs+=[v.co.copy() for v in o.data.vertices]; fs+=[[b+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs,fs)
JT=jtree(); tn=40.; js=[j for j in range(rear.N) if j/(rear.N-1)*rear.am>=tn]; dl_={}
for i in range(0,240,4):
    for j in js[::2]:
        z=rear.zz[i]; a=math.radians(j/(rear.N-1)*rear.am); d=V((math.sin(a),math.cos(a),0)); rs=rear.tab[i,j]; h,_=cast(JT,V((0,CR2,z))+d*(rs+.15),-d)
        if h: q=(h-V((0,CR2,z))).length-rs; 
        if h and abs(q)<.07: dl_[(i,j)]=q
0 and print('delta side',{(round(float(rear.zz[i]),2),round(j/(rear.N-1)*rear.am)):round(v,3) for (i,j),v in dl_.items() if i%24==0 and j>100})
from scipy.interpolate import NearestNDInterpolator,LinearNDInterpolator
from scipy.ndimage import gaussian_filter
k_=np.array(list(dl_)); v_=np.array(list(dl_.values())); I,J_=np.mgrid[0:240,0:rear.N]; Dn=NearestNDInterpolator(k_/[1,.5],v_)(I,J_/.5); Dn=gaussian_filter(Dn,(5,2))
ang=J_/(rear.N-1)*rear.am; zz_=rear.zz[I]; sv=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
wT=sv(.60,.685,zz_)*sv(41,51,ang); wS=sv(50,59,ang); rear.tab=rear.tab+Dn*(1-(1-wT)*(1-wS))
np.save('rear.npy',rear.tab)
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
# painted band: between lamp and crease, then down the corner
poly=[(0,.583)]+hole[1:]+side+[(ltip[0][0]+.006,SE-.002),(ltip[1][0]+.004,ltip[1][1]-.005)]+[(a,z-.003) for a,z in lbot]
full=poly[1:]; full=full+[(-a,z) for a,z in full[::-1] if a>1e-4]; 
# closed loop: lower edge right->left is the crease itself
ring=[p for p in poly if p[0]>1e-4 or p[1]>.65]; L_=hole[1:]; 
loop=[(-a,z) for a,z in L_[::-1]]+[(0,.583)]+L_+side+[(ltip[0][0]+.006,SE-.002),(ltip[1][0]+.004,ltip[1][1]-.005)]+[(a,z-.003) for a,z in lbot]
loop+=[(-a,z) for a,z in (side+[(ltip[0][0]+.006,SE-.002),(ltip[1][0]+.004,ltip[1][1]-.005)]+[(a,z-.003) for a,z in lbot[:-1]])[::-1]]
panel('shell_rbump',loop,r3,PAINT,d=.016,edge=.008,roll=.006,depth=.035,out=Oy)
for sg in (1,-1):
    Z=np.linspace(.146,SE-.004,30); wall('ret',[[r3(sg*AM,z,-.001) for z in Z],[rear.p(sg*AM/U,z,-.03)+V((-sg*.02,-.03,0)) for z in Z]],BLK,shell,False)
# lamp housing
h=both(lamp[:-1])+[]; h=lamp[:-1]+[(0,lbot[-1][1])]+[(-a,z) for a,z in lamp[::-1] if a>1e-4]
lh=resample(h,.01); W=[[r3(a,z,-.002) for a,z in lh],[r3(a,z,-.022) for a,z in offset(lh,.003)]]; orient(wall('lhw',W,GBLK,shell),lambda c:V((0,1,0))*.0+V((0,.3,0))+V((0,0,.74-c.z)))
sheet('lhb',offset(lh,.003),lambda a,z:r3(a,z,-.022),GBLK,shell,d=.03,edge=99)
bar=X_([(0,.768),(.20,.767),(.38,.759),(.52,.745),(.63,.732),(.70,.722)]); bl=[(-a,z) for a,z in bar[::-1][:-1]]+bar; bl=[tuple(p) for p in rspl_(bl,90)] if 0 else bl
def strip(name,pts,hw,o,m,n=100):
    q=np.array(pts); t=np.linspace(0,1,len(q)); u=np.linspace(0,1,n); s_=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; c=CubicSpline(s_/s_[-1],q)(u); G=[]
    for a,z in c: G.append([r3(a,z-hw,o-.008),r3(a,z-hw,o-.002),r3(a,z-hw*.6,o),r3(a,z+hw*.6,o),r3(a,z+hw,o-.002),r3(a,z+hw,o-.008)])
    k=6; ob=obj(name,[p for r in G for p in r],[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(n-1) for j in range(k-1)]+[tuple(range(k)),tuple((n-1)*k+j for j in range(k))[::-1]],m,shell); fix(ob,40); orient(ob,Oy)
strip('bar',bl,.0062,-.002,RED)
for s in (1,-1):
    lw=X_([(.20,.7205),(.38,.7155),(.55,.704),(.68,.690)]); strip('lwb',[(s*a,z) for a,z in lw],.0030,-.006,ALD,40)
    lw=X_([(.20,.7125),(.38,.7075),(.55,.696),(.66,.685)]); strip('lwb',[(s*a,z) for a,z in lw],.0016,-.006,ALU,40)
for i,ch in enumerate('PORSCHE'):
    cu=bpy.data.curves.new('t','FONT'); cu.body=ch; cu.size=.030; cu.extrude=.0035; cu.bevel_depth=.0006; cu.align_x='CENTER'; cu.align_y='CENTER'; to=bpy.data.objects.new('t',cu); S.collection.objects.link(to)
    x=(3-i)*.054; a=tx(x,.734); p=rear.p(a,.734,-.012); n=rear.n(a,.734); Rm=Matrix((Vector_:=V((0,0,1)).cross(n).normalized(),n.cross(V((0,0,1)).cross(n).normalized()),n)).transposed().to_4x4(); 
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(to); me.transform(Matrix.Translation(p)@Rm@Matrix.Diagonal((1.55,1,1,1))); me.materials.clear(); me.materials.append(ALD); o=bpy.data.objects.new('ltr',me); S.collection.objects.link(o); o.parent=shell; bpy.data.objects.remove(to)
# centre panel, set back under the crease
r4=lambda u,z,o=0:rear.p(u/U,z,-.030-.02*ss(.62,.80,abs(u))+o)
pe=X_([(.655,.560),(.680,.515),(.700,.43),(.722,.32),(.752,.172)])
cp_=[(0,.62)]+[(a,z+.03) for a,z in crease[1:5]]+pe+X_([(.62,.19),(.58,.38)])+[(0,.40)]
panel('rpan',both(cp_[:-1]+[(0,.40)]) if 0 else cp_[:-1]+[(0,.40)]+[(-a,z) for a,z in cp_[::-1] if a>1e-4],r4,PAINT,d=.02,edge=.01,roll=.008,depth=.09,out=Oy)
for s in (1,-1):
    vq=[(s*a,z) for a,z in X_([(.60,.58),(.70,.56),(.83,.50),(.845,.40),(.84,.28),(.82,.14),(.70,.14),(.66,.40)])]
    sheet('vmesh',vq,lambda a,z:rear.p(a/U,z,-.075),MESH,shell,d=.05)
    for i in range(22):
        for j in range(26):
            z=.15+j*.0155; x=.66+i*.0135*.9+(j%2)*.0065
            if x<.835 and z<.55-.25*max(0,x-.68): q=rear.p(s*tx(x,z),z,-.073); cyl('vh',q,q+rear.n(s*tx(x,z),z)*.004,.0058,GBLK,shell,seg=6)
    # corner wall behind the opening
    W=[[r3(s*a,z,-.03) for a,z in vo],[rear.p(s*a/U,z,-.03)+V((-s*.03,-.10,0)) for a,z in vo]]; wall('vw',W,BLK,shell,False)
# silver blade around the diffuser
def fbl(x,z,o=0): return V((x,2.088+.417*z-.9*max(0,abs(x)-.60)**1.6+o,z))
bo=[(0,.418),(.30,.418),(.545,.414),(.585,.402),(.612,.380),(.722,.212),(.745,.197),(.816,.176)]; bi=[(.816,.154),(.70,.150),(.678,.160),(.655,.190),(.566,.352),(.545,.372),(.52,.380),(.30,.384),(0,.384)]
bq=bo+bi; panel('blade',bq[:-1]+[(0,.384)]+[(-a,z) for a,z in bq[::-1] if a>1e-4],fbl,PAINT,d=.03,edge=.01,roll=.005,depth=.075,out=lambda c:V((0,1,0)))
for s in (1,-1): # blade runs forward along the corner
    Q=[]; 
    for t in np.linspace(0,1,12): 
        y=2.10+(1.64-2.10)*t; x=.806+.066*ss(0,1,t); Q.append([V((s*(x-.05),y,.172-.004*t)),V((s*x,y,.170-.008*t)),V((s*(x+.006),y,.163-.008*t)),V((s*x,y,.150-.008*t)),V((s*(x-.05),y,.146-.008*t))])
    o=obj('blf',[p for r in Q for p in r],[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(11) for j in range(4)],PAINT,shell); fix(o,30)
# diffuser: inner frame with silver edge, slats, fins, exhausts
fdi=lambda x,z,o=0:V((x,2.055+.417*z-.5*max(0,abs(x)-.55)+o,z))
ie=[(.600,.170),(.575,.215),(.545,.300),(.520,.325),(.48,.335),(.16,.338),(.135,.345),(.110,.362),(0,.364)]; ie=ie[:-1]+[(-a,z) for a,z in [(0,.364)]]+[(-a,z) for a,z in ie[::-1][1:]]
tube('iedge',[fdi(x,z,.012) for x,z in ie],.0055,PAINT,shell,seg=8,sub=4)
sheet('dfb',[(-.70,.15),(.70,.15),(.56,.40),(-.56,.40)],lambda x,z:fdi(x,z,-.06),BLK,shell,d=.06)
for s in (1,-1):
    for k in range(5):
        t=k/4; z=.345-.145*t; x0=.535+.075*t; tube('dsl',[fdi(s*x0,z,.0),fdi(s*(x0+.062),z,.02)],.0045,PAINT,shell,seg=6,sub=1)
    for x in (.14,.30,.46): sheet('grl',[(s*x,.345),(s*(x+.10),.345),(s*(x+.10),.378),(s*x,.378)],lambda a,z:fdi(a,z,-.035),MESH,shell,d=.03)
di=[(.600,.170),(.575,.215),(.545,.300),(.520,.325),(.48,.335),(.16,.338),(.110,.362)]; 
U0=[fdi(x,z,.006) for x,z in ie]; U1=[V((p.x*.94,1.72,.085+(p.z-.17)*.35)) for p in U0]; wall('dfu',[U0,[a.lerp(b,.35) for a,b in zip(U0,U1)],U1],BLK,shell,False)
for x in (-.43,-.27,-.15,.15,.27,.43):
    f=[(2.16,.275),(2.175,.20),(2.12,.125),(1.80,.085),(1.80,.16)]; L=len(f); a=[V((x-.004,y,z)) for y,z in f]; b=[V((x+.004,y,z)) for y,z in f]; fix(obj('fin',a+b,[tuple(range(L)),tuple(range(L,2*L))[::-1]]+[(i,(i+1)%L,L+(i+1)%L,L+i) for i in range(L)],BLK,shell),30)
for s in (1,-1):
    lathe('ex',[(-.20,.036),(-.02,.040),(.018,.0435),(.022,.042),(.018,.039),(-.12,.036)],STEEL,shell,axis='y',c=(s*.058,2.235,.286),seg=40); lathe('exi',[(-.10,0),(-.10,.038)],BLK,shell,axis='y',c=(s*.058,2.235,.286),seg=24)
# rain light, tow strap
q=[(-.029*U/1.2,.455),(.029*U/1.2,.455),(.029*U/1.2,.548),(-.029*U/1.2,.548)]; panel('rain',q,lambda a,z,o=0:r4(a,z,.004+o),GBLK,d=.02,roll=.003,depth=.01,out=Oy)
WH=mat('m_dot',(.8,.8,.78),0,.3)
for i in range(7):
    for j in range(2): p=r4((-.012+.024*j+.006*(i%2)*0)*1,.465+i*.0125,.004); cyl('dt',p,p+V((0,.0015,0)),.0042,WH,shell,seg=10)
STR=mat('m_strap',(.55,.01,.008),0,.6); a=tx(-.33,.455)*U; decal_=panel('tws',chaikin([(a-.045,.438),(a+.045,.438),(a+.045,.470),(a-.045,.470)],2),lambda u,z,o=0:r4(u,z,.0015+o),GBLK,d=.02,roll=.002,depth=.006,out=Oy)
p=r4(a,.46,.0); tube('strap',[p+V((0,-.01,.0)),p+V((0,.022,.004)),p+V((0,.030,-.02)),p+V((0,.026,-.055))],.011,STR,shell,seg=8)
bpy.ops.wm.save_as_mainfile(filepath='s3.blend')
