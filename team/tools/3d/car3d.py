# Builds the neutral race car model: base body by Karol Miklas (CC BY-SA 4.0) + race parts and mechanicals.
# Run with Python 3.13 and `pip install bpy==5.3.1`: python car3d.py base.glb out.glb
import sys,math
SRC,OUT=sys.argv[1:3]
import bpy,bmesh
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
S=bpy.context.scene
pi=math.pi
# ---------- materials
def mat(n,c,m=0,r=.5,e=None,a=1):
    x=bpy.data.materials.get(n) or bpy.data.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF'].inputs
    b['Base Color'].default_value=(*c,1); b['Metallic'].default_value=m; b['Roughness'].default_value=r
    if e: b['Emission Color'].default_value=(*e,1); b['Emission Strength'].default_value=1
    if a<1: b['Alpha'].default_value=a
    return x
PAINT=mat('m_paint',(.62,.64,.66),.55,.3); BLK=mat('m_black',(.012,.012,.014),.1,.45); CARB=mat('m_carbon',(.02,.02,.023),.25,.34)
GLS=mat('m_glass',(.01,.012,.015),.0,.05); LENS=mat('m_lens',(.5,.55,.6),0,.03,a=.22); LAMP=mat('m_lamp',(.35,.36,.38),.8,.25); LED=mat('m_led',(1,1,1),0,.4,(1,1,1))
RED=mat('m_red',(.25,.01,.01),0,.3,(1,.03,.02)); TYRE=mat('m_tyre',(.018,.018,.019),0,.82); MARK=mat('m_mark',(.85,.85,.85),0,.6)
RIM=mat('m_rim',(.10,.105,.115),.85,.32); NUT=mat('m_nut',(.93,.37,.005),.6,.3); DISC=mat('m_disc',(.45,.45,.47),.95,.34); CAL=mat('m_caliper',(.05,.05,.055),.5,.4)
ALU=mat('m_alu',(.60,.61,.63),.9,.38); ALD=mat('m_alud',(.28,.29,.31),.85,.45); STEEL=mat('m_steel',(.5,.47,.43),.95,.28); HOSE=mat('m_hose',(.02,.02,.022),0,.6)
SPR=mat('m_spring',(.93,.37,.005),.2,.35); GOLD=mat('m_gold',(.75,.52,.2),.9,.3)
# ---------- helpers
def obj(name,verts,faces,m,parent=None,smooth=True,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],faces); me.materials.append(m)
    if uv:
        l=me.uv_layers.new()
        for lp in me.loops: l.data[lp.index].uv=uv[lp.vertex_index]
    me.update(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=smooth
    if parent: o.parent=parent
    return o
def empty(n,loc=(0,0,0),parent=None):
    o=bpy.data.objects.new(n,None); S.collection.objects.link(o); o.location=loc; o.parent=parent; return o
def fix(o,ang=35,bev=0,seg=2):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bev:
        es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.5]
        bmesh.ops.bevel(bm,geom=es,offset=bev,segments=seg,affect='EDGES',profile=.6)
    bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=math.radians(ang)); return o
def box(n,c,s,m,p=None,bev=.008,rot=None,taper=None):
    x,y,z=[a/2 for a in s]; vs=[V((i*x,j*y,k*z)) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    if taper: vs=[V((v.x*(taper[0] if v.y>0 else 1),v.y,v.z*(taper[1] if v.y>0 else 1))) for v in vs]
    R=rot.to_matrix() if rot else Matrix.Identity(3); vs=[R@v+V(c) for v in vs]
    return fix(obj(n,vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,p),bev=bev)
def lathe(n,prof,m,p=None,axis='y',c=(0,0,0),seg=32,uv=False,ang=35):
    vs=[];uvs=[]
    for i in range(seg+(1 if uv else 0)):
        a=2*pi*i/seg
        for j,(t,r) in enumerate(prof):
            u,w=r*math.cos(a),r*math.sin(a)
            vs.append(V((t,u,w) if axis=='x' else (u,t,w) if axis=='y' else (u,w,t))+V(c)); uvs.append((i/seg,j/(len(prof)-1)))
    k=len(prof); N=seg+(1 if uv else 0); fs=[]
    for i in range(seg):
        for j in range(k-1): a=i*k+j; b=((i+1)%N)*k+j; fs.append((a,b,b+1,a+1))
    o=obj(n,vs,fs,m,p,uv=uvs if uv else None); return fix(o,ang)
def tube(n,pts,r,m,p=None,seg=10,sub=8,closed=False):
    pts=[V(q) for q in pts]
    if sub>1 and len(pts)>2:
        q=[];L=len(pts)
        for i in range(L-1):
            a,b,c,d=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,L-1)]
            for s in range(sub):
                t=s/sub; q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
        q.append(pts[-1]); pts=q
    vs=[];nrm=None
    for i,q in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        nrm=(nrm-t*nrm.dot(t)).normalized() if nrm else t.orthogonal().normalized()
        b=t.cross(nrm); rr=r(i/(len(pts)-1)) if callable(r) else r
        vs+=[q+nrm*math.cos(2*pi*k/seg)*rr+b*math.sin(2*pi*k/seg)*rr for k in range(seg)]
    fs=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(len(pts)-1) for k in range(seg)]
    fs+=[tuple(range(seg))[::-1],tuple((len(pts)-1)*seg+k for k in range(seg))]
    return fix(obj(n,vs,fs,m,p),50)
