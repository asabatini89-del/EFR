"""Render the scroll sequence of the team site as pre-rendered frames (Blender Cycles).
The 3D model itself is never published: only these images are.
  python sequenza.py car.glb outdir [--n 16] [--w 1600] [--spp 48] [--part 0/4] [--only main|turn|used|in] [--turn 36] [--arrive 20]
The model needs one root object "car" with the groups used in auto3d.js:
shell wing splitter frame engine gearbox, and wheel/brake/damper/arm + FL FR RL RR.
Output: f000.png.. (main path), t00.png.. (turntable at stop 0), u.png (used tyre), i00.png.. (arrival), each with m_*.png = paint mask."""
import sys, math, os, argparse, bpy
from mathutils import Vector, Quaternion
A = argparse.ArgumentParser(); A.add_argument('src'); A.add_argument('out')
for k, v in dict(n=16, w=1600, spp=48, turn=36, arrive=20).items(): A.add_argument('--' + k, type=int, default=v)
A.add_argument('--part', default='0/1'); A.add_argument('--only', default=''); A = A.parse_args()
pi, pn = map(int, A.part.split('/')); os.makedirs(A.out, exist_ok=True)

# same stops as auto3d.js: target (x, up, front), azimuth, height, distance, x-ray, exploded, wheel out, group in focus
STOPS = [((0, .56, 0), -58, 9, 7.9, 0, 0, 0, ''), ((0, .34, -1.0), -108, 30, 3.7, 1, 0, 0, 'gearbox'), ((0, .42, -1.62), -206, 21, 3.1, 1, 0, 0, 'engine'),
         ((-.45, .46, 1.22), -52, 13, 3.1, 1, 0, 0, 'damper'), ((0, .80, 0), -128, 20, 11.6, 0, 1, 0, ''), ((-1.25, .40, 1.28), -62, 5, 3.7, 0, 0, 1, 'wheelFR')]
MARGIN = 1.16          # wider than the page needs, so the player can crop for phones
LOOK = {  # colour, metallic, roughness, coat
    'm_paint': ((.42, .43, .445), .8, .28, 1), 'm_glass': ((.004, .005, .006), 0, .03, 1), 'm_black': ((.01, .01, .011), 0, .4, .2), 'm_carbon': ((.012, .012, .013), 0, .3, 1),
    'm_rim': ((.05, .048, .046), .9, .3, 0), 'm_tyre': ((.012, .012, .012), 0, .75, 0)}
bl = lambda p: Vector((p[0], -p[2], p[1]))
lerp = lambda a, b, t: a + (b - a) * t

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A.src); S = bpy.context.scene
G = {o.name: o for o in bpy.data.objects['car'].children}; HOME = {n: (o.location.copy(), o.rotation_quaternion.copy()) for n, o in G.items()}
MATS = []
def dress(m, group):
    """own copy of a material with three dials: X = x-ray, D = dimmed, M = mask pass"""
    base = m.name.split('.')[0]; m = m.copy(); m.use_nodes = True; t = m.node_tree; N = t.nodes; b = N['Principled BSDF'].inputs
    if base in LOOK:
        c, me, r, cc = LOOK[base]
        for s in ('Base Color', 'Roughness', 'Metallic'):
            for l in list(b[s].links): t.links.remove(l)
        b['Base Color'].default_value = (*c, 1); b['Metallic'].default_value = me; b['Roughness'].default_value = r; b['Coat Weight'].default_value = cc; b['Coat Roughness'].default_value = .03
    if base in ('m_red', 'm_led'): b['Emission Strength'].default_value = 9 if base == 'm_red' else 5
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket
    def node(k, **v):
        n = N.new(k)
        for a, x in v.items(): n.inputs[a].default_value = x
        return n
    def mix(a, c):
        n = N.new('ShaderNodeMixShader'); n.inputs[0].default_value = 0; t.links.new(a, n.inputs[1]); t.links.new(c, n.inputs[2]); return n
    dark = node('ShaderNodeBsdfDiffuse', Color=(.012, .012, .014, 1)); D = mix(src, dark.outputs[0])
    lw = node('ShaderNodeLayerWeight', Blend=.5); pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.2; t.links.new(lw.outputs['Facing'], pw.inputs[0])
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = .26; k.inputs[2].default_value = .008; t.links.new(pw.outputs[0], k.inputs[0])
    g = N.new('ShaderNodeMixShader'); t.links.new(k.outputs[0], g.inputs[0]); t.links.new(N.new('ShaderNodeBsdfTransparent').outputs[0], g.inputs[1]); t.links.new(node('ShaderNodeEmission', Color=(.5, .55, .63, 1), Strength=.9).outputs[0], g.inputs[2])
    X = mix(D.outputs[0], g.outputs[0]); M = mix(X.outputs[0], node('ShaderNodeEmission', Color=(1, 1, 1, 1) if base == 'm_paint' else (0, 0, 0, 1)).outputs[0]); t.links.new(M.outputs[0], out.inputs[0])
    MATS.append((group, X.inputs[0], D.inputs[0], M.inputs[0])); return m
for n, g in G.items():
    seen = {}; kk = 'body' if n.startswith(('shell', 'wing', 'splitter')) else n if n == 'wheelFR' else n.rstrip('LR').rstrip('FR') if n[-2:] in ('FL', 'FR', 'RL', 'RR') else n
    for o in [g] + list(g.children_recursive):
        if o.type != 'MESH': continue
        o.data = o.data.copy()
        for i, m in enumerate(o.data.materials): o.data.materials[i] = seen.setdefault(m.name, None) or seen.__setitem__(m.name, dress(m, kk)) or seen[m.name]

