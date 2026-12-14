import bpy,json,sys,math,os,numpy as np
J=json.load(open('cams.json')); SIZE={'paris':(2880,1607),'library':(4096,4096)}
for k in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; f,cy,yaw,X,Z,H=J[k]; W,Hh=SIZE.get(k,(2880,2150)); D=np.load(f'mesh-{k}.npz')
    for n in 'TSC':
        me=bpy.data.meshes.new(n); F=D[n+'f']; me.from_pydata(D[n+'v'].tolist(),[],F.tolist()); uv=me.uv_layers.new(); uv.data.foreach_set('uv',D[n+'u'][F.ravel()].astype(np.float32).ravel())
        m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(f't{n}-{k}.png')); t.interpolation='Cubic'; t.extension='EXTEND'
        e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0]); me.materials.append(m)
        b=bpy.data.objects.new(n,me); sc.collection.objects.link(b); b.rotation_euler=(0,0,yaw); b.location=(X,Z,0)
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); co.location=(0,0,H); co.rotation_euler=(math.pi/2,0,0); sc.camera=co
    c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.lens=f*1000/W*36; c.shift_y=(cy*1000-Hh/2)/W; c.clip_start=.01
    sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=False; sc.cycles.filter_width=1.2; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=W; sc.render.resolution_y=Hh; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=os.path.abspath(f'x-{k}.png'); bpy.ops.render.render(write_still=True)