def cyl(n,a,b,r,m,p=None,seg=20): return tube(n,[a,b],r,m,p,seg=seg,sub=1)
def join(objs,name,parent=None):
    """join per material to keep draw calls low"""
    by={}
    for o in objs: by.setdefault(o.data.materials[0].name,[]).append(o)
    for k,l in by.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in l: o.select_set(True)
        bpy.context.view_layer.objects.active=l[0]
        if len(l)>1: bpy.ops.object.join()
        l[0].name=f'{name}_{k[2:]}'
        if parent: l[0].parent=parent
# ---------- body
src={o.name:o for o in bpy.data.objects if o.type=='MESH'}
for o in src.values():
    o.data=o.data.copy(); mw=o.matrix_world.copy(); o.parent=None; o.data.transform(mw); o.matrix_world=Matrix.Identity(4)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
FY,RY=-1.275,1.17
def warp(v):
    x,y,z=v.x+.0153,v.y,v.z
    s=1 if x>0 else -1; ax=abs(x)
    f=ss(.52,.86,ax)*(1-ss(.0,.24,z))
    w=.055*math.exp(-((y-FY)/.36)**2)+.072*math.exp(-((y-RY)/(.46 if y<RY else .95))**2)+.018*(1 if -1.7<y<1.9 else 0)
    return V((s*(ax+f*w),y,z+.63-.032))
for o in src.values():
    for v in o.data.vertices: v.co=warp(v.co)
def split_keep(o,test):
    bm=bmesh.new(); bm.from_mesh(o.data); seen=set(); kill=[]
    for v0 in bm.verts:
        if v0 in seen: continue
        st=[v0]; seen.add(v0); isl=[]
        while st:
            v=st.pop(); isl.append(v)
            for e in v.link_edges:
                w=e.other_vert(v)
                if w not in seen: seen.add(w); st.append(w)
        lo=V([min(v.co[i] for v in isl) for i in range(3)]); hi=V([max(v.co[i] for v in isl) for i in range(3)])
        if not test(lo,hi): kill+=isl
    bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(o.data); bm.free()
root=empty('car'); shell=empty('shell',parent=root)
groups=[('paint',PAINT,['boot.001_0','boot.002_0','boot.005_0','boot.008_0']),
 ('trim',BLK,['boot.010_0','boot.009_0','boot.006_0','windshield_1','window_rear.001_0','Cube.001_0','bumper_front.004_2','bumper_front.001_0','bumper_front.003_0']),
 ('inner',BLK,['underbody_0','boot_0']),
 ('glass',GLS,['boot.004_0','window_rear_0','windshield_0']),('lens',LENS,['bumper_front.007_0']),('lamp',LAMP,['bumper_front.004_0','bumper_front.001_1']),
 ('led',LED,['bumper_front.004_1']),('tail',GLS,['Plane.001_0','boot.003_0','bumper_front.009_0'])]
# exhaust tips at the sides and small badges go away
split_keep(src['boot.009_0'],lambda lo,hi: not(hi.y>1.9 and hi.z<.5) and not(hi.y<-1.5 and hi.x-lo.x<.05))
used=set()
def clean(o,m,dist=1e-5):
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index=0
    for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
for n,m,l in groups:
    for k in l: clean(src[k],m); used.add(k)
    bpy.ops.object.select_all(action='DESELECT')
    for k in l: src[k].select_set(True)
    bpy.context.view_layer.objects.active=src[l[0]]
    if len(l)>1: bpy.ops.object.join()
    src[l[0]].name='shell_'+n; src[l[0]].parent=shell
for k,o in src.items():
    if k not in used: bpy.data.objects.remove(o)
P=bpy.data.objects['shell_paint']
dg=bpy.context.evaluated_depsgraph_get()
bvh=BVHTree.FromObject(P,dg)
def hit(o,d,off=.004):
    h,n,_,_=bvh.ray_cast(V(o),V(d).normalized())
    if h is None: return None
    if n.dot(V(d))>0: n=-n
    return h+n*off
