# Builds the neutral race car model: base body by Karol Miklas (CC BY-SA 4.0), new front, tail, race parts and mechanicals.
# Run with Python 3.13 and `pip install bpy==5.3.1`: python car3d.py base.glb out.glb   (NOAO=1 skips the baked shading, faster)
import sys,math,os
SRC,OUT=sys.argv[1:3]; NOAO=os.environ.get('NOAO')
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
GLS=mat('m_glass',(.01,.012,.015),.0,.05); LENS=mat('m_lens',(.10,.11,.12),0,.03,a=.42); LAMP=mat('m_lamp',(.07,.072,.078),.7,.28); LED=mat('m_led',(1,1,1),0,.4,(1,1,1))
RED=mat('m_red',(.25,.01,.01),0,.3,(1,.03,.02)); TYRE=mat('m_tyre',(.018,.018,.019),0,.82); MARK=mat('m_mark',(.85,.85,.85),0,.6)
RIM=mat('m_rim',(.17,.175,.185),.9,.36); NUT=mat('m_nut',(.93,.37,.005),.6,.3); DISC=mat('m_disc',(.45,.45,.47),.95,.34); CAL=mat('m_caliper',(.05,.05,.055),.5,.4)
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
    w=.055*math.exp(-((y-FY)/.36)**2)+.072*math.exp(-((y-RY)/(.46 if y<RY else .95))**2)+.018*ss(-2.1,-1.45,y)*(1-ss(1.75,2.1,y))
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
groups=[('paint',PAINT,['boot.001_0','boot.002_0','boot.005_0','boot.008_0','bumper_front.009_0']),
 ('trim',BLK,['boot.010_0','boot.009_0','boot.006_0','windshield_1','window_rear.001_0','Cube.001_0','bumper_front.004_2','bumper_front.001_0','bumper_front.003_0']),
 ('inner',BLK,['underbody_0','boot_0']),
 ('glass',GLS,['boot.004_0','window_rear_0','windshield_0']),('lens',LENS,['bumper_front.007_0']),('lamp',LAMP,['bumper_front.004_0','bumper_front.001_1']),
 ('led',LED,['bumper_front.004_1']),('tail',GLS,['Plane.001_0','boot.003_0'])]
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
# ---------- new front and rear, modelled over the base body after the user's photos of the 911 Cup
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
def rc(cy,f,th,z):
    d=V((math.sin(th),f*math.cos(th),0)); h,_,_,dist=bvh.ray_cast(V((0,cy,z))+d*3,-d); return 3-dist if h else None
class Skin:
    """surface r(angle,z) around a vertical axis; f=-1 front, +1 rear. rows {z: radii at the given angles}.
    Each row is a smooth even curve, rows are joined by a natural cubic spline, and the last radius meets the base body."""
    def __init__(s,cy,f,lim,angles,rows):
        s.cy,s.f,s.lim=cy,f,lim; am=math.degrees(lim); s.am=lim; s.z=np.array(sorted(rows)); Q=[]
        for z in s.z:
            row=list(rows[z]); r=rc(cy,f,lim+.008,float(min(max(z,.16),.735)))
            if r and abs(r-row[-1])<.05 and z>.13: row[-1]=r
            w=np.ones(len(row)); w[-1]=12; Q.append(np.polyfit([(x/am)**2 for x in angles],row,3,w=w))
        s.Q=np.array(Q)
        n=len(s.z); h=np.diff(s.z); A=np.eye(n); B=np.zeros((n,4))
        for i in range(1,n-1): A[i,i-1:i+2]=(h[i-1],2*(h[i-1]+h[i]),h[i]); B[i]=6*((s.Q[i+1]-s.Q[i])/h[i]-(s.Q[i]-s.Q[i-1])/h[i-1])
        s.M=np.linalg.solve(A,B); s.h=h
    def g(s,a,z):
        zc=min(max(z,s.z[0]),s.z[-1]); i=min(int(np.searchsorted(s.z,zc,'right'))-1,len(s.h)-1); i=max(i,0); h=s.h[i]; u=s.z[i+1]-zc; v=zc-s.z[i]
        q=s.M[i]*u**3/(6*h)+s.M[i+1]*v**3/(6*h)+(s.Q[i]/h-s.M[i]*h/6)*u+(s.Q[i+1]/h-s.M[i+1]*h/6)*v
        r=float(np.polyval(q,min((a/s.am)**2,1.35)))
        return r+((s.g(a,zc)-s.g(a,zc-.004))/.004*(z-zc) if z>zc else 0)
    def p(s,a,z,off=0):
        r=s.g(a,z); q=V((math.sin(a)*r,s.cy+s.f*math.cos(a)*r,z))
        if off: q+=s.n(a,z)*off
        return q
    def n(s,a,z):
        e=.004; A=s.p(a+e,z)-s.p(a-e,z); B=s.p(a,z+e)-s.p(a,z-e); n=A.cross(B).normalized(); d=V((math.sin(a),s.f*math.cos(a),0)); return n if n.dot(d)>0 else -n
    def th(s,x,z):
        lo,hi=-1.3,1.3
        for _ in range(26):
            m=(lo+hi)/2
            if s.p(m,z).x<x: lo=m
            else: hi=m
        return (lo+hi)/2
