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
