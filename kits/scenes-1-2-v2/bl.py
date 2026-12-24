# Lanternreach in Blender: loads the exported geometry, builds the surfaces and lights, renders linear light + depth
import bpy, numpy as np, math, sys, os
ROOT = os.path.dirname(os.path.abspath(__file__)) + '/'
from mathutils import Matrix, Vector

def B(p): p = np.asarray(p, dtype=np.float32); return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)

def reset(w, h, spp, thr=0.02):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = thr; c.adaptive_min_samples = 16
    c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 12; c.volume_bounces = 0; c.sample_clamp_indirect = 1.5; c.sample_clamp_direct = 0; c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 1.0; c.use_light_tree = True
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.render.film_transparent = True; s.view_settings.view_transform = 'Raw' if 'Raw' in [i.identifier for i in s.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    s.render.fps = 30; s.render.fps_base = 1 # speeds are in metres a second
    s.render.use_persistent_data = True; s.view_layers[0].use_pass_z = True; s.view_layers[0].use_pass_mist = True
    return s

def load(path):
    f = open(path, 'rb'); nv, nt = np.fromfile(f, np.int32, 2); v = np.fromfile(f, np.float32, nv * 6).reshape(-1, 6); t = np.fromfile(f, np.int32, nt * 4).reshape(-1, 4); return v, t

def mesh(name, v, tri, mat=None, smooth=True, attrs=None, vel=None):
    used, inv = np.unique(tri, return_inverse=True); inv = inv.reshape(-1, 3).astype(np.int32); q = v[used]
    me = bpy.data.meshes.new(name); n = len(used); m = len(inv); me.vertices.add(n); me.vertices.foreach_set('co', B(q[:, :3]).ravel()); me.loops.add(m * 3); me.loops.foreach_set('vertex_index', inv.ravel()); me.polygons.add(m); me.polygons.foreach_set('loop_start', np.arange(0, m * 3, 3, dtype=np.int32))
    if q.shape[1] >= 6:
        a = me.attributes.new('uva', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', q[:, 3:6].astype(np.float32).ravel())
    if vel is not None: a = me.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', B(vel[used]).astype(np.float32).ravel())
    me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), smooth)); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o

# ------------------------------------------------ a small language for shader maths
class S:
    def __init__(s, g, out): s.g, s.o = g, out
    def _m(s, op, *a, clamp=False):
        n = s.g.t.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, x in enumerate((s,) + a): s.g.put(n.inputs[i], x)
        return S(s.g, n.outputs[0])
    def __add__(s, b): return s._m('ADD', b)
    __radd__ = __add__
    def __mul__(s, b): return s._m('MULTIPLY', b)
    __rmul__ = __mul__
    def __sub__(s, b): return s._m('SUBTRACT', b)
    def __rsub__(s, b): return s.g.v(b)._m('SUBTRACT', s)
    def __truediv__(s, b): return s._m('DIVIDE', b)
    def __rtruediv__(s, b): return s.g.v(b)._m('DIVIDE', s)
    def __neg__(s): return s * -1
    def pow(s, b): return s._m('POWER', b)
    def abs(s): return s._m('ABSOLUTE')
    def floor(s): return s._m('FLOOR')
    def frac(s): return s._m('FRACT')
    def sin(s): return s._m('SINE')
    def cos(s): return s._m('COSINE')
    def sqrt(s): return s._m('SQRT')
    def min(s, b): return s._m('MINIMUM', b)
    def max(s, b): return s._m('MAXIMUM', b)
    def lt(s, b): return s._m('LESS_THAN', b)
    def gt(s, b): return s._m('GREATER_THAN', b)
    def sat(s): return s._m('ADD', 0, clamp=True)
    def step(s, a, b): # smoothstep a..b (falls instead of rising when a > b)
        if a > b: return 1 - s.step(b, a)
        n = s.g.t.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; s.g.put(n.inputs[0], s); n.inputs[1].default_value = a; n.inputs[2].default_value = b; return S(s.g, n.outputs[0])

CLOCKS = []
def set_clock(t):
    for n in CLOCKS: n.outputs[0].default_value = t