def resample(poly,d,closed=True):
    out=[];n=len(poly)
    for i in range(n if closed else n-1):
        a,b=poly[i],poly[(i+1)%n]; L=math.hypot(b[0]-a[0],b[1]-a[1]); k=max(1,round(L/d)); out+=[(a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k) for j in range(k)]
    return out if closed else out+[poly[-1]]
def chaikin(poly,k=2,closed=True):
    for _ in range(k):
        q=[];n=len(poly)
        for i in range(n):
            a,b=poly[i],poly[(i+1)%n]; q+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
        poly=q
    return poly
def inside(p,poly):
    c=False;n=len(poly);x,y=p
    for i in range(n):
        (x1,y1),(x2,y2)=poly[i],poly[i-1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def area2(p): return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))
def offset(poly,d):
    """inset a closed 2D polygon by d"""
    s=1 if area2(poly)>0 else -1; n=len(poly); o=[]
    for i in range(n):
        a,b,c=V(poly[i-1]),V(poly[i]),V(poly[(i+1)%n]); t=((b-a).normalized()+(c-b).normalized()); t=t.normalized() if t.length>1e-6 else V((1,0)); o.append((b.x-t.y*s*d,b.y+t.x*s*d))
    return o
def sheet(name,poly,f3,m,parent,holes=(),d=.03,edge=None,fine=None):
    """triangulated panel: poly and holes in 2D, f3 maps to 3D"""
    edge=edge or d; outer=resample(poly,edge); hs=[resample(h,edge*.6) for h in holes]
    vs=[V(p) for p in outer]; es=[(i,(i+1)%len(outer)) for i in range(len(outer))]
    for h in hs: b=len(vs); vs+=[V(p) for p in h]; es+=[(b+i,b+(i+1)%len(h)) for i in range(len(h))]
    rim=np.array([(v.x,v.y) for v in vs]); lo=rim.min(0);hi=rim.max(0)
    y=lo[1]+d*.5; j=0
    while y<hi[1]:   # finer rows where the surface bends (fine = from, to, step)
        q=fine[2] if fine and fine[0]<y<fine[1] else d
        for x in np.arange(lo[0]+q*(.25+.5*(j%2)),hi[0],q):
            if inside((x,y),outer) and not any(inside((x,y),h) for h in hs) and np.hypot(rim[:,0]-x,rim[:,1]-y).min()>q*.45: vs.append(V((x,y)))
        y+=q*.87; j+=1
    v2,_,fs,*_=delaunay_2d_cdt(vs,es,[],0,1e-5)
    keep=[]
    for f in fs:
        c=(sum(v2[i].x for i in f)/len(f),sum(v2[i].y for i in f)/len(f))
        if inside(c,outer) and not any(inside(c,h) for h in hs): keep.append(tuple(f))
    o=obj(name,[f3(v.x,v.y) for v in v2],keep,m,parent); return o,hs
def orient(o,out):
    """faces point along out(center)"""
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    s=sum(f.normal.dot(out(f.calc_center_median()))*f.calc_area() for f in bm.faces)
    if s<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); return o
def skin_normals(o,skin):
    o.data.normals_split_custom_set_from_vertices([skin.n(math.atan2(v.co.x,skin.f*(v.co.y-skin.cy)),v.co.z) for v in o.data.vertices])
def wall(name,loops,m,parent,closed=True):
    n=len(loops[0]); vs=[p for l in loops for p in l]; fs=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(loops)-1) for i in range(n if closed else n-1)]
    return obj(name,vs,fs,m,parent)
def cut(o,test,planes):
    bm=bmesh.new(); bm.from_mesh(o.data)
    for co,no,box_ in planes:
        g=[f for f in bm.faces if box_(f.calc_center_median())]; g+=list({e for f in g for e in f.edges})+list({v for f in g for v in f.verts})
        bmesh.ops.bisect_plane(bm,geom=g,plane_co=co,plane_no=no,dist=1e-5)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if test(f.calc_center_median())],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free()
