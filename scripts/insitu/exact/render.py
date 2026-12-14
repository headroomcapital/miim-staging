# blender -b --python render.py -- key   : exact table from the fitted camera -> r-{key}.png (RGBA) + id masks m-{key}.png (R=top slab, G=columns)
import bpy, json, sys, math
from mathutils import Vector
keys=sys.argv[sys.argv.index('--')+1:]; J=json.load(open('cams.json'))
META={'farmhouse':('i','cobalt','brass',-1),'cafe':('ii','yellow','brass',-1),'canal':('i','stone','aluminium',0),'birch-cool':('ii','cobalt','aluminium',1),'birch-mvs':('i','yellow','brass',0),'walnut':('i','yellow','aluminium',1),
'kitchen':('ii','plum','brass',-1),'paris':('i','plum','brass',0),'terracotta':('i','plum','brass',-1),'terrazzo':('ii','plum','brass',1),'library':('i','cobalt','brass',1)}
SIZE={k:(2880,2150) for k in META}; SIZE['paris']=(2880,1607); SIZE['library']=(4096,4096)
def lin(h): 
    v=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return [(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in v]+[1]
COL={'yellow':'DFE145','stone':'DCD3C4','cobalt':'25227B','plum':'502D38'}
for k in keys:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; o,c,m,side=META[k]; f,cy,yaw,X,Z,H=J[k]; W,Hh=SIZE[k]
    L=2.1 if o=='i' else 1.0; cols=[-.525,.525] if o=='i' else [0]
    def mat(n,base,metal,rough,emit=None):
        a=bpy.data.materials.new(n); a.use_nodes=True; nt=a.node_tree
        if emit: 
            e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=emit; nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]); return a
        b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=base; b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough; return a
    top=mat('top',lin(COL[c]),0,.45); leg=mat('leg',[.62,.46,.27,1] if m=='brass' else [.62,.62,.63,1],1,.28)
    # slab: rounded rectangle, R55, 38 thick
    pts=[];R=.055
    for sx,sy,t0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(33): t=math.radians(t0+90*i/32); pts.append((sx*(L/2-R)+R*math.cos(t),sy*(.5-R)+R*math.sin(t)))
    n=len(pts); V=[(x,y,.722) for x,y in pts]+[(x,y,.76) for x,y in pts]; F=[list(range(n))[::-1],list(range(n,2*n))]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]
    me=bpy.data.meshes.new('slab'); me.from_pydata(V,[],F); slab=bpy.data.objects.new('slab',me); sc.collection.objects.link(slab); slab.data.materials.append(top)
    b=slab.modifiers.new('b','BEVEL'); b.width=.0015; b.segments=3; b.limit_method='ANGLE'
    objs=[slab]; legs=[]
    for cx in cols:
        bpy.ops.mesh.primitive_cylinder_add(vertices=256,radius=.2,depth=.722,location=(cx,0,.361)); q=bpy.context.object; bpy.ops.object.shade_smooth(use_auto_smooth=True); q.data.materials.append(leg); objs.append(q); legs.append(q)
    e=bpy.data.objects.new('root',None); sc.collection.objects.link(e)
    for q in objs: q.parent=e
    # image x = right, depth = +Y ; fit: x=c*px - s*pz + X, z=s*px + c*pz + Z
    e.rotation_euler=(0,0,yaw); e.location=(X,Z,0)
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); co.location=(0,0,H); co.rotation_euler=(math.pi/2,0,0); sc.camera=co
    cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=f*1000/W*36; cam.shift_y=(cy*1000-Hh/2)/W; cam.clip_start=.01
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.76,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    def area(loc,size,en):
        l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=en; lo=bpy.data.objects.new('a',l); lo.location=loc; sc.collection.objects.link(lo); lo.rotation_euler=(Vector((X,Z,.5))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    s=side if side else 1; area((X+s*2.6,Z-.6 if side else Z+2.5,1.9),1.6,90); area((X-s*2.2,Z-2,2.2),1.2,18)
    sc.render.engine='CYCLES'; sc.cycles.samples=64; sc.cycles.use_denoising=True; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=W; sc.render.resolution_y=Hh; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=f'//r-{k}.png'
    import os; sc.render.filepath=os.path.abspath(f'r-{k}.png'); bpy.ops.render.render(write_still=True)
    a=mat('a',None,0,0,(1,0,0,1)); g=mat('g',None,0,0,(0,1,0,1)); slab.data.materials[0]=a
    for q in legs: q.data.materials[0]=g
    sc.cycles.samples=16; sc.cycles.use_denoising=False; sc.render.filepath=os.path.abspath(f'm-{k}.png'); bpy.ops.render.render(write_still=True)
