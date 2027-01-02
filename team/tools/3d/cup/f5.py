import sys; sys.argv=['x','x','x']
import bpy; bpy.ops.wm.open_mainfile(filepath='s4.blend')
exec(open('lib0.py').read()); exec(open('lib1.py').read())
import numpy as np
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
from mathutils.geometry import delaunay_2d_cdt
root=bpy.data.objects['car']; shell=bpy.data.objects['shell']
FX=.920;FY=-1.275;FR=.325; RX=.895;RY=1.193;RR=.355
fx={}
for o in bpy.data.objects:
    if o.name.split('.')[0]=='flare':
        c=[v.co for v in o.data.vertices]; y=sum(v.y for v in c)/len(c)
        if c[0].x>0: fx['F' if y<0 else 'R']=[round(max(v.x for v in c if abs(v.z-z)<.03),3) for z in (.35,.5,.6,.66)]
print('flare x at z .35 .5 .6 .66',fx)
RIM=mat('m_rim',(.17,.165,.155),.9,.3); LIPM=mat('m_riml',(.30,.29,.28),.95,.26); NUT=mat('m_nutr',(.45,.008,.012),.75,.3); CAP=mat('m_cap',(.55,.55,.56),.95,.25); YEL=mat('m_tyrey',(.80,.50,.02),0,.6); DISC=mat('m_disc',(.52,.47,.40),.95,.32); GOLDC=mat('m_goldc',(.62,.40,.10),.75,.34); TYRE=mat('m_tyre',(.014,.014,.014),0,.72)
def sweep(n,rows,m,close=True):
    k=len(rows[0]); vs=[p for r in rows for p in r]; L=len(rows); return fix(obj(n,vs,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(L-1) for j in range(k)]+[tuple(range(k)),tuple((L-1)*k+j for j in range(k))[::-1]],m),42)
def text(s,size,ext=.0006):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=size; cu.extrude=ext; cu.align_x='CENTER'; cu.align_y='CENTER'; to=bpy.data.objects.new('t',cu); S.collection.objects.link(to); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(to); bpy.data.objects.remove(to); return me
def wheel(n,hw,R,txt,rr=.246):
    g=empty(n); o=[]; h=R-rr
    prof=[(hw-.034,rr-.004),(hw-.022,rr+.003),(hw-.010,rr+.010),(hw-.004,rr+h*.30),(hw-.0035,rr+h*.50),(hw-.006,rr+h*.66),(hw-.013,rr+h*.80),(hw-.024,rr+h*.915),(hw-.040,rr+h*.975),(hw-.062,R-.0004),(hw-.09,R)]
    prof=prof+[(0,R)]+[(-x,r) for x,r in prof[::-1]]
    t=lathe(n+'_tyre',prof,TYRE,axis='x',seg=96,uv=True,ang=50); t.parent=g
    px_=lambda r:float(np.interp(r,[p[1] for p in prof[:11]],[p[0] for p in prof[:11]]))
    for r in (rr+h*.15,rr+h*.86): o.append(lathe('rg',[(px_(r-.001)+.0001,r-.0012),(px_(r)+.0009,r),(px_(r+.001)+.0001,r+.0012)],TYRE,axis='x',seg=96))
    for s,a0,sz in txt:
        adv=.0; w=[]
        for ch in s: me=text(ch,sz) if ch!=' ' else None; xs=[v.co.x for v in me.vertices] if me else [0,sz*.35]; w.append((me,max(xs)-min(xs)+sz*.13,(max(xs)+min(xs))/2))
        rm=rr+h*.53; tot=sum(q[1] for q in w)*1.12/rm; a=a0+tot/2
        for me,wd,cx in w:
            da=wd*1.12/rm; a-=da/2
            if me:
                for v in me.vertices:
                    X,Y,Zz=v.co; r=rm+Y; th=a-(X-cx)*1.12/rm; v.co=V((px_(r)+.0022+Zz*.5,r*math.cos(th),r*math.sin(th)))
                me.materials.clear(); me.materials.append(YEL); q=bpy.data.objects.new('tx',me); S.collection.objects.link(q); o.append(q)
            a-=da/2
    # barrel and lip
    o.append(lathe('b',[(-hw+.03,rr-.004),(-hw+.034,rr-.016),(-.03,rr-.030),(hw-.075,rr-.020),(hw-.040,rr-.014)],RIM,axis='x',seg=96))
    o.append(lathe('lip',[(hw-.042,rr-.015),(hw-.030,rr-.0155),(hw-.0245,rr-.0125),(hw-.0225,rr-.006),(hw-.0225,rr+.002),(hw-.026,rr+.005),(hw-.032,rr+.004)],LIPM,axis='x',seg=96,ang=50))
    # five forked spokes: ten tips, evenly spaced
    hx=hw-.100; tipx=hw-.031; N=22
    for i in range(5):
        a=2*pi*i/5+pi/2
        for s in (-1,1):
            rows=[]
            for k in range(N+1):
                t=k/N; r=.052+(rr-.013-.052)*t; e=ss(0,1,t); da=s*(math.radians(7.5)+math.radians(10.5)*ss(.10,.95,t)); xf=hx+(tipx-hx)*(t**.85*.75+.25*e)
                w=.0155*(1-t)+.0100*t+.004*ss(.88,1,t)+.003*(1-ss(0,.25,t)); d=.040*(1-t)**1.1+.020; lean=s*.004*(1-t)
                c,sn=math.cos(a+da),math.sin(a+da); P=lambda u,x:V((x,r*c-u*sn,r*sn+u*c))
                rows.append([P(-w,xf-.007),P(-w*.80,xf-.0012),P(-w*.35,xf+.0008),P(w*.35,xf+.0008),P(w*.80,xf-.0012),P(w,xf-.007),P(w*.72+lean,xf-d),P(-w*.72+lean,xf-d)])
            o.append(sweep('s',rows,RIM))
        # web in the fork
        rows=[]
        for k in range(8):
            t=k/7*.34; r=.052+(rr-.065)*t; da=math.radians(7.5)+math.radians(10.5)*ss(.10,.95,t); xf=hx+(tipx-hx)*(t**.85*.75+.25*ss(0,1,t))-.004-.012*(k/7)**2
            rows.append([V((x,r*math.cos(a+q*da),r*math.sin(a+q*da))) for q in (-1,-.4,.4,1) for x in (xf,)]+[V((xf-.03,r*math.cos(a+da),r*math.sin(a+da))),V((xf-.03,r*math.cos(a-da),r*math.sin(a-da)))])
        o.append(sweep('web',rows,RIM))
    o.append(lathe('hub',[(hx-.05,.0),(hx-.05,.078),(hx-.012,.074),(hx-.001,.066),(hx+.002,.052),(hx+.001,.044)],RIM,axis='x',seg=60))
    o.append(lathe('nut',[(hx-.002,.050),(hx+.010,.050),(hx+.014,.047),(hx+.026,.0455),(hx+.029,.042),(hx+.029,.031),(hx+.022,.029)],NUT,axis='x',seg=48,ang=30))
    for k in range(16): a=2*pi*k/16; o.append(cyl('nh',(hx+.028,.0365*math.cos(a),.0365*math.sin(a)),(hx+.0296,.0365*math.cos(a),.0365*math.sin(a)),.0032,BLK,seg=10))
    o.append(lathe('cap',[(hx+.015,.029),(hx+.034,.0285),(hx+.038,.025),(hx+.0385,.021),(hx+.0365,.020),(hx+.0365,0)],CAP,axis='x',seg=48,ang=30))
    o.append(cyl('val',(tipx-.02,.0,-(rr-.022)),(tipx+.004,.0,-(rr-.026)),.0032,CAP,seg=8))
    join(o,n,g); return g
