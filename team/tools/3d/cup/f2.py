exec(open('front.py').read().replace('base.blend','s1.blend').split('# ---- 1. pull')[0]+'\nB=RY_.J["pts"]\ndef tree'+open('front.py').read().split('\ndef tree',1)[1].split('T0=tree')[0]+'\nTB=tree(["paint","trim","glass","lens"]); TP=tree(["paint"])\ndef cast'+open('front.py').read().split('\ndef cast',1)[1])
yz=lambda k,pts,X:[tuple(RY_.onx(*dp(k,*p),X)[1:]) for p in pts]
def sidex(f_pts,it=2): # smooth x(y,z)
    return fitz(f_pts,.0015,(5,4),it)
# smooth side of the greenhouse, used for the window panels
sm=[]
for y in np.arange(-.72,1.30,.02):
    for z in np.arange(.80,1.19,.012):
        h,_=cast(TB,(3,y,z),(-1,0,0))
        if h and .42<h.x<.735+(.83-z)*.45: sm.append((y,z,h.x))
gx=fitz(sm,.002,(5,5),2,.006)
def side(y,z,o=0):
    p=V((float(gx.ev(y,z)),y,z)); return p+V((1,-float(gx.ev(y,z,dx=1)),-float(gx.ev(y,z,dy=1)))).normalized()*o if o else p
def onside(k,pts):
    r=[]
    for p in pts:
        x=.62
        for _ in range(8): q=RY_.onx(*dp(k,*p),x); x=float(gx.ev(q[1],q[2]))
        r.append((q[1],q[2]))
    return r
both_=lambda f:[f(1),f(-1)]
dlo=onside('A1',[(1175,352),(1235,300),(1300,250),(1400,187),(1500,145),(1596,123)])+onside('A2',[(100,113),(250,118),(380,143),(500,175),(620,210),(720,245),(785,268),(808,281),(798,293),(760,303),(600,318),(420,333),(200,341),(0,347)])+onside('A1',[(1590,347)])
print('dlo',[(round(a,2),round(b,2)) for a,b in dlo])
dlo=[dlo[0]]+chaikin(dlo,2)[1:]
div=onside('A2',[(378,160),(327,345)]); dv=lambda z:div[1][0]+(div[0][0]-div[1][0])*(z-div[1][1])/(div[0][1]-div[1][1])
fr=[p for p in dlo if p[0]<dv(p[1])-.002]; bk=[p for p in dlo if p[0]>dv(p[1])+.002]
def ordn(q,c): return sorted(q,key=lambda p:math.atan2(p[1]-c[1],p[0]-c[0]))
zt=max(p[1] for p in dlo if abs(p[0]-div[0][0])<.05)-.004; zb=min(p[1] for p in dlo if abs(p[0]-div[1][0])<.05)+.001
fr=ordn(fr+[(dv(zt)-.0015,zt),(dv(zb)-.0015,zb)],(.0,.95)); bk=ordn(bk+[(dv(zt)+.0015,zt-.001),(dv(zb)+.0015,zb)],(.75,.97))
clr=onside('A1',[(1330,290),(1390,235),(1470,190),(1596,168)])+onside('A2',[(100,163),(285,172),(318,190),(312,225),(272,322)])+onside('A1',[(1596,330),(1330,333)]); clr=chaikin(clr,2)
slots=[onside('A2',q) for q in ([(484,207),(497,207),(566,297),(552,297)],[(520,212),(533,212),(594,294),(580,294)],[(556,216),(568,218),(618,291),(606,292)],[(590,226),(601,229),(641,288),(630,289)],[(618,240),(628,243),(662,285),(652,286)],[(644,256),(652,259),(680,282),(671,283)])]
rnd=onside('A2',[(460+30*math.cos(a),283+27*math.sin(a)) for a in np.linspace(0,2*pi,17)[:-1]])
def sf(s): return lambda y,z,o=0:(lambda q:V((q.x*s,q.y,q.z)))(side(y,z,.0015+o))
HOLE=mat("m_hole",(.003,.003,.003),0,1); CLR=mat('m_clear',(.05,.055,.06),0,.02); 
for s in (1,-1):
    O=lambda c,s=s:V((s,0,0)); q=fr if s>0 else fr
    panel('dloF',fr,sf(s),GBLK,[clr],d=.03,edge=.01,roll=.002,depth=.006,out=O); panel('dloR',bk,sf(s),GBLK,slots+[rnd],d=.03,edge=.006,roll=.0012,depth=.006,out=O)
    sheet('clear',offset(clr,-.006) if 1 else clr,lambda y,z,s=s:sf(s)(y,z,-.0085),CLR,shell,d=.05,edge=.02)
    for y,z in onside('A2',[(450,190),(430,318),(745,262),(700,300),(600,222)]): q=sf(s)(y,z,.001); cyl('bolt',q,q+V((.002*s,0,0)),.005,STEEL,shell,seg=10)