# light bar across the tail
import numpy as np
pts=[hit((x/30*.78,4,.700),(0,-1,0),.0) for x in range(-30,31)]
pts=[p for p in pts if p and p.y>1.6]; co=np.polyfit([p.x**2 for p in pts],[p.y for p in pts],2)
pts=[V((x/30*.76,float(np.polyval(co,(x/30*.76)**2))+.014,.700)) for x in range(-30,31)]
tube('bar_red',pts,.0085,RED,shell,seg=8,sub=1)
# ---------- aero
aero=empty('splitter',parent=root)
edge=[];N=28
for i in range(N+1):
    a=-1+2*i/N; x=a*.97; y=-2.255+.50*abs(a)**3.6; edge.append((x,y))
vs=[];
for x,y in edge: vs+=[V((x*1.01,y-.035,.094)),V((x*1.01,y-.035,.110)),V((x*.93,-1.62,.125)),V((x*.93,-1.62,.094))]
fs=[]
for i in range(N):
    a=i*4;b=a+4
    for j in range(4): fs.append((a+j,a+(j+1)%4,b+(j+1)%4,b+j))
fs+=[(0,1,2,3),tuple(N*4+k for k in(3,2,1,0))]
sp=[fix(obj('sp',vs,fs,CARB))]
for s in(-1,1):
    sp.append(box('sk',(s*.945,-.06,.128),(.075,1.66,.055),CARB,bev=.01))
join(sp,'splitter',aero)
# diffuser + exhaust
d=[]
d.append(box('df',(0,1.95,.235),(1.24,.28,.13),CARB,bev=.03))
for i in range(-3,4):
    if i: d.append(box('fin',(i*.175,1.95,.17),(.012,.32,.14),CARB,bev=.003))
for s in(-1,1): d.append(lathe('ex',[(-.16,.036),(0,.044),(.03,.044),(.03,.037),(-.12,.034)],STEEL,axis='y',c=(s*.052,2.13,.262),seg=28))
d.append(box('exb',(0,2.13,.262),(.26,.045,.125),BLK,bev=.03))
join(d,'shelldif',shell)
# rear wing: swan neck
wing=empty('wing',parent=root)
def foil(c,w,n=22):
    up=[];lo=[]
    for i in range(n+1):
        t=i/n; th=.055*(1.4845*math.sqrt(t)-.63*t-1.758*t*t+1.4215*t**3-.5075*t**4)*2.0; cam=-.16*t*(1-t)
        up.append((t*c,(cam+th*.45)*c)); lo.append((t*c,(cam-th*.55)*c))
    return up+lo[::-1][1:-1]
pr=foil(.33,0); W=.93;an=math.radians(9)
def wp(x,q): y,z=q; return V((x,1.93+y*math.cos(an)-z*math.sin(an),1.205+y*math.sin(an)+z*math.cos(an)))
vs=[];xs=[-W+2*W*i/12 for i in range(13)]
for x in xs: vs+=[wp(x,q) for q in pr]
k=len(pr); fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(12) for j in range(k)]+[tuple(range(k)),tuple(12*k+j for j in range(k))[::-1]]
w=[fix(obj('w',vs,fs,CARB),40)]
def plate(n,poly,x,t,m):
    a=[V((x-t/2,y,z)) for y,z in poly]; b=[V((x+t/2,y,z)) for y,z in poly]; L=len(poly)
    return fix(obj(n,a+b,[tuple(range(L)),tuple(range(L,2*L))[::-1]]+[(i,(i+1)%L,L+(i+1)%L,L+i) for i in range(L)],m),30,bev=.002,seg=1)
for s in(-1,1):
    w.append(plate('ep',[(1.86,1.26),(1.93,1.275),(2.30,1.305),(2.315,1.28),(2.29,1.09),(2.16,1.06),(2.0,1.13),(1.87,1.195)],s*(W+.006),.012,CARB))
    # swan neck: from deck, up and over the leading edge, to the top surface
    c0=[(1.69,.78),(1.72,.96),(1.775,1.12),(1.85,1.225),(1.94,1.265),(2.03,1.262),(2.10,1.238)]; w0=[.085,.068,.055,.045,.038,.03,.016]; c=[];wd=[]
    for i in range(6):
        a_,b_,c_,d_=[(*c0[j],w0[j]) for j in (max(i-1,0),i,i+1,min(i+2,6))]
        for q in range(5):
            t=q/5; v=[.5*(2*b_[m]+(c_[m]-a_[m])*t+(2*a_[m]-5*b_[m]+4*c_[m]-d_[m])*t*t+(3*b_[m]-a_[m]-3*c_[m]+d_[m])*t**3) for m in range(3)]; c.append((v[0],v[1])); wd.append(v[2])
    c.append(c0[-1]); wd.append(w0[-1])
    L=[];R=[]
    for i,(y,z) in enumerate(c):
        a=c[max(i-1,0)];b=c[min(i+1,len(c)-1)]; t=V((b[0]-a[0],b[1]-a[1])).normalized(); n=V((-t.y,t.x)); L.append((y+n.x*wd[i],z+n.y*wd[i]*.6)); R.append((y-n.x*wd[i]*.45,z-n.y*wd[i]*.45))
    w.append(plate('sn',L+R[::-1],s*.37,.011,CARB))
