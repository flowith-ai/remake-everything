#!/usr/bin/env python3
"""DM-2 R1. Blender/Cycles procedural reconstruction. No source images are loaded.
Local design axes: +Y up, +Z dockward, metres. Trees are rotated into Blender Z-up.
"""
import argparse,json,math,sys,random,os,time,itertools
from pathlib import Path
import bpy
from mathutils import Vector,Matrix,Quaternion
from math import cos,sin,pi,radians,sqrt

HERE=Path(__file__).resolve().parent
FIT=json.loads((HERE/'fit-r2.json').read_text())
TAU=2*pi; RNG=random.Random(592130); LAYER=None; MAT={}
M=Matrix.Rotation(pi/2,4,'X'); m3=M.to_3x3()
V=Vector
COLLECTIONS={}; KEEP=[]; DETAILS=FIT['round2']

def v(*q):return V(q)
def rxy(r,a,z):return (r*cos(a),r*sin(a),z)
def mv(p):return m3@V(p)
def srgb(x):return ((x+.055)/1.055)**2.4 if x>.04045 else x/12.92

def collection(name):
    global LAYER
    LAYER=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(LAYER); COLLECTIONS[name]=LAYER; return LAYER

def shade(ob,mat,smooth=False):
    if mat: ob.data.materials.append(MAT[mat] if isinstance(mat,str) else mat)
    if smooth and ob.type=='MESH':
        for p in ob.data.polygons:p.use_smooth=True
    return ob

def mesh(name,verts,faces,mat=None,smooth=False,fix=True):
    d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(name,d);LAYER.objects.link(o)
    if fix:
        import bmesh
        b=bmesh.new();b.from_mesh(d);bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);b.to_mesh(d);b.free()
    return shade(o,mat,smooth)

def attach(o):
    for c in list(o.users_collection):c.objects.unlink(o)
    LAYER.objects.link(o);return o

def bevel(o,w=.008,seg=2,weighted=False):
    if w:
        d=o.modifiers.new('Edge radius','BEVEL');d.width=w;d.segments=seg;d.limit_method='ANGLE'
    if weighted:
        n=o.modifiers.new('Face normals','WEIGHTED_NORMAL');n.keep_sharp=True;n.weight=50
    return o

