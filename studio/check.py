"""Run after reopening the packaged .blend in background mode."""
import bpy
assert bpy.context.scene.render.engine=='CYCLES'
assert len([o for o in bpy.data.objects if o.type=='CAMERA'])==12
for img in bpy.data.images:
    if img.source=='FILE' and img.filepath:
        assert img.packed_file,img.name
        assert min(img.size)>0,img.name
for name in ['MOCHI 兩人座','MOCHI 轉角單人','寢具','窗簾','胡桃邊桌','工作角','廊間版畫','衣帽架配件','玄關與門套','影音與冷藏','衣櫥']:
    assert bpy.data.collections[name].objects
print('Verified packed textures, cameras, sofa, bed and window groups')