join(w,'wing',wing)
# ducktail lip on the engine lid
vs=[];fs=[];M=24
for i in range(M+1):
    a=-1+2*i/M; x=a*.60; drop=.05*abs(a)**2.6; y0=1.80-.13*a*a
    h=hit((x,y0-.10,3),(0,0,-1),.0); h2=hit((x,y0+.12,3),(0,0,-1),0)
    z1=h.z if h else .8; z2=h2.z if h2 else .7
    tip=max(z1,z2)+.05*(1-abs(a)**3)
    vs+=[V((x,y0-.10,z1-.004)),V((x,y0+.03,z1+.012*(1-abs(a)**4))),V((x,y0+.155,tip)),V((x,y0+.165,tip-.008)),V((x,y0+.13,z2-.02))]
for i in range(M):
    for j in range(4): fs.append((i*5+j,i*5+j+1,i*5+j+6,i*5+j+5))
fix(obj('shell_duck',vs,fs,PAINT,shell),60)
# roof hatch/antenna + tow strap
rz=1.172; join([cyl('ant',(0,.45,rz-.01),(0,.48,rz+.055),.005,BLK),box('cam',(0,.30,1.184),(.05,.09,.018),BLK,bev=.006)],'shellroof',shell)
# canards
for s in(-1,1):
        vs=[V((s*.90,-1.95,.34)),V((s*1.0,-1.80,.37)),V((s*1.01,-1.66,.42)),V((s*.93,-1.66,.42)),V((s*.90,-1.95,.348)),V((s*1.0,-1.80,.378)),V((s*1.01,-1.66,.428)),V((s*.93,-1.66,.428))]
# ---------- wheels
def wheel(n,hw,R=.333,rr=.236):
    g=empty(n)
    prof=[(-hw+.012,rr),(-hw,rr+.025),(-hw-.002,rr+.052),(-hw+.010,R-.022),(-hw+.03,R-.004),(-hw+.06,R),(hw-.06,R),(hw-.03,R-.004),(hw-.010,R-.022),(hw+.002,rr+.052),(hw,rr+.025),(hw-.012,rr)]
    t=lathe(n+'_tyre',prof,TYRE,axis='x',seg=72,uv=True,ang=60); t.parent=g
    o=[]
    for a0 in(0,pi):  # two sidewall marks
        vs=[];m=26
        for i in range(m+1):
            a=a0-.62+1.24*i/m
            for r in(rr+.060,rr+.070): vs.append(V((hw+.0022-(.0 if r<rr+.065 else .0006),r*math.cos(a),r*math.sin(a))))
        o.append(obj('mk',vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(m)],MARK))
    # rim barrel
    o.append(lathe('b',[(-hw+.01,rr+.004),(-hw+.014,rr-.012),(-.02,rr-.030),(hw-.05,rr-.022),(hw-.016,rr-.012),(hw-.006,rr-.004),(hw-.004,rr+.006),(hw-.014,rr+.006)],RIM,axis='x',seg=64))
    def beam(p0,p1,w0,w1,d0,d1):
        p0,p1=V(p0),V(p1); ax=(p1-p0).normalized(); side=V((1,0,0)).cross(ax).normalized(); nn=ax.cross(side); nn=nn if nn.x>0 else -nn
        vs=[]
        for p,w_,d_ in((p0,w0,d0),(p1,w1,d1)):
            vs+=[p+side*w_*.5,p+side*w_*.32+nn*.0-nn*-.004,p-side*w_*.32+nn*.004,p-side*w_*.5,p-side*w_*.42-nn*d_,p+side*w_*.42-nn*d_]
        return fix(obj('s',vs,[(j,(j+1)%6,6+(j+1)%6,6+j) for j in range(6)]+[(0,1,2,3,4,5),(11,10,9,8,7,6)],RIM),25)
    hx=hw-.075; rx=hw-.022; n_s=7
    for i in range(n_s):
        a=2*pi*i/n_s; pol=lambda r,da:(0,r*math.cos(a+da),r*math.sin(a+da))
        q=lambda x,r,da:(x,)+pol(r,da)[1:]
        o.append(beam(q(hx,.05,0),q(hx+.018,.125,0),.044,.036,.045,.036))
        for s in(-1,1): o.append(beam(q(hx+.016,.115,s*.03),q(rx,rr-.012,s*.215),.026,.024,.036,.026))
    o.append(lathe('hub',[(hx-.05,.0),(hx-.05,.075),(hx-.005,.07),(hx+.006,.058),(hx+.006,.045)],RIM,axis='x',seg=40))
    o.append(lathe('nut',[(hx,.046),(hx+.022,.042),(hx+.03,.036),(hx+.03,.026),(hx+.008,.022),(hx+.008,0)],NUT,axis='x',seg=12,ang=20))
    join(o,n,g); return g