sd=sdf(dlo); inb=lambda c:abs(c.x)>.40 and -.75<c.y<1.3 and c.z>.78 and abs(abs(c.x)-float(gx.ev(c.y,c.z)))<lim_[0]
lim_=[.06]; hl=sdf(offset(dlo,.006))
for n in ('paint','trim','glass','inner'): lim_[0]=.06 if n=='paint' else .15; levelcut(SH(n),lambda c:hl(c.y,c.z),inb,1 if n=='paint' else 0)
hc=sdf(offset(clr,-.012)); inc=lambda c:abs(c.x)>.30 and -.80<c.y<1.0 and c.z>.80 and abs(c.x)-float(gx.ev(c.y,c.z))<.02
for n in ('paint','trim','glass','inner'): levelcut(SH(n),lambda c:hc(c.y,c.z),inc,0)
print('dlo ok')
# ---- wheel arches
AR={'F':(yz('A1',[(338,808),(345,720),(360,640),(400,555),(470,480),(560,440),(630,432),(700,430),(800,446),(900,495),(970,575),(1005,660),(1022,795)],.95),yz('A1',[(412,812),(418,700),(440,620),(490,560),(560,510),(630,484),(700,472),(800,486),(890,553),(940,650),(962,795)],.965),.957,.135,.185),
    'R':(yz('A2',[(530,830),(535,700),(560,600),(620,520),(700,455),(800,425),(900,430),(980,480),(1050,560),(1110,660),(1125,840)],.93),yz('A2',[(555,840),(560,720),(590,620),(650,530),(740,470),(830,455),(930,480),(1010,540),(1070,620),(1110,740),(1119,840)],.93),.945,.15,.14)}
def rspl(q,n):
    q=np.array(q); t=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t/=t[-1]; u=np.linspace(0,1,n); c=CubicSpline(t,q); k=c(u)
    for _ in range(6): k[1:-1]=(k[:-2]+2*k[1:-1]+k[2:])/4
    return k
NS=90
for w,(ou,inn,xm,z0,z1) in AR.items():
    O_,I_=rspl(ou,NS),rspl(inn,NS); xo=[]
    for y,z in O_:
        h,_=cast(TP,(3,y,z),(-1,0,0)); xo.append(h.x if h and h.x>.6 else np.nan)
    xo=np.array(xo); ok=~np.isnan(xo); xo=np.interp(np.arange(NS),np.arange(NS)[ok],xo[ok]); 
    if w=='F': n=int(NS*.16); xo[:n]=np.maximum(xo[:n],np.linspace(.945,xo[n],n))
    for _ in range(25): xo[1:-1]=(xo[:-2]+2*xo[1:-1]+xo[2:])/4
    print(w,'outer x',xo[::12].round(3)); rows=[]
    for i in range(NS):
        o,i_=O_[i],I_[i]; d=(i_-o); L=np.hypot(*d); d=d/L; r=[]; xe=max(xm,xo[i]+.012)-.012*(1-math.sin(pi*i/(NS-1)))*(w=='R')
        r.append((xo[i]-.014,*(o-d*.000))); r.append((xo[i]-.002,*(o+d*.0008))); r.append((xo[i]+.0022,*(o+d*.004)))
        for t in np.linspace(.12,1,9): r.append((xo[i]+.0022+(xe-xo[i]-.0022)*math.sin(t*pi/2)**.9,*(o+d*(L*t-.006*(t==1)))))
        r+=[(xe-.0015,*(o+d*(L-.002))),(xe-.006,*(o+d*L)),(xe-.016,*(o+d*(L+.001))),(xe-.07,*(o+d*(L-.004)))]; rows.append([V(p) for p in r])
    k=len(rows[0]); 
    for s in (1,-1):
        o=obj('flare',[V((p.x*s,p.y,p.z)) for r in rows for p in r],[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(NS-1) for j in range(k-1)],PAINT,shell); fix(o,45); orient(o,lambda c,s=s:V((s,0,0)))
        # wheel well liner
        W_=[[V((s*(rows[i][-1].x-t),rows[i][-1].y,rows[i][-1].z+.012*(t>0))) for i in range(NS)] for t in (0,.03,.34)]; orient(wall('liner',W_,BLK,shell,False),lambda c,w=w:V((0,(-1.275 if w=='F' else 1.193)-c.y,.33-c.z)))
    pl=[tuple(p) for p in O_]+[(O_[-1][0],-.2),(O_[0][0],-.2)]; sa=sdf(pl); hw=(-1.9,-.7) if w=='F' else (.6,1.75)
    bb=lambda c:abs(c.x)>.55 and hw[0]<c.y<hw[1] and c.z<.85
    for n in ('paint','trim'): levelcut(SH(n),lambda c:sa(c.y,c.z)+.004,bb,1 if n=='paint' else 0)
    if w=='F': levelcut(bpy.data.objects['shell_bump'],lambda c:sa(c.y,c.z)+.004,bb,0)