SHIFT = [0, 0, 0] # moves the pattern of the materials made from here on, for pieces shared between the two scenes
class G:
    def __init__(g, name):
        g.m = bpy.data.materials.new(name)
        try: g.m.use_nodes = True
        except Exception: pass
        g.t = g.m.node_tree; g.t.nodes.clear(); g.out = g.t.nodes.new('ShaderNodeOutputMaterial'); a = g.t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'uva'; x = g.t.nodes.new('ShaderNodeSeparateXYZ'); g.t.links.new(a.outputs['Vector'], x.inputs[0]); g.u, g.vv, g.ax = [S(g, x.outputs[i]) for i in range(3)]
        geo = g.t.nodes.new('ShaderNodeNewGeometry'); g.P = S(g, geo.outputs['Position']); g.N = S(g, geo.outputs['Normal']); sh = g.t.nodes.new('ShaderNodeVectorMath'); sh.operation = 'ADD'; g.put(sh.inputs[0], g.P); sh.inputs[1].default_value = SHIFT; g.P = S(g, sh.outputs[0]); x = g.t.nodes.new('ShaderNodeSeparateXYZ'); g.t.links.new(sh.outputs[0], x.inputs[0]); g.px, g.py, g.pz = [S(g, x.outputs[i]) for i in range(3)]; x = g.t.nodes.new('ShaderNodeSeparateXYZ'); g.t.links.new(geo.outputs['Normal'], x.inputs[0]); g.nx, g.ny, g.nz = [S(g, x.outputs[i]) for i in range(3)]; g.geo = geo
    def put(g, sock, x):
        if isinstance(x, S): g.t.links.new(x.o, sock)
        elif isinstance(x, (tuple, list)): sock.default_value = tuple(x) + ((1,) if len(x) == 3 and sock.type == 'RGBA' else ())
        else: sock.default_value = x
    def v(g, x):
        n = g.t.nodes.new('ShaderNodeValue'); n.outputs[0].default_value = x; return S(g, n.outputs[0])
    def vec(g, x, y, z=0):
        n = g.t.nodes.new('ShaderNodeCombineXYZ'); [g.put(n.inputs[i], q) for i, q in enumerate((x, y, z))]; return S(g, n.outputs[0])
    def scale(g, p, k):
        n = g.t.nodes.new('ShaderNodeVectorMath'); n.operation = 'MULTIPLY'; g.put(n.inputs[0], p); n.inputs[1].default_value = k if isinstance(k, tuple) else (k, k, k); return S(g, n.outputs[0])
    def noise(g, p, sc=1, det=3, rough=.5, dist=0):
        n = g.t.nodes.new('ShaderNodeTexNoise'); g.put(n.inputs['Vector'], p); g.put(n.inputs['Scale'], sc); n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; return S(g, n.outputs[0])
    def rnd(g, *a):
        n = g.t.nodes.new('ShaderNodeTexWhiteNoise'); n.noise_dimensions = '3D'; g.put(n.inputs['Vector'], g.vec(*a)); return S(g, n.outputs['Value'])
    def mix(g, a, b, f):
        n = g.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; g.put(n.inputs[0], f); g.put(n.inputs[6], a); g.put(n.inputs[7], b); return S(g, n.outputs[2])
    def mul(g, c, k): # colour times a number
        n = g.t.nodes.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; g.put(n.inputs[0], c if isinstance(c, S) else c); g.put(n.inputs['Scale'], k); return S(g, n.outputs[0])
    def bump(g, h, dist, strength=1, n=None):
        b = g.t.nodes.new('ShaderNodeBump'); g.put(b.inputs['Height'], h); b.inputs['Distance'].default_value = dist; b.inputs['Strength'].default_value = strength
        if n: g.put(b.inputs['Normal'], n)
        return S(g, b.outputs[0])
    def pbr(g, col, rough=.8, normal=None, spec=.5, metal=0, em=None, emk=0, sss=0, sheen=0, trans=0, ior=1.45, coat=0):
        n = g.t.nodes.new('ShaderNodeBsdfPrincipled'); I = n.inputs; g.put(I['Base Color'], col); g.put(I['Roughness'], rough); g.put(I['Metallic'], metal); g.put(I['Specular IOR Level'], spec); I['IOR'].default_value = ior
        if normal: g.put(I['Normal'], normal)
        if em is not None: g.put(I['Emission Color'], em); g.put(I['Emission Strength'], emk)
        if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (1, .35, .12); I['Subsurface Scale'].default_value = .02
        if sheen: I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = .4
        if trans: I['Transmission Weight'].default_value = trans
        if coat: g.put(I['Coat Weight'], coat); I['Coat Roughness'].default_value = .2
        return S(g, n.outputs[0])
    def emis(g, col, k=1):
        n = g.t.nodes.new('ShaderNodeEmission'); g.put(n.inputs[0], col); g.put(n.inputs[1], k); return S(g, n.outputs[0])
    def path(g, what):
        n = g.t.nodes.new('ShaderNodeLightPath'); return S(g, n.outputs[what])
    def clock(g): # the time in seconds, set once per frame
        n = g.t.nodes.new('ShaderNodeValue'); n.label = 'clock'; CLOCKS.append(n); return S(g, n.outputs[0])
    def wet(g): # true for reflections that start at the water's surface
        n = g.t.nodes.new('ShaderNodeLightPath'); x = g.t.nodes.new('ShaderNodeSeparateXYZ'); g.t.links.new(g.geo.outputs['Incoming'], x.inputs[0]); return S(g, n.outputs['Is Glossy Ray']) * (g.pz + S(g, x.outputs[2]) * S(g, n.outputs['Ray Length'])).lt(1.2)
    def ao(g, dist, n=2): # how tucked-away a point is: 1 open, 0 deep in a corner
        a = g.t.nodes.new('ShaderNodeAmbientOcclusion'); a.samples = n; a.inputs['Distance'].default_value = dist; return S(g, a.outputs['AO'])
    def dot(g, a, b):
        n = g.t.nodes.new('ShaderNodeVectorMath'); n.operation = 'DOT_PRODUCT'; g.put(n.inputs[0], a); g.put(n.inputs[1], b); return S(g, n.outputs['Value'])
    def cross(g, a, b):
        n = g.t.nodes.new('ShaderNodeVectorMath'); n.operation = 'CROSS_PRODUCT'; g.put(n.inputs[0], a); g.put(n.inputs[1], b); return S(g, n.outputs['Vector'])
    def add(g, a, b):
        n = g.t.nodes.new('ShaderNodeAddShader'); g.put(n.inputs[0], a); g.put(n.inputs[1], b); return S(g, n.outputs[0])
    def translucent(g, col, normal=None):
        n = g.t.nodes.new('ShaderNodeBsdfTranslucent'); g.put(n.inputs[0], col); return S(g, n.outputs[0])
    def mixs(g, a, b, f):
        n = g.t.nodes.new('ShaderNodeMixShader'); g.put(n.inputs[0], f); g.put(n.inputs[1], a); g.put(n.inputs[2], b); return S(g, n.outputs[0])
    def done(g, s, light=False):
        g.t.links.new(s.o, g.out.inputs[0])
        try: g.m.cycles.emission_sampling = 'AUTO' if light else 'NONE'
        except Exception: pass
        return g.m

