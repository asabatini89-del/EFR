import sys; sys.argv=['x','x','x']
import bpy; bpy.ops.wm.open_mainfile(filepath='s5.blend')
exec(open('lib0.py').read()); exec(open('lib1.py').read())
import numpy as np
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
from mathutils.geometry import delaunay_2d_cdt
root=bpy.data.objects['car']; shell=bpy.data.objects['shell']

FX=.920;FY=-1.275;FR=.325; RX=.895;RY=1.193;RR=.355
CLR=mat('m_clear',(.03,.035,.04),0,.02,a=.22); CAGE=mat('m_cage',(.50,.51,.53),.2,.35); SUE=mat('m_suede',(.016,.016,.017),0,.9); SCR=mat('m_screen',(.01,.05,.09),0,.2,(.10,.35,.55)); BELT=mat('m_belt',(.02,.02,.022),0,.8)
def jt(names,pred=lambda c:True):
    vs=[];fs=[]
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name.split('.')[0] in names:
            b=len(vs); vs+=[v.co.copy() for v in o.data.vertices]; fs+=[[b+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs,fs)
T=jt(('shell_paint','shell_glass','shell_trim','shell_hood')); 
def roof(x,y): h=T.ray_cast(V((x,y,3)),V((0,0,-1)))[0]; return h.z
def sidex(y,z): h=T.ray_cast(V((3,y,z)),V((-1,0,0)))[0]; return h.x if h else None
print('roof',[(round(y,2),round(roof(0,y),3),round(roof(.45,y),3)) for y in np.arange(-1.0,1.41,.2)]); print('side z.6/.9',[(round(y,1),round(sidex(y,.6) or 0,3),round(sidex(y,.92) or 0,3)) for y in np.arange(-.7,1.0,.2)])
# what closes the cabin?
import collections; c_=collections.Counter()
for o in bpy.data.objects:
    if o.name in('shell_inner','shell_trim','shell_glass','shell_tail'):
        b=[v.co for v in o.data.vertices]; print(o.name,[(round(min(v[i] for v in b),2),round(max(v[i] for v in b),2)) for i in range(3)])
fl=empty('frame',parent=root); f=[]; r_=.020
ry=lambda y,x:roof(x,y)-.045
for s in(-1,1):
    f.append(tube('a',[(s*.62,-.66,.20),(s*.64,-.66,.66),(s*.585,-.40,.90),(s*.52,-.10,ry(-.10,.52)),(s*.50,.10,ry(.10,.50)),(s*.49,.42,ry(.42,.49))],r_,CAGE,seg=14,sub=8))
    f.append(tube('b',[(s*.64,.42,.18),(s*.65,.42,.66),(s*.57,.42,.99),(s*.49,.42,ry(.42,.49)),(s*.40,.42,ry(.42,.40))],r_,CAGE,seg=14,sub=8))
    f.append(cyl('c',(s*.48,.44,ry(.42,.48)),(s*.47,1.22,.70),r_*.9,CAGE)); f.append(cyl('d',(s*.66,-.62,.30),(s*.66,.42,.60),r_*.9,CAGE)); f.append(cyl('d2',(s*.66,-.62,.58),(s*.66,.42,.32),r_*.9,CAGE))
    f.append(cyl('g1',(s*.585,-.38,.905),(s*.62,-.60,.45),r_*.7,CAGE))
f.append(cyl('e',(-.45,.42,ry(.42,.42)),(.45,.42,ry(.42,.42)),r_,CAGE)); f.append(cyl('g',(-.52,-.10,ry(-.10,.52)),(.52,-.10,ry(-.10,.52)),r_*.9,CAGE)); f.append(cyl('h',(-.64,.42,.36),(.47,.42,ry(.42,.47)-.01),r_*.9,CAGE)); f.append(cyl('h2',(.64,.42,.36),(-.47,.42,ry(.42,.47)-.01),r_*.9,CAGE)); f.append(cyl('k',(-.63,-.64,.60),(.63,-.64,.60),r_*.9,CAGE))
f.append(cyl('rx',(-.50,-.08,ry(-.08,.50)),(.48,.42,ry(.42,.48)),r_*.9,CAGE)); f.append(cyl('rx',(.50,-.08,ry(-.08,.50)),(-.48,.42,ry(.42,.48)),r_*.9,CAGE)); f.append(cyl('bx',(-.47,1.20,.70),(.47,.46,ry(.46,.47)),r_*.9,CAGE)); f.append(cyl('bx',(.47,1.20,.70),(-.47,.46,ry(.46,.47)),r_*.9,CAGE))
# floor, firewall, door cards
f.append(box('fl',(0,-.05,.155),(1.40,1.50,.02),ALD,bev=.003)); f.append(box('tun',(0,.0,.24),(.24,1.3,.16),SUE,bev=.05)); f.append(box('fw',(0,-.80,.48),(1.30,.02,.62),SUE,bev=.003)); f.append(box('rw',(0,.86,.42),(1.24,.02,.52),ALD,bev=.003))
for s in(-1,1): f.append(box('dc',(s*.755,-.14,.50),(.03,1.02,.50),SUE,bev=.02))
# seat: shell lofted from sections, left-hand drive
sx=.345; rows=[]
for y,z,w,d,wg in ((-.20,.33,.20,.02,.07),(-.12,.315,.225,.02,.11),(.06,.285,.23,.02,.15),(.20,.29,.23,.03,.16),(.29,.38,.225,.035,.16),(.345,.52,.235,.04,.15),(.385,.66,.25,.045,.16),(.41,.76,.25,.05,.17),(.43,.84,.20,.05,.19),(.445,.92,.165,.05,.20),(.455,.985,.145,.045,.19),(.46,1.01,.10,.04,.10)):
    nrm=V((0,-1,.0)) if z>.36 else V((0,-.15,1)); nrm.normalize(); rows.append([V((sx+u*w,y,z))+nrm*(wg*abs(u)**3.2) for u in np.linspace(-1,1,15)]+[V((sx+u*(w+.014),y,z))+nrm*(wg*abs(u)**3.2)-nrm*.03 for u in np.linspace(1,-1,15)])
k=30; vs=[p for r in rows for p in r]; o=fix(obj('seat',vs,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(rows)-1) for j in range(k)]+[tuple(range(k)),tuple((len(rows)-1)*k+j for j in range(k))[::-1]],SUE),50); md=o.modifiers.new('s','SUBSURF'); md.levels=1; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='s'); f.append(o)
RB=mat('m_belt2',(.40,.01,.01),0,.7)
for s in(-1,1): f.append(tube('blt',[(sx+s*.07,.43,.80),(sx+s*.075,.37,.74),(sx+s*.08,.32,.56),(sx+s*.05,.24,.37)],.014,RB,seg=6,sub=5)); f.append(box('sst',(sx+s*.27,.10,.24),(.012,.44,.16),ALD,bev=.003))
# dash, display, steering wheel, pedals, switch panel, mirror
rows=[]
for x in np.linspace(-.70,.70,29):
    k_=1-.5*abs(x/.70)**4; rows.append([V((x,-.78,.60)),V((x,-.76,.80)),V((x,-.62,.825*1+.0*k_)),V((x,-.50,.80)),V((x,-.455,.765)),V((x,-.46,.70)),V((x,-.54,.64))])