levelcut(SH('inner'),lambda c:-1,lambda c:abs(c.x)>.5 and (-1.75<c.y<-.8 or .7<c.y<1.7),0)
# ---- louvred panel over the front wheel
K_=.42
def fend(y,v,o=0,T=TP):
    a=v/K_; q,n=cast(T,V((.50,y,.40))+V((math.cos(a),0,math.sin(a)))*1.2,V((-math.cos(a),0,-math.sin(a)))); return q+n*o
def onf(k,pts):
    r=[]
    for X,Y in pts:
        p=px(*dp(k,X,Y),T=TP); r.append((p.y,math.atan2(p.z-.40,p.x-.50)*K_))
    return r
lp=onf('A1',[(604,434),(640,408),(672,384),(700,375),(800,374),(900,376),(1000,378),(988,440),(962,512),(978,578),(958,545),(918,492),(860,449),(790,430),(700,431)])
print('louvre',[(round(a,2),round(b,2)) for a,b in lp])
ys=[p[0] for p in lp]; top_=max(p[1] for p in lp)
# the upper edge lies just inside the crest of the fender
FV=[]
for y in np.linspace(-1.46,-.76,36):
    for v in np.linspace(.02,.52,26):
        a_=v/K_; q,_=cast(TP,V((.50,y,.40))+V((math.cos(a_),0,math.sin(a_)))*1.2,V((-math.cos(a_),0,-math.sin(a_))))
        if q and q.x>.5 and q.z>.42: FV.append((y,v,q.x,q.z))
FV=np.array(FV); gX=fitz(FV[:,[0,1,2]],.002,(5,5),2); gZ=fitz(FV[:,[0,1,3]],.002,(5,5),2)
def fs(y,v,o=0):
    g=lambda a,b:V((float(gX.ev(a,b)),a,float(gZ.ev(a,b)))); p=g(y,v)
    if o: e=.003; n=(g(y+e,v)-g(y-e,v)).cross(g(y,v+e)-g(y,v-e)).normalized(); n=n if n.dot(V((math.cos(v/K_),0,math.sin(v/K_))))>0 else -n; p+=n*o
    return p
