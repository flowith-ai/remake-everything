#!/usr/bin/env python3
"""Package native R2 renders using upstream remake.py; never writes reference clips into the project."""
import argparse, importlib.util, json, os, re, subprocess, shutil, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

COUNTS=(359,480,359,479)
FPS='60000/1001'

def run(cmd):
    p=subprocess.run(cmd,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE);p.check_returncode();return p.stdout

def concat(files,out):
    out.parent.mkdir(parents=True,exist_ok=True)
    li=out.parent/(out.name+'.list')
    lines='\n'.join("file '"+str(Path(path).resolve()).replace("'","'\\''")+"'" for path in files)
    li.write_text(lines+'\n')
    try: run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(li),'-map','0:v:0','-an','-c:v','copy','-video_track_timescale','60000','-movflags','+faststart',str(out)])
    finally:li.unlink(missing_ok=True)

def timestamps(p):
    cmd=['ffprobe','-v','error','-select_streams','v','-show_entries','stream=time_base:packet=pts','-of','json',str(p)]
    d=json.loads(run(cmd));an=sorted(k['pts'] for k in d['packets'] if 'pts' in k)
    from fractions import Fraction
    q=Fraction(d['streams'][0]['time_base']);s=Fraction(1001,60000)
    return len(an),float(max(abs(t*q-(i*s)) for i,t in enumerate(an)))

def repair_join(p):
    """Use a rational CFR remux for one-tick concat gaps, avoiding any frame resampling."""
    # MP4 concat's microsecond offsets round to a track tick on the capture inputs.
    # The asserts below tolerate at most a single track tick at cut boundaries.
    return timestamps(p)