def aim(o, t): o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(t) - o.location).to_track_quat('-Z', 'Y')
def area(p, sx, sy, e, t=(0, 0, .5)):
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = e; o = bpy.data.objects.new('l', l); o.location = p; S.collection.objects.link(o); aim(o, t); return l
LIGHTS = [area((0, 0, 4.6), 1.6, 7, 330), area((6, -.5, 2.3), 8, .7, 150, (0, 0, .6)), area((-6, 0, 2.5), 8, .7, 190, (0, 0, .6)), area((1.5, -8, 2.6), 4, .7, 110), area((0, 8, 2.8), 5, .7, 130)]
bpy.ops.mesh.primitive_plane_add(size=30); F = bpy.context.object; F.is_shadow_catcher = True
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; BG = w.node_tree.nodes['Background'].inputs; BG[0].default_value = (.5, .53, .58, 1)
cd = bpy.data.cameras.new('c'); CAM = bpy.data.objects.new('c', cd); S.collection.objects.link(CAM); S.camera = CAM; cd.sensor_fit = 'HORIZONTAL'
r = S.render; r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x, r.resolution_y = A.w, A.w * 5 // 8; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.use_persistent_data = True
C = S.cycles; C.use_denoising = True; C.max_bounces = 6; C.transparent_max_bounces = 24; C.use_adaptive_sampling = True; C.adaptive_threshold = .03
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'

def pose(p, turn=0, z=0):
    i = min(len(STOPS) - 2, int(p)); k = p - i; k = k * k * (3 - 2 * k); a, b = STOPS[i], STOPS[i + 1]
    az, el, d, x, e, wo = (lerp(a[j], b[j], k) for j in range(1, 7)); tg = bl(a[0]).lerp(bl(b[0]), k); fa, fb = a[7], b[7]
    for n, (l, q) in HOME.items(): G[n].location = l; G[n].rotation_quaternion = q
    mv = lambda n, x, y, z: n in G and setattr(G[n], 'location', HOME[n][0] + bl((x * e, y * e, z * e)))
    mv('shell', 0, .98, 0); mv('wing', 0, 1.28, -.55); mv('splitter', 0, .10, .75); mv('engine', 0, 0, -.95); mv('gearbox', 0, 0, -.30)
    for s, sx in (('L', 1), ('R', -1)):
        for ax, z in (('F', .1), ('R', -.1)): mv('wheel' + ax + s, sx * .78, 0, z); mv('brake' + ax + s, sx * .38, 0, z * .5); mv('damper' + ax + s, sx * .02, .10, 0); mv('arm' + ax + s, sx * .08, 0, 0)
    G['wheelFR'].location += bl((-.62 * wo, 0, .04 * wo)); G['wheelFR'].rotation_quaternion = Quaternion((0, 0, 1), -.30 * wo) @ HOME['wheelFR'][1]
    for n, o in G.items():
        if n.startswith('wheel'): o.rotation_quaternion = o.rotation_quaternion @ Quaternion((1, 0, 0), (z / .333 + p * 2.4) * (1 if n.endswith('L') else -1))
        o.location.y -= z
    w8 = lambda *f: (1 - k if fa in f else 0) + (k if fb in f else 0)
    wx, gx, anyf = w8('damper', 'gearbox'), w8('gearbox'), w8('gearbox', 'engine', 'damper')
    for g, X, D, M in MATS:
        X.default_value = x if g == 'body' else wx if g.startswith('wheel') else gx if g in ('damper', 'arm') else 0
        D.default_value = 0 if g == 'body' else max(0, min(1, anyf - w8(g, *(['damper'] if g == 'arm' else [])))) * .8
    az, el = math.radians(az + turn), math.radians(el); cd.angle = 2 * math.atan(math.tan(math.radians(13)) * 1.6 * MARGIN)
    CAM.location = tg + Vector((d * math.sin(az) * math.cos(el), -d * math.cos(az) * math.cos(el), d * math.sin(el))); aim(CAM, tg); BG[1].default_value = lerp(.55, .30, min(1, p / .55))

def shoot(name):
    C.samples = A.spp; F.hide_render = False; r.filepath = f'{A.out}/{name}.png'; bpy.ops.render.render(write_still=True)
    vt = S.view_settings.view_transform, S.view_settings.look; S.view_settings.look = 'None'; S.view_settings.view_transform = 'Standard'; F.hide_render = True; C.samples = 8; C.use_denoising = False
    for *_, M in MATS: M.default_value = 1
    r.filepath = f'{A.out}/m_{name}.png'; bpy.ops.render.render(write_still=True)
    for *_, M in MATS: M.default_value = 0
    S.view_settings.view_transform, S.view_settings.look = vt; C.use_denoising = True

jobs = []
if A.only in ('', 'main'): jobs += [(f'f{i:03d}', i / A.n, 0, 0) for i in range(A.n * (len(STOPS) - 1) + 1)]
if A.only in ('', 'turn'): jobs += [(f't{i:02d}', 0, 360 * i / A.turn, 0) for i in range(1, A.turn)]
if A.only in ('', 'used'): jobs += [('u', len(STOPS) - 1, 0, 0)]
if A.only in ('', 'in'): jobs += [(f'i{i:02d}', 0, 0, -15 * (1 - i / A.arrive) ** 3) for i in range(A.arrive)]
for j, (name, p, turn, z) in enumerate(jobs):
    if j % pn != pi or os.path.exists(f'{A.out}/m_{name}.png'): continue
    for m in bpy.data.materials:
        if m.name.startswith('m_tyre'): b = m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value = (.045, .042, .04, 1) if name == 'u' else (.012, .012, .012, 1); b['Roughness'].default_value = 1 if name == 'u' else .75
    pose(p, turn, z); shoot(name); print('OK', name, flush=True)
