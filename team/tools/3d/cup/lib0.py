# Builds the neutral race car model: base body by Karol Miklas (CC BY-SA 4.0), new front, tail, race parts and mechanicals.
# Run with Python 3.13 and `pip install bpy==5.3.1`: python car3d.py base.glb out.glb   (NOAO=1 skips the baked shading, faster)
import sys,math,os
import bpy,bmesh
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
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