SH=lambda n:bpy.data.objects['shell_'+n]
GBLK=mat('m_gloss',(.01,.01,.011),0,.12)
# --- skins sampled before cutting
FL=math.radians(54); ZF=.475
front=Skin(-1.15,-1,FL,(0,10,20,30,40,45,50,54),{.475:(1.014,1.022,1.043,1.074,1.093,1.080,1.065,1.050),.44:(1.052,1.060,1.080,1.106,1.114,1.098,1.079,1.060),.40:(1.078,1.083,1.096,1.112,1.117,1.102,1.083,1.062),
 .33:(1.088,1.091,1.101,1.113,1.117,1.102,1.08,1.057),.2:(1.09,1.092,1.10,1.108,1.108,1.087,1.063,1.041),.12:(1.083,1.085,1.09,1.095,1.092,1.072,1.050,1.029)})
RL=math.radians(55); ZR=.738
rear=Skin(1.05,1,RL,(0,10,20,30,40,50,55),{.738:(.966,.968,.973,.976,.973,.9685,.962),.69:(.984,.988,.999,1.012,1.022,1.024,1.018),.645:(1.014,1.020,1.037,1.055,1.068,1.066,1.060),.60:(1.040,1.047,1.065,1.083,1.092,1.084,1.078),
 .54:(1.053,1.061,1.081,1.097,1.106,1.097,1.088),.45:(1.045,1.055,1.082,1.102,1.112,1.107,1.097),.33:(1.03,1.042,1.075,1.10,1.112,1.10,1.088),.2:(1.01,1.022,1.055,1.082,1.090,1.070,1.059),.11:(.99,1.0,1.03,1.052,1.055,1.03,1.02)})
ang=lambda c,cy,f:math.atan2(abs(c.x),f*(c.y-cy))
isF=lambda c:c.z<ZF and c.y<-1.55 and ang(c,-1.15,-1)<FL
isR=lambda c:c.z<ZR and c.y>1.55 and ang(c,1.05,1)<RL
pl=[(V((0,0,ZF)),V((0,0,1)),lambda c:c.y<-1.5 and abs(c.z-ZF)<.1),(V((0,0,ZR)),V((0,0,1)),lambda c:c.y>1.5 and abs(c.z-ZR)<.1)]
for s in(-1,1): pl+=[(V((0,-1.15,0)),V((math.cos(FL)*s,math.sin(FL),0)),lambda c,s=s:c.y<-1.5 and c.z<.6 and c.x*s>.5),(V((0,1.05,0)),V((math.cos(RL)*s,-math.sin(RL),0)),lambda c,s=s:c.y>1.5 and c.z<.85 and c.x*s>.5)]
def deep(c):
    if c.y<-1.5 and c.z<.47: a=ang(c,-1.15,-1); return a<1.0 and math.hypot(c.x,c.y+1.15)<front.g(a,max(.12,c.z))-.03
    return False
pl+=[(V((0,0,z)),V((0,0,1)),lambda c,y=y,z=z:abs(c.z-z)<.06 and c.y*y>1.45) for y,z in((-1,.121),(1,.128))]
cut(P,lambda c:isF(c) or isR(c) or deep(c) or (c.y<-1.45 and c.z<.121) or (c.y>1.45 and c.z<.128),pl)
for n in('trim','inner','lamp','led'): cut(SH(n),lambda c:isF(c) or isR(c) or (c.y>1.25 and c.z>.66 and abs(c.x)<.66) or c.y<-1.7 and c.z<.47 or (c.y<-1.5 and .49<c.z<.57 and abs(c.x)>.84),[])
bpy.data.objects.remove(SH('tail'))
# --- front bumper: one wide mouth, two side curtains, black lower lip
S_=1.08
f3=lambda u,z:front.p(u/S_,z)
def fpoly(pts,both=True): 
    q=[(front.th(x,z)*S_,z) for x,z in pts]; return q+[(-a,z) for a,z in q[::-1] if a>1e-4] if both else q
mouth=fpoly([(0,.160),(.3,.160),(.60,.163),(.74,.172),(.800,.195),(.818,.235),(.818,.395),(.805,.418),(.785,.425),(.60,.425),(.565,.418),(.50,.378),(.465,.366),(.3,.360),(0,.360)])
zl=.118
body=[(-FL*S_,zl),(FL*S_,zl),(FL*S_,ZF),(-FL*S_,ZF)]
o,hs=sheet('shell_bump',body,f3,PAINT,shell,[mouth],d=.032,edge=.014,fine=(.35,.48,.012)); orient(o,lambda c:V((c.x,c.y+1.15,0))); skin_normals(o,front)
def recess(h,skin,S0,name,depth=.09,lip=.006):
    L=[[skin.p(a/S0,z) for a,z in h]]
    i1=offset(h,lip*.7); L.append([skin.p(a/S0,z)-skin.n(a/S0,z)*lip for a,z in i1]); i2=offset(h,lip); L.append([skin.p(a/S0,z)-skin.n(a/S0,z)*(lip*3) for a,z in i2])
    w=wall(name+'lip',L,PAINT,shell); orient(w,lambda c:-V((0,0,0)) if 0 else V((0,0,(c.z<.3)*2-1))*0+V((c.x,skin.f*9,0)))
    inn=V((0,-skin.f*depth,0)); sheet(name+'bk2',[(a*.995,z) for a,z in i2],lambda u,z:skin.p(u/S0,z)-skin.n(u/S0,z)*.062,BLK,shell,d=.05); i3=offset(h,lip+.002); wall(name+'wall',[L[-1],[p+inn*.5 for p in L[-1]],[p+inn for p in [skin.p(a/S0,z) for a,z in i3]]],BLK,shell)
    sheet(name+'back',i3,lambda u,z:skin.p(u/S0,z)+inn*.99,BLK,shell,d=.06)