vs=[p for r in rows for p in r]; f.append(fix(obj('dash',vs,[(i*7+j,i*7+j+1,(i+1)*7+j+1,(i+1)*7+j) for i in range(28) for j in range(6)],SUE),40))
tilt=Matrix.Rotation(-.30,3,'X'); wc=V((sx,-.255,.715)); W_=lambda x,z,y=0:wc+tilt@V((x,y,z))
ring=[(.150*math.cos(a)*(1.0),.118*math.sin(a) if abs(math.sin(a))<.86 else .118*.86*math.copysign(1,math.sin(a))) for a in np.linspace(0,2*pi,41)[:-1]]
f.append(tube('sw',[W_(x,z) for x,z in ring]+[W_(*ring[0])],.0155,SUE,seg=12,sub=1)); q=[(-.11,-.05),(.11,-.05),(.125,.02),(.10,.065),(-.10,.065),(-.125,.02)]; L=6
f.append(fix(obj('swp',[W_(x,z,-.008) for x,z in q]+[W_(x,z,.008) for x,z in q],[tuple(range(L)),tuple(range(L,2*L))[::-1]]+[(i,(i+1)%L,L+(i+1)%L,L+i) for i in range(L)],CARB),30,bev=.002))
cols=[(.5,.02,.02),(.02,.25,.05),(.03,.08,.5),(.6,.35,.02),(.5,.5,.5)]
for i,(x,z) in enumerate([(-.085,.045),(-.05,.045),(.05,.045),(.085,.045),(-.095,.005),(.095,.005),(-.085,-.03),(.085,-.03),(-.03,-.03),(.03,-.03)]): f.append(cyl('btn',W_(x,z,.006),W_(x,z,.015),.0085,mat('m_btn%d'%(i%5),cols[i%5],0,.4),seg=14))
f.append(cyl('hubq',W_(0,0,-.05),W_(0,0,.012),.028,ALU,seg=24)); f.append(cyl('col',W_(0,0,-.05),(sx,-.62,.63),.022,ALD))
dt=Matrix.Rotation(-.18,3,'X').to_euler(); f.append(box('disp',(sx,-.455,.855),(.27,.025,.155),BLK,bev=.008,rot=dt)); f.append(box('scr',(sx,-.4405,.858),(.235,.002,.122),SCR,bev=0.0003,rot=dt))
WHT=mat('m_dot',(.8,.8,.78),0,.3)
for i,(x,z,w,h) in enumerate(((-.075,.03,.05,.02),(0,.02,.05,.045),(.075,.03,.05,.02),(-.075,-.02,.05,.02),(.075,-.02,.05,.02))): f.append(box('sg',V((sx+x,-.4385,.858+z)),(w*.7,.001,h*.55),WHT,bev=.0002,rot=dt))
f.append(box('swb',(.02,-.43,.60),(.20,.05,.22),CARB,bev=.01,rot=Matrix.Rotation(-.35,3,'X').to_euler()))
for i in range(3):
    for j in range(4): f.append(cyl('tg',V((-.045+i*.045,-.405-(j*.045-.07)*.36*-1*-1,.53+j*.045)),V((-.045+i*.045,-.385-(j*.045-.07)*.36,.535+j*.045)),.009,mat('m_btn%d'%((i+j)%5),cols[(i+j)%5],0,.4),seg=10))