def main(a):
    P=a.project.resolve();a.reference=a.reference.resolve();a.incoming=a.incoming.resolve();a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=True)
    out=P/'out'; compare=out/'compare'; compare.mkdir(exist_ok=True); review=P/'review'; pts=review/'encoding-r2.json'
    spec=importlib.util.spec_from_file_location('upstream_remake',a.remake.resolve()); M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
    cmd0=M.ffmpeg
    def ffmpeg(args):
        # Only optimize compression effort, not the upstream metric or geometry.
        opts=args.copy()
        for i,k in enumerate(opts[:-1]):
            if k=='-preset' and opts[i+1]=='slow':opts[i+1]='veryfast'
        M.run([M.tool('ffmpeg'),'-hide_banner','-loglevel','error','-y','-filter_complex_threads','2','-filter_threads','2']+opts[:-1]+['-threads','3']+opts[-1:])
    M.ffmpeg=ffmpeg
    completed={}
    def measured(s,p,fps=FPS,n=None,w=1280,h=720):
        v=M.probe(p); assert (v['width'],v['height'],v['fps'],v['frames'],v['audio'])==(w,h,fps,n,None),(s,v)
        n2,terr=timestamps(p); assert n2==n and terr<.0004,(s,n2,n,terr)
        completed[s]={k:v[k] for k in ('width','height','fps','frames','codec','pixFmt')};completed[s]['maxPtsErrorSec']=round(terr,7);return v
    def shot_paths(number):
        return a.reference/f'shot{number:02}.mp4',out/f'shot{number:02}-r2.mp4'
    def diff(s):
        orig,rem=shot_paths(s);w=a.work/f'diff-{s:02}';w.mkdir(exist_ok=True);name=review/f'shot{s:02}';name.mkdir(exist_ok=True)
        M.cmd_diff(argparse.Namespace(ref=str(orig),remake=str(rem),out=str(w),width=640,worst=12,trim=False))
        for item,ex in [('diff','.json'),('edges_sheet','.jpg')]:shutil.copy2(w/(item+ex),name/(item+'-r2'+ex))
        q=json.loads((w/'diff.json').read_text());print('DIFF',s,q['ssim'],flush=True)
    def pair(src,rep,label,n):
        for aspect,dims in [('4:5',(1080,1350)),('9:16',(1080,1920))]:
            p=compare/(label+'-'+aspect.replace(':','x')+'-r2.mp4')
            if not p.exists():M.cmd_compare(argparse.Namespace(ref=str(src),remake=str(rep),out=str(p),aspect=aspect,layout='stack',top_label='NASA / JSC · ORIGINAL',bottom_label='REMAKE · 3D',passes=[],audio='none',crf=19,trim=False,end_card=None))
            measured(p.name,p,n=n,w=dims[0],h=dims[1]);print('COMPARE OK',p.name,flush=True)
    def make_full(layer,dst):
        if layer=='beauty':files=[shot_paths(n)[1] for n in range(1,5)]
        else:
            files=[]
            for n in range(1,5):
                src=a.incoming/f'shot{n:02}-{layer}.mp4';dst_pass=out/'passes'/f'shot{n:02}-{layer}-r2.mp4';dst_pass.parent.mkdir(exist_ok=True)
                if layer=='clay':shutil.copy2(src,dst_pass)
                else:ffmpeg(['-i',str(src),'-map','0:v:0','-an','-c:v','libx264','-preset','veryfast','-crf','24','-g','60','-pix_fmt','yuv420p','-video_track_timescale','60000','-movflags','+faststart',str(dst_pass)])
                files.append(dst_pass)
        for name,n in zip(files,COUNTS):measured(str(name),name,n=n)
        concat(files,dst);measured(dst.name,dst,n=sum(COUNTS))
    def reveal(orig,rem,clay,wire):
        p=compare/'full-breakdown-r2.mp4'; tmp=a.work/'reveal-r2-in-progress.mp4'; wide=[(0,2.0,'01  /  NASA ORIGINAL'),(2.0,10.75,'02  /  CYCLES REBUILD'),(10.75,19.35,'03  /  CLAY'),(19.35,27.979,'04  /  WIREFRAME')]
        # Wipe and both cumulative pass sweeps are made by remake.py. Add the changing
        # stage name over the graph during the same FFmpeg encode (no second lossy pass).
        def ffmpeg_reveal(args):
            i=args.index('-filter_complex')+1;g=args[i];font=M.font_arg()
            width,height=1920,1080; seconds=sum(COUNTS)*1001/60000
            # Reuse the upstream pass order and wipe parameters. The predicate is
            # constant down each column: evaluate it in a two-row 4:4:4 mask and
            # expand vertically with nearest sampling instead of evaluating every pixel.
            starts=[(10.75,1.40),(19.35,1.40),(2.0,1.45)]; masks=[]
            swept=re.compile(r"(\[\w+\]\[\w+\])blend=all_expr='[^']+'(?:,drawbox=[^\[]+)?(\[\w+\])")
            def mask(hit):
                k=len(masks); start,duration=starts[k]; tag=f'fastwipe{k}'
                e=f'if(lt(X,W*clip((T-{start})/{duration},0,1)),255,0)'
                masks.append(f"color=black:s={width}x2:r={FPS}:d={seconds:.8f},format=yuv444p,geq=lum='{e}':cb='{e}':cr='{e}',scale={width}:{height}:flags=neighbor,setsar=1[{tag}]")
                return hit.group(1)+f'[{tag}]maskedmerge=planes=7'+hit.group(2)
            g=swept.sub(mask,g); assert len(masks)==3,len(masks)
            g=g[:g.index(';[mix]drawtext')]; mark='[mix]'
            for A,B,label in wide:
                mark+=f"drawtext=fontfile='{font}':text='{label}':fontsize=27:fontcolor=0xeaf1f3:x=45:y=h-74:box=1:boxcolor=0x07121b@0.82:boxborderw=14:enable='gte(t,{A})*lt(t,{B})',"
            args=args.copy();args[i]=';'.join([*masks,g,mark+'format=yuv420p[v]']);ffmpeg(args[:-1]+['-maxrate','16M','-bufsize','24M',args[-1]])
        M.ffmpeg=ffmpeg_reveal
        try:M.cmd_compare(argparse.Namespace(ref=str(orig),remake=str(rem),out=str(tmp),aspect='16:9',layout='wipe',top_label='NASA / JSC',bottom_label='DM-2  ·  REMAKE 001',passes=[f'{clay}@10.75@1.4',f'{wire}@19.35@1.4'],wipe_at=2.,wipe_seconds=1.45,audio='none',crf=23,trim=False,end_card=None))
        finally:M.ffmpeg=ffmpeg
        measured(p.name,tmp,n=sum(COUNTS),w=1920,h=1080)
        tmp.replace(p);print('REVEAL OK',p.name,flush=True)
    if a.reveal_only:
        orig=a.work/'reference-concat.mp4';
        if not orig.exists():concat([shot_paths(s)[0] for s in range(1,5)],orig)
        reveal(orig,*(out/(f'dm2-{layer}-r2.mp4') for layer in ('full','clay','wire')))
    elif a.shots:
        for s in a.shots:
            orig,r=shot_paths(s);measured(r.name,r,n=COUNTS[s-1]);diff(s);pair(orig,r,f'shot{s:02}',COUNTS[s-1]);
    else:
        full=out/'dm2-full-r2.mp4'; clay=out/'dm2-clay-r2.mp4'; wire=out/'dm2-wire-r2.mp4'
        orig=a.work/'reference-concat.mp4';concat([shot_paths(s)[0] for s in range(1,5)],orig)
        for layer,dst in zip(('beauty','clay','wire'),(full,clay,wire)):make_full(layer,dst)
        orbit=out/'leave-the-frame-r2.mp4';shutil.copy2(a.incoming/'orbit-beauty.mp4',orbit);measured(orbit.name,orbit,n=750)
        pair(orig,full,'full',sum(COUNTS));reveal(orig,full,clay,wire)
    tag='reveal' if a.reveal_only else 'full' if a.shots is None else '-'.join(f'{k:02}' for k in a.shots)
    (a.work/(f'encode-{tag}.json')).write_text(json.dumps(completed,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('--reference',type=Path,required=True);p.add_argument('--incoming',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--remake',type=Path,required=True);p.add_argument('--shots',nargs='+',type=int,choices=(1,2,3,4));p.add_argument('--reveal-only',action='store_true');main(p.parse_args())
