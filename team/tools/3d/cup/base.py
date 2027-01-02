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
bpy.ops.wm.save_as_mainfile(filepath=OUT)
import json
B=json.load(open('ba.json'))['pts']
al=[]
for o in bpy.data.objects:
    if o.type=='MESH' and o.parent==shell and o.name!='shell_inner': al.append((o.name,BVHTree.FromObject(o,dg)))
for n,p in B.items():
    p=V(p); r=[(t.find_nearest(p),k) for k,t in al]; r=min(((x[0]-p).length,k,x[0]-p) for x,k in r if x[0]); print(n.ljust(7),[round(c,3) for c in p],'%.3f'%r[0],r[1],[round(c,3) for c in r[2]])
print('centre profile front: z -> y'); 
for z in np.arange(.2,.9,.05) if 0 else [i*.05 for i in range(4,18)]:
    h=bvh.ray_cast(V((0,-4,z)),V((0,1,0)))[0]; print(round(z,2),round(h.y,3) if h else None,end=' | ')
print(); 
for x in(0,.3,.5,.62,.7,.8):
    print(x,[(y,round(h.z,3)) if (h:=bvh.ray_cast(V((x,y,3)),V((0,0,-1)))[0]) else None for y in(-2.1,-2.0,-1.9,-1.8,-1.6,-1.4,-1.2,-1.0,-.8)])