f.append(box('irm',(0,-.36,ry(-.36,0)-.02),(.26,.03,.06),BLK,bev=.01))
# window net on the driver's door side
for i in range(7): f.append(tube('net',[(sx+.27,-.20+i*.07,.74),(sx+.245,-.20+i*.07,.98)],.0035,BELT,seg=5,sub=1))
for j in range(5): f.append(tube('net',[(sx+.27-j*.006,-.20,.75+j*.055),(sx+.27-j*.006,.22,.75+j*.055)],.0035,BELT,seg=5,sub=1))
f.append(box('tank',(0,-1.28,.42),(.62,.44,.28),BLK,bev=.05))
for s in(-1,1): f.append(box('rad',(s*.50,-1.80,.30),(.28,.05,.22),ALD,bev=.006,rot=Matrix.Rotation(-.35*s,3,'Z').to_euler()))
join(f,'frame',fl)
# old road wipers go; black printed edge on the glass; single upright race wiper
from mathutils.kdtree import KDTree
bm=bmesh.new(); tr_=bpy.data.objects['shell_trim']; bm.from_mesh(tr_.data); seen=set(); kill=[]
for v in bm.verts:
    if v in seen: continue
    st=[v]; comp=[]; seen.add(v)
    while st:
        q=st.pop(); comp.append(q)
        for e in q.link_edges:
            w=e.other_vert(q)
            if w not in seen: seen.add(w); st.append(w)
    b=[(min(c.co[i] for c in comp),max(c.co[i] for c in comp)) for i in range(3)]
    if b[1][0]>-1.05 and b[1][1]<-.55 and b[2][0]>.80 and b[2][1]<1.0 and abs(b[0][0])<.72 and abs(b[0][1])<.72 and b[0][1]-b[0][0]<.95: kill+=comp
bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(tr_.data); bm.free()
g=bpy.data.objects['shell_glass']; bm=bmesh.new(); bm.from_mesh(g.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); B=[]
for e in bm.edges:
    if len(e.link_faces)==1:
        a_,b_=e.verts[0].co,e.verts[1].co; n=max(1,int((b_-a_).length/.006)); B+=[a_.lerp(b_,i/n) for i in range(n)]