def brake(n,hw,rear=False):
    g=empty(n); o=[]; x=hw-.155
    o.append(lathe('d',[(x-.017,.10),(x-.017,.188),(x-.006,.190),(x-.006,.186),(x+.006,.186),(x+.006,.190),(x+.017,.188),(x+.017,.10),(x-.017,.10)],DISC,axis='x',seg=64))
    o.append(lathe('bell',[(x+.016,.108),(x+.03,.10),(x+.05,.07),(x+.05,.03)],CAL,axis='x',seg=40))
    for i in range(36):
        a=2*pi*i/36; r=.125+.045*((i*2)%3)/2
        o.append(cyl('h',(x+.0165,r*math.cos(a),r*math.sin(a)),(x+.0178,r*math.cos(a),r*math.sin(a)),.0045,BLK,seg=8))
    sgn=-1 if rear else 1
    vs=[];m=14
    for i in range(m+1):
        a=(-.62+1.24*i/m)+(0 if not rear else pi)
        for xx,r in((x-.055,.135),(x-.055,.205),(x-.03,.214),(x+.03,.214),(x+.055,.205),(x+.055,.135)): vs.append(V((xx,r*math.cos(a),r*math.sin(a))))
    fs=[(i*6+j,i*6+j+1,i*6+j+7,i*6+j+6) for i in range(m) for j in range(5)]+[tuple(range(6)),tuple(m*6+j for j in range(6))[::-1]]
    c=fix(obj('cal',vs,fs,SPR),35); o.append(c)
    o.append(cyl('upr',(x-.09,0,0),(x+.03,0,0),.055,ALD)); o.append(box('up',(x-.085,0,.0),(.045,.075,.26),ALD,bev=.012))
    join(o,n,g); return g
FX,RX=.862,.852
def place(maker,nm,hw,y,x,**k):
    a=maker(nm+'L',hw,**k); a.parent=root; a.location=(x,y,.333)
    b=empty(nm+'R',parent=root); b.location=(-x,y,.333); b.rotation_euler=(0,0,pi)
    for c in a.children:
        d=bpy.data.objects.new(c.name.replace('L_','R_'),c.data); S.collection.objects.link(d); d.parent=b
    return a,b
place(wheel,'wheelF',.145,FY,FX-.005); place(wheel,'wheelR',.158,RY,RX)
place(brake,'brakeF',.145,FY,FX); place(brake,'brakeR',.158,RY,RX,rear=True)
# ---------- dampers, arms
def helix(n,a,b,r,turns,wr,m):
    a,b=V(a),V(b); ax=(b-a); L=ax.length; ax.normalize(); u=ax.orthogonal().normalized(); v=ax.cross(u); K=turns*22
    pts=[a+ax*L*i/K+(u*math.cos(2*pi*turns*i/K)+v*math.sin(2*pi*turns*i/K))*r for i in range(K+1)]
    return tube(n,pts,wr,m,seg=7,sub=1)
def damper(nm,y,lo,hi,s):
    g=empty(nm,parent=root); o=[]; lo=V((lo[0]*s,lo[1],lo[2])); hi=V((hi[0]*s,hi[1],hi[2])); at=lambda t:lo.lerp(hi,t)
    o.append(cyl('body',at(.06),at(.58),.033,ALU,seg=28)); o.append(cyl('collar',at(.30),at(.34),.058,ALD,seg=28)); o.append(cyl('collar2',at(.35),at(.37),.054,GOLD,seg=28))
    o.append(cyl('rod',at(.5),at(.95),.013,STEEL,seg=16)); o.append(cyl('top',at(.90),at(.93),.058,ALD,seg=28)); o.append(cyl('tm',at(.94),at(.97),.07,ALU,seg=28)); o.append(cyl('bump',at(.80),at(.89),.022,HOSE,seg=16))
    o.append(helix('spr',at(.375),at(.895),.051,7,.0078,SPR))
    ax=(hi-lo).normalized(); sd=V((0,1,0))*(.075 if y<0 else -.075)
    o.append(cyl('res',at(.10)+sd,at(.42)+sd,.024,GOLD,seg=20)); o.append(cyl('rc',at(.09)+sd,at(.12)+sd,.026,ALD,seg=20)); o.append(cyl('rl',at(.16),at(.16)+sd,.012,ALD,seg=12))
    o.append(cyl('eye',at(0)+V((0,-.03,0)),at(0)+V((0,.03,0)),.026,ALD,seg=18))
    join(o,nm,g)
