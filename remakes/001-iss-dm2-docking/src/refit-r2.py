#!/usr/bin/env python3
"""Fit metered primitives to sampled screen landmarks. No images are used by Blender.
The R1 optical tracks supply relative frame-to-frame motion around the calibrated poses.
"""
import argparse, json, math
from pathlib import Path
import numpy as np
import cv2 as cv
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

CEN=np.array([640,360]); CV=np.diag([1.,-1.,-1.])
RIM1=np.array([(804,553),(802,534),(807,513),(820,486),(844,467),(874,451),(904,451),(934,460),(955,487),(965,518),(964,552),(831,602)])
DOME=np.array([(765,344),(780,304),(798,259),(827,215),(855,192),(891,175),(909,173),(936,177),(965,195),(996,220),(1024,252),(1048,283),(1034,307),(996,327),(944,341),(880,353),(821,359),(785,359)])
SOLAR=np.array([(350,244),(370,219),(396,193),(429,174),(457,162),(477,156)])
TAIL=np.array([(305,423),(316,455),(341,489),(372,526),(414,551),(455,578),(493,600)])
FINS=np.array([(498,80),(560,101),(577,119),(601,151),(625,183),(236,389),(276,411),(302,420),(367,435),(456,455)])
GUIDE4={0:np.array([(695,711),(699,643),(713,568),(744,478),(788,394),(837,342),(892,292),(941,273),(984,270),(1025,285),(1060,311),(1094,355),(1112,401),(1125,452)]),478:np.array([(871,717),(881,638),(912,556),(946,465),(996,402),(1043,361),(1096,330),(1150,328),(1191,337),(1237,357),(1274,386)])}
HINGE4={0:np.array([[500,495],[405,474],[300,470],[206,475],[145,495],[80,526]]),478:np.array([[627,627],[507,584],[402,553],[306,566],[205,604],[115,632]])}
N=120
a=np.linspace(0,2*np.pi,N,endpoint=False)

def circ(r,z):return np.c_[r*np.cos(a),r*np.sin(a),np.full(N,z)]
def pose(k):
 c=np.array(k['position']); f=np.array(k['target'])-c; f/=np.linalg.norm(f); u=np.array(k['up']);u/=np.linalg.norm(u); rr=np.cross(f,u);rr/=np.linalg.norm(rr); u=np.cross(rr,f)
 R=np.stack([rr,-u,f]);return np.r_[Rotation.from_matrix(R@CV).as_rotvec(),-R@c]
def get(q):return Rotation.from_rotvec(q[:3]).as_matrix()@CV,q[3:]
def project(pts,q,f):
 R,t=get(q); m=np.asarray(pts)@R.T+t
 return m[:,:2]*(f/m[:,2,None])+CEN

def hull(x):return cv.convexHull(np.float32(x))[:,0,:].astype(float)
def seg(x,p):
 u=p-np.roll(p,1,axis=0);w=x[:,None,:]-p[None,:,:]; alpha=-np.sum(w*u[None,:,:],axis=2)/np.maximum(.000001,(u*u).sum(1));e=w+np.clip(alpha,0,1)[:,:,None]*u[None,:,:]
 return np.sqrt(np.min((e*e).sum(2),axis=1))
def err_ring(x,q,f,r,z):
 R,t=get(q); cam=-R.T@t; p=(x-CEN)/f;u=np.c_[p,np.ones(len(p))]@R; v=cam+(z-cam[2])/u[:,2,None]*u;return (np.linalg.norm(v[:,:2],axis=1)-r)*f/(v@R.T+t)[:,2]

def sm(v,b):
 w=np.clip(v,0,1); return w*w*(3-2*w)

def fins(n):
 # Thin outboard tip and a more proportioned inboard chord. Same mesh for every camera.
 k=n*math.pi/2;a2=k+math.radians(-1.6 if n==2 else .6)
 shape=[(-7.59,1.935),(-7.49,2.70),(-6.19,2.68),(-5.95,2.56),(-4.43,2.025),(-4.28,1.99)]
 return np.array([[r*math.cos(a2),r*math.sin(a2),z] for z,r in shape])

def update(k,q,f):
 R,t=get(q);c=-R.T@t; v=R.T@np.array([0,0,1.]); u=R.T@np.array([0,-1.,0]);
 return dict(k,position=c.round(6).tolist(),target=(c+10*v).round(6).tolist(),up=u.round(6).tolist(),noseAxisInCamera=(R@np.array([0,0,1])).round(6).tolist(),fovY=math.degrees(2*math.atan(360/f)))

