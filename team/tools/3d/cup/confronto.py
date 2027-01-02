# python views.py car.blend|glb tag [cams] [scale] : render model through the solved photo cameras; makes side-by-side + blend
import sys,json,math; sys.path.insert(0,'.'); import bpy,numpy as np
from mathutils import Matrix,Vector; from obs import SZ,K
src,tag=sys.argv[1:3]; cams=sys.argv[3] if len(sys.argv)>3 else 'ABCDEFG'; sc=float(sys.argv[4]) if len(sys.argv)>4 else .6; mode=sys.argv[5] if len(sys.argv)>5 else 'photo'
J=json.load(open('ba.json'))['cams']
if src.endswith('blend'): bpy.ops.wm.open_mainfile(filepath=src)
else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
S=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
LOOK={'m_paint':((.34,.346,.358),.8,.33,1),'m_glass':((.004,.005,.006),0,.03,1),'m_black':((.008,.008,.009),0,.5,0),'m_carbon':((.012,.012,.013),0,.38,.4),'m_rim':((.15,.145,.14),.9,.34,0),'m_tyre':((.012,.012,.012),0,.75,0)}
for n,(c,m,r,cc) in LOOK.items():
    x=bpy.data.materials.get(n)
    if not x: continue
    x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF'].inputs
    for k in('Base Color','Roughness','Metallic'):
        for l in list(b[k].links): x.node_tree.links.remove(l)
    b['Base Color'].default_value=(*c,1); b['Metallic'].default_value=m; b['Roughness'].default_value=r; b['Coat Weight'].default_value=cc; b['Coat Roughness'].default_value=.03
def glassy(n,tint,k=1.):
    x=bpy.data.materials.get(n)
    if not x: return
    t=x.node_tree; N=t.nodes; N.clear(); o=N.new('ShaderNodeOutputMaterial'); m=N.new('ShaderNodeMixShader'); a=N.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value=(*tint,1); g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02; lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; pw=N.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=4; t.links.new(lw.outputs['Facing'],pw.inputs[0]); f=N.new('ShaderNodeMath'); f.operation='MULTIPLY_ADD'; f.inputs[1].default_value=.9; f.inputs[2].default_value=.05; t.links.new(pw.outputs[0],f.inputs[0])
    t.links.new(f.outputs[0],m.inputs[0]); t.links.new(a.outputs[0],m.inputs[1]); t.links.new(g.outputs[0],m.inputs[2]); t.links.new(m.outputs[0],o.inputs[0])
for n_,e_ in(('m_led',6),('m_red',5)):
    if bpy.data.materials.get(n_): bpy.data.materials['m_led'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=6
glassy('m_glass',(.55,.58,.60)); glassy('m_clear',(.80,.83,.84)); glassy('m_lens',(.93,.94,.95))
for n_ in('m_black',):
    bpy.data.materials[n_].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.22
w=S.world or bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear()
bg=t.nodes.new('ShaderNodeBackground'); out=t.nodes.new('ShaderNodeOutputWorld'); tc=t.nodes.new('ShaderNodeTexCoord'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); cr=t.nodes.new('ShaderNodeValToRGB')
t.links.new(tc.outputs['Generated'],sx.inputs[0]); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; t.links.new(sx.outputs['Z'],mr.inputs[0]); t.links.new(mr.outputs[0],cr.inputs[0]); t.links.new(cr.outputs[0],bg.inputs[0]); t.links.new(bg.outputs[0],out.inputs[0])
e=cr.color_ramp.elements; e[0].position=.0; e[0].color=(.05,.046,.042,1); e[1].position=1; e[1].color=(.10,.17,.34,1)
for p,c in((.497,(.07,.063,.055,1)),(.503,(.035,.037,.035,1)),(.53,(.05,.055,.05,1)),(.545,(.95,1.0,1.08,1)),(.60,(.62,.74,.95,1)),(.72,(.22,.32,.52,1))): x=e.new(p); x.color=c
l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.12; l.color=(1,.95,.88); o=bpy.data.objects.new('s',l); o.rotation_euler=(.75,.55,0); S.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.002)); fl=bpy.context.object; m=bpy.data.materials.new('fl'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.085,.078,.07,1); fl.data.materials.append(m)
if mode=='clay':
    for m in bpy.data.materials:
        if m.name.startswith('m_') and m.name!='m_glass':
            b=m.node_tree.nodes['Principled BSDF'].inputs; b['Metallic'].default_value=0; b['Roughness'].default_value=.45; b['Coat Weight'].default_value=0
S.render.engine='CYCLES'; S.cycles.samples=int(__import__('os').environ.get('SPP','24')); S.cycles.use_denoising=True; S.render.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.45
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); S.collection.objects.link(co); S.camera=co; cd.clip_end=200; cd.sensor_fit='HORIZONTAL'
from PIL import Image
for c in cams:
    v=J[c]; th=Vector(v[:3]); R=Matrix.Rotation(th.length,3,th.normalized()); T=Vector(v[3:6]); cen=-(R.transposed()@T)
    M=(Matrix.Diagonal((1,-1,-1))@R).transposed().to_4x4(); M.translation=cen; co.matrix_world=M; W,H=SZ[c]; cd.sensor_width=36; cd.lens=36*math.exp(v[6])/W; fl.hide_render=False
    S.render.resolution_x,S.render.resolution_y=int(W*sc),int(H*sc); S.render.filepath=f'{tag}_{c}.png'; bpy.ops.render.render(write_still=True)
    a=Image.open(f'{tag}_{c}.png').convert('RGB'); p=Image.open(f'/mnt/user-data/uploads/{K[c]}-image.png').convert('RGB').resize(a.size,3)
    bx={'A':(0,300,1140,670),'B':(180,400,1210,790),'C':(140,500,980,1100),'D':(90,440,1230,960),'E':(120,230,1000,880),'F':(40,370,1060,680),'G':(150,460,1250,810)}[c]; bx=[int(q*sc) for q in bx]
    a,p=a.crop(bx),p.crop(bx); W2=Image.new('RGB',(a.width,a.height*3 if mode!='two' else a.height*2)); W2.paste(p,(0,0)); W2.paste(a,(0,a.height)); 
    if mode!='two': W2.paste(Image.blend(a,p,.5),(0,2*a.height))
    W2.save(f'{tag}_{c}.jpg',quality=90)
