import sys; sys.path.insert(0,'.')
import numpy as np, json
from obs import *; from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
R=parse(); N=sorted({r[1] for r in R}); cams=list(SZ); ni={n:i for i,n in enumerate(N)}
# initial guess of points (x>=0,y,z)
G=dict(hubF=(.93,-1.275,.325),hubR=(.94,1.193,.355),tyF=(.9,-1.275,0),tyR=(.9,1.193,0),dloR=(.6,1.15,.95),divT=(.56,.53,1.17),divB=(.7,.47,.88),dloF=(.72,-.58,.87),doorFT=(.8,-.65,.85),doorFB=(.87,-.7,.22),doorRT=(.72,.5,.88),hanF=(.88,.2,.68),hanR=(.88,.47,.7),intT=(.8,.9,.8),intB=(.88,.68,.55),wsT=(.55,-.17,1.2),hlF=(.65,-1.9,.57),hlR=(.7,-1.58,.77),hlC=(.67,-1.75,.68),louF=(.8,-1.4,.72),louT=(.75,-.8,.82),louB=(.88,-.85,.5),tlT=(.85,1.65,.75),epRT=(.9,2.3,1.27),epFB=(.9,1.9,1.05),epFT=(.9,1.95,1.25),stF=(.45,1.5,1.03),stR=(.45,1.68,.93),blT=(.8,2.2,.4),blB=(.8,2.1,.16),duck=(.5,2.1,.93),crest=(0,-1.95,.62),pad=(.28,-1.95,.62),hoF=(.38,-2,.58),hoR=(.62,-.75,.85),ducT=(.07,-1.75,.7),venO=(.4,-1.5,.77),venI=(.1,-1.6,.73),bpTO=(.72,-2,.47),bpBO=(.72,-1.95,.15),bpTI=(.47,-2.2,.43),bpMI=(.45,-2.2,.35),lipC=(.9,-1.75,.12),wsB=(.62,-.72,.87),exh=(.07,2.15,.28),rain=(0,2.25,.5),cup=(0,2.2,.7),rvT=(.85,2,.6),rvB=(.85,2,.2))
X0=np.array([G[n] for n in N]); fix={'hubF','hubR'}
pos={'A':(12,0,1.3),'B':(-6,-7.5,1.5),'C':(0,-9,1.7),'D':(-5,8,1.6),'E':(0,9,.8),'F':(6,-7,.6),'G':(-12,0,1.4)}
def cam0(c):
    p=np.array(pos[c]); z=np.array([0,0,.6])-p; d=np.linalg.norm(z); z=z/d; x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); y=np.cross(z,x); Rm=np.array([x,y,z]); return [*Ro.from_matrix(Rm).as_rotvec(),*(-Rm@p),np.log(SZ[c][0]*d/5.5)]
C0=np.array([cam0(c) for c in cams]); ci={c:i for i,c in enumerate(cams)}
ic=np.array([ci[r[0]] for r in R]); ip=np.array([ni[r[1]] for r in R]); sg=np.array([r[2] for r in R]); uv=np.array([r[3:] for r in R]); pp=np.array([[SZ[c][0]/2,SZ[c][1]/2] for c in cams])
W=np.array([1000/SZ[r[0]][0] for r in R])
def proj(C,P,ic):
    q=Ro.from_rotvec(C[ic,:3]).apply(P)+C[ic,3:6]; f=np.exp(C[ic,6]); return pp[ic]+f[:,None]*q[:,:2]/q[:,2:]
def split(v): return v[:C0.size].reshape(C0.shape),v[C0.size:].reshape(X0.shape)
pri=np.array([[.03,.004,.01] if n in fix else [.03,.03,.008] if n in('tyF','tyR') else [.001,.3,.3] if n in('crest','rain','cup') else [.12,.2,.15] for n in N])
def res(v):
    C,X=split(v); P=X[ip]*np.stack([sg,np.ones(len(sg)),np.ones(len(sg))],1); e=(proj(C,P,ic)-uv)*W[:,None]/2.0
    return np.concatenate([e.ravel(),((X-X0)/pri).ravel(),(C[:,6]-C0[:,6])*.3])
v=np.concatenate([C0.ravel(),X0.ravel()])
# cameras first
f=lambda c:res(np.concatenate([c,X0.ravel()])); s=least_squares(f,C0.ravel(),loss='soft_l1',x_scale='jac',max_nfev=300); v[:C0.size]=s.x
s=least_squares(res,v,loss='soft_l1',x_scale='jac',max_nfev=300); C,X=split(s.x)
P=X[ip]*np.stack([sg,np.ones(len(sg)),np.ones(len(sg))],1); e=np.linalg.norm(proj(C,P,ic)-uv,axis=1)
for c in cams: m=ic==ci[c]; cen=-Ro.from_rotvec(C[ci[c],:3]).as_matrix().T@C[ci[c],3:6]; print(c,'rms px %.1f'%np.sqrt((e[m]**2).mean()),'cam',cen.round(2),'f',round(np.exp(C[ci[c],6])))
for n in N: print(n.ljust(7),X[ni[n]].round(3),(X[ni[n]]-X0[ni[n]]).round(2))
print('worst',[(R[i][0],R[i][1],R[i][2],round(e[i],1)) for i in np.argsort(-e)[:14]])
json.dump({'cams':{c:C[ci[c]].tolist() for c in cams},'pts':{n:X[ni[n]].tolist() for n in N}},open('ba.json','w'))
