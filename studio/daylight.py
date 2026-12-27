"""Daylight study. All design coordinates in metres, Y up until passed to Blender."""
import bpy, math, json, os, sys, time, argparse, random, bmesh
import numpy as np
from math import sin,cos,pi,sqrt,exp
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
cache=ROOT/'cache'
parser=argparse.ArgumentParser()
parser.add_argument('--width',type=int,default=840)
parser.add_argument('--samples',type=int,default=12)
parser.add_argument('--views',default='window')
parser.add_argument('--save',action='store_true')
parser.add_argument('--export',action='store_true')
parser.add_argument('--bake',action='store_true')
parser.add_argument('--cpu',action='store_true')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.render.engine='CYCLES'
S.cycles.samples=args.samples
S.cycles.max_bounces=10
S.cycles.diffuse_bounces=6
S.cycles.glossy_bounces=4
S.cycles.transparent_max_bounces=12
S.cycles.use_denoising=True
S.cycles.use_adaptive_sampling=True
S.cycles.adaptive_threshold=.013
S.cycles.sample_clamp_indirect=8
S.cycles.caustics_reflective=False
S.cycles.caustics_refractive=False
S.render.use_persistent_data=True
S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGB'
S.render.image_settings.color_depth='8'
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=0.15
if not args.cpu:
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='METAL'
        prefs.refresh_devices()
        for dev in prefs.devices:dev.use=dev.type=='METAL'
        if any(dev.use for dev in prefs.devices):S.cycles.device='GPU'
    except Exception as e:print(e)
print('CYCLES DEVICE',S.cycles.device,flush=True)
G=json.loads((cache/'geometry.json').read_text())
blob=(cache/'geometry.bin').read_bytes()
rand=random.Random(8340)
materials={}
def rgb(hex):
    if not isinstance(hex,str):return tuple(hex)
    c=[v/255 for v in bytes.fromhex(hex.strip('#'))]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)
def socket(nt,typ,**kwargs):
    n=nt.nodes.new('ShaderNode'+typ)
    for k,v in kwargs.items():
        if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,n.inputs[k.replace('_',' ')])
        else:n.inputs[k.replace('_',' ')].default_value=v
    return n
def image(nt,path,uv,non=False):
    n=socket(nt,'TexImage',Vector=uv)
    n.image=bpy.data.images.load(str(path),check_existing=True)
    if non:n.image.colorspace_settings.name='Non-Color'
    return n.outputs[0]
def mul(nt,a,b,blend='MULTIPLY',fac=1):
    n=socket(nt,'MixRGB',Fac=fac);n.blend_type=blend
    for i,v in enumerate([a,b],1):
        if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,n.inputs[i])
        else:n.inputs[i].default_value=(*v,1)
    return n.outputs[0]
def ramp(nt,v,col1,col2,lo=.22,hi=.78):
    r=socket(nt,'ValToRGB',Fac=v)
    for e,c,pos in zip(r.color_ramp.elements,[col1,col2],[lo,hi]):
        e.color=(*rgb(c),1);e.position=pos
    return r.outputs[0]