def box(n,p,dim,mat,b=.012,rot=None):
    x,y,z=[q/2 for q in dim];verts=[(i*x,j*y,k*z) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    o=mesh(n,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,fix=False);o.location=p
    if rot is not None:o.rotation_euler=rot
    if b:bevel(o,b,2,True)
    return o

def orient(o,axis):o.rotation_mode='QUATERNION';o.rotation_quaternion=V(axis).to_track_quat('Z','Y'); return o

def lathe(n,profile,mat,segs=128,closed=False,smooth=True,p=(0,0,0),axis=None,span=None,fac=None):
    lo,hi=span or (0,TAU); count=segs+int(bool(span)); verts=[]
    for z,r in profile:
        for i in range(count):
            a=lo+(hi-lo)*i/segs; rr=r*(fac(z,a) if fac else 1.)
            verts.append(rxy(rr,a,z))
    fs=[]
    for j in range(len(profile)-1+int(closed)):
        k=(j+1)%len(profile)
        for i in range(segs):
            a=j*count+i;b=j*count+(i+1)%count;c=k*count+(i+1)%count;d=k*count+i;fs.append((a,b,c,d))
    if span and closed:
        fs.extend([tuple(range(0,len(verts),count)),tuple(range(count-1,len(verts),count))])
    o=mesh(n,verts,fs,mat,smooth);o.location=p
    if axis is not None:orient(o,axis)
    return o

def cyl(n,p,r,depth,mat,axis=None,edges=48,b=.005):
    d=depth/2
    profile=[(-d,.0005),(-d,r),(-d+b,r+b*.01),(d-b,r+b*.01),(d,r),(d,.0005)] if b else [(-d,.0005),(-d,r),(d,r),(d,.0005)]
    o=lathe(n,profile,mat,edges,True,b!=0,p,axis)
    if b:
        # preserve normals of the flat caps and direct specular on the beveled barrel
        for f in o.data.polygons:
            if f.index<edges or f.index>=edges*(len(profile)-2): f.use_smooth=False
    return o

def rod(n,a,b,rad,mat,edges=12):
    a,b=V(a),V(b);return cyl(n,(a+b)*.5,rad,(b-a).length,mat,b-a,edges,min(.003,rad*.18))

def bead(n,r,z,t,mat,span=None,segs=160,p=(0,0,0),axis=None):
    return lathe(n,[(z+t*sin(i*TAU/10),r+t*cos(i*TAU/10)) for i in range(10)],mat,segs,True,True,p,axis,span)

def tube(n,pts,r,mat,res=2):
    c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=res;c.use_fill_caps=True
    sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,xyz in zip(sp.points,pts):p.co=(*xyz,1.)
    o=bpy.data.objects.new(n,c);LAYER.objects.link(o);shade(o,mat);return o

def booldiff(target,cut):
    m=target.modifiers.new('Recess machining','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=cut
    bpy.context.view_layer.objects.active=target
    bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(cut,do_unlink=True)

def poly_puck(n,points,depth,mat,rad=.009):
    N=len(points);vs=[tuple(p) for p in points]+[(p[0],p[1],p[2]+depth) for p in points]
    return bevel(mesh(n,vs,[tuple(range(N)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)],mat),rad,2,True)

def material(n,col,rough=.4,metal=0.,variants=None,scale=7,bump=0.,coat=0.,em=0.):
    m=bpy.data.materials.new(n);m.use_nodes=True; m.diffuse_color=(*col,1.);MAT[n]=m
    nt=m.node_tree; N=nt.nodes; L=nt.links; bs=N.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*col,1.);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal;bs.inputs['Coat Weight'].default_value=coat
    bs.inputs['Specular IOR Level'].default_value=.42
    if em:bs.inputs['Emission Color'].default_value=(*col,1);bs.inputs['Emission Strength'].default_value=em
    if variants or bump:
        tex=N.new('ShaderNodeTexCoord'); tex.label='Meter-scale local coordinates'
    if variants:
        no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=2.6;L.new(tex.outputs['Object'],no.inputs['Vector'])
        ramp=N.new('ShaderNodeValToRGB'); L.new(no.outputs['Fac'],ramp.inputs[0]);L.new(ramp.outputs[0],bs.inputs['Base Color'])
        for i,(t,c) in enumerate(variants):
            point=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(t)
            point.position=t;point.color=(*c,1.)
        mp=N.new('ShaderNodeMapRange');mp.inputs[3].default_value=rough*.83;mp.inputs[4].default_value=min(1,rough*1.17);L.new(no.outputs['Fac'],mp.inputs[0]);L.new(mp.outputs[0],bs.inputs['Roughness'])
    if bump:
        nn=N.new('ShaderNodeTexNoise');nn.inputs['Scale'].default_value=94 if n!='MLI foil' else 114;nn.inputs['Detail'].default_value=2.;L.new(tex.outputs['Object'],nn.inputs['Vector'])
        bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.26;bp.inputs['Distance'].default_value=bump;L.new(nn.outputs['Fac'],bp.inputs['Height']);L.new(bp.outputs['Normal'],bs.inputs['Normal'])
    return m

def material_library():
    material('PICA-X tiles',(.067,.065,.06),.77,variants=[(.19,(.023,.024,.021)),(.81,(.155,.145,.13))],scale=16,bump=.009)
    material('Dragon silica',(.64,.65,.66),.38,variants=[(.18,(.53,.534,.543)),(.85,(.70,.703,.709)),(.49,(.642,.648,.655))],scale=9,bump=.00095)
    material('Nose ceramic',(.72,.725,.731),.34,variants=[(.12,(.61,.614,.622)),(.83,(.79,.792,.789)),(.46,(.71,.719,.725))],scale=11,bump=.00065)
    material('Upper lozenge',(.54,.55,.55),.42,variants=[(.1,(.32,.34,.365)),(.9,(.68,.69,.697))],scale=7,bump=.002)
    material('Warm seam',(.22,.218,.209),.54,variants=[(.15,(.055,.048,.042)),(.86,(.31,.30,.28))],scale=18)
    material('Pale seam',(.56,.574,.583),.53)
    material('Trunk light',(.65,.65,.67),.50,variants=[(.15,(.44,.452,.475)),(.9,(.72,.73,.76))],scale=6,bump=.0013)
    material('Carbon graphite',(.022,.024,.03),.46,variants=[(.16,(.007,.009,.011)),(.81,(.049,.052,.065))],scale=12,bump=.0025)
    material('Composite rim',(.014,.016,.019),.395,.16,bump=.002)
    material('Socket black',(.00045,.00055,.00066),.83)
    material('Red-orange outer seal',(.285,.025,.012),.45,variants=[(.13,(.075,.008,.003)),(.94,(.52,.066,.026)),(.47,(.356,.028,.011))],scale=27,bump=.003)
    material('Copper gasket',(.29,.074,.032),.27,.48,variants=[(.16,(.087,.02,.009)),(.9,(.58,.228,.11))],scale=29,bump=.002)
    material('Crown anodized',(.34,.355,.38),.29,.69,variants=[(.13,(.16,.17,.184)),(.83,(.63,.655,.69))],scale=18,bump=.0023)
    material('Machined aluminium',(.59,.612,.635),.22,.80,variants=[(.10,(.325,.34,.355)),(.87,(.84,.852,.87))],scale=34,bump=.001)
    material('Polished bevel',(.72,.74,.78),.17,.87,bump=.0008)
    material('Dull steel',(.17,.18,.197),.35,.72,variants=[(.14,(.075,.076,.08)),(.88,(.34,.366,.4))],scale=17,bump=.002)
    material('Lock grey',(.075,.082,.095),.374,.46,variants=[(.12,(.022,.024,.031)),(.83,(.18,.194,.214))],scale=22,bump=.002)
    material('Hatch paint',(.49,.50,.51),.47,variants=[(.12,(.27,.28,.30)),(.82,(.61,.63,.66))],scale=28,bump=.002)
    material('Hinge blue steel',(.11,.192,.255),.305,.61,variants=[(.18,(.033,.050,.066)),(.86,(.22,.303,.355))],scale=5,bump=.0012)
    material('RCS ceramic',(.31,.315,.308),.45,.25,bump=.0023)
    material('Small bushing',(.36,.29,.16),.35,.70,bump=.0008)
    material('Yellow kapton',(.68,.415,.027),.33,.42,variants=[(.12,(.24,.086,.004)),(.9,(.85,.58,.055))],scale=22,bump=.0017)
    material('Gold insulation',(.60,.31,.050),.27,.68,variants=[(.14,(.23,.076,.003)),(.90,(.84,.52,.11))],scale=17,bump=.0016)
    foil=material('MLI foil',(.78,.80,.83),.206,.96,variants=[(.10,(.29,.32,.37)),(.90,(.86,.90,.96))],scale=15,bump=.0016)
    bs=foil.node_tree.nodes.get('Principled BSDF');bs.inputs['Anisotropic'].default_value=.59
    # Continuous microheight, stretched along the cylindrical quilt seam.
    tex=foil.node_tree.nodes.new('ShaderNodeTexCoord'); shape=foil.node_tree.nodes.new('ShaderNodeVectorMath');shape.operation='MULTIPLY';shape.inputs[1].default_value=(1,1,1.9)
    no=foil.node_tree.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=102;no.inputs['Detail'].default_value=3.0;no.inputs['Roughness'].default_value=.64;no.inputs['Distortion'].default_value=.37
    bp=foil.node_tree.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.38;bp.inputs['Distance'].default_value=.0029
    for a,b in [(tex.outputs['Object'],shape.inputs[0]),(shape.outputs[0],no.inputs['Vector']),(no.outputs['Fac'],bp.inputs['Height']),(bp.outputs['Normal'],bs.inputs['Normal'])]: foil.node_tree.links.new(a,b)
    material('Foil close glints',(.86,.87,.90),.116,.94)
    material('Hatch graphite baffle',(.011,.013,.017),.51,.22,bump=.002)
    material('Sooted Dull Steel',(.055,.059,.067),.43,.57,variants=[(.1,(.019,.02,.025)),(.9,(.18,.19,.207))],scale=27,bump=.0022)
    material('Nylon quilt oxide',(.324,.255,.173),.61,.14,variants=[(.16,(.115,.079,.047)),(.85,(.52,.451,.338))],scale=16,bump=.0032)
    material('Brown restraint webbing',(.245,.122,.042),.56,.15,variants=[(.18,(.075,.031,.009)),(.88,(.42,.235,.085))],scale=52,bump=.0014)
    material('Foil light',(.902,.935,.983),.26,.46,bump=.0013)
    material('Foil black',(.048,.053,.063),.29,.72,bump=.0016)
    material('ISS beta cloth',(.52,.475,.41),.68,variants=[(.13,(.16,.13,.10)),(.86,(.77,.70,.58))],scale=11,bump=.007)
    material('ISS oxide',(.31,.087,.017),.37,.52,variants=[(.11,(.094,.02,.004)),(.88,(.5,.18,.028))],scale=28,bump=.003)
    material('Solar navy',(.014,.036,.092),.275,.39,variants=[(.13,(.005,.014,.038)),(.82,(.026,.061,.14))],scale=8,bump=.0009,coat=.44,em=.17)
    material('Solar backing',(.008,.018,.03),.45,.35)
    material('Solar bus',(.18,.19,.206),.37,.61)
    material('Window glass',(.006,.024,.037),.25,.41,variants=[(.1,(.001,.003,.007)),(.87,(.033,.070,.108))],scale=5,coat=.55)
    material('Tinted fairing',(.24,.342,.418),.40,.19,variants=[(.15,(.084,.132,.186)),(.85,(.35,.453,.498))],scale=7,bump=.0014)
    material('Green indicator',(.35,1.,.61),.25,.1,em=2.)
    material('Amber indicator',(1.,.55,.065),.24,.1,em=1.6)
    material('Clay grey',(.495,.532,.555),.58)

def facets(n,verts,faces,choices,indices,smooth=False):
    o=mesh(n,verts,faces,None,smooth)
    for ma in choices:o.data.materials.append(MAT[ma])
    for p,i in zip(o.data.polygons,indices):p.material_index=i
    return o

def interpolate(pt, z):
    if z<=pt[0][0]:return pt[0][1]
    for (a,ra),(b,rb) in zip(pt,pt[1:]):
        if z<=b:
            t=(z-a)/(b-a);return ra+(rb-ra)*t
    return pt[-1][1]

PROFILE=[(-3.79,1.87),(-3.76,1.96),(-3.69,1.997),(-3.56,2.00),(-3.37,1.997),(-3.12,1.981),(-2.88,1.95),(-2.60,1.908),(-2.28,1.847),(-1.94,1.764),(-1.62,1.668),(-1.29,1.565),(-1.02,1.483),(-.76,1.409),(-.53,1.350),(-.36,1.303),(-.24,1.267),(-.185,1.25)]

def hull_f(z,a):
    tail=math.exp(-((z+1.83)/1.24)**2); th=(-.57, .57, pi-.56, pi+.60)
    def ad(x,y):return math.atan2(sin(x-y),cos(x-y))
    return 1.+tail*(.039*sum(math.exp(-(ad(a,d)/.18)**2) for d in th)-.009*cos(4*a+.4))

def surf(n,z0,z1,a0,a1,mat,add=.01,nz=13,na=27,ell=False):
    vs=[]
    for j in range(nz+1):
        z=z0+(z1-z0)*j/nz
        span=sqrt(max(.001,1-((j/nz-.5)*2)**2)) if ell else 1.
        am=(a0+a1)/2
        for i in range(na+1):
            a=am+(a0+(a1-a0)*i/na-am)*span
            r=interpolate(PROFILE,z)*hull_f(z,a)+add;vs.append(rxy(r,a,z))
    f=[(j*(na+1)+i,j*(na+1)+i+1,(j+1)*(na+1)+i+1,(j+1)*(na+1)+i) for i in range(na) for j in range(nz)]
    return mesh(n,vs,f,mat,True,False)

def hatch_plate(z0,rad):
    # Inclined lip, hard black relief and a recessed termination at the weld shoulder.
    lathe('Inner hatch pressure bulkhead',[(z0-.135,.001),(z0-.16,rad-.05),(z0-.11,rad),(z0+.01,rad),(z0+.043,rad-.05),(z0+.06,.001)],'Hatch paint',128,True)
    bead('Hatch black O-ring',rad-.024,z0+.022,.018,'Carbon graphite')
    bead('Hatch polished inner surround',rad-.045,z0+.041,.009,'Polished bevel')
    cyl('Round window dark seat',(.035,-.035,z0+.067),.157,.033,'Lock grey',edges=64)
    cyl('Small observation glass',(.035,-.035,z0+.087),.115,.019,'Window glass',edges=64)
    bead('Observation glass retainer',.127,z0+.079,.006,'Machined aluminium',p=(.035,-.035,0))
    for a in [radians(v) for v in (38,158,278)]:
        r=.42; p=rxy(r,a,z0+.055)
        box('Pressure hatch latch',p,(.11,.055,.065),'Composite rim',b=.008,rot=(0,0,a))
        rod('Slotted latch bar',rxy(r-.05,a,z0+.08),rxy(r+.03,a,z0+.08),.013,'Dull steel')
    tube('Exterior hatch handle',[(.23,-.18,z0+.057),(.22,-.18,z0+.12),(.19,-.24,z0+.145),(.116,-.286,z0+.123),(.11,-.28,z0+.059)],.021,'Dull steel')

def face():
    # Dished outer face. Bores are cut through the panel and have depth.
    prof=[(.022,.754),(.019,.78),(-.014,.833),(-.041,.891),(-.063,.951),(-.085,1.011),(-.109,1.081),(-.143,1.164),(-.178,1.239),(-.188,1.257),(-.246,1.245),(-.227,.741),(-.02,.741)]
    panel=lathe('Dished ceramic docking surround',prof,'Nose ceramic',192,True)
    for key,rad in [('ul',.128),('ur',.124),('ll',.123),('lr',.119)]:
        x,y,z=FIT['plateMeters']['featureCenter'][key]
        cutter=cyl('cutter',(x,y,-.10),rad,.58,None,edges=80,b=0);booldiff(panel,cutter)
        bore=lathe('Recessed RCS aperture collar',[(-.16,rad*.55),(-.08,rad*.82),(-.016,rad*.962),(-.001,rad*.992),
                                      (-.035,rad*1.001),(-.194,rad*.94),(-.194,rad*.53)] ,'Socket black',80,True,p=(x,y,0))
        disk=cyl('Deep RCS bore',(x,y,-.237),rad*.98,.059,'Socket black',edges=64,b=.002)
        # Trim the lip to the changing tangent plane of the ceramic face.
        zs=sorted((r,Z) for Z,r in prof[:10])
        inset=interpolate(zs,math.hypot(x,y));
        for vert in bore.data.vertices:
            vert.co.z+=interpolate(zs, math.hypot(x+vert.co.x,y+vert.co.y))
        floor=cyl('RCS internal black annulus',(x,y,inset-.039),rad*.98,.017,'Socket black',edges=64,b=.001)

    for x,y,z,rr in [(-.62,.682,-.064,.047),(-.50,.721,-.042,.024),(-.55,.642,-.048,.018),(-.66,.597,-.06,.019),(-.267,-.888,-.065,.027)]:
        cutter=cyl('cutter',(x,y,z),rr,.24,None,edges=40,b=0);booldiff(panel,cutter)
        cyl('Instrumentation dark recess',(x,y,z-.088),rr*.94,.035,'Composite rim',edges=24,b=.002)
        if rr<.04:cyl('Gauge ferrule',(x,y,z+.018),rr*.52,.021,'Crown anodized',edges=16,b=.002)
    # Upper-left elongated sensor, with a gated inset.
    at=math.radians(134); x,y,_=rxy(1.11,at,0)
    slot=cyl('cutter',(x,y,-.09),.117,.49,None,edges=64,b=0); slot.scale=(1.0,2.12,1);slot.rotation_euler.z=at;booldiff(panel,slot)
    slot=cyl('Oblong sensor recess',(x,y,-.276),.116,.032,'Socket black',edges=64,b=.002);slot.scale=(1.03,2.14,1);slot.rotation_euler.z=at
    bead('Red-orange perimeter seal',1.250,-.185,.014,'Red-orange outer seal',segs=232)
    bead('Seal panel counterbore',1.218,-.167,.006,'Warm seam',segs=232)
    bead('Outer perimeter thin clearance',1.273,-.243,.005,'Composite rim',segs=232)
    # Mechanical standoffs at the sides are above the ceramic, not painted on it.
    for key in ('right','left'):
        x,y,z=FIT['plateMeters']['featureCenter'][key]; sign=1 if x>0 else -1
        zoff=-.019
        mount=cyl('Datum lug pocket',(x,y,-.013),.108,.030,'Lock grey',edges=48);mount.scale=(1.22,.70,1)
        box('Retainer mount',(x+.035*sign,y,-.018),(.123,.128,.039),'Carbon graphite',.020)
        box('Retainer machined slider',(x+.023*sign,y,.002),(.061,.073,.041),'Dull steel',.013)
        for dy in (-.041,.041):
            box('Electrical carrier',(x-.021*sign,y+dy,.010),(.061,.023,.031),'Small bushing',.005)
            cyl('Torx fastener',(x+.051*sign,y+dy,.034),.012,.007,'Polished bevel',edges=12,b=.001)
    for a in (radians(15),radians(75),radians(190),radians(255)):
        pts=[rxy(r,a,-.012-(r-.84)*.423) for r in [.84,.89,.94,1.00,1.06,1.12,1.19,1.216]]
        tube('Annular ceramic join',pts,.00135,'Pale seam',1)
    # Stacked flanges, RE2 seal and floating capture crown.
    lathe('Docking ring mounting flange',[(-.09,.674),(-.10,.781),(-.06,.801),(-.006,.797),(.051,.769),(.047,.664)],'Lock grey',180,True)
    lathe('Docking ring machined crown',[(.012,.663),(.016,.766),(.064,.778),(.102,.777),(.116,.763),(.117,.726),(.099,.694),(.069,.674)],'Crown anodized',192,True)
    lathe('Hard capture cut face',[(.087,.694),(.087,.741),(.121,.749),(.136,.747),(.14,.729),(.135,.706)],'Machined aluminium',176,True)
    bead('Outer crown machined arris',.774,.095,.0055,'Polished bevel',segs=192)
    bead('Dry copper / two narrow seams',.732,.137,.011,'Copper gasket',segs=216)
    bead('Red inboard gasket',.716,.137,.007,'Red-orange outer seal',segs=216)
    bead('Black seat',.705,.128,.007,'Carbon graphite',segs=216)
    lathe('Reflector lip',[(.138,.705),(.131,.689),(.107,.668),(.060,.655),(.026,.656),(.018,.681),(.066,.694),(.100,.705)],'Polished bevel',176,True)
    for i in range(56):
        a=TAU*(i+.18)/56
        p=rxy(.756,a,.118)
        cyl('Recessed bolt pocket',p,.014,.006,'Socket black',edges=14,b=0)
        if i%3==0:cyl('Countersunk metal pin',rxy(.756,a,.122),.0068,.008,'Dull steel',edges=12,b=0)
        if i%2:
            tri=[rxy(.781,a-.014,.056),rxy(.812,a+.006,.053),rxy(.781,a+.026,.055)]
            poly_puck('Locking tooth',tri,.026,'Dull steel',.0035)
        if i%7 in (0,3):
            lathe('Clearance window on crown',[(.12,.745),(.122,.766),(.115,.773),(.11,.747)],'Composite rim',12,True,span=(a-.074,a+.074))
    # Tensioned and crumpled aluminised blanket, smooth spatially coherent displacement.
    # A numerical surface and procedural shading replace the R1 random flat triangles.
    na,nz=208,94; vs=[]; fs=[]
    def foil_r(a,t):
        folds=sin(a*19+t*8+1.5*sin(a*8-t*13))+0.60*cos(a*31-t*17+.82*sin(t*24+a*9))
        pleats=sin(a*47+t*31+.66*sin(a*21-t*18))
        wave= .016*math.tanh(folds*1.65)+.010*sin(a*14+t*27.+.84*cos(a*17))+.0065*pleats+.0025*sin(a*89-33*t)
        shrink=(.36+.64*max(0,sin(pi*t))**.45)
        return .669-.117*t+wave*shrink
    for j in range(nz+1):
        t=j/nz;z=.032-.63*t
        for i in range(na):
            a=TAU*i/na;vs.append(rxy(foil_r(a,t),a,z+.007*sin(a*17+t*21)*sin(pi*t)))
    for j in range(nz):
        for i in range(na):
            p=j*na+i;q=j*na+(i+1)%na;r=(j+1)*na+i;u=(j+1)*na+(i+1)%na;fs.append((p,q,u,r))
    mesh('Lined capture vestibule / smooth foil pleats',vs,fs,'MLI foil',True)
    for i in range(34):
        a=(TAU*i/34+RNG.uniform(-.067,.067))%TAU;t=RNG.uniform(.11,.87)
        w=RNG.uniform(.020,.075);le=RNG.uniform(.023,.090);x=[];faces=[]
        theta=RNG.uniform(-.7,.7)
        for j in range(6):
            for k in range(6):
                u=(j/5-.5)*le;v=(k/5-.5)*w;A=a+v+u*theta;T=t+u-v*theta
                x.append(rxy(foil_r(A,T)-.0055,A,.032-.63*T+.007*sin(A*17+T*21)*sin(pi*T)))
        for j in range(5):
            for k in range(5):i0=j*6+k;faces.append((i0,i0+1,i0+7,i0+6))
        mesh('Folded amber polyimide tape',x,faces,'Gold insulation' if i%3 else 'Yellow kapton',True,False)
    hatch_plate(-.693,.530)
    # The close camera sees the cabin hatch through a largely black baffle sector.
    # A variable-radius piece leaves the opposite side free for the foil and connectors.
    a0,a1=radians(11),radians(169)
    pts=[rxy(.491,a0+(a1-a0)*j/46,-.468) for j in range(47)]+[(.105,.075,-.423),(-.019,-.209,-.432),(.14,-.262,-.451)]
    poly_puck('Hatch blackout sector',pts,.017,'Hatch graphite baffle',.008)
    o=lathe('Pressure-hatch lit shoulder',[(-.602,.354),(-.590,.377),(-.577,.381),(-.562,.365),(-.564,.352)],'Machined aluminium',112,True,span=(radians(-123),radians(160)),p=(.12,.025,0))
    # Three sliding/centering petals and the raised guide through which the hatch is seen.
    for i in range(3):
        a=radians(40+120*i);pts=[rxy(.685,a-.40,.052),rxy(.700,a+.30,.050),rxy(.559,a+.42,.213),rxy(.489,a+.14,.217),rxy(.52,a-.30,.192)]
        vs=[tuple(p) for p in pts]+[(p[0],p[1],p[2]-.037) for p in pts];N=len(pts)
        bevel(mesh('Soft capture guide petal',vs,[tuple(range(N)),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)],'Lock grey'),.004,2,True)
        for d in (-.12,.17):cyl('Capture petal stud',rxy(.607,a+d,.157),.009,.013,'Crown anodized',edges=12)
    for i in range(6):
        a=TAU*i/6+.15
        gz,gx,gy,gr=DETAILS['shot04']['guide'];q1=V(rxy(gr-.016,a,gz-.013))+V((gx,gy,0))
        rod('Radial inboard guide',rxy(.676,a,.04),q1,.021,'Lock grey',edges=12)
        rod('Capture link clevis',rxy(.641,a+.06,-.060),rxy(.552,a-.05,-.34),.019,'Machined aluminium')
        pp=rxy(.577,a+.13,-.33)
        box('Corridor protected connector',pp,(.111,.108,.146),'Foil light',.010,rot=(0,0,a-.31))
        box('Harness block',rxy(.615,a-.11,-.27),(.125,.066,.106),'Composite rim',.009,rot=(0,0,a))
    gz,gx,gy,gr=DETAILS['shot04']['guide']
    lathe('Raised capture collar ring',[(gz+z,gr+r) for z,r in [(-.041,-.028),(-.033,.014),(-.008,.020),(.004,.012),(.011,-.003),(.002,-.028)]],'Crown anodized',168,True,p=(gx,gy,0))
    bead('Capture collar silver chamfer',gr,gz,.0068,'Polished bevel',segs=192,p=(gx,gy,0))
    cyl('Guidance eye housing',(-.402,.369,-.305),.097,.106,'Carbon graphite',axis=(-.46,.45,1),edges=32)
    cyl('Guidance pin light',(-.419,.387,-.248),.010,.018,'Green indicator',axis=(-.46,.45,1),edges=20)
    for a in (.38,1.12,2.81,3.44,4.31,5.07,5.68):
        pts=[rxy(.645-.12*t+.018*sin(t*15+a),a+.06*sin(t*7),.01-.60*t) for t in [i/28 for i in range(29)]]
        tube('Redundant capture harness',pts,.009,'Composite rim')
        for k in (.245,.625,.87):
            q=pts[int(k*28)];box('Harness crimp sleeve',q,(.021,.033,.028),'Gold insulation',.004,rot=(0,0,a))

