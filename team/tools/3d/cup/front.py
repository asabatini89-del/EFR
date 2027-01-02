import sys; sys.path.insert(0,'.'); NOAO=1
import bpy; bpy.ops.wm.open_mainfile(filepath='base.blend')
exec(open('lib0.py').read()); import numpy as np; from mathutils.geometry import delaunay_2d_cdt
exec(open('lib1.py').read()); import ray as RY_; from scipy.interpolate import PchipInterpolator,SmoothBivariateSpline,CubicSpline
PK=1
GBLK=mat('m_gloss',(.01,.01,.011),0,.12); MESH=mat('m_mesh',(.008,.008,.009),0,.6)
root=bpy.data.objects['car']; shell=bpy.data.objects['shell']; P=SH('paint')
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
# ---- 1. pull the base onto the measured points (smooth gaussian field, even in x)
B=RY_.J['pts']
def tree(names): 
    vs=[];fs=[]
    for n in names:
        me=SH(n).data; b=len(vs); vs+=[v.co.copy() for v in me.vertices]; fs+=[[b+i for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(vs,fs)
T0=tree(['paint','trim','glass','lens'])
cp=[];dl=[]
for n in 'divB divT dloF doorFB doorFT doorRT hlC hlF hlR hoF hoR louB louT pad crest venI tlT wsB wsT intT'.split():
    p=V(B[n]); q,_,_,d=T0.find_nearest(p); 
    if d<.045: cp.append(q); dl.append(p-q)
for y,z,dy,dz in ((1.09,.93,.055,.018),(.53,1.10,.04,.0)): # window tip and pillar, along the side
    q=T0.ray_cast(V((3,y,z)),V((-1,0,0)))[0]; cp.append(q); dl.append(V((0,dy,dz)))
A=np.array(cp); D=np.array(dl); sg=.30; K=lambda X,Y:np.exp(-((X[:,None]-Y[None])**2).sum(2)/(2*sg*sg)); w_=np.linalg.solve(K(A,A)+.25*np.eye(len(A)),D)
for o in [o for o in bpy.data.objects if o.type=='MESH' and o.parent==shell]:
    c=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); sx=np.sign(c[:,0]); X=c.copy(); X[:,0]=abs(X[:,0]); d=K(X,A)@w_; d[:,0]*=np.minimum(1,X[:,0]/.25)*sx; c+=d; o.data.vertices.foreach_set('co',c.ravel()); o.data.update()
r=[(V(B[n])-T0.find_nearest(V(B[n]))[0]).length for n in ('hoF','pad','wsT','doorFB')]
TB=tree(['paint','trim','glass','lens']); TP=tree(['paint'])
print('residual mm',{n:round(TB.find_nearest(V(B[n]))[3]*1000) for n in 'divB divT dloF dloR doorFB doorFT hlC hlF hlR hoF hoR louB louF louT pad crest venI venO tlT wsB wsT'.split()})
def cast(T,o,d):
    h,n,_,_=T.ray_cast(V(o),V(d).normalized()); return (h,(n if n.dot(V(d))<0 else -n)) if h else (None,None)
def px(c,x,y,T=None):
    """photo pixel -> point on the surface, folded to the +x side"""
    o,d=RY_.ray(c,x,y); h,_=cast(T or TB,o,d); return V((abs(h.x),h.y,h.z)) if h else None
# disp coordinates of the zoomed crops
CR={'A1':('A',0,310,2.8),'A2':('A',560,310,2.8),'B1':('B',190,410,3),'B2':('B',690,410,3),'C':('C',140,510,1.9),'D1':('D',90,450,2.7),'D2':('D',640,450,2.7),'E':('E',120,230,1.9),'F1':('F',40,370,3),'F2':('F',530,370,3)}
def dp(k,X,Y): c,a,b,s=CR[k]; return c,a+X/s,b+Y/s
class Skin:
    def __init__(s,cy,f,lim,deg,rows,am=None):
        s.cy,s.f,s.lim=cy,f,lim; s.z=np.array(sorted(rows)); s.deg=np.array(deg,float); R=np.array([rows[z] for z in s.z]); 
        # smooth even curve across the car, monotone spline in height
        s.N=121; s.am=max(deg); aa=np.linspace(0,s.am,s.N); sm=[]
        for row in R: sm.append(CubicSpline(np.r_[-s.deg[:0:-1],s.deg],np.r_[row[:0:-1],row])(aa))
        s.pz=PchipInterpolator(s.z,np.array(sm),axis=0); zz=np.linspace(s.z[0],s.z[-1],240); t=s.pz(zz); k=np.exp(-np.linspace(-2,2,9)**2); k/=k.sum(); pad=np.pad(t,((4,4),(0,0)),mode='reflect',reflect_type='odd'); s.tab=sum(pad[i:i+240]*k[i] for i in range(9)); s.zz=zz
    def g(s,a,z):
        i=min(max((z-s.zz[0])/(s.zz[1]-s.zz[0]),0),238.999); j=min(abs(math.degrees(a))/s.am*(s.N-1),s.N-1.001); i0,j0=int(i),int(j); u,v=i-i0,j-j0; t=s.tab
        return float((t[i0,j0]*(1-v)+t[i0,j0+1]*v)*(1-u)+(t[i0+1,j0]*(1-v)+t[i0+1,j0+1]*v)*u)
    def p(s,a,z,off=0):
        r=s.g(a,z); q=V((math.sin(a)*r,s.cy+s.f*math.cos(a)*r,z)); return q+s.n(a,z)*off if off else q
    def n(s,a,z):
        e=.006; A=s.p(a+e,z)-s.p(a-e,z); B_=s.p(a,z+e)-s.p(a,z-e); n=A.cross(B_).normalized(); d=V((math.sin(a),s.f*math.cos(a),0)); return n if n.dot(d)>0 else -n
    def px(s,k,X,Y):
        """zoomed-crop coordinates -> (|angle|,z) on this skin"""
        o,d=RY_.ray(*dp(k,X,Y)); o,d=V(o),V(d); F=lambda t:(lambda q:math.hypot(q.x,q.y-s.cy)-s.g(math.atan2(q.x,s.f*(q.y-s.cy)),q.z))(o+d*t)
        t0=(V((0,s.cy,.4))-o).length; lo=t0-2.2; hi=t0
        L=np.linspace(lo,hi,160); 
        for a,b in zip(L,L[1:]):
            if F(a)>0>=F(b):
                for _ in range(30):
                    m=(a+b)/2; a,b=(m,b) if F(m)>0 else (a,m)
                q=o+d*b; return abs(math.atan2(q.x,s.f*(q.y-s.cy))),q.z
        return None
def finish(obs,name,out=None,ang=38):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=obs[0]; o.name=name; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if out and sum(f.normal.dot(out(f.calc_center_median()))*f.calc_area() for f in bm.faces)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=math.radians(ang)); return o
def panel(name,poly,f,m,holes=(),d=.03,edge=.01,roll=.004,depth=.016,parent=None,out=None,ang=38):
    """sheet with rounded edges that turn inwards; f(u,v,off)"""
    parent=parent or shell; poly=resample(poly,edge); holes=[resample(h,edge) for h in holes]
    ins=lambda P_,k:offset(P_,roll*k); H=lambda h,k:offset(h,-roll*k)
    o,hs=sheet(name,ins(poly,1),lambda u,v:f(u,v,0),m,parent,[H(h,1) for h in holes],d=d,edge=99); obs=[o]
    for P_,fn in [(poly,ins)]+[(h,H) for h in holes]:
        L=[]
        for k,dz in ((1,0),(.62,.08),(.29,.3),(.08,.62),(0,1)): L.append([f(u,v,-roll*dz) for u,v in fn(P_,k)])
        L.append([f(u,v,-depth) for u,v in P_]); obs.append(wall(name+'w',L,m,parent))
    return finish(obs,name,out or (lambda c:f(*poly[0],.05)-f(*poly[0],0)),ang)