def brake(n,x,rear=False):
    g=empty(n); o=[]
    o.append(lathe('d',[(x-.017,.115),(x-.017,.188),(x-.007,.190),(x-.006,.184),(x+.006,.184),(x+.007,.190),(x+.017,.188),(x+.017,.115),(x-.017,.115)],DISC,axis='x',seg=96))
    o.append(lathe('bell',[(x+.010,.118),(x+.020,.112),(x+.040,.085),(x+.044,.05),(x+.044,0)],BLK,axis='x',seg=48))
    for i in range(12): a=2*pi*i/12; o.append(cyl('bb',(x+.014,.109*math.cos(a),.109*math.sin(a)),(x+.022,.109*math.cos(a),.109*math.sin(a)),.0045,STEEL,seg=8))
    for i in range(36):
        for r in (.130,.150,.170):
            a=2*pi*(i+(r-.13)*14)/36
            o.append(cyl('h',(x+.0165,r*math.cos(a),r*math.sin(a)),(x+.0174,r*math.cos(a),r*math.sin(a)),.0026,BLK,seg=6))
    rows=[];m=20; ca=0 if not rear else pi
    for i in range(m+1):
        u=-1+2*i/m; a=ca+.60*u; k=1-.25*abs(u)**4
        rows.append([V((x+dx,r*math.cos(a),r*math.sin(a))) for dx,r in((-.052,.128+.01*(1-k)),(-.052,.198*k+.14*(1-k)),(-.036,.2105*k+.14*(1-k)),(.036,.2105*k+.14*(1-k)),(.052,.198*k+.14*(1-k)),(.052,.128+.01*(1-k)))])
    o.append(sweep('cal',rows,GOLDC))
    for u in (-.36,0,.36): a=ca+u; o.append(cyl('pis',(x+.050,.165*math.cos(a),.165*math.sin(a)),(x+.0545,.165*math.cos(a),.165*math.sin(a)),.017,GOLDC,seg=24))
    o.append(cyl('upr',(x-.09,0,0),(x+.03,0,0),.055,ALD)); o.append(box('up',(x-.085,0,.0),(.045,.075,.26),ALD,bev=.012))
    join(o,n,g); return g
def place(a,nm,x,y,z):
    a.parent=root; a.location=(x,y,z); b=empty(nm+'R',parent=root); b.location=(-x,y,z); b.rotation_euler=(0,0,pi)
    for c in list(a.children):
        d=bpy.data.objects.new(c.name.replace('L_','R_'),c.data); S.collection.objects.link(d); d.parent=b
OF,OR=.945,.958; HF,HR=.150,.155
TF_=lambda a:[('30/65-18',a,.034),('SLICK',a+pi,.034)]; TR_=lambda a:[('31/71-18',a,.042),('SLICK',a+pi,.042)]
place(wheel('wheelFL',HF,FR,TF_(.65)),'wheelF',OF-HF,FY,FR); place(wheel('wheelRL',HR,RR,TR_(1.0)),'wheelR',OR-HR,RY,RR)
place(brake('brakeFL',-.012),'brakeF',OF-HF,FY,FR); place(brake('brakeRL',-.012,True),'brakeR',OR-HR,RY,RR)
src=open('../car3d.py').read(); a=src.index('# ---------- dampers, arms'); b=src.index('# ---------- flat floor + roll cage')
exec(src[a:b].replace('(s*.66,1.168,.333)','(s*.66,RY,RR)').replace('c=(s*.70,1.17,.333)','c=(s*.70,RY,RR)'))
bpy.ops.wm.save_as_mainfile(filepath='s5.blend')