def capsule():
    global LAYER
    collection('01 · Crew Dragon structural skin')
    lathe('Four metre heat-shield / four-lobe crew hull',PROFILE,'Dragon silica',224,fac=hull_f)
    lathe('Ablative base shield',[(-4.008,.002),(-4.002,1.22),(-3.960,1.63),(-3.896,1.83),(-3.821,1.944),(-3.754,1.955),(-3.724,1.91),(-3.745,.002)],'PICA-X tiles',164,True)
    # Heat shield tile courses and isolated plugs (the trunk hides most of this in R1).
    for r in [.28,.53,.79,1.03,1.31,1.56,1.77,1.91]:
        z=interpolate([(0,-4.008),(1.22,-4.003),(1.63,-3.96),(1.83,-3.896),(1.944,-3.82)],r)
        bead('Ablator tile seam',r,z-.003,.0035,'Carbon graphite')
    for i in range(18):
        a=i*TAU/18; pp=[rxy(r,a,interpolate([(0,-4.008),(1.22,-4.003),(1.63,-3.96),(1.83,-3.896),(1.944,-3.82)],r)-.006) for r in [1.23,1.45,1.63,1.81,1.92]]
        tube('Radial PICA joint',pp,.003,'Carbon graphite',1)
    for z in (-3.69,-3.41,-2.38,-1.40,-.698):
        tube('Thermal panel hoop line',[rxy(interpolate(PROFILE,z)*hull_f(z,a)+.0018,a,z) for a in [TAU*i/161 for i in range(162)]],.0029,'Pale seam',1)
    for a in (-.96,.08,.79,1.70,2.61,3.31,4.11,5.23):
        zs=[-3.68+i*2.96/34 for i in range(35)];pts=[rxy(interpolate(PROFILE,z)*hull_f(z,a)+.0025,a,z) for z in zs]
        tube('Longitudinal coating panel join',pts,.0035,'Pale seam',1)
    for a in (2.46,3.70,5.78,.56):
        surf('Conformal thruster or RCS bay blister',-3.70,-1.41,a-.245,a+.234,'Dragon silica',.023,nz=21,na=34,ell=True)
        surf('Bay exposed titanium panel',-3.49,-1.96,a-.112,a+.12,'Tinted fairing' if 3.2<a<4 else 'Upper lozenge',.042,nz=18,na=26,ell=True)
        for ang in (a-.13,a+.13):
            z=-2.80 if ang<a else -2.55;r=interpolate(PROFILE,z)*hull_f(z,ang)+.055;p=rxy(r,ang,z)
            o=cyl('Thruster body side aperture',p,.085,.024,'Carbon graphite',axis=rxy(1,ang,.04),edges=40);o.scale.x=.63
    for a,z in [(3.94,-2.13),(4.40,-2.36),(.67,-2.61),(2.23,-2.61)]:
        n=V(rxy(1,a,.29)).normalized();p=V(rxy(interpolate(PROFILE,z)*hull_f(z,a)+.001,a,z));
        o=cyl('Crew window stepped seal',p,.175,.033,'Composite rim',axis=n,edges=56);o.scale=(.74,1.16,1)
        o=cyl('Crew window optical glass',p+n*.018,.150,.019,'Window glass',axis=n,edges=56);o.scale=(.73,1.16,1)
    for a in (2.97,3.22,6.07,.11):
        z=-.82 if a in (2.97,6.07) else -.99; rr=interpolate(PROFILE,z)*hull_f(z,a)+.004; p=V(rxy(rr,a,z)); norm=V(rxy(1,a,.25))
        cyl('Dorsal positioning sensor',p,.078,.045,'Composite rim',axis=norm,edges=42)
        if a in (2.97,6.07):
            q=V(rxy(rr+.029,a+.11,z-.026));cyl('Approach marker LED',q,.026,.018,'Green indicator' if a<4 else 'Amber indicator',axis=norm,edges=36)
    # Flush plugs distributed along the forward TPS skin, all geometry and no lettering.
    for i in range(104):
        a=RNG.uniform(0,TAU);z=RNG.uniform(-3.4,-.28)
        if i<50:a=2.22+RNG.random()*2.35;z=RNG.uniform(-1.55,-.30)
        p=rxy(interpolate(PROFILE,z)*hull_f(z,a)+.001,a,z)
        cyl('Flush thermal protection plug',p,RNG.uniform(.017,.042),.008,'Pale seam' if i%4==0 else 'Dragon silica',axis=rxy(1,a,.24),edges=12,b=.0017)
    for a,z in [(2.79,-1.15),(.32,-1.36),(4.23,-1.33),(1.96,-2.95)]:
        surf('Recessed field-service panel',z-.27,z+.27,a-.14,a+.16,'Upper lozenge',.0035,nz=6,na=14,ell=True)
    for a in (3.40,.18,4.05,6.01):
        z=-3.30;rr=interpolate(PROFILE,z)*hull_f(z,a)
        pp=rxy(rr,a,z); tip=rxy(rr+.51,a,z-.15)
        rod('Flush VHF whip',pp,tip,.012,'Crown anodized',edges=10)
    collection('02 · Docking face, seals and ring');face()

