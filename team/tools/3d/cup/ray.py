import json,numpy as np,sys
sys.path.insert(0,'.'); from obs import SZ
from scipy.spatial.transform import Rotation as Ro
J=json.load(open('ba.json')); C=J['cams']
def ray(c,x,y):
    v=C[c]; R=Ro.from_rotvec(v[:3]).as_matrix(); f=np.exp(v[6]); o=-R.T@np.array(v[3:6]); d=R.T@np.array([(x-SZ[c][0]/2)/f,(y-SZ[c][1]/2)/f,1]); return o,d/np.linalg.norm(d)
def onx(c,x,y,X): o,d=ray(c,x,y); return (o+d*(X-o[0])/d[0])
def ony(c,x,y,Y): o,d=ray(c,x,y); return (o+d*(Y-o[1])/d[1])
def tri(*obs):
    A=np.zeros((3,3));b=np.zeros(3)
    for c,x,y,s in obs:
        o,d=ray(c,x,y); S=np.diag([s,1,1]); o,d=S@o,S@d; M=np.eye(3)-np.outer(d,d); A+=M;b+=M@o
    return np.linalg.solve(A,b)
