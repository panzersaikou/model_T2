import bpy
s=bpy.context.scene
print('CHECK',s.name,len(bpy.data.scenes),[i.name for i in bpy.data.images if i.packed_file])
assert s.name.startswith('03') and len(bpy.data.scenes)==6
for scene in bpy.data.scenes:
 print('CHECK',scene.name,len(scene.objects),scene.camera.name)
for i,scene in enumerate(sorted(bpy.data.scenes,key=lambda s:s.name)):
 if i==5:assert len(scene.timeline_markers)==7
 for t in ([1,800] if i==5 else [1] if i==3 else []):
  bpy.context.window.scene=scene;scene.frame_set(t)
  scene.render.resolution_percentage=56;scene.cycles.samples=6;scene.render.filepath='//preview/blender'+str(i)+'-'+str(t)+'.jpg';scene.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)