def open_nose():
    collection('03 · Raised nose cap and four-bar hinge')
    base=V((-.04,1.81,.20));ax=V((0,.894,-.449)).normalized();qt=ax.to_track_quat('Z','Y')
    def point(p):return base+qt@V(p)
    prof=[]
    for k in range(34):
        t=k/34;rr=1.275*(max(0.,1-t**1.58))**.55;prof.append((1.295*t,rr))
    prof.append((1.295,.002))
    lathe('Opened silica nose cap skin',prof,'Nose ceramic',176,False,p=base,axis=ax)
    inner=[(.012+k*.035,1.23*max(.001,1-(k/34)**1.55)**.61) for k in range(34)]
    inner.append((1.18,.002))
    lathe('Blue grey inside of nose cap',inner,'Hinge blue steel',148,False,p=base+ax*.004,axis=ax)
    lathe('Nose cap perimeter flange',[(-.025,1.184),(-.035,1.24),(-.02,1.274),(.011,1.278),(.026,1.245),(.016,1.212)],'Upper lozenge',148,True,p=base,axis=ax)
    lip_o=LAYER.objects.get('Nose cap perimeter flange');lip_o.data.materials[0]=MAT['Hinge blue steel']
    bead('Nose lip seal',1.227,-.017,.008,'Lock grey',p=base,axis=ax)
    for j in range(5):
        a=j*TAU/5+.3
        pts=[point(rxy(r,a,z-.009)) for z,r in inner[2:-2]]
        tube('Cap internal structural rib',pts,.007,'Dull steel',1)
    slot_a=-.8; rr=1.03
    p=point(rxy(rr,slot_a,.622));
    o=box('Nose cap rectangular pocket',p,(.22,.095,.032),'Carbon graphite',.015);o.rotation_mode='QUATERNION';o.rotation_quaternion=qt@Quaternion((0,0,1),slot_a+pi/2)
    for a in [radians(-67),radians(134)]:
        o=cyl('Gold cap insert',point(rxy(1.13,a,-.021)),.121,.037,'Yellow kapton',axis=ax,edges=48);o.scale=(1.18,.72,1)
    for j in range(38):
        a=j*TAU/38;cyl('Nose rim rivet',point(rxy(1.249,a,-.029)),.009,.006,'Machined aluminium',axis=ax,edges=10,b=0)
    # Section fit: preserve the cap silhouette while lifting the camera-facing arm.
    rc=V(DETAILS['shot01']['capRotvec']);dq=Quaternion(rc.normalized(),rc.length);dp=V(DETAILS['shot01']['capTranslate']); C0=base.copy()
    cap_transform=tf(C0+dp,dq)@Matrix.Translation(-C0)
    bpy.context.view_layer.update()
    for o in list(LAYER.objects):o.matrix_world=cap_transform@o.matrix_local
    # Twin rocker arms and rails; their shadows explain part of the hard edge on the cap.
    box('Ceramic hinge well',(.065,.961,-.129),(.42,.41,.13),'Nose ceramic',.027)
    box('Recessed four-bar hinge well',(.078,1.041,-.128),(.332,.43,.104),'Composite rim',.025)
    for x in (-.129,.104):
        A=v(x+.065,.904,-.102);B=v(x+.142,1.134,-.220);C=v(x+.145,1.438,-.387);D=v(x+.104,1.682,-.39)
        for h,(p,q) in enumerate(zip((A,B,C),(B,C,D))):
            mid=(p+q)/2;d=(q-p);o=box('Tapered section hinge rocker',mid,(.092,.091,d.length+.043),'Sooted Dull Steel' if h==0 else 'Lock grey',.010)
            orient(o,d)
            o=box('Light alloy hinge edge',mid+V((-.039,0,.031)),(.044,.027,d.length*.86),'Sooted Dull Steel',.006);orient(o,d)
        for p in (A,B,C,D):
            cyl('Hinge axis pin',p,.065,.129,'Sooted Dull Steel',axis=(1,0,0),edges=32)
            cyl('Recessed spindle end',p+v(-.067,0,0),.036,.012,'Composite rim',axis=(1,0,0),edges=24)
    for y,z in [(1.13,-.20),(1.35,-.32),(1.55,-.39)]:
        box('Cross-braced hinge guide',(.102,y,z),(.273,.089,.057),'Sooted Dull Steel',.009)
    for i in range(6):
        tube('Hinge cable loop',[(.07+i*.024,.94+.69*t,-.113-.26*t+.041*sin(pi*t*1.4)) for t in [k/30 for k in range(31)]],.008,'Carbon graphite')
    for x in (-.115,.258):
        for j in range(6):
            y=.995+j*.101;z=-.105-(y-1.)*.53
            o=cyl('Lock hinge recess bolt',(x,y,z),.015,.009,'Lock grey',axis=(.1,.38,.93),edges=16)
    rod('Hidden cap actuator fulcrum',(.10,1.60,-.41),(.10,1.95,-.22),.067,'Hinge blue steel')