kd=KDTree(len(B)); [kd.insert(p,i) for i,p in enumerate(B)]; kd.balance()
def fr(c):
    q,_,d=kd.find(c); return d-(.030+(.040*ss(.1,.5,1-abs(c.x)/.75) if c.y<.3 and q.y>-.36 and q.z>1.10 else 0)+(.02 if q.z<.95 and c.y<0 else 0))
for _ in range(2): bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.02 and min(fr(v.co) for v in e.verts)<.03],cuts=1); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
bm.normal_update(); fm=bpy.data.meshes.new('frit'); G_={v:fr(v.co) for v in bm.verts}
# exact edge: move the crossing vertices onto the line
for e in bm.edges:
    a_,b_=e.verts; x,y=G_[a_],G_[b_]
    if x*y<0:
        t=x/(x-y); w=a_ if t<.5 else b_; 
        if abs(G_[w])<.008 and w.is_boundary is False: w.co=a_.co.lerp(b_.co,t); G_[w]=0
for f_ in list(bm.faces):
    f_.material_index=1 if sum(G_[v] for v in f_.verts)<-1e-6 else 0
bm.to_mesh(g.data); bm.free(); g.data.materials.append(GBLK:=mat('m_gloss',(.008,.008,.009),0,.12)); g.data.polygons.foreach_set('use_smooth',[True]*len(g.data.polygons))
Tg=jt(('shell_glass',)); gp=lambda x,y,o:next(h[0]+(h[1] if h[1].z>0 else -h[1])*o for h in (Tg.ray_cast(V((x,y+k*.01,3)),V((0,0,-1))) for k in range(30)) if h[0])
tb=V((-.005,-.90,roof(-.005,-.90)+.012)); mid_=gp(-.03,-.62,.035); tip=gp(-.055,-.47,.018)
W=[]; W.append(tube('wa',[tb,tb.lerp(mid_,.5)+V((0,0,.012)),mid_,tip],.007,BLK,seg=8,sub=5)); W.append(cyl('wb',tb-V((0,0,.02)),tb+V((0,0,.012)),.018,BLK,seg=16)); bl=[gp(-.015-.075*t,-.77+.36*t,.006) for t in np.linspace(0,1,14)]; W.append(tube('wbl',bl,.0055,BLK,seg=6,sub=1)); W.append(tube('wbt',[p+V((0,-.003,.010)) for p in bl],.0045,BLK,seg=6,sub=1)); join(W,'wiper',shell)
# mirrors, rebuilt from the front and side photos
RY_={}; exec(open('ray.py').read(),RY_)
for n in ('shell_paint','shell_trim','shell_glass'):
    me=bpy.data.objects[n].data; bm=bmesh.new(); bm.from_mesh(me); seen=set(); kill=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; comp=[]; seen.add(v)
        while st:
            q=st.pop(); comp.append(q)
            for e in q.link_edges:
                w=e.other_vert(q)
                if w not in seen: seen.add(w); st.append(w)
        ax_=[abs(c.co.x) for c in comp]; ys=[c.co.y for c in comp]; zs=[c.co.z for c in comp]
        if min(ys)>-.62 and max(ys)<-.15 and min(zs)>.70 and max(ax_)>.80 and max(zs)<1.0: kill+=comp
    print('mirror verts',n,len(kill)); bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(me); bm.free()
