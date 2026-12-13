"""Assemble the Earth and wide station for the continuous move. Inputs are NASA assets."""
import math
from math import sin,cos
from mathutils import Vector, Matrix, Quaternion

def add_orbit(r,caps,station,lip,assets):
    bpy=r.bpy; V=Vector; pi=math.pi; M=r.M
    assets=assets.resolve()
    imported=r.collection('08 · NASA station exterior, clean materials')
    previous=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(assets/'iss-nasa-current.glb'))
    bpy.context.view_layer.update()
    src=[o for o in bpy.data.objects if o not in previous]; mt=r.MAT
    r.material('Station pale heritage blankets',(.63,.65,.652),.47,.19,variants=[(.15,(.27,.28,.292)),(.89,(.76,.76,.741))],scale=4.8,bump=.016)
    r.material('Station titanium and shadows',(.20,.22,.238),.34,.69,variants=[(.05,(.063,.068,.074)),(.90,(.39,.413,.437))],scale=9,bump=.011)
    r.material('Station warm pipes',(.466,.399,.284),.42,.39,variants=[(.1,(.17,.155,.132)),(.91,(.65,.58,.478))],scale=7,bump=.004)
    r.material('Station solar graphite',(.021,.048,.077),.391,.41,variants=[(.12,(.014,.016,.024)),(.89,(.047,.082,.141))],scale=7,coat=.45,em=.08)
    # Make the thin solar cells read from across the station without copying UV artwork.
    solar=mt['Station solar graphite']; nt=solar.node_tree; nodes=nt.nodes;links=nt.links
    tc=nodes.new('ShaderNodeTexCoord'); W=nodes.new('ShaderNodeTexWave');W.wave_type='BANDS';W.bands_direction='Z';W.inputs['Scale'].default_value=5.1;W.inputs['Distortion'].default_value=.18
    S=nodes.new('ShaderNodeValToRGB');S.color_ramp.elements[0].position=.39;S.color_ramp.elements[1].position=.89;S.color_ramp.elements[0].color=(.011,.023,.046,1);S.color_ramp.elements[1].color=(.097,.071,.050,1)
    links.new(tc.outputs['Object'],W.inputs['Vector']);links.new(W.outputs['Fac'],S.inputs[0]);links.new(S.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    for ob in src:
        name=ob.name.lower()
        if ob.type!='MESH' or name.startswith(('04 (pma)','iss.','iss_root')) or name in ('iss','oc03-logo'):
            continue
        # Keep the actual truss, arrays, nodes, external payloads and arm geometry.
        original=ob.matrix_world.copy(); ob.parent=None
        T=Matrix.Translation((0,-21.32,.08))@Matrix.Rotation(pi,4,'Z');ob.matrix_world=T@original
        imported.objects.link(ob)
        for c in list(ob.users_collection):
            if c!=imported:c.objects.unlink(ob)
        for i,slot in enumerate(list(ob.material_slots)):
            key=slot.material.name.lower() if slot.material else ''
            if 'shiny_panel' in key:material='Station solar graphite'
            elif 'foil' in key:material='MLI foil'
            elif 'dark' in key or 'metal' in key or 'black' in key:material='Station titanium and shadows'
            elif 'olive' in key:material='Station warm pipes'
            else:material='Station pale heritage blankets'
            ob.material_slots[i].material=mt[material]
    for ob in src:
        if ob.name not in imported.objects:bpy.data.objects.remove(ob,do_unlink=True)
    # The reference asset includes PMA-2 geometry, but we substitute the local R2 adapter.
    collar=r.collection('09 · Continuous IDA / PMA join')
    for ob in station.objects:
        if any(s in ob.name for s in ('Harmony','truss','lattice')):continue
        copy=ob.copy();collar.objects.link(copy);copy.matrix_local=ob.matrix_local
    old=r.bpy.context.scene
    s=bpy.data.scenes.new('Leave the frame'); s.frame_end=750
    r.settings(s,1280,720,0.0,False); r.world(s,.032,False); s.cycles.max_bounces=4
    r.instance(s,caps,'actor_crew_dragon_docked',M)
    r.instance(s,collar,'set_heatshields_ida',M@r.tf((0,0,.266),Matrix.Rotation(pi,3,'Y')))
    r.instance(s,imported,'set_nasa_station',Matrix.Identity(4))
    first,last=r.FIT['shots']['4']['keys'][0],r.FIT['shots']['4']['keys'][-1]; B0=r.basis(first);BL=r.basis(last)
    F=r.FIT['shots']['4']['focalPx']
    # Original foreground, in the final relative coordinate system.
    p=r.transform_point(first,1923,1003,2.15,F)
    ghost=r.instance(s,lip,'set_camera_mount_close_edge',M@BL@B0.inverted()@r.tf(p,B0.to_3x3(),(1.04,1.08,1.)))
    ghost.hide_render=False;ghost.keyframe_insert('hide_render',frame=1);ghost.hide_render=True;ghost.keyframe_insert('hide_render',frame=129)
    camera=r.camera(s,'cam_leave_frame',M@BL,last['fovY']);camera.data.clip_start=.025;camera.data.clip_end=16000000
    camera.rotation_mode='QUATERNION'
    sun0=r.lamp(s,'Close contact key',r.mv(BL.to_3x3()@V((.87,-.463,.16))),2.35,angle=.0092,col=(1,.963,.926))
    sun1=r.lamp(s,'Orbital sun',r.mv((-.34,.73,.60)),.00,angle=.0092,col=(1,.948,.878))
    for frame,u in [(1,0),(78,0),(193,1),(750,1)]:
        sun0.data.energy=2.35*(1-u);sun0.data.keyframe_insert('energy',frame=frame);sun1.data.energy=3.0*u;sun1.data.keyframe_insert('energy',frame=frame)
    # Texture coordinates come from named NASA data assets, not any source footage.
    earth=r.collection('10 · NASA Blue Marble full-scale Earth');
    make_earth(r,assets,earth,s)
    focus=V((0,2.8,20.0))
    # Three control curves: lens exit, long pull, then almost 180 degrees in azimuth.
    def H(a,b,c,d,u):
        return ((1-u)**3)*V(a)+3*((1-u)**2)*u*V(b)+3*(1-u)*u*u*V(c)+u*u*u*V(d)
    def y2(v):return r.mv(v)
    start=BL.translation; start_f=-BL.to_3x3().col[2];start_up=BL.to_3x3().col[1]
    target0=start+3.99*start_f
    anchor=V((16.,9.2,-4.0)); curve_end=V((82.,32.,58.)); h0=math.atan2(curve_end.z-focus.z,curve_end.x)
    R0=math.hypot(curve_end.x,curve_end.z-focus.z)
    def smoother(x):return x*x*(3-2*x)
    frames=list(range(1,751,3))+[750]
    for f in frames:
        t=(f-1)/59.94005994
        if f<=27:
            frac=(f-1)/26; pos=start+V((.021,.036,0))*smoother(frac);target=target0+V((0,.007,0))*frac;up=start_up
            lens=last['fovY']+frac*.23
        elif f<=148:
            u=(f-27)/121;x=u*u*(2-u)
            pos=H(start+V((.021,.036,0)),(2.2,3.8,1.4),(5.4,6.6,-2.05),anchor,x)
            up=start_up.lerp(V((0,1,0)),smoother(u)).normalized()
            target=target0.lerp(V((0,.45,1.20)),smoother(u)); lens=last['fovY']+16.2*smoother(u)
        elif f<=312:
            u=(f-148)/164
            pos=H(anchor,(27,12.0,-6.0),(68,36,26),curve_end,u)
            up=V((0,1,0));target=V((0,.45,1.20)).lerp(focus,smoother(u)); lens=41.4+3.5*smoother(u)
        else:
            u=(f-312)/438;x=(.67*u+.33*smoother(u));az=h0+(math.radians(175))*x
            R=R0+34*smoother(u)-13*sin(pi*u); yy=32.+12*sin(pi*u)-3*u
            pos=focus+V((R*math.cos(az),yy-focus.y,R*math.sin(az)))
            up=V((.035*sin(pi*u),1,.018*sin(pi*u))).normalized();target=focus+V((0,2.8*sin(pi*u),-6*smoother(u)));lens=44.9-4.1*smoother(u)
        FWD=(target-pos).normalized();right=FWD.cross(up).normalized();up=right.cross(FWD)
        R=Matrix((y2(right),y2(up),-y2(FWD))).transposed()
        camera.location=y2(pos); camera.rotation_quaternion=R.to_quaternion();camera.data.lens=12/math.tan(math.radians(lens)/2)
        camera.keyframe_insert('location',frame=f);camera.keyframe_insert('rotation_quaternion',frame=f);camera.data.keyframe_insert('lens',frame=f)
    # Real variable exposure keeps the close frame connected to the opening.
    s['exposure_track']='[[0,-0.47],[34,-0.47],[110,-0.34],[194,-0.17],[315,-0.07],[749,-0.04]]'
    s.frame_set(1)
    return s

def make_earth(r,assets,col,sc):
    bpy=r.bpy;V=r.V;pi=math.pi
    def sphere(n,R,mat,center,reverse=False):
        vs=[]; rows=84; cols=168;fs=[];uv=[]
        # The Blue Marble cylindrical map runs north to south, west to east.
        for j in range(rows+1):
            lat=pi*(j/rows-.5)
            for i in range(cols+1):
                lon=2*pi*(i/cols-.5)
                vs.append((R*math.cos(lat)*math.cos(lon),R*math.cos(lat)*math.sin(lon),R*math.sin(lat)))
        stride=cols+1
        for y in range(rows):
            for x in range(cols):
                a=y*stride+x;fs.append((a,a+1,a+stride+1,a+stride));uv.append(((x/cols,y/rows),((x+1)/cols,y/rows),((x+1)/cols,(y+1)/rows),(x/cols,(y+1)/rows)))
        o=r.mesh(n,vs,fs,None,True,False);o.data.materials.append(mat)
        v=o.data.uv_layers.new(name='Equirectangular');
        for pp, row in zip(o.data.polygons,uv):
            for li,u in zip(pp.loop_indices,row):v.data[li].uv=u
        q=math.radians(-38);a=math.radians(21);pole=V((math.cos(a)*math.cos(q),math.cos(a)*math.sin(q),math.sin(a)))
        o.rotation_mode='QUATERNION';o.rotation_quaternion=pole.rotation_difference(r.mv((0,1,0)))
        o.location=r.mv(center);return o
    def image(n):
        a=bpy.data.images.load(str(assets/n));a.pack();return a
    def mat(n):
        m=bpy.data.materials.new(n);m.use_nodes=True;m.node_tree.nodes.clear();return m,m.node_tree.nodes,m.node_tree.links
    tile=image('blue-marble-base.jpg'); mask=image('blue-marble-clouds.jpg');mask.colorspace_settings.name='Non-Color'
    ground,N,L=mat('NASA Blue Marble Next Generation / Jul 2004');o=N.new('ShaderNodeOutputMaterial'); P=N.new('ShaderNodeBsdfPrincipled'); Tex=N.new('ShaderNodeTexImage');Tex.image=tile;Tex.extension='REPEAT'
    for a,b in [(Tex.outputs['Color'],P.inputs['Base Color']),(Tex.outputs['Color'],P.inputs['Emission Color']),(P.outputs[0],o.inputs[0])]:L.new(a,b)
    P.inputs['Roughness'].default_value=.55;P.inputs['Emission Strength'].default_value=.125;P.inputs['Specular IOR Level'].default_value=.18
    cm,N,L=mat('NASA Blue Marble observed cloud composite');o=N.new('ShaderNodeOutputMaterial');P=N.new('ShaderNodeBsdfPrincipled');P.inputs['Base Color'].default_value=(.82,.86,.92,1);P.inputs['Roughness'].default_value=.89
    P.inputs['Emission Color'].default_value=(.6,.65,.73,1);P.inputs['Emission Strength'].default_value=.14
    tex=N.new('ShaderNodeTexImage');tex.image=mask;tex.extension='REPEAT';rans=N.new('ShaderNodeValToRGB');rans.color_ramp.elements[0].position=.091;rans.color_ramp.elements[1].position=.85;rans.color_ramp.elements[1].color=(.90,.90,.90,1)
    tr=N.new('ShaderNodeBsdfTransparent');mix=N.new('ShaderNodeMixShader');L.new(tex.outputs['Color'],rans.inputs[0]);L.new(rans.outputs[0],mix.inputs[0]);L.new(tr.outputs[0],mix.inputs[1]);L.new(P.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],o.inputs[0])
    am,N,L=mat('Thin blue atmosphere / Fresnel');o=N.new('ShaderNodeOutputMaterial');P=N.new('ShaderNodeEmission');P.inputs[0].default_value=(.049,.28,.83,1);P.inputs[1].default_value=1.1
    geo=N.new('ShaderNodeNewGeometry'); dot=N.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';L.new(geo.outputs['Incoming'],dot.inputs[0]);L.new(geo.outputs['Normal'],dot.inputs[1]); val=N.new('ShaderNodeMath');val.operation='ABSOLUTE';L.new(dot.outputs['Value'],val.inputs[0]); rr=N.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].position=.003;rr.color_ramp.elements[0].color=(.97,.97,.97,1);rr.color_ramp.elements[1].position=.27;rr.color_ramp.elements[1].color=(.015,.015,.015,1);L.new(val.outputs[0],rr.inputs[0]);tr=N.new('ShaderNodeBsdfTransparent');mix=N.new('ShaderNodeMixShader');L.new(rr.outputs[0],mix.inputs[0]);L.new(tr.outputs[0],mix.inputs[1]);L.new(P.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],o.inputs[0])
    center=(0,-6_761_000,20.0)
    earth=sphere('Earth / Blue Marble 5400 by 2700',6_371_000, ground,center); clouds=sphere('Clouds / Blue Marble mosaic',6_379_000,cm,center);气=sphere('Thin orbital airglow',6_391_000,am,center)
    for ob in (earth,clouds,气):
        ob.visible_diffuse=False;ob.visible_glossy=False;ob.visible_transmission=False;ob.visible_shadow=False
    r.instance(sc,col,'set_earth_in_orbit',r.Matrix.Identity(4))