def mat(key,hex,rough=.6,metal=0,kind='',sheen=0,scale=1,glow=0):
    m=bpy.data.materials.new(key);m.use_nodes=True
    nt=m.node_tree;p=nt.nodes.get('Principled BSDF');c=rgb(hex)
    m.diffuse_color=(*c,1);m.roughness=rough;m.metallic=metal;m['kind']=kind;m['scale_']=scale
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    p.inputs['Base Color'].default_value=(*c,1)
    if glow:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=glow;m['glow']=glow
    if sheen:p.inputs['Sheen Weight'].default_value=sheen;p.inputs['Sheen Roughness'].default_value=.66
    def link(pin,value):nt.links.new(value,p.inputs[pin])
    tc=socket(nt,'TexCoord');world=tc.outputs['Object']
    uv=socket(nt,'VectorMath',Vector=tc.outputs['UV']);uv.operation='SCALE';uv.inputs[3].default_value=scale
    uv=uv.outputs[0]
    def noise(vec,scale,detail=3):return socket(nt,'TexNoise',Vector=vec,Scale=scale,Detail=detail,Roughness=.66).outputs[0]
    maps=ROOT/'studio/maps'
    if kind in ['oak','tile','desk','shelf']:
        d=image(nt,maps/'oak_veneer_03_diff_2k.jpg',uv)
        val=socket(nt,'HueSaturation',Color=d,Saturation=.75,Value=1.08).outputs[0]
        link('Base Color',mul(nt, socket(nt,'BrightContrast',Color=val,Contrast=(.55 if kind=='tile' else .22)).outputs[0],c))
        norm=image(nt,maps/'oak_veneer_03_nor_gl_2k.jpg',uv,True)
        link('Normal',socket(nt,'NormalMap',Color=norm,Strength=.24 if kind=='tile' else .52).outputs[0])
        var=image(nt,maps/'oak_veneer_03_rough_2k.jpg',uv,True)
        link('Roughness',ramp(nt,var,[rough-.10]*3,[rough+.105]*3,.18,.85))
        if kind=='tile':p.inputs['Coat Weight'].default_value=.23;p.inputs['Coat Roughness'].default_value=.26
    if kind=='walnut':
        d=image(nt,ROOT/'assets/table/walnut-top.jpg',uv)
        link('Base Color',mul(nt,d,c))
        link('Normal',socket(nt,'Bump',Height=d,Strength=.26,Distance=.00085).outputs[0])
        p.inputs['Coat Weight'].default_value=.26;p.inputs['Coat Roughness'].default_value=.26
    if kind in ['fabric','mochi','twill','pique','plaid']:
        d=image(nt,maps/'rough_linen_diff_2k.jpg',uv)
        fiber=socket(nt,'RGBToBW',Color=d).outputs[0]
        base=ramp(nt,fiber,[.56]*3,[1.35]*3,.19,.49)
        mottling=noise(world,460 if kind=='mochi' else 265,2)
        tweed=ramp(nt,mottling,[.36]*3,[1.48]*3,.32,.68)
        base=mul(nt,base,tweed,fac=.82 if kind=='mochi' else .36)
        if kind=='plaid':
            sep=socket(nt,'SeparateXYZ',Vector=uv)
            for axis in [0,1]:
                n=socket(nt,'Math');n.operation='FRACT';nt.links.new(sep.outputs[axis],n.inputs[0])
                band=ramp(nt,n.outputs[0],'#747778','#ffffff',.46,.48)
                base=mul(nt,base,band,fac=.7)
        if kind=='mochi':
            pat=image(nt,ROOT/'assets/sofas/fabrics/linen-gray.jpg',uv)
            base=mul(nt,base,pat,fac=.60)
        link('Base Color',mul(nt,base,c))
        norm=image(nt,maps/'rough_linen_nor_gl_2k.jpg',uv,True)
        nn=socket(nt,'NormalMap',Color=norm,Strength=.62 if kind=='mochi' else .44)
        bump=socket(nt,'Bump',Height=mottling,Strength=.34,Distance=.00065,Normal=nn.outputs[0])
        if kind in ['twill','pique']:
            cloth=socket(nt,'TexWave',Vector=uv,Scale=19,Distortion=.32,Detail=2)
            cloth.bands_direction='Y'
            bump=socket(nt,'Bump',Height=cloth.outputs[0],Strength=.55,Distance=.0012,Normal=bump.outputs[0])
        link('Normal',bump.outputs[0])
    if kind in ['wall','ceramic','stone']:
        v=noise(world,3.4)
        if kind=='ceramic':
            vec=socket(nt,'VectorMath',Vector=world);vec.operation='MULTIPLY';vec.inputs[1].default_value=(1.1,1.1,36)
            v=noise(vec.outputs[0],3.3,4)
        span=.026 if kind=='wall' else .09
        link('Base Color',ramp(nt,v,np.array(c)*(1-span),np.array(c)*(1+span)))
        link('Normal',socket(nt,'Bump',Height=noise(world,285),Strength=.21,Distance=.00045).outputs[0])
    if kind=='glass':
        # Thin glazing: retain Fresnel reflections and transmit the direct sun.
        fr=socket(nt,'Fresnel',IOR=1.47);tr=socket(nt,'BsdfTransparent',Color=(.96,.986,.99,1))
        mx=socket(nt,'MixShader',Fac=fr.outputs[0])
        nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(p.outputs[0],mx.inputs[2])
        nt.links.new(mx.outputs[0],nt.nodes['Material Output'].inputs[0])
    for i,n in enumerate(nt.nodes):
        if n not in [p,nt.nodes['Material Output']]:n.location=(-1160+(i%5)*190,720-400*(i//5))
    materials[key]=m
    return m
wall=mat('暖白漆','#eae8df',.86,kind='wall')
trim=mat('白色平光漆','#f3f1e9',.7,kind='wall')
gray=mat('雲灰釉面磚','#bcb9b4',.28,kind='ceramic')
grout=mat('淺灰填縫','#a09a92',.68)
white=mat('象牙白 ABS','#ebeae4',.36)
black=mat('石墨黑','#252729',.45,.14)
frame=mat('陽極鋁框','#343739',.27,.62)
metal=mat('拉絲金屬','#b0b1ae',.25,.8)
polish=mat('亮面金屬','#d4d6d3',.16,.93)
door=mat('玄關烤漆','#434643',.43,.08)
glass=mat('玻璃','#dbebf0',.045,1,'glass')
oak=mat('原木床架','#d9cfc5',.42,0,'oak')
oakdark=mat('陰面木料','#b8a591',.47,0,'oak')
shelf=mat('深色木架','#975e38',.41,0,'shelf')
walnut=mat('胡桃木','#ccb69f',.38,0,'walnut')
walleg=mat('實木腳','#9c785c',.43,0,'walnut')
sheet=mat('霧灰精梳棉','#cecfc9',.8,0,'fabric',.2,3.8)
sofa=mat('亞麻灰貓抓布','#aaa7a0',.83,0,'mochi',.29,1.15)
seam=mat('拷克滾邊','#99978d',.79,0,'',.2)
refrig=mat('冰箱不鏽鋼','#a6a5a0',.36,.64)
tv=mat('關機螢幕','#14171a',.102,.34)
rubber=mat('橡膠邊條','#151718',.56)
items={}
def coords(x,y,z):return (x,-z,y)
def mesh(n,v,f,m,uv=None,norm=None,smooth=True,group=None):
    me=bpy.data.meshes.new(n)
    verts=np.asarray(v,dtype=np.float32)[:,[0,2,1]].copy();verts[:,1]*=-1
    f=np.asarray(f,np.int32)
    me.vertices.add(len(verts));me.vertices.foreach_set('co',verts.ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype=np.int32))
    me.update(calc_edges=True)
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
    if uv is not None:
        lyr=me.uv_layers.new(name='Weave')
        lyr.data.foreach_set('uv',np.asarray(uv,dtype=np.float32)[f.ravel()].ravel())
    if norm is not None:
        nn=norm[:,[0,2,1]].copy();nn[:,1]*=-1;me.normals_split_custom_set_from_vertices(nn)
    return wrap(n,me,m,group)
def wrap(n,me,m,group=None):
    o=bpy.data.objects.new(n,me);me.materials.append(m)
    if group:
        if group not in items:
            items[group]=bpy.data.collections.new(group);S.collection.children.link(items[group])
        items[group].objects.link(o)
    else:S.collection.objects.link(o)
    return o
def bevel(o,r,s=3):
    if r:
        md=o.modifiers.new('微倒角','BEVEL');md.width=r;md.segments=s;md.harden_normals=True
        md=o.modifiers.new('平面法線','WEIGHTED_NORMAL');md.keep_sharp=True
    return o
def box(name,x,y,z,w,h,d,m,r=0,group='細節',offset=None):
    dat=np.array([[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1],[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1]])*[w/2,h/2,d/2]
    faces=np.array([[0,1,2,3],[5,4,7,6],[3,2,6,7],[4,5,1,0],[4,0,3,7],[1,5,6,2]])
    v=dat[faces.ravel()]
    uv=np.zeros((24,2))
    off=offset if offset is not None else [rand.random(),rand.random()]
    for i,ax in enumerate([[0,1],[0,1],[0,2],[0,2],[2,1],[2,1]]):
        if [w,h,d][ax[0]]<[w,h,d][ax[1]] and m.get('kind')!='tile':ax.reverse()
        uv[i*4:i*4+4]=v[i*4:i*4+4][:,ax]+off
    o=mesh(name,v,np.arange(24).reshape((6,4)),m,uv,smooth=False,group=group)
    o.location=coords(x,y,z)
    if r:
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-6);bm.to_mesh(o.data);bm.free()
        bevel(o,r)
    return o
