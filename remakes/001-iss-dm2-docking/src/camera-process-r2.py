#!/usr/bin/env python3
"""Per-camera optical response, applied to the synthetic MP4 only.

The plate's radius/name and the confidence track are numbers. This program
neither opens a reference frame nor replaces any object in the Cycles render.
"""
import argparse, json, math, subprocess, sys
from pathlib import Path
import cv2 as cv
import numpy as np

W,H=1280,720
FPS='60000/1001'
L=4
w,h=W//L,H//L
Y,X=np.ogrid[:h,:w];X=(X.astype(np.float32)+.5)*L;Y=(Y.astype(np.float32)+.5)*L

def smooth(x,a,b):
    z=np.clip((x-a)/(b-a),0,1);return z*z*(3-2*z)

def bloom(a,s):return cv.GaussianBlur(a,(0,0),s,borderType=cv.BORDER_CONSTANT)

def add_axis(uv,xyz):
    return (np.arange(3)[None,:]*0+uv)*xyz

def k_at(sh,i):
    keys=sh['keys']; a,b=keys[0],keys[-1]
    for q,r in zip(keys,keys[1:]):
        if q['frame']<=i<=r['frame']:a,b=q,r;break
    delta=b['frame']-a['frame']; t=np.clip((i-a['frame'])/delta,0,1)
    def lerp(name):return np.array(a[name],np.float32)*(1-t)+np.array(b[name],np.float32)*t
    C=lerp('position');F=lerp('target')-C;F/=np.linalg.norm(F);U=lerp('up');U/=np.linalg.norm(U);R=np.cross(F,U);R/=np.linalg.norm(R);return C,F,U,R

def plane(sh,i,z):
    C,F,U,R=k_at(sh,i); focal=sh['focalPx']; a=(X-640)/focal;b=(360-Y)/focal
    D=[F[j]+a*R[j]+b*U[j] for j in range(3)];t=(z-C[2])/D[2]
    return C[0]+t*D[0],C[1]+t*D[1]

def small(a):return cv.resize(a,(w,h),interpolation=cv.INTER_AREA)
def big(a):return cv.resize(a,(W,H),interpolation=cv.INTER_LINEAR)

def process(RGB,n,f,fit):
    F=RGB.astype(np.float32)/255.
    luma=cv.cvtColor(F,cv.COLOR_RGB2GRAY)
    light=small(luma)
    if n==1:
        f01=f/358.;d=6*f01
        # Flatten the hot dome chroma and retain a little optical scatter on its lower lip.
        cap=np.exp(-(((X-913-d)/183)**6+((Y-233)/126)**6)).astype('float32');bright=smooth(light,.61,.94)*cap
        gleam=big(bloom(bright,2.1))*.031
        F+=gleam[...,None]*np.array([1.,.992,1.006],dtype='float32')
    elif n==2:
        drift=-.0325*f
        hot=(smooth(light,.71,.99)*smooth(Y,285,387)*smooth(X,449,530)).astype('float32')
        # PSF with a narrow core and large wings, fed only by the clipped DG render.
        floor=smooth(f,0,194)*.87+smooth(f,190,420)*.15
        narrow=bloom(hot,2.18)*.262
        medium=bloom(hot,10.4)*(.16+.152*floor)
        skirt=bloom(hot,24.)*(.151+.15*floor)
        wide=bloom(hot,52.)*(.105+.269*floor)
        # White haze over the lower ring plus faint elliptical ghosts in the lens.
        G=lambda mx,my,sx,sy:np.exp(-.5*((X-mx)**2/sx**2+(Y-my)**2/sy**2))
        ghost=(.048*G(942+drift,390,165,11)+.047*G(492+drift,425,42,18)+.011*G(365,225,172,140))*floor
        flare=big(narrow+medium+skirt+wide+ghost)
        target=smooth(X,430,530)*smooth(light,.063,.20)
        upper=(1-smooth(Y,298,527))*.845+.14
        body=big(target*upper)
        F=F*(1+(.63+.18*floor)*body[...,None])+(.027+.023*floor)*body[...,None]
        # Reduce the clipped station jacket at extreme left without touching the black pixels.
        F*=big(1-.48*(1-smooth(X,85,421))*smooth(Y,265,388))[...,None]
        F+=flare[...,None]*np.array([.959,.958,1.07],np.float32)
    elif n==3:
        # Upper range mottling corresponds to the dark/bright break of the station lens.
        # Preserve the physical shadow and taper the bright wing on the right.
        mask=smooth(X,825,977)*(1-smooth(Y,305,375)); F*=big(1-mask*.81)[...,None]
        # Naturally lit plate/hatch scatter is small and restricted to the open half.
        hatch=(np.exp(-.5*((X-(731-f*.052))/86)**2-.5*((Y-351)/74)**2)*smooth(Y,288,329)*smooth(light,.026,.13)).astype('float32')
        F+=big(hatch)[...,None]*np.array([.050,.051,.056],np.float32)
    elif n==4:
        x,y=plane(fit,f,.081);r2=x*x+y*y;r=np.sqrt(r2)
        ax=(-.355*x-.934*y)/np.maximum(.05,r)
        sector=smooth(ax,.52,.936)
        # The photographed lobe tails off toward the final station obstruction.
        fall=.83-.60*smooth(f,140,432)
        halo=np.exp(-.5*((r-.760)/.056)**2).astype('float32')*sector*fall
        glints=smooth(light,.046,.30)
        inside=np.exp(-.5*((r-.530)/.199)**2).astype('float32')*smooth(ax,.23,.82)*(1-smooth(r,.687,.814))
        shine=big((halo*(.48+.92*glints))+.26*inside*glints*fall)
        ratio=smooth(r,.75,.859)
        face=big(ratio*smooth(light,.034,.28))*((.05+.40*smooth(f,0,460)))
        F=(F*np.array([1.019,1.0,.965],np.float32))*(1+face[...,None])
        # Gain acts on the rendered neutral material, so holes remain dark.
        refl=(luma*shine*2.85+.049*shine)
        F+=refl[...,None]*np.array([1.,.980,.951],np.float32)
    return np.clip(F*255+.5,0,255).astype('uint8')

def run(a):
    fit=json.loads(a.fit.read_text())['shots'][str(a.shot)];cap=cv.VideoCapture(str(a.input));cv.setNumThreads(2)
    if not cap.isOpened():raise RuntimeError('Could not decode '+str(a.input))
    if a.preview:
        a.output.mkdir(parents=True,exist_ok=True)
        for f in [int(q) for q in a.preview.split(',')]:
            cap.set(cv.CAP_PROP_POS_FRAMES,f);ok,im=cap.read();assert ok
            f2=process(im[:,:,::-1],a.shot,f,fit);assert cv.imwrite(str(a.output/f'frame-{f:04d}.jpg'),f2[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,96])
        return
    a.output.parent.mkdir(parents=True,exist_ok=True)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-framerate',FPS,'-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','2','-crf','16','-g','60','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(a.output)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        i=0
        while True:
            ok,fr=cap.read()
            if not ok:break
            M=process(fr[:,:,::-1],a.shot,i,fit);p.stdin.write(M.tobytes()); i+=1
        p.stdin.close();err=p.wait();assert err==0,err
    assert i==fit['keys'][-1]['frame']+1,(i,fit['keys'][-1]['frame'])
    print(f'Shot {a.shot}: {i} frames with optical response.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('shot',type=int,choices=(1,2,3,4));p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('--fit',default=Path(__file__).with_name('fit-r2.json'),type=Path);p.add_argument('--preview');run(p.parse_args())
