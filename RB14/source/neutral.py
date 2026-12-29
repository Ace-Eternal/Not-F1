import bpy
s=bpy.context.scene
s.view_settings.view_transform='Khronos PBR Neutral'
s.view_settings.look='None'
s.view_settings.exposure=-.72
for obj in s.objects:
    if obj.type=='LIGHT' and obj.name.startswith(('Tail','Sill','Silk','Floor')):obj.data.energy*=.56