# ------------------------------------------------ surfaces photographed in the real world (Poly Haven, CC0)
import json
PHOTO = json.load(open(ROOT + 'tex/tex.json')); PICS = {}
def pic(g, name, kind, vec):
    k = f'{name}_{kind}'
    if k not in PICS or k not in bpy.data.images: im = bpy.data.images.load(ROOT + 'tex/' + k + ('.png' if kind == 'hgt' else '.jpg')); im.name = k; im.colorspace_settings.name = 'sRGB' if kind == 'col' else 'Non-Color'; PICS[k] = im
    n = g.t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images[k]; g.put(n.inputs[0], vec); return S(g, n.outputs[0])
def photo(g, name, U, W, tile=None, seed=0, patch=.2):
    """colour, height in metres and roughness of a photographed surface laid in metres; patches are taken from different parts of it so nothing repeats"""
    L, h = PHOTO[name]; L = tile or L; h = h * L / PHOTO[name][0]; asp = 949 / 1024 if name == 'slate' else 1; a = g.vec(U / L, W / (L * asp)); b = g.vec(U * -1 / L + .37, W / (L * asp) + .5); m = g.noise(g.vec(U, W, seed * 13.7), patch, 5, .65).step(.49, .51)
    return g.mix(pic(g, name, 'col', a), pic(g, name, 'col', b), m), g.mix(pic(g, name, 'hgt', a), pic(g, name, 'hgt', b), m)._m('MULTIPLY', h), g.mix(pic(g, name, 'rgh', a), pic(g, name, 'rgh', b), m)._m('MULTIPLY', 1)
def toned(g, c, tint, grey, gain): # pulls a photographed colour towards the stone of this place
    l = g.dot(c, (.3, .59, .11)); return g.mul(g.mix(c, g.scale(g.vec(l, l, l), tint), grey), gain)
def box(g, name, tile=None, seed=0): # photographed surface wrapped round a rough shape from three sides
    ax, ay, az = g.nx.abs(), g.ny.abs(), g.nz.abs(); X = photo(g, name, g.py, g.pz, tile, seed + 1); Y = photo(g, name, g.px, g.pz, tile, seed + 2); Z = photo(g, name, g.px, g.py, tile, seed + 3); wob = g.noise(g.P, .8, 4) - .5
    fx = (ax - ay + wob * .5).step(-.06, .06); fz = (az - ax.max(ay) + wob * .4).step(.02, .16); return tuple(g.mix(g.mix(q, p, fx), r, fz) if i == 0 else g.mix(g.mix(q, p, fx), r, fz)._m('MULTIPLY', 1) for i, (p, q, r) in enumerate(zip(X, Y, Z)))