def trunk():
    collection('04 · Trunk, fixed photovoltaic skin and fins')
    lathe('Trunk cylinder graphite',[(-7.55,1.86),(-7.52,1.94),(-7.409,1.985),(-6.95,1.995),(-4.19,1.995),(-3.93,1.952),(-3.79,1.913)],'Carbon graphite',180)
    lathe('White heat rejection quadrant',[(-7.535,1.918),(-7.426,1.996),(-7.18,2.013),(-4.28,2.013),(-3.93,1.973),(-3.820,1.948)],'Trunk light',136,span=(math.radians(178),math.radians(366)))
    for a in [math.radians(192+i*173/12) for i in range(13)]:
        tube('Radiator longitudinal channel',[rxy(1.995,a,-7.45),rxy(2.017,a,-7.17),rxy(2.017,a,-4.28),rxy(1.985,a,-3.95)],.0037,'Pale seam',1)
    az0,az1=radians(42),radians(196)
    lathe('Solar laminate bonded to trunk',[(-7.48,1.978),(-7.20,2.002),(-4.18,2.002),(-4.02,1.984)],'Solar backing',100,span=(az0,az1))
    vs=[];fs=[];mats=[]
    cols,rows=12,13
    for j in range(rows):
        z0=-7.44+(7.44-4.07)*j/rows+.014;z1=-7.44+(7.44-4.07)*(j+1)/rows-.017
        for i in range(cols):
            a0=az0+(az1-az0)*i/cols+.005;a1=az0+(az1-az0)*(i+1)/cols-.005
            rr0=2.008-(max(0,-7.15-z0)*.076);rr1=2.008-(max(0,-7.15-z1)*.076)
            v0=len(vs)
            for k in range(6):
                a=a0+(a1-a0)*k/5;vs.extend([rxy(rr0,a,z0),rxy(rr1,a,z1)])
            for k in range(5):fs.append((v0+2*k,v0+2*k+1,v0+2*k+3,v0+2*k+2));mats.append(0 if RNG.random()<.86 else 1)
    facets('Curved solar cell tesserae',vs,fs,['Solar navy','Solar backing'],mats,True)
    for a in [az0+(az1-az0)*i/cols for i in range(cols+1)]:
        tube('Fine silver solar bus',[rxy(1.993,a,-7.42),rxy(2.010,a,-7.22),rxy(2.010,a,-4.12)],.0043,'Solar bus',1)
    for z in [-7.43,-6.79,-6.15,-5.51,-4.88,-4.24]:
        tube('Solar circumferential tab',[rxy(2.011 if z>-7.31 else 1.991,az0+(az1-az0)*i/75,z) for i in range(76)],.0030,'Solar bus',1)
    lathe('Trunk interface strap',[(-4.27,1.985),(-4.25,2.008),(-4.22,2.010),(-4.197,1.998),(-4.197,1.981)],'Lock grey',152,True)
    lathe('Trunk aft cavity',[(-7.58,1.39),(-7.60,1.81),(-7.56,1.925),(-7.49,1.948),(-7.44,1.858),(-7.04,1.682),(-7.01,1.46)],'Composite rim',152,True)
    cyl('Aft cavity dark aft plate',(0,0,-7.05),1.52,.044,'Carbon graphite')
    for k,a in enumerate([radians(x+(-1.6 if i==2 else .6)) for i,x in enumerate((0,90,180,270))]):
        # Four thin fixed stabilizing fins swept forward toward the interface.
        shape=[(-7.59,1.935),(-7.49,2.70),(-6.19,2.68),(-5.95,2.56),(-4.43,2.025),(-4.28,1.99)]
        edge=[];rv=v(cos(a),sin(a),0);tv=v(-sin(a),cos(a),0)
        for z,r in shape:edge.append(rv*r+v(0,0,z))
        N=len(edge);w=.038 if k!=2 else .017
        coords=[tuple(p+s*w*tv) for s in (-1,1) for p in edge]
        o=mesh('Swept trunk stabilizer fin',coords,[tuple(range(N)),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)],'Carbon graphite' if k in (0,1) else 'Trunk light')
        bevel(o,.019,3,True)
        tube('Finned trunk edge trim',[tuple(q) for q in edge[1:5]],.008,'Pale seam',1)
        tube('Fin root flange',[rxy(2.008,a,-7.52),rxy(2.029,a,-5.238)],.035,'Lock grey')
    for a in [i*TAU/16 for i in range(16)]:
        box('Trunk umbilical recess',rxy(1.953,a,-4.076),(.10,.12,.14),'Composite rim',.012,rot=(0,0,a-.5*pi))
    for i in range(6):
        a=i*TAU/6;rod('Aft bell support tie',rxy(1.60,a,-7.47),rxy(1.21,a,-7.13),.037,'Crown anodized')
    SL=DETAILS['shot01']['trunkLengthScale']
    T=Matrix.Translation((0,0,-3.88))@Matrix.Diagonal((1,1,SL,1))@Matrix.Translation((0,0,3.88))
    bpy.context.view_layer.update()
    for o in LAYER.objects:o.matrix_world=T@o.matrix_local


def blanket(n,rad,z0,z1,mat,seed,span=(-pi,pi),h=.026,k=.0):
    rr=random.Random(seed);m=82;steps=13;coords=[]
    for j in range(steps+1):
        u=j/steps;z=z0+(z1-z0)*u
        for i in range(m+1):
            a=span[0]+(span[1]-span[0])*i/m
            fi=.40*sin(a*11+u*12)+.17*sin(a*25-u*19)+.16*cos(a*41+u*42)+.12*sin(a*73+u*65)+rr.uniform(-.15,.15)
            r=rad+k*u+h*fi
            coords.append(rxy(r,a,z+rr.uniform(-h*.40,h*.40)))
    fs=[(j*(m+1)+i,j*(m+1)+i+1,(j+1)*(m+1)+i+1,(j+1)*(m+1)+i) for j in range(steps) for i in range(m)]
    return mesh(n,coords,fs,mat,True,False)

