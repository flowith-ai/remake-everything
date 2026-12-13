#!/usr/bin/env python3
"""Verify decoded frame counts, rational frame rate, and PTS continuity."""
import argparse, concurrent.futures, hashlib, json, re, subprocess
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile

p=argparse.ArgumentParser(); p.add_argument('project',type=Path); p.add_argument('--write',type=Path); a=p.parse_args(); root=a.project
spec={}; counts=[359,480,359,479]; fps=Fraction(60000,1001)
for i,n in enumerate(counts,1):
    shot=f'shot{i:02}'; spec[f'out/{shot}-r2.mp4']=(1280,720,n)
    for l in ('clay','wire'):spec[f'out/passes/{shot}-{l}-r2.mp4']=(1280,720,n)
    for l,h in [('4x5',1350),('9x16',1920)]:spec[f'out/compare/{shot}-{l}-r2.mp4']=(1080,h,n)
for l in ('full','clay','wire'):spec[f'out/dm2-{l}-r2.mp4']=(1280,720,1677)
for l,h in [('4x5',1350),('9x16',1920)]:spec[f'out/compare/full-{l}-r2.mp4']=(1080,h,1677)
spec.update({'out/compare/full-breakdown-r2.mp4':(1920,1080,1677),'out/leave-the-frame-r2.mp4':(1280,720,750)})

def run(args):
    r=subprocess.run(args,capture_output=True,text=True,check=True)
    if r.stderr.strip():raise RuntimeError(r.stderr.strip()[:400])
    return json.loads(r.stdout)

def video(item):
    rel,(w,h,n)=item; f=root/rel
    d=run(['ffprobe','-v','error','-threads','2','-count_frames','-show_entries','stream=codec_type,codec_name,pix_fmt,width,height,r_frame_rate,avg_frame_rate,nb_read_frames,time_base','-of','json',str(f)])['streams']
    assert len(d)==1 and d[0]['codec_type']=='video', (f,d)
    d=d[0];assert (d['width'],d['height'],int(d['nb_read_frames']),Fraction(d['r_frame_rate']),d['codec_name'],d['pix_fmt'])==(w,h,n,fps,'h264','yuv420p'), (f,d)
    pts=run(['ffprobe','-v','error','-show_entries','packet=pts','-select_streams','v:0','-of','json',str(f)])['packets']; q=Fraction(d['time_base']); ts=sorted(o['pts'] for o in pts);err=max(abs(i/fps-t*q) for i,t in enumerate(ts));assert len(ts)==n and err<=Fraction(1,2000),(f,len(ts),err)
    with f.open('rb') as b: S=hashlib.file_digest(b,'sha256').hexdigest()
    print(rel,n,'frames, PTS max error',float(err),flush=True)
    return (rel,dict(width=w,height=h,decodedFrames=n,fps=str(fps),maxPtsErrorSec=float(err),audio=False,sha256=S))

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex: clips=dict(ex.map(video,spec.items()))
for o in root.rglob('*.md'):
    if not o.stem.endswith('-r2'):continue
    for link in re.findall(r'\]\(([^)]+)\)',o.read_text()):
        if not link.startswith(('#','https://','http://')):assert (o.parent/link).exists(),(o,link)
with ZipFile(root/'play'/'soft-capture-r2.zip') as z:
    assert sorted(z.namelist())==['index.html','scene.glb']
    assert z.read('index.html')==(root/'play'/'index-r2.html').read_bytes()
    assert z.read('scene.glb')==(root/'scene'/'scene-r2.glb').read_bytes()
for i,n in enumerate(counts,1):
    f=root/'review'/f'shot{i:02}'/'diff-r2.json';record=json.loads(f.read_text());assert record['comparedFrames']==n and record['reference']==record['remake'],f
if a.write:a.write.write_text(json.dumps({'ffprobe':subprocess.check_output(['ffprobe','-version'],text=True).splitlines()[0],'videos':clips},indent=2)+'\n')
print('All 27 films checked, plus diagnostics, review links, and portable game package.')
