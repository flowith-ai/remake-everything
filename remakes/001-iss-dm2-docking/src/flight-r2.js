import {Vector3, Euler, Quaternion, MathUtils} from 'three';
const {clamp,degToRad} = MathUtils;
export const PORT_Z=.085;
export const CAPTURE_GAP=.19;
export const LIMITS={speed:.23,lateral:.29,tilt:6,roll:9};
export const ZERO=Object.freeze({x:0,y:0,z:0,pitch:0,yaw:0,roll:0,brake:false});
export function resetFlight(){return {p:new Vector3(1.05,-.56,-8.6),v:new Vector3(0,0,.024),e:new Euler(degToRad(-3),degToRad(7),degToRad(-5),'YXZ'),w:new Vector3,phase:'flight',settle:0,contact:0,alert:'',alertTime:0};}
export function readings(s){
  const angle=Math.PI/180;
  const tilt=Math.acos(clamp(Math.cos(s.e.x)*Math.cos(s.e.y),-1,1))/angle;
  const roll=Math.abs(s.e.z)/angle;
  const off=Math.hypot(s.p.x,s.p.y);
  return {gap:Math.max(PORT_Z-s.p.z,0),speed:s.v.z,off,tilt,roll,aligned:off<=LIMITS.lateral&&tilt<=LIMITS.tilt&&roll<=LIMITS.roll,slow:s.v.z<=LIMITS.speed&&s.v.z>=0};
}
export function stepFlight(s,input,dt){
  if(s.phase==='docked')return;
  dt=Math.min(.045,Math.max(0,dt));
  if(s.phase==='capture'){
    s.settle=Math.min(1,s.settle+dt/1.53);
    const u=s.settle*s.settle*(3-2*s.settle);
    s.p.lerpVectors(s.from,new Vector3(0,0,PORT_Z),u);
    s.e.set(s.angles.x*(1-u),s.angles.y*(1-u),s.angles.z*(1-u),'YXZ');
    s.v.set(0,0,0);
    if(s.settle===1)s.phase='docked';
    return;
  }
  const {x,y,z,pitch,yaw,roll,brake}=input;
  s.alertTime=Math.max(0,s.alertTime-dt);
  const close=readings(s);
  const slowCorr=close.gap<2.2;
  const accel=slowCorr?.44:.97;
  s.v.x=clamp(s.v.x+x*(slowCorr?.41:.66)*dt,-.60,.60);
  s.v.y=clamp(s.v.y+y*(slowCorr?.41:.66)*dt,-.60,.60);
  s.v.z=clamp(s.v.z+z*accel*dt,-1.15,slowCorr?.62:1.55);
  s.v.x*=Math.exp(-dt*(brake?7:Math.abs(x)<.01?1.95:.42));
  s.v.y*=Math.exp(-dt*(brake?7:Math.abs(y)<.01?1.95:.42));
  s.v.z*=Math.exp(-dt*(brake?5.0:Math.abs(z)<.01?.88:.245));
  s.w.x+=(pitch*.55-s.w.x)*Math.min(1,dt*6.4);
  s.w.y+=(yaw*.58-s.w.y)*Math.min(1,dt*6.4);
  s.w.z+=(roll*.56-s.w.z)*Math.min(1,dt*6.4);
  if(brake)s.w.multiplyScalar(Math.exp(-4.3*dt));
  s.e.x=clamp(s.e.x+s.w.x*dt,-.49,.49);
  s.e.y=clamp(s.e.y+s.w.y*dt,-.56,.56);
  s.e.z=clamp(s.e.z+s.w.z*dt,-.84,.84);
  const priorZ=s.p.z;
  s.p.addScaledVector(s.v,dt);
  if(s.p.z< -30){s.p.z=-30;s.v.z=Math.max(0,s.v.z)}
  for(const a of ['x','y'])if(Math.abs(s.p[a])>4.5){s.p[a]=Math.sign(s.p[a])*4.5;s.v[a]=0}
  if(s.p.z>=PORT_Z-CAPTURE_GAP&&priorZ<PORT_Z-CAPTURE_GAP){
    const q=readings(s);
    if(q.aligned&&q.slow&&Math.hypot(s.v.x,s.v.y)<.22){s.phase='capture';s.settle=0;s.from=s.p.clone();s.angles=s.e.clone();s.v.set(0,0,0);}
    else{ s.contact++; s.p.z=PORT_Z-CAPTURE_GAP-.045; s.v.z=-.42; s.alert=q.aligned?'Approach too fast':'Contact outside alignment';s.alertTime=2.3; }
  }
}