def arms(nm,y,s,rear):
    g=empty(nm,parent=root); o=[]; X=lambda x:x*s
    for dy in(-.17,.15):
        o.append(tube('l',[(X(.36),y+dy,.20),(X(.55),y+dy*.55,.205),(X(.73),y+.0,.215)],.016,ALD,sub=5)); 
        o.append(tube('u',[(X(.42),y+dy*.8,.47),(X(.58),y+dy*.4,.475),(X(.72),y,.47)],.012,ALD,sub=5))
    o.append(cyl('tr',(X(.34),y+.10 if not rear else y+.2,.26),(X(.74),y+.10,.27),.010,STEEL)); o.append(cyl('bj',(X(.73),y,.19),(X(.73),y,.24),.022,STEEL))
    join(o,nm,g)
for s,t in((1,'L'),(-1,'R')):
    damper('damperF'+t,FY,(.64,FY+.02,.24),(.55,FY+.03,.74),s); damper('damperR'+t,RY,(.63,RY-.05,.25),(.53,RY-.03,.80),s)
    arms('armF'+t,FY,s,False); arms('armR'+t,RY,s,True)
# ---------- flat six, behind the rear axle. Centre z .36
eng=empty('engine',parent=root); e=[]
EY=1.64; EZ=.36
e.append(box('cc',(0,EY,EZ),(.30,.50,.26),ALU,bev=.03)); e.append(box('sump',(0,EY,EZ-.165),(.26,.44,.09),ALD,bev=.02))
for i in range(5): e.append(box('rib',(0,EY-.19+i*.095,EZ+.01),(.31,.012,.27),ALU,bev=.004))
for s in(-1,1):
    e.append(box('cyl',(s*.20,EY+.01*s,EZ),(.12,.45,.17),ALD,bev=.012)); e.append(box('hd',(s*.30,EY+.01*s,EZ),(.10,.48,.21),ALU,bev=.016)); e.append(box('cv',(s*.385,EY+.01*s,EZ),(.085,.49,.19),BLK,bev=.028,seg=3) if False else box('cv',(s*.385,EY+.01*s,EZ),(.085,.49,.19),BLK,bev=.026))
    for i in range(3):
        y=EY+.01*s+(i-1)*.15
        e.append(box('fin',(s*.20,y-.05,EZ),(.10,.006,.19),ALU,bev=.001)); e.append(box('fin',(s*.20,y,EZ),(.10,.006,.19),ALU,bev=.001)); e.append(box('fin',(s*.20,y+.05,EZ),(.10,.006,.19),ALU,bev=.001))
        e.append(cyl('coil',(s*.41,y,EZ+.02),(s*.445,y,EZ+.02),.024,ALD)); 
        for zz in(-.07,.07): e.append(cyl('bolt',(s*.42,y+.06,EZ+zz),(s*.433,y+.06,EZ+zz),.008,STEEL,seg=6))
        # intake runner
        e.append(tube('run',[(s*.10,y,EZ+.27),(s*.17,y,EZ+.285),(s*.265,y,EZ+.235),(s*.30,y,EZ+.10)],.029,ALU,seg=14,sub=6)); e.append(lathe('fl',[(EZ+.10,.0),(EZ+.10,.042),(EZ+.115,.042),(EZ+.115,.0)],ALD,axis='z',c=(s*.30,y,0),seg=20))
        e.append(cyl('inj',(s*.335,y,EZ+.10),(s*.315,y,EZ+.18),.010,GOLD))
        # exhaust
        e.append(tube('exh',[(s*.30,y,EZ-.10),(s*.315,y+.01,EZ-.165),(s*.33,y+.06,EZ-.20),(s*.33,EY+.21,EZ-.205),(s*.30,EY+.29,EZ-.17)],.021,STEEL,seg=12,sub=6))
    e.append(cyl('rail',(s*.318,EY-.20,EZ+.185),(s*.318,EY+.20,EZ+.185),.010,ALU)); e.append(tube('plen',[(s*.085,EY-.22,EZ+.27),(s*.085,EY,EZ+.275),(s*.085,EY+.22,EZ+.27)],.052,ALU,seg=20,sub=5))
    e.append(tube('col',[(s*.31,EY+.27,EZ-.18),(s*.26,EY+.33,EZ-.14),(s*.17,EY+.36,EZ-.12)],.032,STEEL,seg=14,sub=6))