def rounded(g, r, n=4): # corners that have been knocked and worn round
    b = g.t.nodes.new('ShaderNodeBevel'); b.samples = n; b.inputs['Radius'].default_value = r; o = S(g, b.outputs[0]); return o, (1 - g.dot(o, g.N)).step(.015, .16)

def blocks(g, U, W, w, h, seed=0, warp=.012):
    """courses of cut stone: returns a random number per stone, a second one, and distance to the joint in metres"""
    wob = (g.noise(g.P, 1.7, 2) - .5) * warp * 2; W = W + wob; U = U + wob
    row = (W / h).floor(); uu = U / w + (row * .5).frac(); cu = uu.floor(); fu, fv = uu - cu, W / h - row
    j = (fu.min(1 - fu) * w).min(fv.min(1 - fv) * h); return g.rnd(cu, row, seed), g.rnd(cu, row, seed + 7), j

def ashlar(g, U, W, seed=0):
    """hand-cut masonry: courses of four different heights, stones of different lengths, some of them split"""
    H = (.44, .66, .52, .74); T = sum(H); wob = (g.noise(g.P, 1.1, 3) - .5); W = W + wob * .050; U = U + wob * .04; q = (W / T).floor(); w = W - q * T; a, b, c = w.gt(H[0]), w.gt(H[0] + H[1]), w.gt(H[0] + H[1] + H[2]); idx = a + b + c; lo = a * H[0] + b * H[1] + c * H[2]; h = H[0] + a * (H[1] - H[0]) + b * (H[2] - H[1]) + c * (H[3] - H[2]); row = q * 4 + idx
    L = .85 + g.rnd(row, 3, seed) * .95; u = U / L + g.rnd(row, 9, seed) * 7; k = u.floor(); f = u - k; sp = g.rnd(k, row, seed + 3).gt(.62); m = .35 + .3 * g.rnd(k, row, seed + 4); left = f.lt(m); uid = k + sp * (1 - left) * .37; e = f.min(1 - f); e2 = (f - m).abs(); e = sp * e.min(e2) + (1 - sp) * e
    chip = (g.noise(g.P, 4.5, 5, .68) - .5) * .060; j = (e * L).min((w - lo).min(lo + h - w)) + chip; return g.rnd(uid, row, seed), g.rnd(uid, row, seed + 7), j

def light(kind, p, col, power, radius=.1, n=None, spot=2.6, glossy=True):
    d = bpy.data.lights.new('l', kind); d.color = tuple(float(c) for c in col); d.energy = float(power)
    if kind in ('POINT', 'SPOT'): d.shadow_soft_size = radius
    if kind == 'SPOT': d.spot_size = spot; d.spot_blend = 1
    if kind == 'SUN': d.angle = radius
    o = bpy.data.objects.new('l', d); o.location = B(np.array(p)); bpy.context.scene.collection.objects.link(o)
    if n is not None: o.rotation_euler = Vector(B(np.array(n))).to_track_quat('-Z', 'Y').to_euler()
    o.visible_glossy = glossy; o.visible_camera = False
    try: d.cycles.use_multiple_importance_sampling = False
    except Exception: d.use_multiple_importance_sampling = False
    return o

def camera(pos, r, u, f, hfov):
    d = bpy.data.cameras.new('c'); d.sensor_fit = 'HORIZONTAL'; d.angle = hfov; d.clip_start = .02; d.clip_end = 6000; o = bpy.data.objects.new('c', d); r, u, f, p = [B(np.array(q)) for q in (r, u, f, pos)]
    o.matrix_world = Matrix(((r[0], u[0], -f[0], p[0]), (r[1], u[1], -f[1], p[1]), (r[2], u[2], -f[2], p[2]), (0, 0, 0, 1))); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; return o

