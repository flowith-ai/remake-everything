"""Download the public NASA data used for the continuous orbit only."""
import argparse, hashlib, subprocess
from pathlib import Path
from PIL import Image
NASA='https://assets.science.nasa.gov/content/dam/science/'
FILES={
 'blue-marble-base.jpg': ('esd/eo/images/bmng/bmng-base/july/world.200407.3x5400x2700.jpg','f55226d46d27e05511f2118dc6aa24f5dbf9b6b2cddc87cc6e0e7dd067c00b11'),
 'clouds.tif': ('esd/eo/content-feature/bluemarble/images/cloud_combined_2048.tif','cf8624a20779435f70d32372f0ab0c43f2c781e527c1f902c6b3c894d2e0455c'),
 'iss-nasa-current.glb': ('psd/solar/2023/09/i/ISS_stationary.glb','26dba905b4b7555edbcb0c5f5a61b5c18659f5166076ab27dbb0e64025759fca'),
}
p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
for name,(rel,sha) in FILES.items():
  q=a.out/name
  if not q.exists():subprocess.run(['curl','-fL','--retry','1',NASA+rel,'-o',str(q)],check=True)
  with q.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha,q
with Image.open(a.out/'clouds.tif') as im:im.convert('L').save(a.out/'blue-marble-clouds.jpg',quality=96)