e.append(cyl('pb',(-.085,EY-.03,EZ+.275),(.085,EY-.03,EZ+.275),.04,ALU)); e.append(tube('tb',[(0,EY+.05,EZ+.29),(0,EY+.16,EZ+.30),(0,EY+.27,EZ+.29)],.044,ALD,seg=22,sub=5)); e.append(lathe('tbf',[(0,.03),(0,.056),(.018,.056),(.018,.03)],ALU,c=(0,EY+.262,EZ+.29),seg=28)); e.append(box('tbm',(.07,EY+.24,EZ+.30),(.05,.06,.07),BLK,bev=.01))
mf=lathe('muf',[(-.27,0),(-.27,.05),(-.25,.072),(.25,.072),(.27,.05),(.27,0)],STEEL,axis='x',c=(0,EY+.375,EZ-.105),seg=28); e.append(mf)
# pulleys + belt at the rear
by=EY+.275; pul=[(0,EZ-.01,.062),(-.13,EZ+.09,.036),(.13,EZ+.10,.042),(.02,EZ+.155,.03)]
for x,z,r in pul: e.append(lathe('pl',[(-.016,0),(-.016,r*.92),(-.010,r),(.010,r),(.016,r*.92),(.016,r*.55),(.008,r*.45),(.008,0)],ALD,c=(x,by,z),seg=32))
belt=[]
ring=[(pul[0],pi*1.05,pi*1.95),(pul[2],-.35,.95),(pul[3],.9,2.3),(pul[1],2.1,3.5)]
for (x,z,r),a0,a1 in ring:
    for i in range(9): a=a0+(a1-a0)*i/8; belt.append((x+(r+.003)*math.cos(a),z+(r+.003)*math.sin(a)))
vs=[];L=len(belt)
for x,z in belt: vs+=[V((x,by-.011,z)),V((x,by+.011,z))]
e.append(obj('belt',vs,[(2*i,2*i+1,(2*i+3)%(2*L),(2*i+2)%(2*L)) for i in range(L)],HOSE))
e.append(lathe('alt',[(-.10,.0),(-.10,.05),(-.085,.06),(-.01,.06),(0,.05),(0,0)],ALU,c=(.13,by-.025,EZ+.10),seg=28)); e.append(lathe('oil',[(EZ+.10,.0),(EZ+.10,.04),(EZ+.11,.046),(EZ+.20,.046),(EZ+.215,.035),(EZ+.215,0)],HOSE,axis='z',c=(-.13,EY+.16,.0),seg=24))
for s in(-1,1): e.append(tube('hz',[(s*.05,EY-.2,EZ+.14),(s*.12,EY-.27,EZ+.2),(s*.22,EY-.27,EZ+.12),(s*.30,EY-.25,EZ+.02)],.014,HOSE,seg=10,sub=6))
join(e,'engine',eng)
# ---------- six speed gearbox, ahead of the engine
gb=empty('gearbox',parent=root); g=[]; GZ=.34
g.append(lathe('bell',[(1.385,.0),(1.385,.205),(1.365,.215),(1.345,.205),(1.25,.165),(1.18,.15),(1.18,0)],ALU,c=(0,0,GZ),seg=44))
for i in range(12):
    a=2*pi*i/12; g.append(cyl('bb',(.2*math.cos(a),1.35,GZ+.2*math.sin(a)),(.2*math.cos(a),1.392,GZ+.2*math.sin(a)),.012,STEEL,seg=6)) 
    g.append(box('br',(.172*math.cos(a+.26),1.27,GZ+.172*math.sin(a+.26)),(.01,.15,.028),ALU,bev=.003,rot=Matrix.Rotation(-(a+.26)+pi/2,3,'Y').to_euler()))