mo_=[(80,200),(100,140),(200,70),(400,25),(650,10),(722,45),(742,200),(738,330),(690,440),(530,490),(300,460),(170,400),(95,290)]
mo_=[(abs(p[0]),p[2]) for p in (RY_['ony']('C',190+x/10,650+y/10,-.37) for x,y in mo_)]; mo_=resample(chaikin(mo_,2),.006); cx=sum(a for a,_ in mo_)/len(mo_); cz=sum(b for _,b in mo_)/len(mo_); ln_=[(abs(p[0]),p[2]) for p in (RY_['ony']('C',190+x/10,650+y/10,-.37) for x,y in ((100,262),(690,342)))]; lz=lambda x:ln_[0][1]+(ln_[1][1]-ln_[0][1])*(x-ln_[0][0])/(ln_[1][0]-ln_[0][0])
print('mirror x',round(min(a for a,_ in mo_),3),round(max(a for a,_ in mo_),3),'z',round(min(b for _,b in mo_),3),round(max(b for _,b in mo_),3))
MIR=mat('m_mirror',(.6,.62,.65),1,.03)
for s in(1,-1):
    R=[]; yb=-.262; N=14
    for i in range(N+1):
        t=i/N; k=(1-t**2.4)**.55 if i<N else .0; y=yb-.205*t; R.append([V((s*(cx+(a-cx)*k-.02*t*t),y-.045*(a-cx)/.12*(1-t)*-1,cz+(b-cz)*k-.012*t*t)) for a,b in mo_])
    n=len(mo_); o=obj('mirb',[p for r in R for p in r],[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(N) for j in range(n)],PAINT,shell); o.data.materials.append(BLK); bm=bmesh.new(); bm.from_mesh(o.data); d_=V((s*(ln_[1][0]-ln_[0][0]),0,ln_[1][1]-ln_[0][1])); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=V((s*ln_[0][0],0,ln_[0][1])),plane_no=V((-d_.z,0,d_.x)).normalized(),dist=1e-5); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons:
        if p.center.z<lz(abs(p.center.x)): p.material_index=1
    fix(o,50); orient(o,lambda c,s=s:c-V((s*cx,-.36,cz)))
    I=offset(mo_,.010); yo=lambda a:.045*(a-cx)/.12; B=[R[0],[V((s*a,yb+yo(a)+.002,b)) for a,b in I],[V((s*a,yb+yo(a)-.010,b)) for a,b in I]]; wall('mirr',B,BLK,shell); sheet('mirg',I,lambda a,b,s=s:V((s*a,yb+yo(a)-.010,b)),MIR,shell,d=.02)
    zt_=min(b for _,b in mo_)+.018; xi=min(a for a,_ in mo_); xf=(sidex(-.44,.79) or .86)-.012
    a_=[V((s*(xi+.055),-.44,zt_)),V((s*(xi+.055),-.33,zt_)),V((s*(xi+.005),-.33,zt_+.03)),V((s*(xi+.005),-.44,zt_+.03))]; b_=[V((s*(xf+.022),-.475,.785)),V((s*(xf+.022),-.40,.785)),V((s*xf,-.40,.835)),V((s*xf,-.475,.835))]
    fix(obj('mirs',a_+b_,[(0,1,2,3),(7,6,5,4)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],BLK,shell),30,bev=.008,seg=3)
# side skirts
for s in(1,-1):
    Y=np.linspace(-.86,.765,40); rows=[]
    for y in Y:
        xs=sidex(y,.20) or .86; e=.030*(1-ss(-.86,-.80,y)*1)+.030*ss(.70,.765,y)
        rows.append([V((s*(xs-.10),y,.135)),V((s*(xs-.004),y,.140)),V((s*(xs+.026),y,.118)),V((s*(xs+.030),y,.108)),V((s*(xs+.022),y,.100)),V((s*(xs-.10),y,.098))])
    k=6; fix(obj('skirt',[p for r in rows for p in r],[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(39) for j in range(k)]+[tuple(range(k)),tuple(39*k+j for j in range(k))[::-1]],BLK,shell),30)
# flat floor
obj('under',[V(p) for p in ((-.84,-.95,.10),(.84,-.95,.10),(.84,.80,.10),(-.84,.80,.10))],[(0,1,2,3)],BLK,shell)
# tidy the cut body: no slivers, no crumbs, smooth normals
me=bpy.data.objects['shell_paint'].data; bm=bmesh.new(); bm.from_mesh(me); n0=len(bm.verts)
for l in list(bm.loops.layers.float_vector.values()): bm.loops.layers.float_vector.remove(l)
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0006); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=.0008)
seen=set(); kill=[]
for v in bm.verts:
    if v in seen: continue
    st=[v]; comp=[]; seen.add(v)
    while st:
        q=st.pop(); comp.append(q)
        for e in q.link_edges:
            w=e.other_vert(q)
            if w not in seen: seen.add(w); st.append(w)
    if max(max(c.co[i] for c in comp)-min(c.co[i] for c in comp) for i in range(3))<.03: kill+=comp
bmesh.ops.delete(bm,geom=kill,context='VERTS'); print('tidy',n0,len(bm.verts),'crumbs',len(kill)); bm.to_mesh(me); bm.free()
if me.has_custom_normals: me.normals_split_custom_set([(0,0,0)]*len(me.loops))
me.set_sharp_from_angle(angle=math.radians(38))
bpy.ops.wm.save_as_mainfile(filepath='s6.blend')
