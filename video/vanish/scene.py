# Blender 4.0 headless build + per-frame animation for "When she asks what you'd do if she disappeared"
import bpy, json, math, os, sys, time
from mathutils import Vector, Quaternion, Euler, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "vo.json"))); SEGS, TOTAL = D["segs"], D["total"]; FPS = 30
def S(i): return SEGS[i]["start"]
def E(i): return SEGS[i]["end"]
def amp(who, t):
    for s in SEGS:
        if s["who"] == who and s["start"] <= t < s["end"]:
            j = int((t - s["start"]) * FPS)
            if j < len(s["env"]): return s["env"][j]
    return 0.0
def clamp(x, a, b): return max(a, min(b, x))
def ss(a, b, t):
    if b <= a: return 1.0 if t >= b else 0.0
    x = clamp((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def lerpv(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))

# ---------------------------------------------------------------- beats
STARE = (E(7) + 0.05, S(8))
AWW = (S(10), E(10) + 0.2)
WARM = (E(17) + 0.05, S(18))
THINK = (E(19) + 0.05, S(20))
DROP = (E(20) + 0.05, S(21))
ZOOM = (E(24) + 0.05, S(25))
FOLD = E(26) + 0.1
GRAB = (E(28) + 0.05, S(29))
FLEE = (S(29) + 0.1, TOTAL)

# ---------------------------------------------------------------- materials
def hexc(h, a=1.0):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (a,)
MATS = {}
def mat(name, col, rough=0.6, emit=0.0, ecol=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(col); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = hexc(ecol or col); b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m; return m
def outline_mat():
    if "OUT" in MATS: return MATS["OUT"]
    m = bpy.data.materials.new("OUT"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = hexc("141414"); e.inputs["Strength"].default_value = 1.0
    nt.links.new(e.outputs[0], o.inputs[0])
    m.use_backface_culling = True; MATS["OUT"] = m; return m
def dots_mat(name, base, dot, scale=14.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.65
    tc = nt.nodes.new("ShaderNodeTexCoord"); v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = scale
    v.inputs["Randomness"].default_value = 0.0
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.22; mr.inputs[2].default_value = 0.26; mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = 0.0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs[6].default_value = hexc(base); mx.inputs[7].default_value = hexc(dot)
    nt.links.new(tc.outputs["Object"], v.inputs["Vector"]); nt.links.new(v.outputs["Distance"], mr.inputs[0])
    nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m
def wood_mat(name, c1, c2, scale=3.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord"); w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = scale; w.inputs["Distortion"].default_value = 4
    w.bands_direction = "Y"
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = hexc(c1); cr.color_ramp.elements[1].color = hexc(c2)
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"]); nt.links.new(w.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    return m

def add_outline(o, th=0.012):
    o.data.materials.append(outline_mat())
    md = o.modifiers.new("ol", "SOLIDIFY"); md.thickness = th; md.offset = 1.0; md.use_flip_normals = True
    md.material_offset = len(o.data.materials) - 1; md.use_rim = False

def finish(o, m, parent=None, ol=0.012, smooth=True):
    if m is not None:
        o.data.materials.clear(); o.data.materials.append(m)
    if smooth and o.type == "MESH":
        for p in o.data.polygons: p.use_smooth = True
    if ol: add_outline(o, ol)
    if parent: o.parent = parent; o.matrix_parent_inverse.identity()
    return o

def sphere(name, r, loc, m, parent=None, scale=(1, 1, 1), ol=0.012, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = scale
    if scale != (1, 1, 1): bpy.ops.object.transform_apply(scale=True)
    finish(o, m, parent, ol); o.location = loc; return o
def box(name, size, loc, m, parent=None, bevel=0.05, ol=0.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 4
    finish(o, m, parent, ol); o.location = loc
    if bevel: bpy.context.view_layer.objects.active = o
    return o
def cyl(name, r, m, parent=None, ol=0.01, depth=1.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=20, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    for v in o.data.vertices: v.co.z += depth / 2          # origin at the base, grows along +z
    finish(o, m, parent, ol); return o
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    o.location = loc; return o
def curve(name, pts, bevel, m, parent=None, loc=(0, 0, 0)):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = bevel; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (c[0], c[1], c[2], 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; return o
def place_seg(o, p, q):
    p, q = Vector(p), Vector(q); d = q - p
    o.location = p; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); o.scale = (1, 1, max(d.length, 1e-3))
def show(o, on): o.hide_render = not on; o.hide_viewport = not on

# ---------------------------------------------------------------- scene setup
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = FPS
ee = sc.eevee
ee.taa_render_samples = int(os.environ.get("SAMPLES", "6")); ee.use_gtao = True; ee.gtao_distance = 0.4; ee.use_bloom = True; ee.bloom_intensity = 0.04; ee.bloom_threshold = 1.2
ee.use_soft_shadows = True; ee.shadow_cube_size = "1024"; ee.shadow_cascade_size = "2048"
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0.0
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = hexc("1c2a3a"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"

# ---------------------------------------------------------------- room
WALL_Y = 1.25
floor = box("floor", (12, 10, 0.1), (0, -2.5, -0.05), wood_mat("floorw", "8a5a3a", "a8744c", 2.5), bevel=0, ol=0)
wallm = mat("wall", "2f6f6a", 0.85)
box("wall", (12, 0.1, 6), (0, WALL_Y + 0.05, 3), wallm, bevel=0, ol=0)
box("wainscot", (12, 0.06, 0.9), (0, WALL_Y - 0.01, 0.45), mat("wain", "285e5a", 0.8), bevel=0, ol=0)
box("rail", (12, 0.08, 0.05), (0, WALL_Y - 0.03, 0.92), mat("railm", "f2ead8", 0.5), bevel=0.01, ol=0)
box("skirting", (12, 0.08, 0.1), (0, WALL_Y - 0.03, 0.05), mat("railm", "f2ead8", 0.5), bevel=0.01, ol=0)
# window (left) with night city + curtains
box("winframe", (1.1, 0.08, 1.4), (-2.05, WALL_Y - 0.02, 2.05), mat("frame", "f2ead8", 0.5), bevel=0.02, ol=0.01)
box("winglass", (0.96, 0.04, 1.26), (-2.05, WALL_Y - 0.05, 2.05), mat("night", "1d2b5a", 0.3, emit=1.0, ecol="22336b"), bevel=0, ol=0)
for i, (x, z, h) in enumerate(((-2.4, 1.55, 0.5), (-2.2, 1.6, 0.75), (-1.95, 1.55, 0.6), (-1.75, 1.6, 0.85))):
    box(f"bld{i}", (0.16, 0.02, h), (x, WALL_Y - 0.075, z + h / 2), mat("bldm", "141c3a", 0.8), bevel=0, ol=0)
    for k in range(int(h / 0.12)):
        box(f"wl{i}_{k}", (0.03, 0.01, 0.04), (x + (0.04 if k % 2 else -0.04), WALL_Y - 0.09, z + 0.08 + k * 0.12), mat("winl", "ffd77a", 0.5, emit=3.0), bevel=0, ol=0)
sphere("moon", 0.09, (-1.8, WALL_Y - 0.08, 2.5), mat("moonm", "fff2c4", 0.5, emit=4.0), ol=0)
box("winbar", (0.03, 0.03, 1.26), (-2.05, WALL_Y - 0.09, 2.05), mat("frame", "f2ead8"), bevel=0, ol=0)
for x in (-2.75, -1.35):
    box(f"curt{x}", (0.32, 0.06, 1.9), (x, WALL_Y - 0.12, 1.95), mat("curtm", "e8b04a", 0.9), bevel=0.06, ol=0.01)
box("curtrod", (1.9, 0.04, 0.04), (-2.05, WALL_Y - 0.14, 2.92), mat("rodm", "3a2a20", 0.4), bevel=0.01, ol=0)
# frames on the wall
for i, (x, z, w_, h_, col) in enumerate(((0.05, 2.25, 0.62, 0.48, "f08a6c"), (0.85, 2.35, 0.36, 0.48, "ffd23f"), (1.45, 2.15, 0.42, 0.32, "8fd3ff"))):
    box(f"pf{i}", (w_, 0.04, h_), (x, WALL_Y - 0.03, z), mat("pfr", "2a2a30", 0.4), bevel=0.01, ol=0.008)
    box(f"pa{i}", (w_ - 0.08, 0.02, h_ - 0.08), (x, WALL_Y - 0.055, z), mat(f"art{i}", col, 0.7), bevel=0, ol=0)
sphere("heartL", 0.06, (0.0, WALL_Y - 0.07, 2.27), mat("hrt", "e8262a", 0.5), scale=(1, 0.3, 1), ol=0)
sphere("heartR", 0.06, (0.1, WALL_Y - 0.07, 2.27), mat("hrt", "e8262a", 0.5), scale=(1, 0.3, 1), ol=0)
# shelf + books
box("shelf", (0.9, 0.22, 0.04), (1.45, WALL_Y - 0.12, 1.65), mat("shelfm", "a8744c", 0.5), bevel=0.01, ol=0.008)
for k, c in enumerate(("e86f7c", "3d5a8f", "f2c94c", "6fae9a", "f2ead8")):
    box(f"book{k}", (0.06, 0.16, 0.22 + 0.03 * (k % 3)), (1.12 + k * 0.08, WALL_Y - 0.12, 1.78 + 0.015 * (k % 3)), mat(f"bk{k}", c, 0.7), bevel=0.005, ol=0.006)
sphere("vase", 0.08, (1.75, WALL_Y - 0.12, 1.75), mat("vasem", "f2ead8", 0.3), ol=0.008)
# floor lamp (right)
LAMP = (2.25, 0.55)
cyl("lamppole", 0.025, mat("lampmetal", "2a2a30", 0.3), ol=0.006, depth=1.75).location = (LAMP[0], LAMP[1], 0)
bpy.ops.mesh.primitive_cone_add(radius1=0.3, radius2=0.18, depth=0.36, vertices=32, location=(LAMP[0], LAMP[1], 1.85)); shade = bpy.context.object
finish(shade, mat("shadem", "fff0c8", 0.6, emit=2.5, ecol="ffd890"), ol=0.01)
sphere("lampbase", 0.17, (LAMP[0], LAMP[1], 0.02), mat("lampmetal", "2a2a30"), scale=(1, 1, 0.15), ol=0.006)
# plant (left of couch)
bpy.ops.mesh.primitive_cone_add(radius1=0.16, radius2=0.22, depth=0.38, vertices=24, location=(-2.2, 0.55, 0.19)); pot = bpy.context.object
finish(pot, mat("potm", "c86b4a", 0.6), ol=0.01)
for k in range(9):
    a = k / 9 * math.tau; lf = sphere(f"leaf{k}", 0.09, (-2.2 + 0.18 * math.cos(a), 0.55 + 0.12 * math.sin(a), 0.6 + 0.08 * (k % 3)), mat("leafm", "3a8f5a", 0.6), scale=(0.6, 0.6, 2.6), ol=0.008)
    lf.rotation_euler = (0.35 * math.sin(a), 0.35 * math.cos(a), 0)
# rug
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=0.02, vertices=64, location=(0, -0.9, 0.01)); rug = bpy.context.object; rug.scale = (2.0, 0.9, 1)
finish(rug, mat("rugm", "f2ead8", 0.95), ol=0)
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=0.022, vertices=64, location=(0, -0.9, 0.012)); rug2 = bpy.context.object; rug2.scale = (1.7, 0.72, 1)
finish(rug2, mat("rug2m", "e86f7c", 0.95), ol=0)

# couch (terracotta)
cm, cm2 = mat("couch", "c8623e", 0.8), mat("couch2", "a84f30", 0.8)
box("c_base", (3.3, 0.95, 0.2), (0, 0.35, 0.18), cm2, bevel=0.06)
for x in (-0.75, 0.75): box(f"c_seat{x}", (1.48, 0.85, 0.2), (x, 0.32, 0.37), cm, bevel=0.08)
for x in (-0.75, 0.75): box(f"c_back{x}", (1.48, 0.28, 0.62), (x, 0.82, 0.78), cm, bevel=0.1)
for x in (-1.72, 1.72): box(f"c_arm{x}", (0.28, 0.98, 0.62), (x, 0.36, 0.4), cm2, bevel=0.1)
for x in (-1.5, 1.5):
    for y in (-0.05, 0.75): cyl(f"c_leg{x}{y}", 0.035, mat("legw", "3a2a20", 0.5), ol=0.006, depth=0.1).location = (x, y, 0)
box("cush_l", (0.42, 0.16, 0.42), (-1.32, 0.62, 0.68), mat("cushc", "f2ead8", 0.9), bevel=0.12).rotation_euler = (0.1, 0, 0.2)
PILLOW_HOME = Vector((1.3, 0.55, 0.66))
pillow = box("pillow", (0.44, 0.16, 0.42), PILLOW_HOME, mat("pillowm", "ff8fb1", 0.9), bevel=0.12)
pillow.rotation_euler = (0.1, 0, -0.25)
# side table + mug
box("stable", (0.5, 0.5, 0.04), (-2.25, -0.2, 0.55), mat("shelfm", "a8744c"), bevel=0.01, ol=0.008)
cyl("stleg", 0.03, mat("legw", "3a2a20"), ol=0.006, depth=0.53).location = (-2.25, -0.2, 0)
cyl("mug", 0.05, mat("mugm", "ffd23f", 0.4), ol=0.008, depth=0.11).location = (-2.15, -0.25, 0.57)

# ---------------------------------------------------------------- characters
WHITE, INK = mat("skin", "fbfbf8", 0.55), mat("ink", "141414", 0.5)
R = 0.30
def fp(x, z, off=0.006):
    return (x, -math.sqrt(max(R * R - x * x - z * z, 0.0)) - off, z)

class Char:
    def __init__(self, nm, x, girl):
        self.nm, self.girl, self.x0 = nm, girl, x
        self.root = empty(nm + "_root", (x, 0.3, 0.5))
        self.chest = empty(nm + "_chest", (0, 0, 0), self.root)
        self.neck = empty(nm + "_neck", (0, 0, 0.56), self.chest)
        self.headp = empty(nm + "_headp", (0, 0, 0.36), self.neck)
        if girl:
            dm = dots_mat("dress", "ffd23f", "fffbe8", 16.0)
            box(nm + "_torso", (0.42, 0.26, 0.58), (0, 0, 0.27), dm, self.chest, bevel=0.1)
            box(nm + "_skirt", (0.5, 0.5, 0.16), (0, -0.2, 0.0), dm, self.root, bevel=0.07)
        else:
            box(nm + "_torso", (0.48, 0.28, 0.58), (0, 0, 0.27), mat("tee", "161616", 0.8), self.chest, bevel=0.08)
            for k in (-1, 1): box(nm + f"_short{k}", (0.17, 0.46, 0.17), (k * 0.11, -0.2, 0.0), mat("shorts", "3d6fc4", 0.8), self.root, bevel=0.06)
        nk = cyl(nm + "_neckc", 0.045, WHITE, self.neck, ol=0.008, depth=0.12); nk.location = (0, 0, -0.04)
        self.head = sphere(nm + "_head", R, (0, 0, 0), WHITE, self.headp, ol=0.014, seg=48)
        hp = self.headp
        # eyes
        self.eyes = [sphere(nm + f"_eye{k}", 1.0, (0, 0, 0), INK, hp, scale=(0.036, 0.02, 0.052), ol=0) for k in (-1, 1)]
        self.shine = [sphere(nm + f"_sh{k}", 0.012, (0, 0, 0), WHITE, hp, ol=0) for k in (-1, 1)]
        def arc(name, pts, bev=0.009):
            return curve(name, pts, bev, INK, hp)
        self.happy = [arc(nm + f"_hap{k}", [fp(k * 0.1 + 0.035 * (j / 6 - 0.5) * 2, 0.04 + 0.026 * (1 - ((j / 6 - 0.5) * 2) ** 2), 0.004) for j in range(7)]) for k in (-1, 1)]
        self.closed = [arc(nm + f"_cls{k}", [fp(k * 0.1 + 0.038 * (j / 6 - 0.5) * 2, 0.03 - 0.008 * (1 - ((j / 6 - 0.5) * 2) ** 2), 0.004) for j in range(7)]) for k in (-1, 1)]
        self.brows = []
        for k in (-1, 1):
            b = curve(nm + f"_brow{k}", [(-0.045, 0, 0), (0.045, 0, 0)], 0.011, INK, hp, loc=fp(k * 0.105, 0.135, 0.008)); self.brows.append(b)
        W_ = 0.085
        self.m_smile = arc(nm + "_msmile", [fp(W_ * (j / 8 - 0.5) * 2, -0.13 + 0.03 * ((j / 8 - 0.5) * 2) ** 2, 0.004) for j in range(9)], 0.01)
        self.m_flat = arc(nm + "_mflat", [fp(0.06 * (j / 4 - 0.5) * 2, -0.12, 0.004) for j in range(5)], 0.01)
        self.m_frown = arc(nm + "_mfrown", [fp(0.065 * (j / 8 - 0.5) * 2, -0.125 - 0.022 * ((j / 8 - 0.5) * 2) ** 2, 0.004) for j in range(9)], 0.01)
        self.m_o = sphere(nm + "_mo", 1.0, fp(0, -0.155, -0.004), mat("mouthin", "5a1a22", 0.5), hp, scale=(0.04, 0.02, 0.05), ol=0)
        self.m_grin = sphere(nm + "_mgrin", 1.0, fp(0, -0.13, -0.004), mat("mouthin", "5a1a22"), hp, scale=(0.08, 0.02, 0.042), ol=0)
        self.mouths = dict(smile=self.m_smile, flat=self.m_flat, frown=self.m_frown, o=self.m_o, grin=self.m_grin)
        if girl:
            hm = mat("hair", "3a2418", 0.6)
            cap = sphere(nm + "_hair", R * 1.04, (0, 0.06, 0.05), hm, hp, ol=0.012, seg=48)
            pt = sphere(nm + "_pony", 1.0, (0.3, 0.12, 0.05), hm, hp, scale=(0.11, 0.11, 0.25), ol=0.012); pt.rotation_euler = (0, math.radians(-28), 0)
            bm = mat("bow", "ff5a8a", 0.5)
            for k in (-1, 1):
                b = sphere(nm + f"_bow{k}", 1.0, (0.2 + k * 0.06, 0.02, 0.27 - k * 0.03), bm, hp, scale=(0.06, 0.03, 0.04), ol=0.008); b.rotation_euler = (0, math.radians(-30 + k * 25), 0)
            sphere(nm + "_bowk", 0.025, (0.2, 0.0, 0.27), bm, hp, ol=0.006)
            self.blush = [sphere(nm + f"_bl{k}", 1.0, fp(k * 0.17, -0.06, -0.002), mat("blush", "ff9fb0", 0.6), hp, scale=(0.045, 0.012, 0.028), ol=0) for k in (-1, 1)]
            for k in (-1, 1):   # lashes
                curve(nm + f"_lash{k}", [fp(k * 0.13, 0.085, 0.004), fp(k * 0.155, 0.105, 0.004)], 0.006, INK, hp)
        else:
            for k, (x0, x1) in enumerate(((-0.06, -0.14), (0.0, 0.01), (0.06, 0.13))):
                curve(nm + f"_hairs{k}", [(x0 + (x1 - x0) * (j / 6), 0.0, R - 0.02 + 0.17 * math.sin(math.pi / 2 * j / 6)) for j in range(7)], 0.012, INK, hp)
            g = sphere(nm + "_grass", 1.0, (0, 0, 0), mat("grass", "6fbf4a", 0.5), hp, scale=(0.13, 0.008, 0.016), ol=0.006)
            g.location = Vector(fp(0.13, -0.1, 0.0)) + Vector((0.07, -0.02, 0.03)); g.rotation_euler = (0, math.radians(-28), 0)
            self.blush = []
        # arms
        sleeve = mat("tee", "161616")
        self.arm = {}
        for k in (-1, 1):
            up = cyl(nm + f"_up{k}", 0.036, WHITE, self.chest, ol=0.009); fo = cyl(nm + f"_fo{k}", 0.034, WHITE, self.chest, ol=0.009)
            hd = sphere(nm + f"_hd{k}", 0.055, (0, 0, 0), WHITE, self.chest, ol=0.01)
            sl = cyl(nm + f"_sl{k}", 0.075 if not girl else 0.06, sleeve if not girl else dm, self.chest, ol=0.01) if True else None
            self.arm[k] = (up, fo, hd, sl)
        # legs (children of root)
        self.leg = {}
        for k in (-1, 1):
            th = cyl(nm + f"_th{k}", 0.05, WHITE, self.root, ol=0.009); sh = cyl(nm + f"_sn{k}", 0.036, WHITE, self.root, ol=0.009)
            ft = sphere(nm + f"_ft{k}", 1.0, (0, 0, 0), mat("shoe", "f4f4f4" if not girl else "ff8fb1", 0.5), self.root, scale=(0.065, 0.11, 0.045), ol=0.008)
            self.leg[k] = (th, sh, ft)

def ik2(S_, T, L1, L2, pole):
    S_, T, pole = Vector(S_), Vector(T), Vector(pole)
    d = T - S_; L = min(d.length, L1 + L2 - 1e-3); L = max(L, abs(L1 - L2) + 1e-3)
    u = d.normalized(); T = S_ + u * L
    a = (L1 * L1 - L2 * L2 + L * L) / (2 * L); h = math.sqrt(max(L1 * L1 - a * a, 0))
    p = pole - u * pole.dot(u)
    if p.length < 1e-6: p = Vector((0, 0, -1))
    p.normalize()
    return S_ + u * a + p * h, T

D_ = Char("dan", -0.55, False)
S_ = Char("sop", 0.55, True)
for c in (D_, S_):
    c.lap = empty(c.nm + "_lap", (0, 0, 0), c.root)
    for o in list(bpy.data.objects):
        if o.name.startswith(c.nm + "_skirt") or o.name.startswith(c.nm + "_short"):
            o.parent = c.lap; o.matrix_parent_inverse.identity()

SH = 0.25
def pose_char(c, st, t):
    girl = c.girl
    rise = st.get("rise", 0.0)
    c.root.location = (c.x0 + st.get("dx", 0.0), 0.3 + st.get("dy", 0.0) - 0.75 * rise, 0.5 + 0.38 * rise + st.get("bob", 0.0))
    c.root.rotation_euler = (0, 0, math.radians(st.get("yaw", -12 if girl else 12)))
    c.lap.rotation_euler = (rise * math.pi / 2 * 0.95, 0, 0)
    c.chest.rotation_euler = (math.radians(-st.get("fwd", 0)), math.radians(st.get("lean", 0)), 0)
    lx, ly = st.get("look", (0, 0))
    c.headp.rotation_euler = (math.radians(-ly * 10 + st.get("nod", 0)), math.radians(st.get("tilt", 0)), math.radians(lx * 18))
    # eyes
    ex, ez = lx * 0.02, -ly * 0.02
    mode = st.get("eyes", "n")
    if st.get("blink") and mode in ("n", "wide"): mode = "closed"
    for i, k in enumerate((-1, 1)):
        e = c.eyes[i]; e.location = Vector(fp(k * 0.1 + ex, 0.04 + ez, -0.008))
        s = 1.35 if mode == "wide" else 1.0
        e.scale = (s, s, s); show(e, mode in ("n", "wide"))
        sh = c.shine[i]; sh.location = Vector(fp(k * 0.1 + ex + 0.012, 0.06 + ez, 0.012)); show(sh, mode in ("n", "wide"))
        show(c.happy[i], mode == "happy"); show(c.closed[i], mode == "closed")
    bl, br = st.get("brows", (8, 8))
    for i, (k, v) in enumerate(((-1, bl), (1, br))):
        b = c.brows[i]; b.location = Vector(fp(k * 0.105, 0.135 + v * 0.0016, 0.008))
        b.rotation_euler = (0, math.radians(-k * v * 0.9), 0)
    m = st.get("mouth", "smile"); a = st.get("amp", 0.0)
    if a > 0.18 and m in ("smile", "flat", "frown", "grin", "o"):
        for kk, o in c.mouths.items(): show(o, kk == "o")
        c.m_o.scale = (1.0 + 0.3 * a, 1, 0.45 + 0.9 * a)
    else:
        for kk, o in c.mouths.items(): show(o, kk == m)
        c.m_o.scale = (1, 1, 1)
    for b in c.blush: show(b, st.get("blush", True))
    # arms (chest-local)
    for k, key in ((-1, "handL"), (1, "handR")):
        sh = Vector((k * SH, 0.0, 0.5))
        hx, hy, hz = st[key]
        T = sh + Vector((k * hx, hy, hz))
        el, hd = ik2(sh, T, 0.3, 0.29, (k * 1.0, 0.4, -1.0))
        up, fo, hdo, sl = c.arm[k]
        place_seg(up, sh, el); place_seg(fo, el, hd); hdo.location = hd
        place_seg(sl, sh - (el - sh).normalized() * 0.02, sh + (el - sh) * 0.42)
    # legs (root-local)
    wph = st.get("walk")
    for k in (-1, 1):
        hip = Vector((k * 0.11, 0.0, 0.0))
        sw = math.sin(wph + (0 if k < 0 else math.pi)) if wph is not None else 0.0
        lift = max(0.0, math.cos(wph + (0 if k < 0 else math.pi))) * 0.06 if wph is not None else 0.0
        seat_foot = Vector((k * 0.13, -0.5, -0.47)); stand_foot = Vector((k * 0.13 + 0.0, -0.02 + 0.12 * sw, -0.85 + lift))
        foot = seat_foot.lerp(stand_foot, rise)
        kn, ft = ik2(hip, foot, 0.44, 0.44, (0, -1.0, 0.2))
        th, sn, fto = c.leg[k]
        place_seg(th, hip, kn); place_seg(sn, kn, ft); fto.location = ft + Vector((0, -0.05, 0.0))

# ---------------------------------------------------------------- poses (hand offsets from shoulder: x outward, y depth(-=toward camera), z up)
LAP = (-0.1, -0.24, -0.44)
CLASP = (-0.2, -0.22, 0.2)
EAR = (-0.02, -0.06, 0.46)
HEART = (-0.22, -0.18, -0.05)
SHRUG = (0.26, -0.18, -0.12)
UP = (0.22, -0.12, 0.22)
HEAD = (0.0, 0.02, 0.5)
CHIN = (-0.12, -0.25, 0.32)
POINT_ = (0.45, -0.12, -0.02)
FOLDX = (-0.3, -0.2, -0.2)
TALK = (0.18, -0.26, -0.08)
PINCH = (0.12, -0.32, 0.15)

def wob(p, t, a=0.03, f=7.0, ph=0.0): return (p[0], p[1], p[2] + a * math.sin(t * f + ph))

def guy(t):
    st = dict(handL=LAP, handR=LAP, look=(0.0, 0.0), brows=(6, 6), mouth="smile", eyes="n", tilt=0)
    st["blink"] = (t % 3.7) < 0.12
    if S(0) - 0.3 <= t: st.update(look=(0.8, 0.0))
    if S(1) <= t < E(1): st.update(nod=6 * math.sin((t - S(1)) * 12))
    if S(3) <= t < E(3): st.update(brows=(14, -4), tilt=8, handR=wob(SHRUG, t), mouth="flat")
    if E(3) <= t < S(5): st.update(brows=(10, 4), mouth="flat", tilt=4)
    if S(5) <= t < E(5) + 0.2: st.update(handR=EAR, tilt=-8, mouth="smile", eyes="n", brows=(8, 8))       # "I'd call you"
    if S(6) <= t < S(7): st.update(brows=(12, 12), mouth="flat")
    if S(7) <= t < STARE[0]: st.update(handR=EAR, tilt=-8, nod=6 * math.sin(t * 10), mouth="smile")
    if STARE[0] <= t < S(8): st.update(eyes="n", mouth="smile", brows=(10, 10), look=(0.8, 0.0))     # innocent blink
    if S(8) <= t < S(9): st.update(eyes="wide", brows=(18, 18), mouth="o")
    if S(9) <= t < E(9):
        n = int((t - S(9)) / ((E(9) - S(9)) / 3))
        st.update(handR=wob(TALK, t, 0.05, 9), handL=(-0.05 + 0.04 * n, -0.3, 0.05), eyes="happy", mouth="grin", brows=(16, 16), nod=4 * math.sin(t * 9))
    if E(9) <= t < S(11): st.update(eyes="happy", mouth="smile", brows=(14, 14))
    if S(11) <= t < E(11): st.update(handR=(0.12, -0.25, 0.25), mouth="smirk" if False else "smile", brows=(-4, 14), eyes="n", tilt=-6)
    if S(12) <= t < S(13): st.update(brows=(10, 10))
    if S(13) <= t < E(13): st.update(handR=wob(TALK, t, 0.04, 8), handL=wob((0.14, -0.26, -0.1), t, 0.04, 8, 1.5), mouth="smile", brows=(10, 10), nod=3 * math.sin(t * 7))
    if S(14) <= t < S(15): st.update(brows=(12, 6), mouth="flat")
    if S(15) <= t < E(15) + 0.2: st.update(handL=HEAD, handR=HEAD, eyes="wide", brows=(24, 24), mouth="o")
    if S(16) <= t < S(17): st.update(brows=(10, 10), mouth="flat")
    if S(17) <= t < E(19): st.update(handR=HEART, eyes="n", mouth="smile", brows=(18, 18), tilt=6)        # sincere
    if WARM[0] <= t < S(18): st.update(eyes="happy")
    if THINK[0] <= t < S(20): st.update(handR=CHIN, look=(0.3, -0.8), eyes="n", brows=(14, -2), mouth="flat", tilt=-6)   # the pause
    if S(20) <= t < DROP[0] + 0.3: st.update(look=(0.2, -0.6), eyes="happy", mouth="grin", brows=(18, 18), tilt=8, handR=(-0.15, -0.2, -0.28), handL=(-0.15, -0.2, -0.28))   # dreaming of food
    if DROP[0] + 0.3 <= t < S(22): st.update(look=(0.8, 0.0), eyes="wide", brows=(20, 20), mouth="flat")
    if S(22) <= t < E(22): st.update(handL=UP, handR=UP, mouth="smile", brows=(20, 20), eyes="n", sweat=True)
    if S(23) <= t < S(24): st.update(eyes="wide", brows=(24, 24), mouth="o")
    if S(24) <= t < E(24) + 0.3:
        b = math.sin(t * 6)
        st.update(handL=(0.26, -0.18, -0.12 + 0.08 * b), handR=(0.26, -0.18, -0.12 - 0.08 * b), eyes="n", mouth="smile", brows=(14, 14))   # weighing scale
    if E(24) + 0.3 <= t < S(26): st.update(eyes="wide", brows=(26, 26), mouth="flat")
    if S(26) <= t < E(26) + 0.3: st.update(handR=PINCH, eyes="n", mouth="smile", brows=(22, 6), tilt=-8)
    if E(26) + 0.3 <= t < S(28): st.update(eyes="wide", brows=(26, 26), mouth="flat")
    if S(28) <= t < GRAB[0]: st.update(handL=HEAD, handR=HEAD, eyes="closed", brows=(20, 20), mouth="frown", tilt=6)
    if GRAB[0] <= t < S(29): st.update(eyes="wide", brows=(28, 28), mouth="o", look=(0.9, 0.0))
    if S(29) <= t:
        k = ss(S(29), S(29) + 0.5, t)
        st.update(rise=k, handL=UP, handR=UP, eyes="wide", brows=(28, 28), mouth="o", look=(0.9, 0.0), yaw=lerp(12, 30, k))
        mv = ss(S(29) + 0.4, TOTAL - 0.3, t)
        st["dx"] = -2.6 * mv
        if 0.01 < mv < 0.99: st["walk"] = t * 14
    st["amp"] = amp("G", t)
    return st

def girl(t):
    st = dict(handL=LAP, handR=LAP, look=(-0.8, 0.0), brows=(10, 10), mouth="smile", eyes="n", tilt=-6, blush=True)
    st["blink"] = (t % 4.1) < 0.12
    if t < S(2): st.update(handL=CLASP, handR=CLASP, tilt=-10, eyes="happy")                          # sweet + curious
    if S(2) <= t < S(4): st.update(handL=CLASP, handR=CLASP, tilt=-8, eyes="n", brows=(14, 14))
    if S(4) <= t < E(4): st.update(handL=wob(SHRUG, t, 0.05, 8), handR=wob(SHRUG, t, 0.05, 8, 1), brows=(18, 18), mouth="o", tilt=0)
    if S(6) <= t < E(6): st.update(handR=(0.1, -0.25, 0.3), brows=(16, 4), tilt=-6)
    if STARE[0] <= t < S(8): st.update(eyes="n", brows=(-6, -6), mouth="flat", tilt=0, blush=False)     # the stare
    if S(8) <= t < E(8): st.update(handL=SHRUG, handR=SHRUG, brows=(22, 22), mouth="o", tilt=0)
    if S(9) <= t < S(10): st.update(eyes="n", brows=(14, 14), mouth="smile")
    if AWW[0] <= t < AWW[1]: st.update(handL=CLASP, handR=CLASP, eyes="happy", mouth="grin", brows=(18, 18), tilt=-12, lean=-6)
    if AWW[1] <= t < S(12): st.update(eyes="happy", mouth="smile", tilt=-8)
    if S(11) + 1.0 <= t < S(12): st.update(eyes="n", brows=(4, 14), mouth="flat", tilt=0)
    if S(12) <= t < E(12): st.update(handR=SHRUG, brows=(-4, 16), mouth="o", tilt=8)
    if S(13) <= t < S(14): st.update(eyes="n", brows=(-8, -8), mouth="flat", tilt=0)
    if S(14) <= t < S(16): st.update(handL=CLASP, handR=CLASP, eyes="n", brows=(16, 16), mouth="smile", tilt=-8)
    if S(16) <= t < E(16) + 0.2: st.update(handL=CLASP, handR=CLASP, eyes="wide", mouth="o", brows=(18, 18), lean=-8, tilt=-8)
    if S(17) <= t < S(18): st.update(handL=CLASP, handR=CLASP, eyes="n", brows=(16, 16), mouth="smile", tilt=-10, lean=-6)
    if WARM[0] <= t < DROP[0]: st.update(handL=CLASP, handR=CLASP, eyes="happy", mouth="grin", brows=(18, 18), tilt=-14, lean=-8)   # warm smile
    if S(18) <= t < E(18): st.update(mouth="smile")
    if DROP[0] <= t < S(21):
        k = ss(DROP[0], DROP[0] + 0.5, t)
        st.update(handL=LAP, handR=LAP, eyes="n", mouth="flat", brows=(lerp(16, -24, k), lerp(16, -24, k)), tilt=0, lean=0, blush=False)   # smile disappears
    if S(21) <= t < E(21) + 0.2: st.update(handL=SHRUG, handR=SHRUG, eyes="wide", brows=(-26, -26), mouth="o", lean=6, blush=False)
    if E(21) + 0.2 <= t < S(23): st.update(eyes="n", brows=(-20, -20), mouth="flat", blush=False)
    if S(23) <= t < E(23): st.update(handL=POINT_, eyes="n", brows=(-26, -26), mouth="o", lean=-6, blush=False)
    if E(23) <= t < ZOOM[0]: st.update(eyes="n", brows=(-18, -18), mouth="flat", blush=False)
    if ZOOM[0] <= t < S(25): st.update(eyes="wide", brows=(-10, -10), mouth="flat", blush=False, tilt=0)
    if S(25) <= t < E(25) + 0.3: st.update(handL=SHRUG, handR=SHRUG, eyes="wide", brows=(-30, -30), mouth="o", lean=-8, blush=False, bob=0.02 * math.sin(t * 30))
    if E(25) + 0.3 <= t < FOLD: st.update(eyes="n", brows=(-24, -24), mouth="flat", blush=False)
    if FOLD <= t < GRAB[0]: st.update(handL=FOLDX, handR=FOLDX, eyes="n", brows=(-26, -26), mouth="frown", blush=False, tilt=6)
    if S(27) <= t < E(27): st.update(tilt=12)
    if GRAB[0] <= t:
        k = ss(GRAB[0], GRAB[0] + 0.45, t)
        st.update(handL=lerpv((0.45, -0.05, -0.1), (-0.05, -0.2, 0.6), ss(GRAB[0] + 0.3, GRAB[0] + 0.7, t)), handR=lerpv((0.45, 0.05, -0.1), (-0.05, -0.2, 0.6), ss(GRAB[0] + 0.3, GRAB[0] + 0.7, t)),
                  eyes="n", brows=(-30, -30), mouth="grin", blush=False, look=(-0.8, 0.0), tilt=0, pillow=k > 0.5)
        if t < GRAB[0] + 0.3: st.update(look=(0.8, 0.0))
    if S(29) <= t:
        k = ss(S(29) + 0.2, S(29) + 0.7, t)
        st.update(rise=k, yaw=lerp(-12, -35, k))
        mv = ss(S(29) + 0.7, TOTAL - 0.3, t); st["dx"] = -1.6 * mv
        if 0.01 < mv < 0.99: st["walk"] = t * 12
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- camera
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data); sc.collection.objects.link(cam); sc.camera = cam
cam_data.sensor_fit = "AUTO"; cam_data.clip_start = 0.05
def head_pos(c):
    bpy.context.view_layer.update(); return c.headp.matrix_world.translation.copy()
def look_cam(loc, tgt, lens):
    cam.location = loc; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y"); cam_data.lens = lens

def cu(c, dist=2.3, lens=50, side=0.0, up=0.05, dz=-0.05):
    h = head_pos(c); return (Vector((h.x * 0.55 + side, h.y - dist, h.z + up)), Vector((h.x, h.y, h.z + dz)), lens)
def wide(t): return (Vector((0.15 * math.sin(t * 0.2), -5.4, 1.45)), Vector((0, 0.3, 1.05)), 36)
def two(t, z=1.0): return (Vector((0.3 * math.sin(t * 0.25), -3.8, 1.5)), Vector((0, 0.3, 1.15)), 38 * z)

SHOTS = [(0, lambda t: two(t)), (1, lambda t: cu(D_)), (2, lambda t: cu(S_)), (3, lambda t: cu(D_)), (4, lambda t: cu(S_, 2.1)), (5, lambda t: cu(D_)),
         (6, lambda t: cu(S_)), (7, lambda t: cu(D_)), (8, lambda t: cu(S_, 2.0)), (9, lambda t: two(t, 1.1)), (10, lambda t: cu(S_)), (11, lambda t: cu(D_)), (12, lambda t: cu(S_)),
         (13, lambda t: cu(D_, 2.5)), (14, lambda t: cu(S_)), (15, lambda t: cu(D_, 2.0)), (16, lambda t: cu(S_, 1.9)), (17, lambda t: cu(D_)), (18, lambda t: cu(S_)), (19, lambda t: cu(D_)),
         (21, lambda t: cu(S_, 1.9)), (22, lambda t: cu(D_)), (23, lambda t: cu(S_)), (24, lambda t: cu(D_)), (26, lambda t: cu(D_)), (27, lambda t: cu(S_, 1.9)), (28, lambda t: cu(D_))]
def camera(t):
    if t < S(0): return wide(t)
    if STARE[0] <= t < S(8): return cu(S_, lerp(2.4, 1.7, ss(STARE[0], S(8), t)))
    if WARM[0] <= t < S(18): return cu(S_, lerp(2.3, 1.8, ss(WARM[0], S(18), t)))
    if THINK[0] <= t < S(20): return two(t, 1.05)
    if S(20) <= t < DROP[0]: return two(t, lerp(1.05, 1.2, ss(S(20), DROP[0], t)))
    if DROP[0] <= t < S(21): return cu(S_, lerp(2.4, 1.6, ss(DROP[0], S(21), t)))
    if ZOOM[0] <= t < S(25):                                                 # crash zoom on Sophia
        k = ss(ZOOM[0], ZOOM[0] + 0.3, t); return cu(S_, lerp(2.6, 1.55, k), lens=lerp(40, 50, k))
    if S(25) <= t < E(25) + 0.3: return cu(S_, 1.6, 50)
    if FOLD <= t < S(27): return cu(S_, 2.1)
    if GRAB[0] <= t < S(29): return two(t, 1.0)
    if S(29) <= t: return wide(t)
    cur = SHOTS[0]
    for i, c in SHOTS:
        if S(i) <= t: cur = (i, c)
    i, c = cur
    loc, tgt, lens = c(t)
    nx = [S(j) for j, _ in SHOTS if S(j) > S(i)]; b = nx[0] if nx else TOTAL
    q = (t - S(i)) / max(0.1, b - S(i))
    return (loc + (Vector(tgt) - loc) * 0.06 * q, tgt, lens)                # slow push-in on every shot
def shake(t):
    for a, amt in ((S(21), 0.03), (ZOOM[0], 0.02), (S(25), 0.04), (S(27), 0.02)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4; return Vector((amt * d * math.sin(t * 90), 0, amt * d * math.cos(t * 77)))
    return Vector((0, 0, 0))

# ---------------------------------------------------------------- lights
def light(name, kind, loc, energy, col, size=1.0, rot=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = hexc(col)[:3]
    if kind == "AREA": ld.size = size
    if kind in ("POINT", "SPOT"): ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    if rot: o.rotation_euler = rot
    else: o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector((0, 0.3, 1.0)) - Vector(loc)).to_track_quat("-Z", "Y")
    return o
light("key", "AREA", (-2.0, -3.2, 3.4), 520, "fff1dc", 2.5)
light("fill", "AREA", (2.6, -3.0, 1.8), 160, "cfe3ff", 3.0)
light("rim", "AREA", (0.5, 1.0, 3.0), 160, "9fc8ff", 2.0)
light("lampL", "POINT", (LAMP[0], LAMP[1], 1.8), 90, "ffc878", 0.25)
light("winL", "AREA", (-2.05, WALL_Y - 0.4, 2.0), 40, "6f8cff", 1.2)

# ---------------------------------------------------------------- per-frame
def setup(t):
    us, gs = guy(t), girl(t)
    pose_char(D_, us, t); pose_char(S_, gs, t)
    bpy.context.view_layer.update()
    if gs.get("pillow"):
        a = S_.arm[-1][2].matrix_world.translation; b = S_.arm[1][2].matrix_world.translation
        pillow.location = (a + b) / 2 + Vector((0, -0.05, 0.12)); pillow.rotation_euler = (0.2, 0, 0.1 * math.sin(t * 8))
    else:
        pillow.location = PILLOW_HOME; pillow.rotation_euler = (0.1, 0, -0.25)
    loc, tgt, lens = camera(t)
    look_cam(Vector(loc) + shake(t), tgt, lens)

def render_frames(frames, outdir):
    os.makedirs(outdir, exist_ok=True)
    for f in frames:
        t = f / FPS; setup(t)
        sc.render.filepath = os.path.join(outdir, f"f_{f:05d}.png")
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = argv[0] if argv else "still"
    if mode == "still":
        render_frames([int(float(x) * FPS) for x in argv[1:]], os.path.join(HERE, "stills"))
    elif mode == "range":
        a, b, k = int(argv[1]), int(argv[2]), int(argv[3]) if len(argv) > 3 else 1
        render_frames(range(a, b, k), os.path.join(HERE, "frames"))
    elif mode == "save":
        setup(float(argv[1]) if len(argv) > 1 else 2.0); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "vanish.blend"))