def mirror(o):
    me=o.data.copy(); me.transform(Matrix.Diagonal((-1,1,1,1))); me.flip_normals(); q=bpy.data.objects.new(o.name,me); S.collection.objects.link(q); q.parent=o.parent; return q
both=lambda h:h+[(-a,b) for a,b in h[::-1] if a>1e-4]
def sdf(poly):
    Q=np.array(poly); R=np.roll(Q,-1,0)
    def f(u,v):
        p=np.array((u,v)); e=R-Q; w=p-Q; t=np.clip((w*e).sum(1)/np.maximum((e*e).sum(1),1e-12),0,1); d=np.hypot(*(w-e*t[:,None]).T).min()
        c=((Q[:,1]>v)!=(R[:,1]>v))&(u<(R[:,0]-Q[:,0])*(v-Q[:,1])/np.where(R[:,1]==Q[:,1],1e-9,R[:,1]-Q[:,1])+Q[:,0]); return -d if c.sum()%2 else d
    return f
def levelcut(o,g,box_=None,sub=0):
    """remove the part of a mesh where g(co)<0, with a clean edge at g=0"""
    bm=bmesh.new(); bm.from_mesh(o.data); inb=box_ or (lambda c:True)
    def val(v): return g(v.co) if inb(v.co) else 1.
    F=[f for f in bm.faces if any(inb(v.co) for v in f.verts)]
    bmesh.ops.triangulate(bm,faces=F)
    for _ in range(sub):
        es={e for f in bm.faces if any(inb(v.co) for v in f.verts) for e in f.edges if e.calc_length()>.02}
        if es: bmesh.ops.subdivide_edges(bm,edges=list(es),cuts=1); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    G={v:val(v) for v in bm.verts}
    for v,x in G.items():
        if abs(x)<1e-5: G[v]=0
    zero=set(v for v,x in G.items() if x==0)
    for e in list(bm.edges):
        a,b=e.verts
        if G[a]*G[b]<0:
            t=G[a]/(G[a]-G[b]); _,n=bmesh.utils.edge_split(e,a,t); G[n]=0; zero.add(n)
    for f in list(bm.faces):
        z=[v for v in f.verts if v in zero]
        if len(z)==2 and len(f.verts)>3:
            try: bmesh.utils.face_split(f,z[0],z[1])
            except ValueError: pass
    kill=[f for f in bm.faces if sum(G[v] for v in f.verts)<0]; bmesh.ops.delete(bm,geom=kill,context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free()
def fitz(pts,s=None,k=(5,5),it=2,tol=.004):
    """smooth height field z(x,y) through samples, seams rejected"""
    a=np.array(pts)
    for i in range(it+1):
        f=SmoothBivariateSpline(a[:,0],a[:,1],a[:,2],kx=k[0],ky=k[1],s=len(a)*(s or .0012)**2); r=abs(f.ev(a[:,0],a[:,1])-a[:,2])
        if i<it: a=a[r<max(tol,np.percentile(r,70))]
    return f
def hf(f):
    """height field -> surface function"""
    def q(x,y,o=0):
        p=V((x,y,float(f.ev(x,y)))); return p+V((-float(f.ev(x,y,dx=1)),-float(f.ev(x,y,dy=1)),1)).normalized()*o if o else p
    return q
