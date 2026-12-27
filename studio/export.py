# Bake diffuse direct and multi-bounce illumination to a dense vertex field.
# Material UVs remain independent and can be tiled at the physical weave scale.
from collections import defaultdict
import mathutils
def attr(seq,name,dtype,cols):
    a=np.empty(len(seq)*cols,dtype)
    seq.foreach_get(name,a)
    return a.reshape((-1,cols))
def world(v):return np.column_stack([v[:,0],v[:,2],-v[:,1]])
def prep():
    override=[];objects=[]
    deps=bpy.context.evaluated_depsgraph_get()
    for o in list(S.objects):
        if o.type!='MESH':continue
        material=o.data.materials[0]
        if material==glass:
            override.append(o);continue
        # Keep a single surface for cloth on the web. The underside is shaded two-sided.
        for mod in list(o.modifiers):
            if mod.type=='SOLIDIFY' and o.name.startswith('三摺'):o.modifiers.remove(mod)
        if o.name.startswith('床包拉摺'):
            o.hide_render=True
            continue
        objects.append(o)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    for o in objects:
        if o.modifiers:
            me=bpy.data.meshes.new_from_object(o.evaluated_get(deps),depsgraph=deps)
            o.modifiers.clear();o.data=me
        me=o.data
        span=max(o.dimensions)
        if span>.10 and not o.get('repeat') and not o.name.startswith(("穗","圍巾織穗","袖口","鉛筆","層巒","鞋床")) and (len(me.polygons)<420 or o.name.startswith(('入口門','浴室門板','床墊','床基座','書桌','衣櫃','冰箱','茶幾桌面','椅背','椅腳','椅子座面','床頭','抽屜','電視'))):
            bm=bmesh.new();bm.from_mesh(me)
            # Keep the split normals at the hard edges of panels.
            limits=.037 if span>2.3 else (.034 if span>.5 else .047)
            if o.name.startswith('木紋地磚'):limits=.020
            if o.name.startswith(('茶幾桌面','床基座','床墊')):limits=.025
            if o.name.startswith(('椅背','椅子座面','電視螢幕')):limits=.022
            if o.name=='地板':limits=.35
            if o.name.startswith(('柱面','下牆收邊','窗扇','窗軌','填縫','插座','擱板','導風','瓷磚填縫')):limits=.12
            if o.get('outside')=='street':limits=1.56 if span>19 else (.46 if span>2.5 else .24)
            if o.get('outside')=='balcony':limits=.054
            for it in range(9):
                edges=[e for e in bm.edges if e.calc_length()>limits*1.25]
                if not edges:break
                bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
            bm.to_mesh(me);bm.free()
        if not me.uv_layers:me.uv_layers.new(name='Weave')
        me.uv_layers[0].name='Weave'
        if me.materials[0].metallic>.7:
            me.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.35
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=bpy.data.objects['地板']
    bpy.ops.object.join()
    o=bpy.context.object;me=o.data
    print('Prepped',len(me.vertices),'verts',len(me.polygons),'faces',len(me.materials),'materials',flush=True)
    colors=me.color_attributes.new(name='Sky',type='FLOAT_COLOR',domain='POINT')
    me.color_attributes.active_color=colors
    # Keep the photo weave in the albedo, not in the low frequency irradiance field.
    for m in me.materials:
        pin=m.node_tree.nodes['Principled BSDF'].inputs['Normal']
        for link in list(pin.links):m.node_tree.links.remove(link)
    S.cycles.bake_type='DIFFUSE'
    S.render.bake.target='VERTEX_COLORS'
    S.render.bake.use_pass_direct=True;S.render.bake.use_pass_indirect=True
    S.render.bake.use_pass_color=False
    S.cycles.use_adaptive_sampling=False
    for lamp in list(S.objects):
        if lamp.type=='LIGHT' and lamp.name.startswith('室內'):
            lamp.data.size=.29;lamp.data.size_y=.29
    print('Baking',flush=True)
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS',use_clear=True)
    print('Baked',flush=True)
    col=attr(me.color_attributes['Sky'].data,'color',np.float32,4)[:,:3].copy()
    print('Baked percentiles',np.nanpercentile(col,[1,10,25,50,75,90,99,100]),flush=True)
    me.calc_loop_triangles()
    pos=attr(me.vertices,'co',np.float32,3)
    pos=np.einsum('ni,ji->nj',pos,np.array(o.matrix_world.to_3x3()))+np.array(o.matrix_world.translation)
    v=world(pos)
    edges=attr(me.edges,'vertices',np.int32,2)
    tris=attr(me.loop_triangles,'loops',np.int32,3)
    mat_idx=attr(me.loop_triangles,'material_index',np.int32,1).ravel()
    idx=attr(me.loops,'vertex_index',np.int32,1).ravel()
    nrm=world(attr(me.corner_normals,'vector',np.float32,3))
    uv=attr(me.uv_layers[0].data,'uv',np.float32,2)
    info=[]
    for m in me.materials:
        info.append(dict(name=m.name,color=list(m.diffuse_color)[:3],kind=m.get('kind',''),scale=m.get('scale_',1),metal=m.metallic,rough=m.roughness,glow=m.get('glow',0)))
    (cache/'materials.json').write_text(json.dumps(info,ensure_ascii=False))
    np.savez(cache/'irradiance.npz',v=v.astype(np.float32),colors=col,edges=edges,tris=tris,idx=idx,nrm=nrm,uv=uv,mat_idx=mat_idx)
    print('Exported',flush=True)
prep()