recess(hs[0],front,S_,'mouth')
# slats and radiator mesh inside the mouth
def along(skin,x0,x1,z,off,n=24): return [skin.p(skin.th(x0+(x1-x0)*i/n,z),z,off) for i in range(n+1)]
for z in (.19,.218,.246,.274,.302,.33): tube('slat',along(front,-.46,.46,z,-.055),.0045,BLK,shell,seg=6,sub=1)
for i in range(-15,16): x=i*.03; cyl('slv',front.p(front.th(x,.16),.16,-.06),front.p(front.th(x,.36),.36,-.06),.003,BLK,shell,seg=5)
for s in(-1,1):
    for z in(.215,.262,.309,.356): tube('blade',along(front,s*.53,s*.80,z,-.035,12),.008,GBLK,shell,seg=6,sub=1)
    # upright between mouth and side intake, and daytime blade
    u=[(front.th(s*x,z),z) for x,z in((.475,.162),(.505,.162),(.535,.405),(.50,.378))]
    q=[front.p(a,z,-.004) for a,z in u]+[front.p(a,z,-.05) for a,z in u]; fix(obj('upr',q,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],GBLK,shell),30,bev=.004)
    u=[(front.th(s*x,z),z) for x,z in((.575,.388),(.808,.388),(.808,.408),(.60,.408))]; q=[front.p(a,z,.004) for a,z in u]+[front.p(a,z,-.04) for a,z in u]; fix(obj('bl2',q,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],GBLK,shell),30,bev=.004)
# --- rear bumper
S2=1.08; r3=lambda u,z:rear.p(u/S2,z)
rt=lambda pts:[(rear.th(x,z)*S2,z) for x,z in pts]
lamp_lo,lamp_hi=.660,.724
arch=rt([(.80,.128),(.775,.165),(.655,.300),(.60,.335),(.50,.345),(.25,.347),(0,.347)]); e=RL*S2
low=[(e,.128)]+arch+[(-a,z) for a,z in arch[::-1][1:]]+[(-e,.128)]
band=[(rear.th(.80,.692)*S2,.700),(rear.th(.79,.67)*S2,.668),(rear.th(.74,lamp_lo)*S2,lamp_lo)]; band=band[::-1]; 
up=[(rear.th(.70,lamp_hi)*S2,lamp_hi)]
lam=[(0,lamp_lo)]+band+[(rear.th(.79,.716)*S2,.718)]+up+[(0,lamp_hi)]; lam=lam+[(-a,z) for a,z in lam[::-1] if a>1e-4]
o,hs=sheet('shell_rbump',low+[(-e,ZR),(e,ZR)],r3,PAINT,shell,[lam],d=.032,edge=.014,fine=(.50,.74,.012)); orient(o,lambda c:V((c.x,c.y-1.05,0))); skin_normals(o,rear)
h=hs[0]; L=[[rear.p(a/S2,z) for a,z in h],[rear.p(a/S2,z)-rear.n(a/S2,z)*.005 for a,z in offset(h,.003)],[rear.p(a/S2,z)-rear.n(a/S2,z)*.022 for a,z in offset(h,.004)]]
orient(wall('llip',L[:2],PAINT,shell),lambda c:V((c.x,9,0))); wall('lwall',L[1:],GBLK,shell); sheet('lback',offset(h,.004),lambda u,z:rear.p(u/S2,z)-rear.n(u/S2,z)*.021,GBLK,shell,d=.05)
n=60; _a=[math.radians(d) for d in range(-50,51,2)]; _c=np.polyfit([a*a for a in _a],[rear.g(a,.700) for a in _a],3)
barp=lambda a,z,o:V((math.sin(a)*(np.polyval(_c,a*a)-o),1.05+math.cos(a)*(np.polyval(_c,a*a)-o),z))
_m=rear.th(.755,.70); tube('shellbar',[barp(-_m+2*_m*i/n,.700,.012) for i in range(n+1)],.0075,RED,shell,seg=8,sub=1)
for s in(-1,1): tube('shellbar',[rear.p(rear.th(s*x,z),z,-.015) for x,z in((.66,.677),(.70,.677),(.745,.678),(.765,.685))],.004,RED,shell,seg=6,sub=3)
# black lower part with diffuser
di=lambda u,z:rear.p(u/S2,z,-.035)
bp=offset(arch+[(-a,z) for a,z in arch[::-1][1:]],-.0) ; bp=[(a*1.02,min(z+.008,.36)) for a,z in bp]; sheet('dback',bp,di,BLK,shell,d=.05)
L0=[rear.p(a/S2,z) for a,z in resample(arch+[(-a,z) for a,z in arch[::-1][1:]],.022,False)]; L1=[p+V((0,-.05,0)) for p in L0]; wall('dwall',[L0,L1],PAINT,shell,False)
for z,x in((.318,.60),(.292,.625)): tube('dslat',along(rear,-x,x,z,-.016,30),.0055,GBLK,shell,seg=6,sub=1)
# vertical corner vents
def decal(name,pts,f3_,m,parent,lift=.003,d=.03,rim=.006,k=2):
    """thin panel lying on the body with a rolled edge"""
    q=chaikin(pts,k); o,_=sheet(name,offset(q,rim),lambda a,b:f3_(a,b,lift),m,parent,d=d,edge=.012); up_=f3_(*pts[0],.02)-f3_(*pts[0],0); orient(o,lambda c_:up_)
    a=resample(q,.012); i=offset(a,rim); w=wall(name+'r',[[f3_(*p,-.004) for p in a],[f3_(*p,lift) for p in i]],m,parent); orient(w,lambda c_:up_); return o
