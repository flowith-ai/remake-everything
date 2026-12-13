"""Keep only the material image assets that a visible assembly uses."""
import sys,bpy
from pathlib import Path

def clean():
    used=set(); visited=set();
    def visit(o):
        if o in visited:return
        visited.add(o)
        if o.type=='EMPTY' and o.instance_type=='COLLECTION' and o.instance_collection:
            for item in o.instance_collection.all_objects:visit(item)
        if o.type in ('MESH','CURVE'):
            for x in o.material_slots:
                m=x.material
                if m and m.node_tree:
                    used.update(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image)
    for s in bpy.data.scenes:
        for o in s.objects:visit(o)
    allowed={'blue-marble-base.jpg','blue-marble-clouds.jpg'}
    assert {a.name for a in used}==allowed,sorted(a.name for a in used)
    for a in list(bpy.data.images):
        if a not in used:bpy.data.images.remove(a,do_unlink=True)
        elif not a.packed_file:a.pack()
    print('Packed maps:',[(a.name,a.size[:]) for a in used])

if __name__=='__main__':
    clean();q=Path(sys.argv[sys.argv.index('--')+1]).resolve();bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(q),compress=True)
