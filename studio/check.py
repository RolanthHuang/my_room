"""Run after reopening the packaged .blend in background mode."""
import bpy
assert bpy.context.scene.render.engine=='CYCLES'
assert len([o for o in bpy.data.objects if o.type=='CAMERA'])==15
assert abs(bpy.data.objects['馬路'].location.z+.105+6.76)<.0001
for n in ['推拉霧面玻璃','換氣扇邊框','直立洗衣機','曬衣架斜撐','青綠弧形採光罩','路樹樹冠','透天外牆','後排大樓']:
    assert bpy.data.objects[n].type=='MESH',n
for img in bpy.data.images:
    if img.source=='FILE' and img.filepath:
        assert img.packed_file,img.name
        assert min(img.size)>0,img.name
for name in ['三樓生活陽台','對街與巷口','MOCHI 兩人座','MOCHI 轉角單人','寢具','窗簾','胡桃邊桌','工作角','廊間版畫','衣帽架配件','玄關與門套','影音與冷藏','衣櫥']:
    assert bpy.data.collections[name].objects
print('Verified packed textures, cameras, sofa, bed and window groups')
# Check the open route through the two sliding leaves and the sightline to the opposite houses.
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
S=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
def first_surface(origin,ray):
    hit,at,_,_,obj,_=S.ray_cast(deps,Vector(origin),Vector(ray).normalized(),distance=110)
    assert hit,(origin,ray)
    return obj.name,at
name,pt=first_surface((.31,2.41,1.54),(0,1,0))
assert pt.y>4.49 and name.startswith('推拉霧面玻璃'),(name,pt)
name,pt=first_surface((-.53,2.41,1.57),(0,1,0))
assert name.startswith('落地窗玻璃'),(name,pt)
name,pt=first_surface((-.41,3.11,1.48),(.118,1,0))
assert 22.8<pt.y<25.0,(name,pt)
name,pt=first_surface((-.41,3.11,1.48),(-.104,1,-.29))
assert name.startswith('外窗橫料'),(name,pt)
name,pt=first_surface((-.41,4.21,1.48),(-.104,1,-.29))
assert pt.y>24 and pt.z<-.5,(name,pt)
print('Verified sliding leaf, clear opening, frosted side, street and upper floor sightlines')
# Check alignment of the unobstructed outdoor view against the centre of the reference.
S.render.resolution_x=2560;S.render.resolution_y=1920
for camName,x0,y0 in [('outside',.49,.515),('street',.48,.518)]:
    cam=S.objects[camName]
    corner=world_to_camera_view(S,cam,Vector((-.09,23.45,.1)))
    assert abs(corner.x-x0)<.07 and abs(corner.y-y0)<.09,(camName,corner)
    print(camName,'terrace corner (normalized)',tuple(round(e,3) for e in corner[:2]))