for s in(-1,1):
    decal('vent',[(s*a,z) for a,z in((.93,.52),(.905,.515),(.865,.44),(.85,.33),(.86,.24),(.895,.20),(.925,.24),(.905,.34),(.915,.44))],lambda a,b,l:rear.p(a,b,l),BLK,shell)
decal('tow',[(-.02,.50),(.02,.50),(.02,.43),(-.02,.43)],lambda a,b,l:rear.p(a,b,l),BLK,shell,k=1)

# ---------- bodywork details
def ray(o,d): 
    h,n,_,_=bvh.ray_cast(V(o),V(d)); 
    return (h,(n if n.dot(V(d))<0 else -n)) if h else (None,None)
def topf(a,b,l):
    h,n=ray((a,b,3),(0,0,-1)); return h+n*l
def sidef(s):
    def f(a,b,l):
        h,n=ray((3*s,a,b),(-s,0,0)); return h+n*l
    return f
# hood: two nostrils and the centre scoop
for s in(-1,1):
    q=[(s*x,y) for x,y in((.10,-1.16),(.125,-1.37),(.16,-1.41),(.37,-1.375),(.415,-1.33),(.42,-1.13),(.38,-1.10),(.14,-1.115))]
    decal('nos',q,topf,BLK,shell,lift=.004)
    q=[(s*x,y) for x,y in((.14,-1.145),(.15,-1.22),(.385,-1.20),(.385,-1.13))]; decal('nos2',q,topf,GBLK,shell,lift=.007,k=1)
    decal('pin',[(s*x,y) for x,y in((.24,-1.70),(.25,-1.725),(.34,-1.70),(.33,-1.675))],topf,BLK,shell,k=1)
decal('sco',[(-.10,-1.44),(.10,-1.44),(.055,-1.56),(-.055,-1.56)],topf,BLK,shell,lift=.006)
# louvres over the front wheels
for s in(-1,1):
    def lf(a,b,l,s=s): return topf(s*a,b,l)
    q=[(.665,-1.29),(.655,-1.06),(.72,-.985),(.845,-1.02),(.872,-1.10),(.868,-1.27),(.80,-1.335),(.70,-1.335)]
    decal('lv',q,lf,BLK,shell,lift=.005,d=.022)
    for y in(-1.265,-1.20,-1.135,-1.07):
        m=10; A=[];
        for i in range(m+1):
            x=.688+(.845-.688)*i/m; A.append([lf(x,y-.022,.006),lf(x,y+.020,.015),lf(x,y+.026,.015),lf(x,y+.030,.006)])
        vs=[p for r in A for p in r]; fix(obj('lvs',vs,[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(m) for j in range(4)]+[(0,1,2,3),(m*4+3,m*4+2,m*4+1,m*4)],GBLK,shell),30)