def camera_moving(rows):
    """three instants a frame apart, so the shutter blurs the picture the way the lens really moved"""
    s = bpy.context.scene; o = s.camera or camera(*rows[1][:4], rows[1][4][0]); o.rotation_mode = 'QUATERNION'; o.animation_data_clear(); o.data.angle = rows[1][4][0]; last = None
    for k, (p, r, u, f, h) in enumerate(rows):
        r, u, f, p = [B(np.array(q)) for q in (r, u, f, p)]; q = Matrix(((r[0], u[0], -f[0]), (r[1], u[1], -f[1]), (r[2], u[2], -f[2]))).to_quaternion()
        if last is not None and q.dot(last) < 0: q.negate()
        last = q.copy(); o.location = p; o.rotation_quaternion = q; o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_quaternion', frame=k)
    act = o.animation_data.action; curves = act.fcurves if hasattr(act, 'fcurves') else [c for l in act.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves]
    for c in curves: # no easing between the instants, or the lens would blur things that fly along with it
        for kp in c.keyframe_points: kp.interpolation = 'LINEAR'
    s.render.fps = 30; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .36; s.render.motion_blur_position = 'CENTER'; s.frame_set(1); return o

def rows(path): # camera file: three instants of position, right, up, forward and angle
    L = [[float(x) for x in l.split()] for l in open(path) if l.strip()]; return [L[i:i + 5] for i in (0, 5, 10)], L[15:]

def drop(objs): # clears last frame's moving things out of memory
    for o in list(objs):
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0: (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.lights).remove(d)

def look(pos, tgt):
    pos, tgt = np.array(pos, float), np.array(tgt, float); f = tgt - pos; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); return pos, r, np.cross(r, f), f

MIST = 2500.
def quiet(d): # single points whose distance disagrees with everything around them take the average of their surroundings; true edges stay
    pad = lambda x, r: np.pad(x, r, mode='edge')
    for _ in range(3):
        p = pad(d, 1); h, w = d.shape; N = np.stack([p[1 + j:1 + j + h, 1 + i:1 + i + w] for j in (-1, 0, 1) for i in (-1, 0, 1)]); med = np.median(N, 0); odd = (np.abs(N - d).__lt__(.06 * np.maximum(d, .02))).sum(0) <= 4; odd &= (N.max(0) - N.min(0)) > .12 * np.maximum(med, .02)
        k = pad(d, 2); c = np.cumsum(np.cumsum(np.pad(k.astype(np.float64), ((1, 0), (1, 0))), 0), 1); mean = (c[5:, 5:] - c[:-5, 5:] - c[5:, :-5] + c[:-5, :-5]) / 25; d = np.where(odd, mean, d).astype(np.float32)
    return d
def render_raw(path):
    """renders and saves premultiplied linear RGBA + depth as raw floats, top row first"""
    s = bpy.context.scene; mm = s.world.mist_settings if s.world else None
    if mm: mm.start = 0; mm.depth = MIST; mm.falloff = 'INVERSE_QUADRATIC'
    s.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; s.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; s.render.image_settings.color_depth = '32'; s.render.image_settings.exr_codec = 'ZIP'; s.render.filepath = path + '.exr'; bpy.ops.render.render(write_still=True)
    import OpenEXR; f = OpenEXR.File(path + '.exr', separate_channels=True); ch = {}
    for k, q in enumerate(f.parts):
        for n, c in q.channels.items(): ch[f'{q.name() if callable(getattr(q, "name", None)) else k}|{n}'] = c.pixels
    def pick(*e):
        for x in e:
            for n in ch:
                if n.endswith(x): return np.asarray(ch[n], np.float32)
        raise KeyError(str(list(ch)))
    comb = [n for n in ch if 'ombined' in n]; get = lambda c: np.asarray(ch[next(n for n in comb if n.endswith(c))], np.float32)
    al = get('A'); z = pick('Depth.Z', 'Depth.V', 'Depth|Z', 'Depth|V', 'Depth|Depth.Z'); m = pick('Mist.Z', 'Mist.V', 'Mist|Z', 'Mist|V', 'Mist|Mist.Z')
    if s.camera.data.type == 'PERSP': # distance averaged over the shutter, so blurred edges take a smooth share of the fog instead of a speckle
        h, w = z.shape; k = math.tan(s.camera.data.angle / 2); X, Y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, (np.arange(h) + .5) / h * 2 - 1); L = np.sqrt(1 + (X * k) ** 2 + (Y * k * h / w) ** 2).astype(np.float32); hit = al > .01; d = np.where(hit, (m - (1 - al)) / np.maximum(al, .01), 1); d = quiet(np.clip(d, 0, 1).astype(np.float32)); zm = np.square(np.clip(d, 0, 1)) * MIST / L; z = np.where(hit & (d < .94), np.maximum(zm, .05), z).astype(np.float32) # past the end of the scale the plain distance is used
    out = np.stack([get('R'), get('G'), get('B'), al, z], -1).astype(np.float32); out.tofile(path + '.raw'); return out
