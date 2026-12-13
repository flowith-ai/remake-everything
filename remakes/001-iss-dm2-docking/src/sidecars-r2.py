"""Y-up camera and frame facts for the review pack. Fits contain no source pixels."""
import argparse, copy, hashlib, json, math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('stage',type=Path);p.add_argument('r1',type=Path);p.add_argument('refs',type=Path);a=p.parse_args()
fit=json.loads((a.stage/'src/fit-r2.json').read_text());r1=json.loads((a.r1/'scene/timeline.json').read_text());
v=r1.copy();cameras={};z0=0
for o,(s,n) in zip(v['shots'],enumerate(['01','02','03','04'],1)):
    o['fullFrames']=[z0,z0+o['frames']-1];z0+=o['frames']
    r=fit['shots'][str(s)];b=copy.deepcopy(r['keys']);cameras['cam_ref' if s==1 else 'cam_ref_'+n]=b
    with (a.refs/o['file']).open('rb') as f:assert o['sha256']==hashlib.file_digest(f,'sha256').hexdigest(),o['file']
    o['render']=f'out/shot{n}-r2.mp4';o['passes']={l:f'out/passes/shot{n}-{l}-r2.mp4' for l in ('clay','wire')}
v['fullFrames']=z0;v['fullSeconds']=z0*1001/60000;v['orbit']={'frames':750,'seconds':750*1001/60000,'render':'out/leave-the-frame-r2.mp4','camera':'cam_leave_frame','timing':'Single 175° fly-around after a pullback from the final estimated Shot 04 camera pose.'}
v['reveal']={'aspect':'16:9','wipesSec':[[2.,1.45,'original to rebuild'],[10.75,1.40,'rebuild to clay'],[19.35,1.40,'clay to wireframe']]}
cs={'fps':'60000/1001','units':'metres','upAxis':'+Y','forwardAxis':'+Z docking axis','note':'The numbered cameras are expressed in Dragon space; in the Blender shot scenes the inverse pose drives Dragon relative to a fixed mount. Both geometry passes use exactly those animated frames. cam_leave_frame is in the Leave the frame scene, separate from the recorded shots.','cameras':cameras}
for n,j in [('cameras',cs),('timeline',v)]: (a.stage/'scene'/f'{n}-r2.json').write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