# intake ahead of the rear wheel
for s in(-1,1):
    f=sidef(s); q=[(.79,.800),(.735,.805),(.69,.765),(.645,.67),(.625,.57),(.645,.535),(.69,.545),(.725,.62),(.775,.72),(.805,.775)]
    decal('int',q,f,GBLK,shell,lift=.004,d=.02)
    for i in range(7):
        t=(i+.5)/7; c=V((.757-.100*t**.8,.775-.215*t)); w=.036+.004*math.sin(pi*t)
        tube('ints',[f(c.x-w,c.y+.010,.005),f(c.x,c.y,.010),f(c.x+w,c.y-.010,.005)],.0038,BLK,shell,seg=6,sub=3)
# engine lid and ducktail
def tail(x): a=rear.th(x,.74); return rear.p(a,.738).y
LW=.67
lidz=lambda x:.820-.076*(abs(x)/LW)**3.2
def front_y(x): return min(1.615+.16*max(0,(abs(x)-.44)/.22)**1.3,tail(x)-.07)
def lid(u,t):
    x=u; y0=front_y(x); y1=tail(x)-.004; y=y0+(y1-y0)*t; h,_=ray((x,y0,3),(0,0,-1)); z0=h.z+.003 if h else .8; z1=lidz(x)
    z=z0+(z1-z0)*t+.030*(-4*t*(1-t))*.35*(1-abs(x)/.74*.8); h,_=ray((x,y,3),(0,0,-1))
    if h and t<.9: z=max(z,h.z+.004)
    return V((x,y,z))
N1,N2=48,22; X=[-LW+2*LW*i/N1 for i in range(N1+1)]; G=[[lid(x,j/N2) for j in range(N2+1)] for x in X]
def grid(name,G,m):
    k=len(G[0]); return obj(name,[p for r in G for p in r],[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(len(G)-1) for j in range(k-1)],m,shell)
orient(grid('shell_lid',G,GBLK),lambda c:V((0,0,1)))
E_=[]
for i,x in enumerate(X):
    p=G[i][-1]; q=rear.p(rear.th(x,.733),.733,-.001); E_.append([p,p+V((0,.009,-.002)),p+V((0,.011,-.009)),p+V((0,.004,-.014)),V((x,q.y-.035*(1-abs(x)/.75),(p.z*.35+.733*.65))),q])
orient(grid('shell_lip',E_,GBLK),lambda c:V((0,1,0)))
# daytime lights inside the lamps
ln=SH('lens'); 
for s in(-1,1):
    p=[v.co for v in ln.data.vertices if v.co.x*s>0]; lo=V([min(q[i] for q in p) for i in range(3)]); hi=V([max(q[i] for q in p) for i in range(3)]); c=(lo+hi)/2
    lb=BVHTree.FromObject(ln,bpy.context.evaluated_depsgraph_get()); d=V((0,1,-.25)).normalized()
    for dx,dz in((-.05,.045),(.05,.045),(-.05,-.045),(.05,-.045)):
        h,n,_,_=lb.ray_cast(V((c.x+dx,c.y-1,c.z+dz+.25)),d)
        if h is None: continue
        h=h+d*.030; fix(box('shellled',h,(.034,.006,.011),LED,shell,bev=.002),30)
bpy.data.objects.remove(SH('led'))
# ---------- aero
aero=empty('splitter',parent=root); sp=[]
def lipl(off,z): 
    L=[front.p(a,.13)+ (V((math.sin(a),-math.cos(a),0))*off*(1-.35*(abs(a)/FL)**4)) for a in np.linspace(-FL*1.0,FL*1.0,49)]
    L=[V((p.x,p.y,z)) for p in L]; e0,e1=L[0],L[-1]
    return [V((e0.x-.012,-1.66,z))]+L+[V((e1.x+.012,-1.66,z))]
sp.append(wall('sp',[lipl(-.05,.116),lipl(.030,.112),lipl(.036,.106),lipl(.034,.094),lipl(-.05,.092)],CARB,None,False))
sp.append(box('spf',(0,-1.72,.096),(1.5,.55,.006),CARB,bev=0))
for s in(-1,1):
    vs=[];ys=np.linspace(-.90,.80,24)
    for y in ys:
        k=ss(-.90,-.75,y)*(1-ss(.68,.80,y)); x1=.875+.030*k+.03*ss(.3,.8,y); vs+=[V((s*.80,y,.150)),V((s*(x1-.02),y,.140)),V((s*x1,y,.118)),V((s*(x1-.004),y,.104)),V((s*.80,y,.100))]
    sp.append(fix(obj('sk',vs,[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(23) for j in range(4)],CARB),40))
join(sp,'splitter',aero)
d=[]
for i in(-3,-2,-1,1,2,3):
    x=i*.155+(.04 if i>0 else -.04); d.append(box('fin',(x,1.93,.165),(.010,.24,.13),CARB,bev=.003))