def iss():
    global LAYER
    collection('05 · ISS adapter, pressurised mating adapter and module stub')
    # Adapter local +Z points toward Dragon; outer cutout and cone continue stationward.
    lathe('IDA structural pressure ring',[(-.44,.725),(-.425,1.15),(-.35,1.225),(-.28,1.255),(-.04,1.258),(.013,1.239),(.08,1.20),(.110,1.055),(.087,.766),(.01,.725)],'Crown anodized',180,True)
    blanket('IDA insulated outer jacket',1.256,-.43,-.06,'ISS beta cloth',616,h=.066)
    bead('IDA chamfered front edge',1.155,.107,.028,'Machined aluminium')
    bead('IDA orange cable retainer',1.244,-.075,.022,'ISS oxide')
    bead('IDA front capture lip',.794,.099,.031,'Dull steel')
    bead('IDA interior dark seal',.745,.055,.019,'Composite rim')
    for i in range(22):
        a=TAU*(i+.1)/22
        x,y,z=rxy(1.056,a,.103)
        box('IDA retention lug',rxy(1.105,a,.106),(.14,.21,.063),'Lock grey',.013,rot=(0,0,a))
        cyl('IDA raised lock bolt',rxy(1.09,a,.151),.023,.036,'Polished bevel',edges=16)
        if i%2==0:rod('Insulation batten',rxy(1.281,a,-.44),rxy(1.276,a,-.095),.017,'Trunk light')
    blanket('PMA thermal blanket, tapered',1.153,-.45,-2.63,'ISS beta cloth',881,h=.117,k=.485)
    lathe('PMA shadowed inner taper',[(-2.70,1.55),(-.43,1.075),(-.41,.731),(-.71,.732),(-2.62,1.53)],'Composite rim',132,True)
    for z in (-.48,-.83,-1.65,-2.65):
        r=1.102+.48*(abs(z+.45)/2.18)
        bead('PMA cinch and harness support band',r,z,.038,'Trunk light')
    for i in range(7):
        a=TAU*(i+.33)/7
        tp=[rxy(1.13+.53*t,a+.052*sin(t*9),-.45-2.18*t) for t in [j/30 for j in range(31)]]
        tube('PMA conduit',tp,.041,'Carbon graphite');
        for t in (4,12,23):
            cyl('PMA conduit keeper',tp[t],.048,.027,'ISS oxide',edges=16)
    lathe('Visible Harmony module stub',[(-4.74,2.08),(-4.71,2.101),(-3.38,2.101),(-3.14,1.98),(-2.82,1.79),(-2.64,1.58),(-2.64,1.525),(-3.10,1.88),(-4.73,2.035)],'Trunk light',160,True)
    blanket('Harmony forward insulation',2.186,-4.71,-3.36,'ISS beta cloth',144,h=.095)
    for a in (-2.14,-1.31,.83,2.13):
        p=rxy(2.14,a,-4.03);o=box('Module hand rail mount',p,(.06,.21,.44),'Dull steel',.018,rot=(0,0,a))
        tube('Harmony anodised EVA hand hold',[rxy(r,a,z) for r,z in [(2.15,-4.33),(2.29,-4.33),(2.33,-4.27),(2.33,-3.75),(2.29,-3.69),(2.15,-3.69)]],.026,'Yellow kapton')
    for a in (.7,1.83):
        R=v(cos(a),sin(a),0);T=v(-sin(a),cos(a),0)
        for i in (-1,1):
            for t in (-1,1):
                A=R*(2.09+i*.17)+T*(t*.19)+v(0,0,-3.85);B=A+R*1.50+v(0,0,-.30)
                rod('Local exposed station truss spar',A,B,.043,'Crown anodized')
                rod('Station lattice brace',A,B-R*.75-T*.38*t,.026,'Dull steel')
    collection('06 · ISS camera rail, multilayer blanket and locker')
    # Layered stitched blankets over the off-axis station hardware; no faceted spikes.
    box('Camera rail structural deck',(0,-.17,-.135),(1.22,.72,.28),'Sooted Dull Steel',.034)
    for j,(x,y,a,l,rd) in enumerate([(-.49,.12,.059,.57,.135),(-.29,.032,.31,.43,.125),(-.095,-.07,-.32,.56,.132),(.145,-.113,-.26,.52,.148),(.352,-.01,-.44,.52,.121),(.501,.045,-.38,.42,.134)]):
        bb=blanket('Stitched amber and taupe multilayer thermal quilt',rd,-l*.5,l*.5,'Nylon quilt oxide' if j in (0,1,4) else 'ISS beta cloth',741+j,h=.050)
        p=v(x,y,.021+.015*cos(j)); q=Quaternion((0,0,1),a)@Quaternion((1,0,0),pi*.5-.24);bb.location=p;bb.rotation_mode='QUATERNION';bb.rotation_quaternion=q
        for zz in [-l*.41,-l*.16,l*.21,l*.44]:
            pts=[p+q@V(rxy(rd+.006+.007*sin(b*6+zz*27),b,zz)) for b in [TAU*i/63 for i in range(64)]]
            tube('Quilt stitching and cinch band',pts,.011 if zz==l*.21 else .0045,'Brown restraint webbing',1)
        box('Layered thermal-metal mount',(x,y-l*.39,.062),(.19,.132,.114),'Sooted Dull Steel',.033,rot=(.18,.18,a))
    for x,a in [(-.592,.015),(.562,-.35)]:
        box('Warm flat restraint',(x,-.115,.173),(.063,.71,.041),'Brown restraint webbing',.013,rot=(0,0,a))
        tube('Anodized keeper',[v(x-.02,-.40,.147),v(x-.02,.13,.159),v(x+.005,.20,.175)],.011,'ISS oxide',1)
    for x,y,z in [(-.19,.21,.08),(.20,.15,.13),(.44,.185,.153)]:
        box('Station indexing latch housing',(x,y,z),(.14,.125,.101),'Lock grey',.022,rot=(-.28,.32,x/2));
        cyl('Dull plated latch fastener',(x+.041,y+.028,z+.056),.022,.023,'Small bushing',edges=18)
    for i in range(5):
        x=-.49+.21*i;t=[k/30 for k in range(31)];tube('Gaffer bound wire run',[(x+.13*sin(w*4),-.34+.637*w,.114+.066*cos(9*w+i)) for w in t],.014,'Composite rim')

def near_side_iss():
    collection('07 · IDA camera bezel and outer lip')
    lathe('Near side of IDA cropped flange',[(-.105,.26),(-.14,.688),(-.155,.699),(.040,.695),(.062,.681),(.050,.26)],'Composite rim',98,True,span=(1.51,4.62))
    blanket('Station-facing MLI at the lip',.689,-.124,.033,'Foil black',13,span=(1.52,4.6),h=.023)
    bead('Turned lip cold reflection',.662,.034,.013,'Lock grey',span=(1.56,4.61))
    for a in (2.37,2.90,3.22,3.55,3.98):
        box('Outer mantle locking block',rxy(.60,a,.072),(.104,.186,.069),'Sooted Dull Steel',.013,rot=(0,0,a))
        cyl('PMA lip mounting rivet',rxy(.59,a,.088),.018,.024,'Sooted Dull Steel',edges=12)
    bead('Backside MLI welt',.63,.051,.009,'Composite rim',span=(1.53,4.61))

CAPSULE='Crew Dragon assembly'; STATION='ISS docking assembly'

def bundle(n, children):
    c=bpy.data.collections.new(n)
    for name in children:c.children.link(COLLECTIONS[name])
    return c

def instance(sc,c,n,tf):
    o=bpy.data.objects.new(n,None);sc.collection.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=c;o.matrix_world=tf;o.empty_display_size=.21
    return o

def tf(p=(0.,0.,0.),rot=None,scale=(1.,1.,1.)):
    T=Matrix.Translation(p);R=(rot.to_matrix() if isinstance(rot,Quaternion) else rot).to_4x4() if rot is not None else Matrix.Identity(4)
    return T@R@Matrix.Diagonal((*scale,1.))

def basis(key):
    p=V(key['position']);f=(V(key['target'])-p).normalized(); up=V(key['up']).normalized(); right=f.cross(up).normalized(); up=right.cross(f)
    return tf(p,Matrix((right,up,-f)).transposed())

def transform_point(key,u,v,depth,f):
    return basis(key)@V(((u-640)*depth/f, (360-v)*depth/f,-depth))

def camera(sc,n,matrix, fov_y):
    d=bpy.data.cameras.new(n);d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=24.;d.lens=12/math.tan(radians(fov_y)*.5)
    d.clip_start=.020;d.clip_end=1000
    o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.matrix_world=matrix;sc.camera=o
    return o

def lamp(s,n,source_dir,energy,angle=.00920,col=(1.,.956,.908),kind='SUN',dist=10,size=1):
    d=bpy.data.lights.new(n,kind); d.energy=energy;d.color=col
    o=bpy.data.objects.new(n,d);s.collection.objects.link(o)
    source_dir=V(source_dir).normalized()
    if kind=='SUN':d.angle=angle
    else:d.shape='DISK';d.size=size;o.location=source_dir*dist
    o.rotation_euler=(-source_dir).to_track_quat('-Z','Y').to_euler()
    return o

def world(s,strength=.13,studio=False):
    w=bpy.data.worlds.new(s.name+' · black space');s.world=w;w.use_nodes=True
    nt=w.node_tree; bg=nt.nodes.get('Background');bg.inputs['Color'].default_value=(.65,.754,1.,1.);bg.inputs['Strength'].default_value=strength
    k=nt.nodes.new('ShaderNodeLightPath');c=nt.nodes.new('ShaderNodeBackground');c.inputs['Color'].default_value=((.022,.029,.036,1.) if studio else (0.,0.,0.,1));c.inputs['Strength'].default_value=1.
    m=nt.nodes.new('ShaderNodeMixShader');nt.links.new(k.outputs['Is Camera Ray'],m.inputs[0]);nt.links.new(bg.outputs[0],m.inputs[1]);nt.links.new(c.outputs[0],m.inputs[2]);nt.links.new(m.outputs[0],nt.nodes.get('World Output').inputs[0]);

def settings(s,w=1280,h=720,exposure=0.,studio=False):
    s.render.engine='CYCLES';s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    s.render.fps=60;s.render.fps_base=1.001;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.image_settings.compression=13
    s.view_settings.view_transform='AgX' if studio else 'Standard';s.view_settings.exposure=exposure
    s.cycles.samples=24;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.055;s.cycles.adaptive_min_samples=8
    s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=2;s.cycles.transparent_max_bounces=4
    s.cycles.sample_clamp_indirect=6.;s.cycles.use_light_tree=True;s.render.use_persistent_data=True
    s.render.film_transparent=False

def optics(s,glare=0,soft=.37):
    if bpy.app.version >= (5,0,0):tree=bpy.data.node_groups.new(s.name+' optics','CompositorNodeTree');s.compositing_node_group=tree;tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor');out=tree.nodes.new('NodeGroupOutput')
    else:s.use_nodes=True;tree=s.node_tree;out=tree.nodes.get('Composite')
    N=tree.nodes;L=tree.links
    render=N.new('CompositorNodeRLayers');out.location=(600,110);cur=render.outputs['Image'];
    if glare:
        g=N.new('CompositorNodeGlare');g.location=(220,100);L.new(cur,g.inputs['Image'])
        if hasattr(g,'glare_type'):g.glare_type='FOG_GLOW';g.quality='HIGH'
        elif 'Type' in g.inputs:g.inputs['Type'].default_value='Fog Glow'
        if 'Threshold' in g.inputs:g.inputs['Threshold'].default_value=1.06
        if 'Strength' in g.inputs:g.inputs['Strength'].default_value=glare
        if 'Size' in g.inputs:g.inputs['Size'].default_value=.21
        cur=g.outputs['Image']
    if soft:
        b=N.new('CompositorNodeBlur');b.location=(405,85)
        if hasattr(b,'filter_type'):b.filter_type='GAUSS'
        if 'Size' in b.inputs:
            try:b.inputs['Size'].default_value=(soft,soft)
            except (TypeError,ValueError):b.inputs['Size'].default_value=soft
        else:b.size_x=1;b.size_y=1
        L.new(cur,b.inputs['Image']);cur=b.outputs['Image']
    L.new(cur,out.inputs['Image'])

# In each camera scene the station and camera are fixed. The inverse of the fitted
# camera pose drives Dragon so the project can also be opened at an external angle.
def blocker(s,n,coords,faces=None):
    global LAYER
    before=LAYER;LAYER=s.collection
    o=mesh(n,coords,faces or [tuple(range(len(coords)))],'Composite rim',fix=False)
    LAYER=before;o.matrix_world=M;o.visible_camera=False;o.visible_glossy=False;o.visible_transmission=False;o.visible_diffuse=False
    return o

