"""Export the docking scene (unmarked assets, Y-up, +Z docking approach)."""
import argparse,sys,bpy,math
from pathlib import Path
from mathutils import Matrix,Vector
p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);M=Matrix.Rotation(math.pi/2,4,'X')
source=bpy.data.scenes['Study · Lit'];s=bpy.data.scenes.new('Docking flight trainer');bpy.context.window.scene=s
for row in source.objects:
 if row.type!='EMPTY' or row.instance_type!='COLLECTION': continue
 name=row.name.split('.')[0]; root=bpy.data.objects.new(row.name.split('.')[0]+'_r2',None);s.collection.objects.link(root)
 root.matrix_world=M if 'actor' in name else M@Matrix.Translation((0,0,.266))@Matrix.Rotation(math.pi,4,'Y')
 # Join composite parts by material in the optimizer; keep named modelling parts here.
 for original in row.instance_collection.all_objects:
  if original.type not in ('MESH','CURVE'):continue
  ob=original.copy();s.collection.objects.link(ob);ob.parent=root;ob.matrix_basis=original.matrix_local.copy()
  if any(k in original.name for k in ('foil pleats','Earth', 'Harmony forward insulation')):
   m=ob.modifiers.new('Game mesh / neutral detail','DECIMATE');m.ratio=.38
shot=bpy.data.scenes['Shot 04']; cam=shot.camera.copy();cam.data=shot.camera.data.copy();s.collection.objects.link(cam);cam.name='cam_ref_04';cam.matrix_world=shot.camera.matrix_world.copy()
a.out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(a.out),export_format='GLB',use_active_scene=True,export_yup=True,export_cameras=True,export_lights=False,export_animations=False,export_apply=True)