d.append(box('dfp',(0,1.86,.128),(1.12,.34,.010),CARB,bev=.003,rot=Matrix.Rotation(.16,3,'X').to_euler()))
d.append(box('exb',(0,2.015,.268),(.27,.09,.125),GBLK,bev=.035))
for s in(-1,1): d.append(lathe('ex',[(-.16,.030),(-.02,.044),(.018,.048),(.022,.046),(.018,.043),(-.10,.038)],STEEL,axis='y',c=(s*.056,2.058,.268),seg=32)); d.append(lathe('exi',[(-.06,0),(-.06,.042)],BLK,axis='y',c=(s*.056,2.058,.268),seg=20))
join(d,'shelldif',shell)

# rear wing: swan neck
wing=empty('wing',parent=root)
def foil(c,w,n=22):
    up=[];lo=[]
    for i in range(n+1):
        t=i/n; th=.055*(1.4845*math.sqrt(t)-.63*t-1.758*t*t+1.4215*t**3-.5075*t**4)*2.0; cam=-.16*t*(1-t)
        up.append((t*c,(cam+th*.45)*c)); lo.append((t*c,(cam-th*.55)*c))
    return up+lo[::-1][1:-1]
pr=foil(.36,0); W=.92;an=math.radians(9)
def wp(x,q): y,z=q; return V((x,1.93+y*math.cos(an)-z*math.sin(an),1.180+y*math.sin(an)+z*math.cos(an)))
vs=[];xs=[-W+2*W*i/12 for i in range(13)]
for x in xs: vs+=[wp(x,q) for q in pr]
k=len(pr); fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(12) for j in range(k)]+[tuple(range(k)),tuple(12*k+j for j in range(k))[::-1]]
w=[fix(obj('w',vs,fs,CARB),40)]
def plate(n,poly,x,t,m):
    a=[V((x-t/2,y,z)) for y,z in poly]; b=[V((x+t/2,y,z)) for y,z in poly]; L=len(poly)
    return fix(obj(n,a+b,[tuple(range(L)),tuple(range(L,2*L))[::-1]]+[(i,(i+1)%L,L+(i+1)%L,L+i) for i in range(L)],m),30,bev=.002,seg=1)
for s in(-1,1):
    w.append(plate('ep',[(1.885,1.215),(1.95,1.235),(2.29,1.275),(2.305,1.25),(2.285,1.075),(2.17,1.045),(2.05,1.10),(1.90,1.165)],s*(W+.006),.012,CARB))
    # swan neck: from deck, up and over the leading edge, to the top surface
    c0=[(1.72,.80),(1.765,.95),(1.81,1.07),(1.855,1.155),(1.915,1.205),(1.99,1.222),(2.06,1.222)]; w0=[.075,.058,.046,.036,.027,.019,.010]; c=[];wd=[]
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
# roof hatch/antenna + tow strap
rz=ray((0,.45,3),(0,0,-1))[0].z; rc_=ray((0,.30,3),(0,0,-1))[0].z; join([cyl('ant',(0,.45,rz-.01),(0,.48,rz+.055),.005,BLK),box('cam',(0,.30,rc_+.002),(.05,.09,.018),BLK,bev=.006)],'shellroof',shell)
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
    hx=hw-.075; rx=hw-.022; n_s=5
    for i in range(n_s):
        a=2*pi*i/n_s; pol=lambda r,da:(0,r*math.cos(a+da),r*math.sin(a+da))
        q=lambda x,r,da:(x,)+pol(r,da)[1:]
        for s in(-1,1): o.append(beam(q(hx,.048,s*.36),q(hx+.022,.135,s*.235),.032,.024,.045,.036)); o.append(beam(q(hx+.021,.128,s*.24),q(rx,rr-.010,s*.262),.025,.030,.036,.026))
        for s in(-1,1): o.append(cyl('bl',q(rx+.006,rr-.016,s*.262+.0),q(rx+.010,rr-.016,s*.262),.0045,STEEL,seg=6))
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
FX,RX=.806,.806
def place(maker,nm,hw,y,x,**k):
    a=maker(nm+'L',hw,**k); a.parent=root; a.location=(x,y,.333)
    b=empty(nm+'R',parent=root); b.location=(-x,y,.333); b.rotation_euler=(0,0,pi)
    for c in a.children:
        d=bpy.data.objects.new(c.name.replace('L_','R_'),c.data); S.collection.objects.link(d); d.parent=b
    return a,b