def lamp_receivers(o,c):
    if c:
        q=bpy.data.collections.new(o.name+' · receivers');q.use_fake_user=True
        for x in c:q.objects.link(x)
        o.light_linking.receiver_collection=q
    return o

def shot1_matte(s):
    # Hard penumbra cast by an off-frame station obstruction at x = -6.5.
    # Piecewise linear sill measured against the visible shadow break points.
    stations=[(-6.1,-1.06,2.4),(-4.3,-1.50,2.4),(-3.55,-1.66,2.4),(-2.29,-1.61,2.4),
              (-1.0,-1.39,2.4),(-.23,-1.29,2.4),(.38,-1.12,2.4),(.62,-.80,2.4),(.85,-.37,2.4),
              (1.10,-.27,2.4),(1.77,-.44,2.4),(2.47,-.60,2.4),(3.10,-.78,2.4),(3.74,-.70,2.4),
              (4.29,-.58,2.4),(4.57,-.61,2.4),(4.86,-.52,2.4),(5.09,-.53,2.4),(5.21,-.51,2.4),(5.75,-.42,2.4),(6.45,-.26,2.4)]
    vs=[(-6.5,y,z) for z,a,b in stations for y in (a,b)];fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(stations)-1)]
    return blocker(s,'Camera side of station: hard shadow flag',vs,fs)

def project_to_face(B,x,y,f,z):
    ray=B.to_3x3()@V(((x-640)/f,(360-y)/f,-1.));return B.translation+ray*((z-B.translation.z)/ray.z)

def cast_strip(s,B,f,src,rows,zPlane=1.5,zFace=-.115,n='Station knife edge'):
    vec=V(src).normalized(); pts=[]
    for u,v in rows:
        q=project_to_face(B,u,v,f,zFace);q+=vec*((zPlane-q.z)/vec.z);pts.append(q)
    return blocker(s,n,[tuple(x) for x in pts])

def sun_in_camera(B,xyz):return tuple(B.to_3x3()@V(xyz).normalized())

def make_shots(caps,station,rail,lip):
    for n in range(1,5):
        s=bpy.data.scenes.new(f'Shot {n:02}')
        info=FIT['shots'][str(n)]; first=info['keys'][0]; B=basis(first); f=info['focalPx']; s.frame_end=info['keys'][-1]['frame']+1
        A=instance(s,caps,'actor_crew_dragon',M);A.rotation_mode='QUATERNION'
        for k in info['keys']:
            A.matrix_world=M@B@basis(k).inverted();fr=k['frame']+1
            A.keyframe_insert(data_path='location',frame=fr,group='Optical fit, m');A.keyframe_insert(data_path='rotation_quaternion',frame=fr,group='Optical fit, attitude')
        C=camera(s,f'cam_ref_{n:02}',M@B,first['fovY']);C['source_frame_zero']=True
        adapter_pos={1:(4.6,-2.2,5.85),2:(-3.8,-1.62,5.15),3:(0,-.6,7.85),4:(.22, -.39,2.88)}[n]
        P=instance(s,station,'set_iss_PMA',M@tf(adapter_pos,Matrix.Rotation(pi,3,'Y')));P.hide_render=True
        if n==1:
            p=transform_point(first,974,681,f/201,f);R=B.to_3x3()@Matrix.Rotation(radians(-3.7),3,'Z')
            instance(s,rail,'set_camera_side_harness',M@tf(p,R,(.971,.886,.98)))
        if n==2:
            p=transform_point(first,-345,791,3.98,f);R=B.to_3x3()@Matrix.Rotation(radians(-28),3,'Z')
            instance(s,station,'set_left_station_Jacket',M@tf(p,R,(.40,.48,.48)))
        if n==4:
            p=transform_point(first,1923,1003,2.15,f);R=B.to_3x3()
            instance(s,lip,'set_close_ISS_lip',M@tf(p,R,(1.04,1.08,1.)))
        settings(s,exposure={1:-.32,2:-.05,3:-.10,4:-1.25}[n]);world(s,{1:.014,2:.28,3:.007,4:.043}[n])
        d0={1:sun_in_camera(B,(.42,.82,.39)),2:sun_in_camera(B,(-.12,-.64,.76)),3:sun_in_camera(B,(.36,-.68,.64)),4:sun_in_camera(B,(.87,-.463,.16))}[n]
        k=lamp(s,'Primary sun · hard disk',mv(d0),{1:6.35,2:10.4,3:3.75,4:2.46}[n],angle=.0092,col=(1.,.963,.926))
        if n==1:
            cap=[o for c in caps.children if c.name.startswith('03') for o in c.objects]
            solar=[o for c in caps.children if c.name.startswith('04') for o in c.objects if any(token in o.name.lower() for token in ('solar','stabilizer fin'))]
            lamp_receivers(k,cap+solar+[o for o in rail.objects if o.type in ('MESH','CURVE')])
            # In view space the primary sun is from upper right. Use a much weaker
            # return from the station on the underside, with its hard shadow matte.
            lo=[o for c in caps.children if not c.name.startswith('03') for o in c.objects]
            ret=lamp(s,'Directional daylight return from ISS',mv((-.81,-.249,.533)),2.57,angle=.0026,col=(.93,.949,1.))
            lamp_receivers(ret,lo+[o for o in rail.objects if o.type in ('MESH','CURVE')])
            fin=lamp(s,'Grazing reflection on trunk fins and solar rim',mv((-.81,.55,.09)),.69,angle=.23,col=(.84,.91,1.))
            lamp_receivers(fin,[o for o in solar if 'fin' in o.name.lower() or 'solar bus' in o.name.lower()])
            q=shot1_matte(s)
            # A second off-camera strip cuts the lower dome out of the primary key.
            w=[(707,580),(725,290),(813,226),(863,228),(901,233),(938,237),(975,231),(1001,246),(1054,260),(1127,313),(1148,590)]
            cast_strip(s,B,f,d0,w,2.10,.60,'Hard key cutoff across the open cap')
            solar_lip=sun_in_camera(B,(.42,.82,.39)); vv=V(solar_lip).normalized(); outline=[]
            for x,y in [(222,420),(338,257),(388,274),(421,257),(471,237),(510,224),(553,213),(599,211),(645,208),(689,213),(765,234)]:
                ray=B.to_3x3()@V(((x-640)/f,(360-y)/f,-1.));C=B.translation
                qa=ray.x**2+ray.y**2;qb=2*(C.x*ray.x+C.y*ray.y);qc=C.x**2+C.y**2-2.013**2
                disc=max(0,qb*qb-4*qa*qc);t=(-qb-disc**.5)/(2*qa);p=C+t*ray;p+=vv*((-1.42-p.z)/vv.z);outline.append(p)
            if len(outline)>2:
                outline.extend([outline[-1]+V((1,-3,0)),outline[0]+V((-1,-3,0))]);blocker(s,'Station shadow on lower trunk laminate',outline)
        if n==2:
            refl=lamp(s,'Broad station return above the flare',mv(sun_in_camera(B,(.10,.44,.894))),2.03,angle=.54,col=(.94,.97,1.))
            # Beam hot only below the midline. The geometric mask does not show in camera.
            w=[(403,306),(528,305),(625,321),(732,329),(849,327),(959,339),(1054,345),(1150,324),(1150,-560),(402,-560)]
            cast_strip(s,B,f,d0,w,1.40,-.11,'Direct lower sunlight boundary')
            s['exposure_track']=json.dumps([[0,-.20],[25,-.2],[106,-.16],[168,-.06],[206,.01],[269,.06],[320,-.02],[381,.06],[419,.08],[479,.18]])
        if n==3:
            w=[(353,291),(452,292),(506,312),(575,325),(647,321),(723,309),(813,317),(893,319),(960,312),(1050,352),(1170,367),(1170,-600),(353,-600)]
            cast_strip(s,B,f,d0,w,1.18,-.12,'ISS shadow break across upper docking face')
        if n==4:
            # The absorber is station-side. The primary ray and the chrome grazing
            # reflection carry the bright sliver; there is no area or bounce fill.
            k.data.energy=2.41
            # Narrow reflected sunlight: this emitter can only reach the turned metal
            # and foil. The white ceramic, hinge and station lip stay under one sun.
            l=bpy.data.lights.new('Local glint as seen in the ring', 'SPOT');l.energy=88;l.spot_size=radians(27);l.spot_blend=.52;l.shadow_soft_size=.054;l.color=(1,.945,.885)
            o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o)
            aim=project_to_face(B,1090,569,f,.070); lightpos=aim+V(sun_in_camera(B,(.65,-.42,.62)))*1.20
            o.location=mv(lightpos);o.rotation_euler=(mv(aim)-o.location).to_track_quat('-Z','Y').to_euler()
            shine=[x for c in caps.children if c.name.startswith('02') for x in c.objects if any(token in x.name.lower() for token in ('hard capture','reflector lip','foil pleats','protected connector','chamfer','turned'))]
            lamp_receivers(o,shine)
            s['exposure_track']=json.dumps([[0,-1.48],[47,-1.32],[92,-1.13],[142,-.91],[197,-.76],[244,-.70],[286,-.60],[342,-.51],[382,-.45],[420,-.46],[478,-.47]])
        s.frame_set(1)

