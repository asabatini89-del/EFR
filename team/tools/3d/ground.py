# python ground.py car.blend out.webp : ground contact shadow of the car, as an alpha picture
import bpy,sys,numpy as np
from PIL import Image
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); S=bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=1); p=bpy.context.object; p.scale=(3.6,6.4,1); m=bpy.data.materials.new('g'); m.use_nodes=True; p.data.materials.append(m)
im=bpy.data.images.new('g',288,512,float_buffer=True); n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
S.render.engine='CYCLES'; S.cycles.samples=96; w=S.world or bpy.data.worlds.new('w'); S.world=w; w.light_settings.distance=.9
bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); bpy.context.view_layer.objects.active=p
S.render.bake.target='IMAGE_TEXTURES'; bpy.ops.object.bake(type='AO')
a=np.array(im.pixels).reshape(512,288,4)[:,:,0][::-1]; al=np.clip(((1-a)-.10)*1.12,0,1)
al=(al+np.roll(al,1,0)+np.roll(al,-1,0)+np.roll(al,1,1)+np.roll(al,-1,1))/5
o=np.zeros((512,288,4),np.uint8); o[...,3]=al*255; Image.fromarray(o).resize((180,320),Image.LANCZOS).save(sys.argv[2],quality=60,alpha_quality=100,method=6); print('max',al.max(),al[0].max())