def tube(n,pts,r,m,group='細節',closed=False,sides=8):
    a=np.array(pts,dtype=float)
    count=len(a);tang=np.roll(a,-1,0)-np.roll(a,1,0)
    if not closed:tang[0]=a[1]-a[0];tang[-1]=a[-1]-a[-2]
    tang/=np.maximum(1e-9,np.linalg.norm(tang,axis=1)[:,None])
    normal=np.eye(3)[np.argmin(np.abs(tang[0]))];n1=[]
    for t in tang:
        normal=normal-t*np.dot(t,normal);normal/=max(1e-9,np.linalg.norm(normal));n1.append(normal)
    n1=np.array(n1);n2=np.cross(tang,n1)
    th=np.arange(sides)*2*pi/sides
    pts=a[:,None,:]+r*(n1[:,None,:]*np.cos(th)[None,:,None]+n2[:,None,:]*np.sin(th)[None,:,None])
    a=np.arange(count*sides).reshape((count,sides));b=np.roll(a,-1,axis=1)
    f=np.stack([a,b,np.roll(b,-1,0),np.roll(a,-1,0)],axis=-1)
    if not closed:f=f[:-1]
    return mesh(n,pts.reshape((-1,3)),f.reshape((-1,4)),m,group=group)
def cylinder(n,x,y,z,r,h,m,group='細節',segments=48,edge=0,axis='y'):
    me=bpy.data.meshes.new(n);bm=bmesh.new()
    bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=segments,radius1=r,radius2=r,depth=h)
    bm.to_mesh(me);bm.free();o=wrap(n,me,m,group);o.location=coords(x,y,z)
    if axis=='x':o.rotation_euler.y=pi/2
    if axis=='z':o.rotation_euler.x=pi/2
    for p in me.polygons:p.use_smooth=len(p.vertices)==4
    return bevel(o,edge)