def make_studio(caps,station,mode):
    s=bpy.data.scenes.new('Study · '+mode);sw=1920;sh=1080
    settings(s,sw,sh,-.14,True);world(s,.25,True)
    instance(s,caps,'actor_crew_dragon',M)
    instance(s,station,'set_iss_PMA',M@tf((0,0,2.22), Matrix.Rotation(pi,3,'Y')))
    at=V((0,0,-1.72)); pos=V((-14.40,7.75,6.72)); R=(pos-at).to_track_quat('Z','Y')
    cam=camera(s,'cam_turntable',M@tf(pos,R),31.5);cam.data.type='ORTHO';cam.data.ortho_scale=13.08
    s.frame_end=180
    for f in [1,31,61,91,121,151,180]:
        a=TAU*(f-1)/179; p=Matrix.Rotation(a,3,'Y')@(pos-at)+at
        # Keep original horizon and a common camera for clay and beauty.
        o=mv(p);look=mv(at);cam.location=o;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(o-look).to_track_quat('Z','Y');cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f)
    if mode=='Clay':s.view_layers[0].material_override=MAT['Clay grey']
    lamp(s,'Large key',mv((-.55,.68,.55)),1850,col=(1.,.958,.89),kind='AREA',dist=7,size=5.)
    lamp(s,'Edge light',mv((.68,.46,-.5)),3700,col=(.63,.78,1.),kind='AREA',dist=10,size=7.5)
    lamp(s,'Interior bounce',mv((-.3,-.4,.8)),420,col=(.81,.91,1.),kind='AREA',dist=6,size=4.)
    lamp(s,'Daylight key',mv((-.70,-.27,.34)),1.25,angle=.20,col=(1.,.945,.89))
    s.frame_set(1)
    return s


def build(a):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='Asset construction (hidden library)'
    # Work in the active Scene for booleans and modifier evaluation.
    material_library();capsule();open_nose();trunk();iss();near_side_iss()
    caps=bundle(CAPSULE,[n for n in COLLECTIONS if n[:2] in ('01','02','03','04')]);st=COLLECTIONS[next(n for n in COLLECTIONS if n.startswith('05'))]
    rail=COLLECTIONS[next(n for n in COLLECTIONS if n.startswith('06'))];lip=COLLECTIONS[next(n for n in COLLECTIONS if n.startswith('07'))]
    make_shots(caps,st,rail,lip);studio=make_studio(caps,st,'Lit');make_studio(caps,st,'Clay')
    if not a.no_orbit:
        import importlib.util,types
        spec=importlib.util.spec_from_file_location('r2_orbit',HERE/'orbit-r2.py'); mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        mod.add_orbit(types.SimpleNamespace(**globals()),caps,st,lip,a.assets or HERE.parent/'scene'/'assets-r2')
    bpy.context.window.scene=studio;bpy.data.scenes.remove(s)


def device(s,mode):
    s.cycles.device='CPU'
    if mode=='CPU':return
    pr=bpy.context.preferences.addons['cycles'].preferences
    for kind in (['OPTIX','CUDA','HIP','ONEAPI'] if mode=='AUTO' else [mode]):
        try:
            pr.compute_device_type=kind;pr.refresh_devices();dev=[d for d in pr.devices if d.type==kind]
            if not dev:continue
            for d in pr.devices:d.use=d in dev
            s.cycles.device='GPU';print('CYCLES DEVICE',kind,[d.name for d in dev],flush=True);return
        except Exception as e:print('DEVICE',kind,str(e),flush=True)
    if mode!='AUTO':raise RuntimeError('No '+mode+' device')

def read_arg():
    pa=argparse.ArgumentParser();pa.add_argument('--build',action='store_true');pa.add_argument('--save',type=Path);pa.add_argument('--shot',choices=['1','2','3','4','lit','clay','orbit']);pa.add_argument('--frames',default='0');pa.add_argument('--out',type=Path,default=Path('work/render'));pa.add_argument('--scale',type=int,default=100);pa.add_argument('--samples',type=int,default=24);pa.add_argument('--device',default='AUTO');pa.add_argument('--threads',type=int,default=4);pa.add_argument('--raw',action='store_true');pa.add_argument('--glb',type=Path);pa.add_argument('--video',type=Path);pa.add_argument('--crf',type=int,default=17);pa.add_argument('--layer',choices=['beauty','clay','wire'],default='beauty');pa.add_argument('--assets',type=Path);pa.add_argument('--no-orbit',action='store_true')
    return pa.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])

def exp_track(s,i):
    if 'exposure_track' not in s:return
    ks=json.loads(s['exposure_track']);
    for (a,y),(b,z) in zip(ks,ks[1:]):
        if i<=b:
            w=(i-a)/(b-a);w=w*w*(3-2*w);s.view_settings.exposure=y+(z-y)*w;return
    s.view_settings.exposure=ks[-1][1]

def check_frames(txt,end):
    if txt=='all':return list(range(end))
    if ':' in txt:
        q=[int(v) for v in txt.split(':')];return list(range(q[0],q[1]+1,q[2] if len(q)>2 else 1))
    return [int(v) for v in txt.split(',')]

def export_glb(path):
    s=bpy.data.scenes['Study · Lit'];bpy.context.window.scene=s;s.frame_set(1)
    # Real objects are needed for stable nodes in glTF. Keep packed .blend authoritative for look.
    for row in list(s.objects):
        if row.type=='EMPTY' and row.instance_type=='COLLECTION':
            root=bpy.data.objects.new(row.name+'_root',None);s.collection.objects.link(root);root.matrix_world=row.matrix_world.copy();root.name=row.name
            for original in row.instance_collection.all_objects:
                if original.type not in ('MESH','CURVE'):continue
                ob=original.copy();s.collection.objects.link(ob);ob.parent=root;ob.matrix_basis=original.matrix_local.copy()
            bpy.data.objects.remove(row,do_unlink=True)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_active_scene=True,export_yup=True,export_cameras=False,export_lights=False,export_animations=False,export_apply=True)

def apply_layer(s, layer):
    if layer=='beauty':return
    s.view_settings.view_transform='AgX' if layer=='clay' else 'Standard';s.view_settings.exposure=-.25 if layer=='clay' else .0
    for o in s.objects:
        if o.type=='LIGHT':o.hide_render=True
    if layer=='clay':
        s.view_layers[0].material_override=bpy.data.materials['Clay grey']
        put=s.camera.matrix_world
        lamp(s,'Clay key',put.to_3x3()@V((-.51,.73,.60)),3.05,angle=.25,col=(1.,.98,.96))
        lamp(s,'Clay fill',put.to_3x3()@V((.72,-.34,.4)),.71,angle=.51,col=(.82,.9,1.))
        world(s,.135,True)
    else:
        m=bpy.data.materials.new('Engineering topology / outline and occluded cells');m.use_nodes=True
        nt=m.node_tree;nd=nt.nodes;lk=nt.links;nd.clear();out=nd.new('ShaderNodeOutputMaterial');E=nd.new('ShaderNodeEmission');wire=nd.new('ShaderNodeWireframe');wire.use_pixel_size=True;wire.inputs['Size'].default_value=.60
        mix=nd.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.007,.014,.025,1);mix.inputs[2].default_value=(.255,.71,.83,1)
        lk.new(wire.outputs[0],mix.inputs[0]);lk.new(mix.outputs[0],E.inputs['Color']);lk.new(E.outputs[0],out.inputs['Surface'])
        s.view_layers[0].material_override=m;world(s,0,False)
        s.cycles.use_denoising=False;s.cycles.max_bounces=1;s.cycles.use_adaptive_sampling=False

def render(a):
    shot=a.shot; s=bpy.data.scenes[f'Shot {int(shot):02}' if shot.isdigit() else ('Leave the frame' if shot=='orbit' else 'Study · '+shot.title())];bpy.context.window.scene=s
    device(s,a.device);s.cycles.samples=a.samples;s.render.resolution_percentage=a.scale;apply_layer(s,a.layer)
    s.render.threads_mode='FIXED';s.render.threads=a.threads
    if a.raw:
        if bpy.app.version>=(5,0,0):s.compositing_node_group=None
        else:s.use_nodes=False
    a.out.mkdir(parents=True,exist_ok=True)
    if a.video:
        import subprocess
        a.video.parent.mkdir(parents=True,exist_ok=True)
        filt='scale=out_color_matrix=bt709,format=yuv420p'
        if a.layer=='beauty' and a.shot.isdigit():
            filt='unsharp=5:5:-0.39:3:3:-0.19,colorbalance=bs=.014:rs=-.009:rh=.006:bh=-.005,scale=out_color_matrix=bt709,format=yuv420p,chromashift=cbh=1:crv=1,noise=c0s=2:c0f=t+u:c1s=1:c1f=t+u:c2s=1:c2f=t+u'
        cmd=['ffmpeg','-hide_banner','-loglevel','warning','-y','-f','image2pipe','-vcodec','png','-framerate','60000/1001','-i','pipe:0','-an','-vf',filt,'-threads','4','-c:v','libx264','-preset','veryfast','-g','60','-crf',str(a.crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(a.video)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    start=time.monotonic();frames=check_frames(a.frames,s.frame_end)
    try:
        for i in frames:
            p=a.out/('frame_%04d.png'%i if not a.video else 'pipe.png')
            if not a.video and p.exists() and p.stat().st_size>200:continue
            s.frame_set(i+1);
            if a.layer=='beauty':exp_track(s,i)
            s.render.filepath=str(p)
            bpy.ops.render.render(write_still=True)
            if a.video:proc.stdin.write(p.read_bytes());p.unlink()
            print(f'FRAME_OK {shot} {a.layer} {i} {time.monotonic()-start:.2f}',flush=True)
    finally:
        if a.video:proc.stdin.close();code=proc.wait();assert code==0,code

if __name__=='__main__':
    a=read_arg()
    if a.build:build(a)
    if a.save:
        a.save.parent.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.save),compress=True)
    if a.shot:render(a)
    if a.glb:export_glb(a.glb)