v1=.385; lv=[(-1.400,.215),(-1.375,.30),(-1.345,v1),(-.845,v1),(-.840,.30),(-.832,.20),(-.818,.075),(-.838,.10)]
lo_=[p for p in lp[9:]]; lv=[lp[0],(lp[0][0]+.03,lp[0][1]+.07),(lp[0][0]+.06,v1),(-.845,v1),(lp[7][0],lp[7][1]+.05),lp[8]]+lp[9:]
cell=[(-1.325,-1.215),(-1.205,-1.095),(-1.085,-.975),(-.965,-.868)]
lowv=lambda y:float(np.interp(y,[p[0] for p in lp[9:][::-1]],[p[1] for p in lp[9:][::-1]]))
for s in (1,-1):
    f=lambda y,v,o=0,s=s:(lambda q:V((q.x*s,q.y,q.z)))(fs(y,v,.004+o)); O=lambda c,s=s:V((s,0,.8))
    # slanted slots: the lower end sits further forward; a thin blade rises over the front edge of each
    SL=.050; W_=.058; hs=[]
    for i,(a,b) in enumerate(cell): lo=lowv(b-W_-SL)+.040+.012*(i==3); hi=v1-.020; hs.append([(b-W_-SL,lo),(b-SL,lo+.012),(b,hi),(b-W_,hi)])
    panel('louv',lv,f,BLK,hs,d=.02,edge=.008,roll=.003,depth=.012,out=O)
    for h in hs:
        sheet('louh',offset(h,-.006),lambda y,v:f(y,v,-.002),HOLE,shell,d=.05)
        n=12; R=[]
        for i in range(n+1):
            t=i/n; y=h[0][0]+(h[3][0]-h[0][0])*t; v=h[0][1]+(h[3][1]-h[0][1])*t; e=min(1,t/.12,(1-t)/.12)**.5
            R.append([f(y-.030,v,.0),f(y-.014,v,.007*e),f(y+.004,v,.017*e),f(y+.016,v,.021*e),f(y+.018,v,.0185*e),f(y+.006,v,.012*e),f(y+.001,v,-.004)])
        k=7; o=obj('louf',[p for r in R for p in r],[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(n) for j in range(k-1)],BLK,shell); fix(o,40); orient(o,O)
# ---- air intake ahead of the rear wheel
def onP(k,pts): return [(p.y,p.z) for p in (px(*dp(k,*q),T=TP) for q in pts)]
it=chaikin(onP('A2',[(648,390),(620,389),(575,398),(548,424),(518,478),(483,552),(484,572),(512,570),(552,548),(596,488),(630,436)]),2); print('intake',[(round(a,2),round(b,2)) for a,b in it[::6]])
si=sdf(it); levelcut(P,lambda c:si(c.y,c.z),lambda c:abs(c.x)>.6 and .55<c.y<1.05 and .45<c.z<.86,2)
yy=np.array([(c[0],c[1]) for c in it]); cs=[]
for y in np.arange(.60,1.02,.02):
    for z in np.arange(.48,.86,.02):
        h,_=cast(TP,(3,y,z),(-1,0,0)); 
        if h and h.x>.6: cs.append((y,z,h.x))
gi=fitz(cs,.002,(4,4),1)
for s in (1,-1):
    f=lambda y,z,o=0,s=s:V((s*(float(gi.ev(y,z))+o),y,z)); q=resample(it,.008); I=lambda d:offset(q,d)
    L=[[f(*p) for p in q],[f(*p,-.0015) for p in I(.0022)],[f(*p,-.005) for p in I(.004)],[f(*p,-.012) for p in I(.005)]]; o=wall('intl',L,PAINT,shell); fix(o,60); orient(o,lambda c,s=s:V((s,0,0))*.3+V((0,.79-c.y,.66-c.z)))
    wall('intw',[L[-1],[f(y+.03,z,-.075) for y,z in I(.006)]],BLK,shell); sheet('intb',I(.003),lambda y,z,s=s:f(y+.02,z,-.055),MESH,shell,d=.03)
    for i in range(1,6):
        t=i/6; 
# ---- headlamps
bpy.data.objects.remove(SH('lamp')); bpy.data.objects.remove(SH('led')); ln=SH('lens'); TL=tree(['lens']); pv=[v.co for v in ln.data.vertices if v.co.x>0]; lc=sum(pv,V())/len(pv)
_,ln_=cast(TL,lc+V((.1,-1,.5)),-V((.1,-1,.5))); ax=V((.25,-.80,.55)).normalized(); up_=(V((0,0,1))-ax*ax.z).normalized(); rt_=up_.cross(ax).normalized(); 
A2_=np.array([((p-lc).dot(rt_),(p-lc).dot(up_)) for p in pv]); c0=(A2_.max(0)+A2_.min(0))/2; R0=(A2_.max(0)-A2_.min(0))/2; print('lamp',lc,c0,R0)
RM_=[]
for t in np.linspace(0,2*pi,73)[:-1]:
    lo,hi=.6,1.25
    for _ in range(18):
        m=(lo+hi)/2; q=lc+rt_*(c0[0]+m*math.cos(t)*R0[0])+up_*(c0[1]+m*math.sin(t)*R0[1]); lo,hi=(m,hi) if cast(TL,q+ax*.6,-ax)[0] else (lo,m)
    RM_.append(lo)