g.append(box('dif',(0,1.13,GZ-.01),(.30,.20,.29),ALU,bev=.045)); g.append(box('case',(0,.83,GZ),(.25,.46,.25),ALU,bev=.035,taper=(1.12,1.1)))
for i in range(6): g.append(box('r1',(0,.655+i*.075,GZ),(.262+.005*i,.010,.262+.004*i),ALU,bev=.003))
for s in(-1,1): g.append(box('r2',(s*.06,.83,GZ),(.010,.44,.272),ALU,bev=.003)); g.append(box('r3',(0,.83,GZ+s*.05),(.275,.44,.010),ALU,bev=.003))
g.append(box('end',(0,.575,GZ),(.22,.07,.22),ALD,bev=.03)); g.append(cyl('endc',(0,.535,GZ+.03),(0,.50,GZ+.03),.05,ALD,seg=28)); g.append(cyl('endc2',(0,.535,GZ-.055),(0,.515,GZ-.055),.036,ALD,seg=28))
g.append(box('act',(.05,.78,GZ+.155),(.09,.17,.055),BLK,bev=.012)); g.append(cyl('act2',(-.05,.70,GZ+.15),(-.05,.87,GZ+.15),.026,GOLD)); g.append(box('cool',(0,1.08,GZ+.19),(.20,.13,.06),ALD,bev=.008))
for i in range(7): g.append(box('cf',(0,1.03+i*.017,GZ+.222),(.19,.004,.012),ALU,bev=0.0005))
g.append(tube('hs',[(.08,1.05,GZ+.2),(.15,.98,GZ+.2),(.16,.85,GZ+.14),(.13,.72,GZ+.09)],.011,HOSE,sub=6)); g.append(tube('hs',[(-.08,1.05,GZ+.2),(-.15,.98,GZ+.2),(-.16,.85,GZ+.14),(-.13,.74,GZ+.06)],.011,HOSE,sub=6))
for s in(-1,1):
    for dy in range(4): g.append(cyl('bo',(s*.125,.68+dy*.09,GZ-.095),(s*.137,.68+dy*.09,GZ-.095),.009,STEEL,seg=6))
    g.append(lathe('of',[(0,0),(0,.062),(.025,.062),(.025,.05),(.05,.05),(.05,0)],ALD,axis='x',c=(s*.15 if s>0 else -.20,1.15,GZ-.005),seg=32))
    bz=[(.0,.048)]
    for i in range(5): bz+=[(.008+i*.014,.052-.004*i),(.015+i*.014,.042-.004*i)]
    g.append(lathe('boot',[(t*s,r) for t,r in bz]+[(.085*s,.02)],HOSE,axis='x',c=(s*.20,1.152,GZ-.005),seg=28)); g.append(cyl('shaft',(s*.27,1.152,GZ-.005),(s*.66,1.168,.333),.017,STEEL)); g.append(lathe('boot2',[(-t*s,r) for t,r in bz]+[(-.085*s,.02)],HOSE,axis='x',c=(s*.70,1.17,.333),seg=28))
join(g,'gearbox',gb)
# ---------- flat floor + roll cage (seen in the x-ray)
fl=empty('frame',parent=root); f=[]
Hc=.045
for s in(-1,1):
    f.append(tube('a',[(s*.56,-.62,.34),(s*.60,-.60,.72),(s*.52,-.28,1.06),(s*.47,.02,1.15),(s*.47,.40,1.16)],.019,ALD,seg=10,sub=6))
    f.append(tube('b',[(s*.60,.42,.22),(s*.60,.42,.72),(s*.50,.41,1.12),(s*.46,.40,1.165)],.019,ALD,seg=10,sub=6)); f.append(cyl('c',(s*.46,.42,1.14),(s*.46,1.12,.72),.017,ALD)); f.append(cyl('d',(s*.60,-.58,.30),(s*.60,.42,.62),.017,ALD)); f.append(cyl('d2',(s*.60,-.58,.62),(s*.60,.42,.30),.017,ALD))
f.append(cyl('e',(-.47,.40,1.16),(.47,.40,1.16),.019,ALD)); f.append(cyl('g',(-.52,-.28,1.055),(.52,-.28,1.055),.017,ALD)); f.append(cyl('h',(-.60,.42,.40),(.47,.41,1.14),.017,ALD)); f.append(cyl('h2',(.60,.42,.40),(-.47,.41,1.14),.017,ALD)); f.append(cyl('k',(-.60,-.60,.60),(.60,-.60,.60),.017,ALD))
# seat and wheel, left-hand drive (car left = +x)
f.append(box('seat',(.33,.10,.30),(.46,.50,.14),BLK,bev=.05)); f.append(box('back',(.33,.33,.62),(.46,.12,.66),BLK,bev=.05,rot=Matrix.Rotation(-.22,3,'X').to_euler())); f.append(box('hw',(.33,.36,.94),(.34,.10,.22),BLK,bev=.04))
f.append(box('dash',(0,-.52,.66),(1.14,.20,.10),BLK,bev=.03)); f.append(cyl('col',(.33,-.50,.66),(.33,-.26,.70),.02,ALD))
f.append(box('sw',(.33,-.245,.70),(.27,.03,.15),BLK,bev=.02,rot=Matrix.Rotation(-.2,3,'X').to_euler())); f.append(box('disp',(.33,-.42,.76),(.20,.02,.11),GLS,bev=.006))
# fuel cell and front radiators
f.append(box('tank',(0,-1.28,.42),(.62,.44,.30),BLK,bev=.05)); 
for s in(-1,1): f.append(box('rad',(s*.60,-1.86,.30),(.30,.05,.24),ALD,bev=.006,rot=Matrix.Rotation(-.35*s,3,'Z').to_euler()))
join(f,'frame',fl)
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.users==1: o.data.name=o.name
# ---------- report, export
tot=0
for o in bpy.data.objects:
    if o.type=='MESH':
        t=sum(len(p.vertices)-2 for p in o.data.polygons); tot+=t
        if t>9000: print('#',o.name,t)
print('# total tris',tot)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_yup=True,export_apply=True,export_materials='EXPORT')