def grid(n,xyz,uv,m,group,flip=False):
    a=np.arange(xyz.shape[0]*xyz.shape[1]).reshape(xyz.shape[:2])
    f=np.stack([a[:-1,:-1],a[1:,:-1],a[1:,1:],a[:-1,1:]],axis=-1).reshape((-1,4))
    if flip:f=f[:,::-1].copy()
    return mesh(n,xyz.reshape((-1,3)),f,m,uv.reshape((-1,2)),group=group)
# Preserve all structural and furniture transforms, replace only the finish layers.
def sat01(x):return np.clip(x,0,1)
def original():
    for rec in G['meshes']:
        n,ma,par=rec['name'],rec['material'],rec['parents']
        if n in ['瓷磚細紋','柱面瓷磚細紋','桌上筆記本','椅背上的黑衣','黑衣袖褶','桌面小物','基座板接縫','中央模組接合陰影']:continue
        if ma=='布料車縫':continue
        k=rec['n']
        def read(which,dims=3):return np.frombuffer(blob,np.float32,k*dims,rec[which]).reshape(-1,dims).copy()
        v,norm,uv=read('p'),read('nor'),read('uv',2)
        f=np.frombuffer(blob,np.uint32,rec['tri']*3,rec['idx']).reshape((-1,3))
        mn=v.min(0);mx=v.max(0);w,h,d=mx-mn;x,y,z=(mx+mn)/2
        m={'floor':grout,'wall':wall,'trim':trim,'gray':gray,'grout':grout,'white':white,'wood':oak,'woodDark':oakdark,'black':black,'metal':metal,'door':door,'bedding':sheet}.get(ma,door)
        group='原室'
        if '兩張沙發擺設' in par:
            group=par[1];m=sofa if ma=='照片參考亞麻貓抓布' else rubber
        if '胡桃木圓邊桌' in par:
            group='胡桃邊桌';m=walnut if n=='茶幾桌面' else walleg
            if n=='外撇實木桌腳':
                base=v[v[:,1]<mn[1]+.012].mean(axis=0)
                cylinder('止滑腳墊',base[0],.0037,base[2],.013,.0074,rubber,group,edge=.001)
        if '三層木架' in par:
            group='三層架';m=shelf if n and '腳墊' not in n else black
        if '單一冰箱' in par:
            group='冰箱';m=white if '內' in n or '置物' in n else (black if '把手' in n else refrig)
        if n=='電視螢幕':m=tv
        for grouping in ['衣櫥','門旁木製衣帽架','入口門組','浴室門組']:
            if grouping in par:group=grouping
        if n in ('窗鋁框左','窗鋁框右','窗中柱','窗橫框','窗下門檻'):m=frame;group='窗框'
        if n=='椅子座面':m=sheet
        if m in (oak,oakdark,shelf,walleg,sheet):
            sel=np.abs(norm).argmax(1)
            off=np.array([rand.random(),rand.random()])
            for ax in range(3):
                a,b=sorted([i for i in range(3) if i!=ax],key=lambda j:(mx-mn)[j],reverse=True)
                uv[sel==ax]=v[sel==ax][:,[a,b]]+off
        if n=='床基座':
            # Flush toe moulding and shadow break along the plinth. Original support envelope stays intact.
            for i in range(3):
                box('床尾飾板',.163,.132,.035+(i-1)*.503,.005,.222,.501,oak,.001,'床座')
            for sign in (-1,1):
                box('側板',1.105,.132,.035+sign*.761,1.865,.222,.004,oak,.001,'床座')
            m=oakdark
        if n in ['灰色下牆磚','嵌牆柱下段灰磚']:
            for j in [1,2]:
                box('瓷磚填縫',x,j/3,z,w+.00035,.0012,d+.00035,grout,group='原室')
        if n=='內縮低底座':
            v[:,0]=x+(v[:,0]-x)*.85;v[:,2]=z+(v[:,2]-z)*.94
        if m==sofa:
            # The front seam counts towards overall depth. Reserve 2.2 mm within the front cap.
            if '扶手' in n:
                v[:,0]+=.00218*sat01((mn[0]+.23-v[:,0])/.165)
                mn[0]=v[:,0].min()
            # Tighten loose diagonal gaps where the foam panels meet while preserving measured extents.
            t=(v-mn)/(mx-mn)*2-1
            if '座墊' in n:
                for axis in [0,1,2]:
                    a=t[:,axis]
                    v[:,axis]+=a*(1-a*a)*[.028,.012,.031][axis]
            if '靠背' in n or '扶手' in n:
                a=t[:,2];v[:,2]+=a*(1-a*a)*(.021 if d<.4 else .035)
            # Slight tension folds at the two end caps only.
            ty=t[:,1];tz=t[:,2]
            waves=.00165*np.sin(ty*24+tz*3)*np.exp(-((np.abs(ty)-.77)/.24)**2)
            v+=norm*waves[:,None]
            v[:]=(v-v.min(0))/(v.max(0)-v.min(0))*(mx-mn)+mn
            # Return a little more foam to the skirt and the creases of the upholstered pieces.
            u=(v[:,1]-.05)/(h+.00001)
            low=(1-np.clip(u,0,1))**2
            v[:,1]-=low*.024
            # Each panel has a rounded toe, softly pressed against its neighbour.
            if '扶手' in n or '側靠背' in n:
                inward=-1 if z>-.96 else 1
                v[:,2]+=inward*(.026*low+.022*np.sin(u*math.pi)**2)*np.clip(.5+inward*t[:,2],0,1)
            if '座墊' in n:
                v[:,2]+=t[:,2]*(.012*low+.011*(np.abs(t[:,1])**1.4))*(1 if x>0 else np.where(t[:,2]>0,1,0))
                v[:,2]=np.clip(v[:,2],-.115 if x<0 else -2.62,.835 if x<0 else -.70)
            if '靠背' in n or '扶手' in n:
                v[:,0]+=(-1 if x>0 else 1)*np.clip((.4-v[:,1])*1.6,0,.44)*(.050 if '靠背' in n and '側靠' not in n else .0)*np.clip(.5+(-1 if x>0 else 1)*t[:,0],0,1)

            if '座墊' in n:
                v[:,1]=np.minimum(.44,v[:,1])
                target=.66 if x>0 else .62
                v[:,0]=mx[0]-target*(v[:,0].max()-v[:,0])/np.ptp(v[:,0])
            # Twin raised French seams aligned to the vertical front cap.
            if '扶手' in n or '側靠背' in n or '座墊' in n:
                front=1 if x<0 else -1
                frontx=mx[0] if front==1 else mn[0]
                for side in ([1] if '座墊' not in n else ([] if x<0 else [1 if z< -1.66 else -1])):
                    fz=z+side*d*(.045 if '座墊' not in n else .475)
                    from mathutils.bvhtree import BVHTree
                    tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
                    for shift in [-.002,.002]:
                        pts=[]
                        for a in np.linspace(.012,.826 if '座墊' in n else .869,90):
                            h0=mn[1]+h*a
                            rz=fz+(.012*sin(3.4*a)-.007 if '座墊' not in n else 0)+shift
                            hit,no,_,_=tree.ray_cast((frontx+front*.12,h0,rz),(-front,0,0))
                            if hit is not None:pts.append(tuple(hit+no*.00075))
                        if len(pts)>10:tube('雙針滾邊',pts,.00135,seam,group,sides=6)
        if m==sofa or n in ['內縮低底座','床墊']:
            # Weld the coincident vertices, preserving all texture seams as loop data.
            o=mesh(n,v,f,m,uv,group=group)
            bm=bmesh.new();bm.from_mesh(o.data)
            bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.000015)
            bm.to_mesh(o.data);bm.free();o.data.update()
        else:
            o=mesh(n or '五金',v,f,m,uv,norm,group=group)
        if n in ('窗鋁框左','窗鋁框右','窗中柱','窗橫框'):o['frame']=1
