# Soft north light, reflected light from the balcony, angled afternoon sunlight.
def aim(o,target):
    o.rotation_euler=(Vector(coords(*target))-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,xyz,target,power,color,width,height,kind='AREA'):
    la=bpy.data.lights.new(name,kind);la.energy=power;la.color=rgb(color)
    if kind=='AREA':
        la.shape='RECTANGLE';la.size=width;la.size_y=height
    else:la.angle=width
    o=bpy.data.objects.new(name,la);S.collection.objects.link(o);o.location=coords(*xyz);aim(o,target)
    return o
W=bpy.data.worlds.new('午後天空');S.world=W;W.use_nodes=True
bg=W.node_tree.nodes.get('Background')
env=socket(W.node_tree,'TexEnvironment')
env.image=bpy.data.images.load(str(ROOT/'studio/maps/city.exr'))
bg.inputs[1].default_value=2.25
# Use the original environment for bounced light. No photographed skyline in views or mirrors.
path=socket(W.node_tree,'LightPath')
sky=socket(W.node_tree,'MixRGB',Fac=path.outputs['Is Diffuse Ray'])
sky.inputs[1].default_value=(2.01,2.83,3.68,1)
W.node_tree.links.new(env.outputs[0],sky.inputs[2])
W.node_tree.links.new(sky.outputs[0],bg.inputs[0])
exec((ROOT/'studio/exterior.py').read_text())
light('窗外漫射',(-.24,1.48,-2.981),(0,.72,0),216,'#deedff',2.40,2.83).visible_glossy=False
light('午後日光',(-3.1,3.29,-7),(.15,.0,-.29),10.5,'#ffe5c3',.046,0,'SUN')
for x in [-1.1,1.1]:
    for z in [-1.90,.45,2.77]:
        light('室內漫反射',(x,2.615,z),(x,0,z),(8.25 if z>2 else 2.5),'#fff0e3',.16,.16)
light('書燈',(1.596,.984,1.099),(1.475,.788,1.117),2.34,'#ffcd8b',.13,.13)
# Presets: eye, focus, 35 mm focal length, f-stop, canvas ratio.
views={
 'balcony':((.021,1.47,-1.643),(-.039,.807,-4.62),15.85,10,1.333),
 'outside':((-.399,1.635,-3.086),(-.361,1.585,-4.608),23.87,12,1.333),
 'street':((-.429,1.467,-4.298),(.486,-.054,-24.9),28.85,11,1.333),
 'window':((-1.36,1.47,1.35),(.647,.955,-1.198),20.8,8,1.56),
 'linen':((-1.48,1.46,-1.22),(1.22,.78,-.045),31,5.6,1.58),
 'mochi':((-.69,1.23,-1.157),(1.414,.494,-1.68),30,4,1.5),
 'corner':((.49,1.08,-.99),(-1.61,.49,.315),33,4,1.5),
 'detail':((.325,.88,-1.529),(1.37,.586,-1.034),56,3.6,1.50),
 'entry':((.281,1.446,1.137),(-1.615,1.089,2.714),21,7,1.56),
 'desk':((-.51,1.367,2.392),(1.41,.92,1.243),29,5,1.56),
 'reverse':((-.28,1.53,-2.236),(-.024,.973,2.16),19.8,9,1.58),
 'storage':((-1.64,1.56,2.788),(1.448,1.133,1.82),24,7,1.56),
 'media':((-.10,1.39,-.14),(-1.854,.985,-1.223),23,5,1.5),
 'threshold':((-.928,1.451,.722),(.016,1.085,3.416),23,7,1.56),
 'all':((-.37,1.58,2.76),(.04,.90,-1.19),19,9,1.58)
}
def camera(key):
    eye,focus,lens,stop,ar=views[key]
    ca=bpy.data.cameras.new(key);ca.lens=lens;ca.clip_start=.015
    o=bpy.data.objects.new(key,ca);S.collection.objects.link(o);o.location=coords(*eye);aim(o,focus)
    ca.dof.use_dof=True;ca.dof.focus_distance=(Vector(coords(*focus))-o.location).length;ca.dof.aperture_fstop=stop;ca.dof.aperture_blades=8
    return o
cameras={key:camera(key) for key in views}
S.camera=cameras['all']
(cache/'shots.json').write_text(json.dumps(views))
if args.save:
    bpy.ops.file.pack_all()
    S.render.resolution_x=2560;S.render.resolution_y=1620
    bpy.ops.wm.save_as_mainfile(filepath=str(cache/'Room-Tour.blend'),compress=True)
for key in args.views.split(','):
    if key=='none':continue
    S.camera=cameras[key]
    S.render.resolution_x=args.width;S.render.resolution_y=round(args.width/views[key][-1])
    S.render.filepath=str(cache/f'{key}-{args.width}.png')
    bpy.ops.render.render(write_still=True)
if args.export or args.bake:exec((ROOT/'studio/export.py').read_text())