def run(i1,model):
 j=json.loads(Path(i1).read_text()); G=json.loads(Path(model).read_text());
 cap=np.concatenate([np.asarray(G[k])[::4] for k in ('Opened silica nose cap skin','Nose cap perimeter flange')])
 raw=cap.copy();cap_center=np.array([-.04,1.81,.20]);
 trunk=np.concatenate([circ(r,z) for z,r in [(-7.61,1.87),(-7.49,1.98),(-7.2,2.013),(-4.28,2.013),(-3.82,1.95)]])
 sel=np.radians(np.linspace(43,194,90));solar=np.concatenate([np.c_[r*np.cos(sel),r*np.sin(sel),np.full(len(sel),z)] for z,r in [(-7.50,1.983),(-7.22,2.008),(-4.17,2.008),(-4.04,1.987)]])
 s=j['shots']['1']; m=s['measurements'][0];A=np.asarray(m['redSamples']); B=RIM1; feat=np.asarray(list(m['features'].values()));world=np.asarray([j['plateMeters']['featureCenter'][k] for k in m['features']]); q0=pose(s['keys'][0]); f0=s['focalPx']
 def error(x,breakdown=False):
  q=x[:6]; f=f0*x[6]; cap=(raw-cap_center)@Rotation.from_rotvec(x[7:10]).as_matrix().T+cap_center+x[10:13]; st=x[13];
  def lg(z):
   z=z.copy();z[:,2]=-3.88+(z[:,2]+3.88)*st;return z
  fin=np.vstack((fins(1),fins(2)));un=np.r_[seg(DOME,hull(project(cap,q,f))),seg(SOLAR,hull(project(lg(solar),q,f))),seg(TAIL,hull(project(lg(trunk),q,f))),np.min(np.stack([seg(FINS,project(lg(fins(n)),q,f)) for n in (1,2)]),axis=0)];
  pl=np.r_[err_ring(A,q,f,1.25,-.185)*1.32,err_ring(B,q,f,.775,.105),((project(world,q,f)-feat)*.69).flatten()];
  if breakdown:return (np.sqrt(np.mean(pl**2)).round(2),np.sqrt(np.mean(un**2)).round(2))
  return np.r_[pl,un*1.14, (q[:3]-q0[:3])*15,(x[6]-1)*12,x[7:10]*21,x[10:13]*14,(st-1)*31]
 ini=np.r_[q0,1.,[0.]*6,1.]
 lo=np.r_[q0[:3]-.18,q0[3:]-[1,1,11],.82,[-.145]*3,[-.23]*3,.924];hi=np.r_[q0[:3]+.18,q0[3:]+[1,1,11],1.18,[.145]*3,[.23]*3,1.12]
 q=least_squares(error,ini,bounds=(lo,hi),max_nfev=170,loss='soft_l1',f_scale=7,diff_step=.0002).x
 print('Shot 1 contour RMS plate & body (pixel, sparse):',error(ini,True),error(q,True),flush=True)
 print('Shot 1 parameters',q.tolist(),flush=True)
 Rn,tn=get(q[:6]);Ro,to=get(q0); D=Rn@Ro.T; dt=tn-D@to; f=f0*q[6]
 s['focalPx']=float(f)
 for ix,k in enumerate(s['keys']):
  R,t=get(pose(k)); new=D@R; pp=np.r_[Rotation.from_matrix(new@CV).as_rotvec(),D@t+dt];s['keys'][ix]=update(k,pp,f)
 j['round2']={'shot01':{'capRotvec':q[7:10].tolist(),'capTranslate':q[10:13].tolist(),'trunkLengthScale':float(q[13]), 'rmsBefore':error(ini,True),'rmsAfter':error(q,True)}}
 s=j['shots']['4'];fit4=[]
 for k in (s['keys'][0],s['keys'][-1]):
  idx=k['frame'];x=GUIDE4[idx]; v=pose(k); f=s['focalPx']
  def e(q):
   dz,rx,ry,r=q
   t=circ(r,dz)+[rx,ry,0]; return np.r_[seg(x,project(t,v,f)),[rx*29,ry*29,(r-.59)*35,(dz-.39)*17]]
  nr=np.array([.395,0,0,.587]); fit4.append((nr,x,v,f))
 def ef(q):
  dz,rx,ry,r=q;err=[]
  for _,x,v,f in fit4:err.extend(seg(x,project(circ(r,dz)+[rx,ry,0],v,f)))
  return np.r_[err,[rx*35,ry*35,(r-.59)*35,(dz-.39)*22]]
 g=least_squares(ef,[.395,.001,.001,.586],bounds=([.16,-.16,-.16,.47],[.54,.16,.16,.70]),max_nfev=150,loss='soft_l1',f_scale=14).x
 print('Shot 4 guide z, x, y, radius:',g,'RMS',np.sqrt(np.mean(ef([.395,0.,0.,.587])[:-4]**2)),np.sqrt(np.mean(ef(g)[:-4]**2)))
 j['round2']['shot04']={'guide':g.tolist(),'guideRmsBeforePx':float(np.sqrt(np.mean(ef([.395,0.,0.,.587])[:-4]**2))),'guideRmsAfterPx':float(np.sqrt(np.mean(ef(g)[:-4]**2))),'hingeScreenSamples':{str(k):x.tolist() for k,x in HINGE4.items()}}
 return j
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('fit');p.add_argument('geometry');p.add_argument('output');x=p.parse_args(); Path(x.output).write_text(json.dumps(run(x.fit,x.geometry),ensure_ascii=False,indent=1)+'\n')
