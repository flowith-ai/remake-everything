import { WebGLRenderer, Scene, Color, Vector3, Quaternion, PerspectiveCamera, HemisphereLight, DirectionalLight, ACESFilmicToneMapping, SRGBColorSpace, BufferGeometry, Float32BufferAttribute, Points, PointsMaterial, MathUtils, RingGeometry, Mesh, MeshBasicMaterial, DoubleSide } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { ZERO, LIMITS, PORT_Z, resetFlight, stepFlight, readings } from './flight-r2.js';
const $=id=>document.getElementById(id);
const coarse=matchMedia('(pointer:coarse)').matches;
const q=(x,y,z)=>new Vector3(x,y,z);
const near=q(0,0,.126); const aimSprite=$('aim');
const keys=new Set, touch={trans:[0,0],rot:[0,0],keys:new Set};
let flight=resetFlight(), mode='intro', view=0, chaseSnap=true, loaded=false, lastSignal='', replayTimer=0;
let rootActor, rootAdapter, refCamera, renderer;
const scene=new Scene();scene.background=new Color('#07121b');
const c=new PerspectiveCamera(38,1,.028,350);
const desired=q(0,0,0), look=q(0,0,0), target=q(0,0,0), alignedPoint=q(0,0,0), goalLook=q(0,0,0);
const camQ=new Quaternion();
function initRenderer(){
  renderer=new WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'});
  renderer.outputColorSpace=SRGBColorSpace;renderer.toneMapping=ACESFilmicToneMapping;renderer.toneMappingExposure=1.30;
  renderer.domElement.setAttribute('aria-hidden','true'); $('viewport').appendChild(renderer.domElement);
  renderer.domElement.addEventListener('webglcontextlost',event=>{event.preventDefault();signal('Graphics paused',true,'Reload the page to resume.');});
  scene.add(new HemisphereLight(0xbcdcf0,0x423e35,1.22));
  const sun=new DirectionalLight(0xffeadb,2.52);sun.position.set(-5.3,6.7,-9.6);scene.add(sun);
  const rim=new DirectionalLight(0x9be9ff,.74);rim.position.set(6,2.6,5.4);scene.add(rim);
  const p=[];let seed=21;const rand=()=>{seed=(1664525*seed+1013904223)|0;return (seed>>>0)/4294967296};
  for(let i=0;i<460;i++){const y=rand()*2-1,a=rand()*Math.PI*2,r=210*Math.sqrt(1-y*y);p.push(r*Math.cos(a),210*y,r*Math.sin(a));}
  const geometry=new BufferGeometry();geometry.setAttribute('position',new Float32BufferAttribute(p,3));
  scene.add(new Points(geometry,new PointsMaterial({color:0x9eb7c9,size:.115,transparent:true,opacity:.58,sizeAttenuation:true,depthWrite:false})));
}
function onResize(){if(!renderer)return;const w=innerWidth,h=innerHeight;renderer.setPixelRatio(Math.min(devicePixelRatio,coarse?1.35:1.75));renderer.setSize(w,h,false);c.aspect=w/h;c.updateProjectionMatrix();if(refCamera){refCamera.aspect=w/h;refCamera.updateProjectionMatrix();}}
function setPhase(m){mode=m;document.body.classList.toggle('flight',m==='flight');$('overlay').hidden=m!=='intro'&&m!=='help'&&m!=='win';keys.clear();touch.keys.clear();touch.trans=[0,0];touch.rot=[0,0];}
function openHelp(){
 if(!loaded)return; const prev=mode;setPhase('help');
 $('start').textContent=prev==='flight'?'Resume flight':'Begin approach';$('panel-label').textContent='Docking trainer / 01';$('panel-title').textContent='Flight controls';
 $('panel-text').textContent='Bring offset below 0.29 m and close below 0.23 m/s. Keep the rings parallel and the roll straight. The sensor turns mint when you are lined up.';
 $('keymap').hidden=false;$('inspect').hidden=false;$('start').focus();
}
function initFlight(){flight=resetFlight();view=0;updateViewButton();setPhase('flight');chaseSnap=true;replayTimer=0;}
function updateViewButton(){$('view').setAttribute('aria-pressed',String(view===1));$('view').textContent=view===0?'View': 'Tracking';}
function switchView(){if(mode!=='flight')return;view=(view+1)%2;updateViewButton();}
function inspect(){if(!loaded)return;setPhase('inspect');chaseSnap=true;}
function showWin(){
 setPhase('win');$('panel-label').textContent='Approach complete';$('panel-title').textContent='Soft capture.';
 $('panel-text').textContent='The guides have closed around the port. Dragon is centered and held by the soft capture system.';
 $('keymap').hidden=true;$('inspect').hidden=false;$('start').textContent='Fly again';$('start').focus();
}
function signal(text,warn=false,sub=''){
 const s=$('signal');if(lastSignal!==text){s.textContent=text;lastSignal=text;}s.classList.toggle('warn',warn);$('instruction').textContent=sub;
}
$('start').onclick=()=>{if(mode==='help'){setPhase('flight');chaseSnap=true;}else initFlight();};
$('inspect').onclick=inspect;$('reset').onclick=()=>{if(loaded)initFlight()};$('help').onclick=openHelp;$('view').onclick=switchView;
const flightCodes=new Set(['KeyW','KeyS','KeyA','KeyD','KeyR','KeyF','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','KeyQ','KeyE','Space','KeyC','KeyX']);
addEventListener('keydown',e=>{
 if(e.code==='Escape'){if(mode==='inspect'||mode==='flight')openHelp();else if(mode==='help'){setPhase('flight');chaseSnap=true;}return;}
 if(mode!=='flight'||!flightCodes.has(e.code))return;
 e.preventDefault(); if(e.code==='KeyX'&&!e.repeat)initFlight(); else if(e.code==='KeyC'&&!e.repeat)switchView(); else keys.add(e.code);
});
addEventListener('keyup',e=>keys.delete(e.code));addEventListener('blur',()=>{keys.clear();touch.keys.clear();touch.trans=[0,0];touch.rot=[0,0];});
function stick(id, field){const el=$(id);let active=null;
 function pos(e){const r=el.getBoundingClientRect();const lim=r.width*.335;let x=(e.clientX-r.left-r.width/2)/lim,y=(e.clientY-r.top-r.height/2)/lim;const d=Math.max(1,Math.hypot(x,y));x/=d;y/=d;
  el.style.setProperty('--dx',`${x*lim}px`);el.style.setProperty('--dy',`${y*lim}px`);touch[field]=[Math.abs(x)<.075?0:x,Math.abs(y)<.075?0:y];e.preventDefault();}
 el.onpointerdown=e=>{if(active!==null)return;active=e.pointerId;el.setPointerCapture(active);pos(e);};
 el.onpointermove=e=>{if(active===e.pointerId)pos(e)};
 el.onpointercancel=el.onlostpointercapture=el.onpointerup=e=>{if(active!==e.pointerId)return;active=null;el.style.setProperty('--dx','0px');el.style.setProperty('--dy','0px');touch[field]=[0,0]};
}
stick('translate','trans');stick('rotate','rot');
for(const id of ['advance','reverse','brake','rollL','rollR']){
 const b=$(id);b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);e.preventDefault();touch.keys.add(id);b.classList.add('down');};
 b.onlostpointercapture=b.onpointerup=b.onpointercancel=e=>{touch.keys.delete(id);b.classList.remove('down')};
}
function input(){
 const d=(a,b)=>Number(keys.has(a))-Number(keys.has(b)); const t=(a,b)=>Number(touch.keys.has(a))-Number(touch.keys.has(b)); const clamp=v=>MathUtils.clamp(v,-1,1);
 return {x:clamp(d('KeyD','KeyA')+touch.trans[0]),y:clamp(d('KeyR','KeyF')-touch.trans[1]),z:clamp(d('KeyW','KeyS')+t('advance','reverse')),
 yaw:clamp(d('ArrowRight','ArrowLeft')+touch.rot[0]),pitch:clamp(d('ArrowDown','ArrowUp')+touch.rot[1]),roll:clamp(d('KeyE','KeyQ')+t('rollR','rollL')),brake:keys.has('Space')||touch.keys.has('brake')};
}
function spatial(dt){
  const viewing=mode==='intro'||mode==='inspect'||(mode==='help'&&flight.p.z < -8.55);
  if(viewing&&refCamera){rootActor.position.set(0,0,0);rootActor.quaternion.identity();renderer.render(scene,refCamera);aimSprite.style.opacity=0;return;}
  rootActor.position.copy(flight.p);rootActor.quaternion.setFromEuler(flight.e);
  const d=readings(flight).gap;
  if(view===0){
    const nearPort=1-MathUtils.smoothstep(d,.6,6.);
    desired.set(flight.p.x-3.85+.22*nearPort,flight.p.y+2.35+.59*nearPort,flight.p.z-10.2+1.68*nearPort);
    goalLook.set(.32*flight.p.x,.25*flight.p.y,-2.0-d*.47);
  } else {
    desired.set(-1.26+flight.p.x*.39,1.39+flight.p.y*.35,flight.p.z-4.1);
    goalLook.set(flight.p.x*.03,flight.p.y*.03,.02);
  }
  if(chaseSnap){c.position.copy(desired);look.copy(goalLook);chaseSnap=false;}
  const e=1-Math.exp(-dt*5.1);c.position.lerp(desired,e);look.lerp(goalLook,e);c.lookAt(look);c.updateMatrixWorld();
  renderer.render(scene,c);
  if(mode==='flight'){
    alignedPoint.copy(near).project(c);const visible=Math.abs(alignedPoint.x)<.95&&Math.abs(alignedPoint.y)<.94&&alignedPoint.z<=1;
    aimSprite.style.opacity=visible?'1':'0';aimSprite.style.left=`${50*(1+alignedPoint.x)}%`;aimSprite.style.top=`${50*(1-alignedPoint.y)}%`;
  }else aimSprite.style.opacity=0;
}
function display(){
 const r=readings(flight);const label=(id,value,unit)=>{ $(id).innerHTML=`${value}<span>${unit}</span>`;};
 label('distance',r.gap.toFixed(2),'m');label('speed',(r.speed>=0?'+':'−')+Math.abs(r.speed).toFixed(2),'m/s');label('offset',r.off.toFixed(2),'m');
 $('speed-box').classList.toggle('warn',r.speed>LIMITS.speed&&r.gap<2.1);$('offset-box').classList.toggle('ok',r.off<LIMITS.lateral);
 aimSprite.classList.toggle('warn',!r.aligned);aimSprite.classList.toggle('lock',r.aligned&&r.slow);
 document.body.dataset.phase=flight.phase;document.body.dataset.mode=mode;
 if(mode==='inspect'){signal('Station view',false,'Reset to start a new approach.');return;}
 if(mode==='intro'){signal('Approach trainer ready');return;}
 if(flight.phase==='docked'){signal('Soft capture confirmed');return;}
 if(flight.phase==='capture'){signal('Soft capture in progress',false,'Hold input while the guides center Dragon.');return;}
 if(flight.alertTime>0){signal(flight.alert,true,'Back away, make a small correction, and try again.');return;}
 if(r.off>LIMITS.lateral)signal('Center the rings',false,r.gap<2.5?'Brake, then translate toward the port.':(coarse?'Use the left stick to translate.':'Translate with A / D and R / F.'));
 else if(!r.aligned)signal('Align attitude',false,coarse?'Use the right stick and roll buttons.':'Use arrows for yaw and pitch, Q / E for roll.');
 else if(r.speed>LIMITS.speed&&r.gap<2.6)signal('Reduce closing speed',true,'Brake below 0.23 m/s before crossing the port.');
 else signal('On the docking axis',false,r.gap<2.1?'Ease forward. Keep the rings parallel.':'Approach and slow down near the port.');
}
function setLoaded(g){
 rootActor=g.scene.getObjectByName('actor_crew_dragon_r2');rootAdapter=g.scene.getObjectByName('set_iss_PMA_r2');
 if(!rootActor||!rootAdapter)throw new Error('Named docking assemblies missing from GLB.');
 refCamera=g.cameras[0];scene.add(g.scene);
 // Give the port subtle visual feedback independent of the screen-space readings.
 const qgeo=new RingGeometry(.718,.728,90);const qm=new MeshBasicMaterial({color:0x86dfcb,transparent:true,opacity:.43,side:DoubleSide,depthWrite:false});const ring=new Mesh(qgeo,qm);ring.position.z=.145;scene.add(ring);
 loaded=true;onResize();$('start').removeAttribute('disabled');$('start').textContent='Begin approach';$('keymap').hidden=coarse;
 $('panel-text').textContent=coarse?'Guide Dragon with the two sticks and the approach buttons. Align the rings and brake before contact.':$('panel-text').textContent;
 let prev=performance.now();
 renderer.setAnimationLoop(now=>{
   const dt=Math.min(.040,Math.max(0,(now-prev)/1000));prev=now;
   if(mode==='flight'){
     stepFlight(flight,input(),dt);
     if(flight.phase==='docked'){replayTimer+=dt;if(replayTimer>.64)showWin();}
   }
   spatial(dt);display();
   qm.opacity=mode==='flight'?(readings(flight).aligned?.72:.35):0;
 });
}
async function boot(){
 try{
   initRenderer();await MeshoptDecoder.ready;
   const data=$('model-data');const src=Uint8Array.from(atob(data.textContent.trim()),x=>x.charCodeAt(0));data.remove();
   const glb=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(src.buffer,'');
   setLoaded(glb);
 }catch(err){console.error(err);$('panel-label').textContent='Graphics unavailable';$('panel-title').textContent='Can’t start this view';$('panel-text').textContent='Open this file in a current browser with WebGL enabled. The scene and controls are included in the file.';$('start').textContent='Reload the page';$('start').disabled=true;$('keymap').hidden=true;$('inspect').hidden=true;}
}
addEventListener('resize',onResize,{passive:true});boot();
