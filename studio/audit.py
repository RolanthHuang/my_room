def combined(objects):
    a=[]
    for o in objects:
        v=np.empty(len(o.data.vertices)*3,np.float32)
        o.data.vertices.foreach_get('co',v)
        v=v.reshape(-1,3)
        v=np.einsum('ni,ji->nj',v,np.array(o.matrix_world.to_3x3()))+np.array(o.matrix_world.translation)
        v=v[:,[0,2,1]];v[:,2]*=-1
        assert np.isfinite(v).all()
        a.append(v)
    v=np.concatenate(a)
    return dict(size=(v.max(0)-v.min(0)).tolist(),center=((v.max(0)+v.min(0))/2).tolist(),min=v.min(0).tolist(),max=v.max(0).tolist())
bpy.context.view_layer.update()
report={}
for n in ['MOCHI 兩人座','MOCHI 轉角單人','胡桃木圓邊桌','床墊','床基座','窗鋁框左','浴室門板','書桌桌面','衣櫥','門旁木製衣帽架','單一冰箱','地板','三層木架','電視與入口間嵌牆柱','小桌子後方嵌牆柱']:
    c={'胡桃木圓邊桌':'胡桃邊桌','三層木架':'三層架','單一冰箱':'冰箱'}.get(n,n)
    objects=list(items[c].objects) if c in items else [bpy.data.objects[n]]
    report[n]=combined(objects)
for o in S.objects:
    if '座墊' in o.name:report[o.name]=combined([o])
report['windowToBed']=report['床墊']['min'][2]-report['窗鋁框左']['max'][2]
report['windowToBath']=report['浴室門板']['min'][2]-report['窗鋁框左']['max'][2]
report['cornerToColumn']=report['電視與入口間嵌牆柱']['min'][2]-report['MOCHI 轉角單人']['max'][2]
(cache/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('AUDIT',report,flush=True)
for n in ['MOCHI 兩人座','MOCHI 轉角單人','床墊','床基座','書桌桌面','衣櫥','門旁木製衣帽架','單一冰箱','地板','三層木架','電視與入口間嵌牆柱','小桌子後方嵌牆柱']:
    for attr in ['size','center']:
        assert np.allclose(report[n][attr],G['locked'][n][attr],rtol=0,atol=.00001),(n,attr,report[n][attr])
for n,d in [('厚實獨立座墊',.66),('厚實獨立座墊.001',.66),('轉角單塊厚座墊',.62)]:
    assert abs(report[n]['max'][1]-.44)<.00001
    assert abs(report[n]['size'][0]-d)<.00001,(n,d,report[n])
for x,y in [('windowToBed',1.95),('windowToBath',6.18),('cornerToColumn',.04)]:assert abs(report[x]-y)<.00001
assert np.allclose(report['胡桃木圓邊桌']['size'],(.50,.50,.50),rtol=0,atol=.00001)
assert np.allclose(report['胡桃木圓邊桌']['center'],(.95,.25,-1.55),rtol=0,atol=.00001)
print('All finished dimensions verified.',flush=True)