def lp_(a,b,o=0):
    k=float(np.interp(math.atan2(b,a)%(2*pi),np.linspace(0,2*pi,73),RM_+RM_[:1]))*.985; a,b=a*k,b*k
    a=c0[0]+a*R0[0]; b=c0[1]+b*R0[1]; q=lc+rt_*a+up_*b; h,_=cast(TL,q+ax*.6,-ax); h=h or q; return h-ax*o
LEDW=mat('m_led',(1,1,1),0,.4,(1,.93,.80)); CHR=mat('m_chrome',(.55,.56,.58),.95,.18)
REFL=mat('m_refl',(.50,.47,.40),.95,.22)
def rr_(cx,cy,w,h,an=0,r=.3,n=5):
    q=[]; k=min(w,h)*r
    for sx,sy,a0 in ((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)):
        for i in range(n): t=a0+pi/2*i/(n-1); x=sx*(w-k)+k*math.cos(t); y=sy*(h-k)+k*math.sin(t); q.append((cx+x*math.cos(an)-y*math.sin(an),cy+x*math.sin(an)+y*math.cos(an)))
    return q
for s in (1,-1):
    M=lambda p,s=s:V((p.x*s,p.y,p.z)); c_=[(math.cos(t),math.sin(t)) for t in np.linspace(0,2*pi,61)[:-1]]
    L=[[M(lp_(x*.985,y*.985,.003)) for x,y in c_],[M(lp_(x*.95,y*.95,.010)) for x,y in c_],[M(lp_(x*.84,y*.84,.014)) for x,y in c_],[M(lp_(x*.79,y*.79,.022)) for x,y in c_]]
    o=wall('bowl',L,GBLK,shell); fix(o,50); orient(o,lambda c,s=s:M(ax))
    L=[L[-1],[M(lp_(x*.74,y*.74,.040)) for x,y in c_],[M(lp_(x*.55,y*.55,.056)) for x,y in c_],[M(lp_(x*.02,y*.02,.062)) for x,y in c_]]
    o=wall('bowl2',L,REFL,shell); fix(o,60); orient(o,lambda c,s=s:M(ax))
    def solid(nm,q,d0,d1,m,ch=.94,top=None):
        n=len(q); cx=sum(a for a,_ in q)/n; cy=sum(b for _,b in q)/n; sh=lambda k:[(cx+(a-cx)*k,cy+(b-cy)*k) for a,b in q]
        R=[[M(lp_(a,b,d0)) for a,b in q],[M(lp_(a,b,d1+.003)) for a,b in q],[M(lp_(a,b,d1)) for a,b in sh(ch)]]; vs=[p for r in R for p in r]
        o=obj(nm,vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(2) for j in range(n)]+[tuple(2*n+j for j in range(n))],m,shell); fix(o,40); orient(o,lambda c:M(ax)); return o
    # dark cross, four light pads at its ends, main projector in the middle, low beam under it
    for an in (pi/4,-pi/4): solid('xarm',rr_(0,.02,.74,.125,an+.08*(1 if an>0 else -1),.3),.055,.026,GBLK)
    solid('ctr',rr_(0,.02,.33,.28,0,.45),.055,.022,CHR); solid('ctl',rr_(0,.02,.27,.22,0,.45),.03,.0205,LEDW)
    solid('lwr',rr_(0,-.44,.34,.13,0,.5),.055,.026,CHR); solid('lwl',rr_(0,-.44,.29,.09,0,.5),.03,.0245,LEDW)
    for k in range(4):
        an=pi/4+k*pi/2+.08*(1 if k%2==0 else -1); r_=.58; solid('pad',rr_(r_*math.cos(an),.02+r_*math.sin(an),.125,.105,an,.35),.04,.0235,CHR); solid('padl',rr_(r_*math.cos(an),.02+r_*math.sin(an),.10,.08,an,.4),.03,.0222,LEDW)
bpy.ops.wm.save_as_mainfile(filepath='s2.blend')