original()
for part in ['MOCHI 兩人座','MOCHI 轉角單人']:
    # Refit the welt together with the foam. The visible outside faces stay on their DM planes.
    obs=[o for o in items[part].objects if '扶手' in o.name or '側靠背' in o.name or '雙針滾邊' in o.name]
    target=1.105 if '兩人' in part else -1.145
    minmax=min if target>0 else max
    edge=minmax(minmax(v.co.x for v in o.data.vertices) for o in obs)
    for o in obs:
        for pt in o.data.vertices:pt.co.x+=(target-edge)*max(0.,1.-((pt.co.x-edge)/.14)**2)**2
        o.data.update()
def surfaces():
    # 60cm wood-print ceramic, with independent bookmatching and 1.4 mm grout.
    tiles=[mat('木紋地磚 '+str(i),tuple(np.array(rgb('#e0ceb7'))*j),.36+.012*i,0,'tile') for i,j in enumerate([.94,1,.90,.965,.99])]
    for i in range(8):
        for j in range(11):
            left=-2.125+i*.6;right=min(left+.6,2.125)
            back=-2.675+j*.6;front=min(back+.6,3.505)
            box('木紋地磚',(left+right)/2,-.003,(back+front)/2,right-left-.0014,.006,front-back-.0014,rand.choice(tiles),.00065,'木紋地磚')
    # Original frame aperture. The inner track is offset in depth to clear the sliding panel.
    for i,x in enumerate([-.5775,.3375]):
        z=-2.727+i*.032
        for side in [-1,1]:
            box('窗扇直料',x+side*.432,1.136,z,.038,2.065,.034,frame,.0015,'窗框')
            box('玻璃壓條',x+side*.411,1.136,z+.003,.007,2.015,.018,rubber,.001,'窗框')
        for y in [.123,2.144]:box('窗扇上下料',x,y,z,.85,.047,.034,frame,.002,'窗框')
        box('落地窗玻璃',x,1.132,z,.818,1.985,.004,glass,0,'窗框')
    for z in [-2.715,-2.687,-2.66]:
        box('窗軌',-.12,.098,z,1.806,.009,.008,metal,.001,'窗框')
    box('把手鎖座',-.091,1.062,-2.656,.027,.172,.016,metal,.004,'窗框')
    tube('窗把手',[(-.09,y,-2.648+.045*sin(pi*(y-.992)/.14)**.55) for y in np.linspace(.992,1.132,40).clip(.992,1.131999)],.009,polish,'窗框')
    for y in [.992,1.132]:cylinder('鎖孔',-.09,y,-2.646,.004,.004,black,'窗框',axis='z')
    # Exterior railing and milk glass visually echo the shallow service balcony in the photos.
    panel=mat('陽台霧面夾膠','#bdd1d2',.37,.10,glow=1.2)
    rail=mat('霧鋁欄杆','#768689',.35,.55)
    box('陽台',-.1,-.062,-3.344,4.8,.13,1.3,gray,.007,'陽台')
    box('霧玻璃',-.10,.556,-3.714,4.25,.756,.014,panel,0,'陽台')
    for x in [-1.9,-.84,.22,1.28,2.34]:box('鋁立柱',x,.52,-3.707,.045,1.05,.047,rail,.002,'陽台')
    for y in [.183,.939,1.034]:box('欄杆上軌',-.12,y,-3.693,4.6,.035,.068,rail,.002,'陽台')
    for sign in [-1,1]:
        for t in [.115,.66]:
            sx=sign*2.101;z=-1.36 if sign>0 else -.95
            if t==.66:z=0
            box('牆面插座',sx,1.20 if sign>0 else .35,z,.018,.076,.123,white,.005,'五金')
            for j in [-1,1]:
                box('插座面板',sx-sign*.010,1.20 if sign>0 else .35,z+j*.026,.006,.047,.044,trim,.002,'五金')
                for l in [-1,1]:box('插孔',sx-sign*.014,1.205 if sign>0 else .355,z+j*.026+l*.0065,.002,.012,.002,black,0,'五金')
    # Slim wall-mounted split unit and vent hardware.
    x=-.12
    box('冷氣外殼',x,2.40,-2.495,.95,.32,.21,white,.036,'空調')
    box('冷氣面蓋',x,2.426,-2.393,.931,.213,.029,trim,.014,'空調')
    box('出風口',x,2.292,-2.398,.856,.05,.041,black,.012,'空調')
    for i in range(25):box('風向葉',x-.396+i*.033,2.29,-2.382,.002,.036,.032,gray,.0005,'空調')
    for i in [-1,1]:
        o=box('導風板',x,2.288+i*.014,-2.36,.833,.004,.063,white,.001,'空調');o.rotation_euler.x=.21
    box('運轉燈',x+.36,2.346,-2.377,.013,.003,.002,mat('青綠燈','#98d1ac',glow=.6),.0005,'空調')
    for i in range(5):box('機種標記',x-.384+.006*i,2.439,-2.377,.004,.009,.001,metal,0,'空調')
    for x in [-1.10,1.10]:
        for z in [-1.9,.45,2.77]:
            cylinder('崁燈框',x,2.643,z,.071,.014,white,edge=.003)
            cylinder('反射杯',x,2.635,z,.062,.004,metal,edge=.001)
            cylinder('崁燈',x,2.632,z,.055,.002,diffuser)
diffuser=mat('柔光板','#fff0de',.26,glow=2.5)
surfaces()
exec((ROOT/'studio/textiles.py').read_text())
exec((ROOT/'studio/details.py').read_text())
exec((ROOT/'studio/interior.py').read_text())
exec((ROOT/'studio/audit.py').read_text())
exec((ROOT/'studio/shoot.py').read_text())