place(wheel,'wheelF',.145,FY,FX); place(wheel,'wheelR',.158,RY,RX)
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
mf=lathe('muf',[(-.27,0),(-.27,.04),(-.25,.056),(.25,.056),(.27,.04),(.27,0)],STEEL,axis='x',c=(0,EY+.265,EZ-.185),seg=28); e.append(mf)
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
    f.append(tube('a',[(s*.56,-.62,.34),(s*.60,-.60,.72),(s*.52,-.28,1.01),(s*.47,.02,1.09),(s*.47,.40,1.10)],.019,ALD,seg=10,sub=6))
    f.append(tube('b',[(s*.60,.42,.22),(s*.60,.42,.72),(s*.50,.41,1.07),(s*.46,.40,1.105)],.019,ALD,seg=10,sub=6)); f.append(cyl('c',(s*.46,.42,1.08),(s*.46,1.12,.72),.017,ALD)); f.append(cyl('d',(s*.60,-.58,.30),(s*.60,.42,.62),.017,ALD)); f.append(cyl('d2',(s*.60,-.58,.62),(s*.60,.42,.30),.017,ALD))
f.append(cyl('e',(-.47,.40,1.10),(.47,.40,1.10),.019,ALD)); f.append(cyl('g',(-.52,-.28,1.01),(.52,-.28,1.01),.017,ALD)); f.append(cyl('h',(-.60,.42,.40),(.47,.41,1.08),.017,ALD)); f.append(cyl('h2',(.60,.42,.40),(-.47,.41,1.08),.017,ALD)); f.append(cyl('k',(-.60,-.60,.60),(.60,-.60,.60),.017,ALD))
# seat and wheel, left-hand drive (car left = +x)
f.append(box('seat',(.33,.10,.30),(.46,.50,.14),BLK,bev=.05)); f.append(box('back',(.33,.33,.62),(.46,.12,.66),BLK,bev=.05,rot=Matrix.Rotation(-.22,3,'X').to_euler())); f.append(box('hw',(.33,.36,.94),(.34,.10,.22),BLK,bev=.04))
f.append(box('dash',(0,-.52,.66),(1.14,.20,.10),BLK,bev=.03)); f.append(cyl('col',(.33,-.50,.66),(.33,-.26,.70),.02,ALD))
f.append(box('sw',(.33,-.245,.70),(.27,.03,.15),BLK,bev=.02,rot=Matrix.Rotation(-.2,3,'X').to_euler())); f.append(box('disp',(.33,-.42,.76),(.20,.02,.11),GLS,bev=.006))
# fuel cell and front radiators
f.append(box('tank',(0,-1.28,.42),(.62,.44,.30),BLK,bev=.05)); 
for s in(-1,1): f.append(box('rad',(s*.52,-1.76,.30),(.30,.05,.24),ALD,bev=.006,rot=Matrix.Rotation(-.35*s,3,'Z').to_euler()))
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
# ---------- ambient occlusion in the vertex colours (car resting on the ground)
def bake(obs,hide):
    for o in hide: o.hide_render=True
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: ca=o.data.color_attributes.get('AO') or o.data.color_attributes.new('AO','BYTE_COLOR','POINT'); o.data.color_attributes.active_color=ca; o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    for o in hide: o.hide_render=False
bpy.ops.mesh.primitive_plane_add(size=14); gp=bpy.context.object; gp.data.materials.append(BLK)
S.render.engine='CYCLES'; S.cycles.samples=40; w_=bpy.data.worlds.new('w'); S.world=w_; w_.light_settings.distance=.5; S.render.bake.target='VERTEX_COLORS'
ALLM=[o for o in bpy.data.objects if o.type=='MESH' and o is not gp]; lensO=bpy.data.objects['shell_lens']; isP=lambda o:o.data.materials[0].name=='m_paint'
deco=[o for o in ALLM if o.parent==shell and o.name.split('.')[0].rstrip('r') in('nos','nos2','pin','sco','lv','lvs','int','ints','vent','tow','shell_lid','shell_lip','upr','bl2')]
bake([o for o in ALLM if isP(o)],[lensO]+deco)
from mathutils.kdtree import KDTree
pv=[]
for o in ALLM:
    if isP(o):
        at=o.data.color_attributes['AO'].data; pv+=[(v.co.copy(),at[i],at[i].color[0]) for i,v in enumerate(o.data.vertices)]
kd=KDTree(len(pv))
for i,(p,_,_) in enumerate(pv): kd.insert(p,i)
kd.balance(); q_=[]
for p,_,a_ in pv:
    l=sorted(pv[i][2] for _,i,_ in kd.find_n(p,160)); q_.append(l[int(len(l)*.8)])
for (p,r,_),a_ in zip(pv,q_): r.color=(a_,a_,a_,1)
done=set(); ob=[]
for o in ALLM:
    if o is not lensO and not isP(o) and o.data.name not in done: done.add(o.data.name); ob.append(o)
bake(ob,[lensO]); bpy.data.objects.remove(gp)
# fewer draw calls: one mesh per material in the shell
jn=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==shell and o.name not in('shell_glass','shell_lens','shell_bump','shell_rbump')]
join(jn,'shell',shell)
bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('.glb','.blend'))
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_yup=True,export_apply=True,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=False)
