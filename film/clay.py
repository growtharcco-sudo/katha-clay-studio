"""Katha Clay film engine (Blender Cycles, runs headless with `pip install bpy`).

Coordinates used everywhere in film/: x = right, y = up, z = towards the camera (converted by V()).
Every object is a pure function of time, so any frame can be rendered alone on any machine.
"""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler

D = bpy.data
TAU = math.tau


def V(x, y, z): return Vector((x, -z, y))
def cl(x, a=0., b=1.): return max(a, min(b, x))
def lerp(a, b, p): return a + (b - a) * p
def ez(p): p = cl(p); return p * p * (3 - 2 * p)
def eo(p): return 1 - (1 - cl(p)) ** 3
def ei(p): return cl(p) ** 3
def pr(t, a, b): return cl((t - a) / (b - a))
def back(p, s=1.7): p = cl(p) - 1; return p * p * ((s + 1) * p + s) + 1
def mixv(a, b, p): return a.lerp(b, p)
def hexc(h): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1.,)
def mixc(a, b, p): A, B = hexc(a), hexc(b); return tuple(lerp(x, y, p) for x, y in zip(A, B))


# ------------------------------------------------------------------ scene
def new_scene(w=1080, h=1920, samples=48):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .035; c.adaptive_min_samples = 8; c.use_light_tree = False
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 1; c.transparent_max_bounces = 6
    c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 1.
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.compression = 15
    s.render.use_persistent_data = False
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = -.62
    cam = D.objects.new('cam', D.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam
    cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.clip_end = 2000; cam.data.clip_start = .02
    return s, cam


def look(cam, pos, tgt, fov=35, roll=0., focus=None, fstop=None, unit=1.):
    cam.location = pos; d = (tgt - pos)
    q = d.to_track_quat('-Z', 'Y') if abs(d.normalized().z) < .999 else Vector((d.x, d.y + 1e-3, d.z)).to_track_quat('-Z', 'Y')
    cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q @ Quaternion((0, 0, 1), roll)
    cam.data.angle = math.radians(fov)
    cam.data.dof.use_dof = bool(fstop)
    if fstop: cam.data.dof.focus_distance = focus or d.length; cam.data.dof.aperture_fstop = fstop


def coll(name, parent=None):
    c = D.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c


def show(c, on): c.hide_render = not on; c.hide_viewport = not on


# ------------------------------------------------------------------ materials
FOG = {}      # shared fog sockets, set each frame by set_fog()


def _fog(nt, shader):
    """Aerial haze: distant clay fades to the horizon colour (no noisy volumetrics)."""
    n, l = nt.nodes, nt.links
    cd = n.new('ShaderNodeCameraData'); mr = n.new('ShaderNodeMapRange'); mr.name = 'fogrange'; mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = 30; mr.inputs['From Max'].default_value = 260; mr.inputs['To Max'].default_value = .0
    em = n.new('ShaderNodeEmission'); em.name = 'fogcol'; mx = n.new('ShaderNodeMixShader')
    l.new(cd.outputs['View Distance'], mr.inputs['Value']); l.new(mr.outputs['Result'], mx.inputs[0]); l.new(shader, mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2])
    return mx.outputs[0]


def set_fog(col, near, far, amt):
    for m in D.materials:
        if m.node_tree and 'fogrange' in m.node_tree.nodes:
            r = m.node_tree.nodes['fogrange']; r.inputs['From Min'].default_value = near; r.inputs['From Max'].default_value = far; r.inputs['To Max'].default_value = amt
            m.node_tree.nodes['fogcol'].inputs['Color'].default_value = col


def clay(name, col, rough=.55, sss=.12, bump=.25, scale=1., emit=0., coat=0., pattern=None, metal=0., col2=None, prints=True, sheen=.25):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; n, l = nt.nodes, nt.links; n.clear()
    b = n.new('ShaderNodeBsdfPrincipled'); b.name = 'b'; out = n.new('ShaderNodeOutputMaterial')
    c = hexc(col) if isinstance(col, str) else col
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Subsurface Weight'].default_value = sss if name in ('ash', 'throat', 'skinK', 'moon') else 0;   # light inside the clay only for skin (3x faster)
    b.inputs['Subsurface Radius'].default_value = (1., .45, .3); b.inputs['Subsurface Scale'].default_value = .09
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .15
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .5
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    tc = n.new('ShaderNodeTexCoord')
    # soft colour variation, like hand-mixed clay
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7 * scale; nz.inputs['Detail'].default_value = 3
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    src = None
    if pattern == 'tiger':
        w = n.new('ShaderNodeTexWave'); w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 1.15; w.inputs['Distortion'].default_value = 7; w.inputs['Detail'].default_value = 1.5; w.inputs['Detail Scale'].default_value = 1.3
        r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .16; r.color_ramp.elements[1].position = .24
        r.color_ramp.elements[0].color = hexc('#2a1710'); r.color_ramp.elements[1].color = c
        l.new(tc.outputs['Object'], w.inputs['Vector']); l.new(w.outputs['Color'], r.inputs['Fac']); src = r.outputs[0]
    if pattern == 'rock':      # snow on top faces, warm rock on steep faces
        g = n.new('ShaderNodeNewGeometry'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Normal'], sp.inputs[0])
        ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .35; l.new(nz.outputs[0], ad.inputs[0]); l.new(sp.outputs['Z'], ad.inputs[2])
        r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .70; r.color_ramp.elements[1].position = .82
        r.color_ramp.elements[0].color = c; r.color_ramp.elements[1].color = hexc(col2 or '#f3f4fb'); l.new(ad.outputs[0], r.inputs['Fac']); src = r.outputs[0]
    hv = n.new('ShaderNodeHueSaturation'); mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .86; mr.inputs['To Max'].default_value = 1.12
    l.new(nz.outputs[0], mr.inputs['Value']); l.new(mr.outputs[0], hv.inputs['Value'])
    if src: l.new(src, hv.inputs['Color'])
    else: hv.inputs['Color'].default_value = c
    hv.name = 'hv'; l.new(hv.outputs[0], b.inputs['Base Color'])
    if bump:
        # thumb dents + fine grain + fingerprint ridges
        a = n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = 5.5 * scale; a.inputs['Detail'].default_value = 2
        f = n.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 48 * scale; f.inputs['Detail'].default_value = 2
        l.new(tc.outputs['Object'], a.inputs['Vector']); l.new(tc.outputs['Object'], f.inputs['Vector'])
        s1 = n.new('ShaderNodeMath'); s1.operation = 'MULTIPLY_ADD'; s1.inputs[1].default_value = .10; l.new(f.outputs[0], s1.inputs[0]); l.new(a.outputs[0], s1.inputs[2])
        h = s1.outputs[0]
        if prints:
            vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.9 * scale; l.new(tc.outputs['Object'], vo.inputs['Vector'])
            sn = n.new('ShaderNodeMath'); sn.operation = 'SINE'; mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 95
            l.new(vo.outputs['Distance'], mu.inputs[0]); l.new(mu.outputs[0], sn.inputs[0])
            mk = n.new('ShaderNodeMapRange'); mk.inputs['From Min'].default_value = .52; mk.inputs['From Max'].default_value = .62; mk.inputs['To Max'].default_value = .035; l.new(nz.outputs[0], mk.inputs['Value'])
            s2 = n.new('ShaderNodeMath'); s2.operation = 'MULTIPLY_ADD'; l.new(sn.outputs[0], s2.inputs[0]); l.new(mk.outputs[0], s2.inputs[1]); l.new(h, s2.inputs[2]); h = s2.outputs[0]
        if pattern == 'scales':
            vs = n.new('ShaderNodeTexVoronoi'); vs.inputs['Scale'].default_value = 17; l.new(tc.outputs['Object'], vs.inputs['Vector'])
            s3 = n.new('ShaderNodeMath'); s3.operation = 'MULTIPLY_ADD'; s3.inputs[1].default_value = -.9; l.new(vs.outputs['Distance'], s3.inputs[0]); l.new(h, s3.inputs[2]); h = s3.outputs[0]
        if pattern == 'hair':
            uv = n.new('ShaderNodeUVMap'); sx = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['UV'], sx.inputs[0])
            cu = n.new('ShaderNodeMath'); cu.operation = 'MULTIPLY'; cu.inputs[1].default_value = TAU * 9
            tw = n.new('ShaderNodeMath'); tw.operation = 'MULTIPLY_ADD'; tw.inputs[1].default_value = 1.6
            l.new(sx.outputs['X'], tw.inputs[0]); l.new(sx.outputs['Y'], tw.inputs[2]); l.new(tw.outputs[0], cu.inputs[0])
            sn2 = n.new('ShaderNodeMath'); sn2.operation = 'SINE'; l.new(cu.outputs[0], sn2.inputs[0])
            s4 = n.new('ShaderNodeMath'); s4.operation = 'MULTIPLY_ADD'; s4.inputs[1].default_value = .55; l.new(sn2.outputs[0], s4.inputs[0]); l.new(h, s4.inputs[2]); h = s4.outputs[0]
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .06 / max(scale, .05) ** .5
        l.new(h, bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    l.new(_fog(nt, b.outputs[0]), out.inputs['Surface']); return m


def glow(name, col, power):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.name = 'e'; e.inputs[0].default_value = hexc(col); e.inputs[1].default_value = power
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m


def halo_mat(name, col, power, ring=False, disc=False):   # plane of half-size 1
    """Soft additive disc (halo, sun, shockwave)."""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; n, l = nt.nodes, nt.links; n.clear()
    tc = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; l.new(tc.outputs['Object'], g.inputs[0])
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    if ring:
        e[0].position = .02; e[0].color = (0, 0, 0, 1); e[1].position = .30; e[1].color = (0, 0, 0, 1); x = e.new(.12); x.color = (1, 1, 1, 1)
    elif disc:       # a golden aura: clear edge, soft light outside
        e[0].color = (0, 0, 0, 1); e[1].color = (.62, .62, .62, 1); x = e.new(.33); x.color = (.22, .22, .22, 1); x = e.new(.35); x.color = (1, 1, 1, 1); x = e.new(.42); x.color = (.72, .72, .72, 1)
    else: e[0].color = (0, 0, 0, 1); e[1].color = (1, 1, 1, 1); r.color_ramp.interpolation = 'EASE'
    l.new(g.outputs[0], r.inputs[0])
    em = n.new('ShaderNodeEmission'); em.name = 'e'; em.inputs[0].default_value = hexc(col); em.inputs[1].default_value = power
    mu = n.new('ShaderNodeMath'); mu.name = 'a'; mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 1; l.new(r.outputs[0], mu.inputs[0])
    tr = n.new('ShaderNodeBsdfTransparent'); ms = n.new('ShaderNodeMixShader'); o = n.new('ShaderNodeOutputMaterial')
    l.new(mu.outputs[0], ms.inputs[0]); l.new(tr.outputs[0], ms.inputs[1]); l.new(em.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], o.inputs[0]); return m


# ------------------------------------------------------------------ geometry
def obj(name, data, c, mat=None, parent=None):
    o = D.objects.new(name, data); c.objects.link(o)
    if mat: data.materials.append(mat)
    if parent: o.parent = parent
    return o


def empty(name, c, parent=None):
    o = D.objects.new(name, None); c.objects.link(o)
    if parent: o.parent = parent
    return o


def smooth(me):
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.update(); return me


def ico(sub=4, r=1.):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); me = D.meshes.new('ico'); bm.to_mesh(me); bm.free(); return smooth(me)


_S = {}
def ball(c, mat, p, s, rot=(0, 0, 0), parent=None, sub=4, name='ball'):
    """Ellipsoid at p (x,y,z), size s (x,y,z radii), rot about x,y,z in our axes."""
    o = obj(name, ico(sub), c, mat, parent); o.location = V(*p); o.scale = (s[0], s[2], s[1]); o.rotation_euler = (rot[0], -rot[2], rot[1]); return o


def tube(c, mat, pts, r, radii=None, parent=None, name='tube', closed=False, res=10, order=4, kind='NURBS', caps=True):
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.use_fill_caps = caps; cu.resolution_u = res
    sp = cu.splines.new(kind); sp.points.add(len(pts) - 1); sp.use_cyclic_u = closed
    if kind == 'NURBS': sp.order_u = min(order, len(pts)); sp.use_endpoint_u = not closed
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1); sp.points[i].radius = radii[i] if radii else 1
    return obj(name, cu, c, mat, parent)


def retube(o, pts, radii=None, k=0):
    P = o.data.splines[k].points
    a = np.ones((len(P), 4), np.float32); a[:, :3] = [tuple(p) for p in pts]; P.foreach_set('co', a.ravel())
    if radii is not None: P.foreach_set('radius', np.asarray(radii, np.float32))
    o.data.update_tag()


def multitube(c, mat, n, m, r, name='strands', res=3, bres=3, parent=None):
    """One curve object with n splines of m points each (hair, water): updated together with set_strands()."""
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = bres; cu.use_fill_caps = True; cu.resolution_u = res
    for _ in range(n):
        sp = cu.splines.new('NURBS'); sp.points.add(m - 1); sp.order_u = 4; sp.use_endpoint_u = True
    return obj(name, cu, c, mat, parent)


def set_strands(o, P, R):
    """P: (n, m, 3) in our axes (x, y up, z front); R: (n, m) radii."""
    n, m, _ = P.shape; a = np.ones((n, m, 4), np.float32); a[..., 0] = P[..., 0]; a[..., 1] = -P[..., 2]; a[..., 2] = P[..., 1]
    for i, sp in enumerate(o.data.splines): sp.points.foreach_set('co', a[i].ravel()); sp.points.foreach_set('radius', np.asarray(R[i], np.float32))
    o.data.update_tag()


def fuse(c, mat, parts, voxel=.03, sm=6, parent=None, name='fused'):
    """Press several ellipsoids / meshes together into one piece of clay (voxel remesh + smoothing)."""
    bm = bmesh.new()
    for p in parts:
        t = bmesh.new()
        if p[0] == 'b':
            bmesh.ops.create_icosphere(t, subdivisions=4, radius=1.); _, pos, s, *r = p; r = r[0] if r else (0, 0, 0)
            M = Matrix.Translation(V(*pos)) @ Euler((r[0], -r[2], r[1])).to_matrix().to_4x4() @ Matrix.Diagonal((s[0], s[2], s[1], 1))
        else:                                             # ('c', pos, r_bottom, r_top, height, squash_z)
            _, pos, r0, r1, h, sq = p; bmesh.ops.create_cone(t, segments=48, radius1=r0, radius2=r1, depth=h, cap_ends=True)
            M = Matrix.Translation(V(*pos)) @ Matrix.Diagonal((1, sq, 1, 1))
        bmesh.ops.transform(t, matrix=M, verts=t.verts); me = D.meshes.new('t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = obj(name, me, c, None)
    a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel; a.use_smooth_shade = True
    b = o.modifiers.new('s', 'SMOOTH'); b.factor = .5; b.iterations = sm
    dg = bpy.context.evaluated_depsgraph_get(); m2 = D.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = m2; D.meshes.remove(me)
    smooth(m2); m2.materials.clear(); m2.materials.append(mat)
    if parent: o.parent = parent
    return o


def noise3(p, seed=0.):
    from mathutils import noise
    return noise.noise(Vector((p[0] + seed, p[1] - seed * .7, p[2] + seed * 1.3)))


def lump(sub=4, amt=.15, seed=1., freq=1.4, squash=(1, 1, 1)):
    me = ico(sub)
    for v in me.vertices: v.co *= 1 + amt * 2 * noise3(v.co * freq, seed * 7.3); v.co = Vector((v.co.x * squash[0], v.co.y * squash[2], v.co.z * squash[1]))
    return smooth(me)


def cloud_mesh(seed, n=9):
    """A puffy hand-pressed clay cloud."""
    R = random.Random(seed); c = bpy.context.scene.collection; parts = []
    for i in range(n):
        a = i / n * TAU; r = R.uniform(.35, .75) if i else 1.
        parts.append(('b', (math.cos(a) * R.uniform(.5, 1.5) if i else 0, R.uniform(-.1, .35) if i else .15, math.sin(a) * R.uniform(.2, .7) if i else 0), (r, r * .8, r * .85)))
    o = fuse(c, None, parts, voxel=.07, sm=3, name=f'cloud{seed}'); me = o.data; D.objects.remove(o); me.materials.clear(); return me


def points_cloud(c, mesh_obj, name, mat=None):
    """Instances of mesh_obj on a point cloud with per-point size ('s', vector) and direction ('d')."""
    me = D.meshes.new(name); o = obj(name, me, c)
    ng = D.node_groups.new(name, 'GeometryNodeTree'); ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    n, l = ng.nodes, ng.links; i = n.new('NodeGroupInput'); u = n.new('NodeGroupOutput'); ip = n.new('GeometryNodeInstanceOnPoints'); oi = n.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = mesh_obj
    s = n.new('GeometryNodeInputNamedAttribute'); s.data_type = 'FLOAT_VECTOR'; s.inputs['Name'].default_value = 's'
    d = n.new('GeometryNodeInputNamedAttribute'); d.data_type = 'FLOAT_VECTOR'; d.inputs['Name'].default_value = 'd'
    al = n.new('FunctionNodeAlignRotationToVector'); al.axis = 'Z'
    l.new(i.outputs[0], ip.inputs['Points']); l.new(oi.outputs['Geometry'], ip.inputs['Instance']); l.new(s.outputs[0], ip.inputs['Scale']); l.new(d.outputs[0], al.inputs['Vector']); l.new(al.outputs[0], ip.inputs['Rotation']); l.new(ip.outputs[0], u.inputs[0])
    md = o.modifiers.new('gn', 'NODES'); md.node_group = ng; return o


def set_points(o, P, S, Dn=None):
    """P (n,3) our axes, S (n,) or (n,3) with [2] = along direction, Dn (n,3) direction in our axes."""
    n = len(P); me = o.data; me.clear_geometry()
    if not n: return
    me.vertices.add(n); a = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).astype(np.float32); me.vertices.foreach_set('co', a.ravel())
    S = np.asarray(S, np.float32); S = np.repeat(S[:, None], 3, 1) if S.ndim == 1 else S
    d = np.tile([0, 0, 1.], (n, 1)) if Dn is None else np.stack([Dn[:, 0], -Dn[:, 2], Dn[:, 1]], 1)
    for k, v in (('s', S), ('d', d)):
        at = me.attributes.get(k) or me.attributes.new(k, 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.asarray(v, np.float32).ravel())
    me.update()


# ------------------------------------------------------------------ sky and light
class Sky:
    def __init__(s, c):
        w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; n, l = nt.nodes, nt.links; n.clear()
        tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sp.inputs[0])
        r = n.new('ShaderNodeValToRGB'); mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.35; mr.inputs['From Max'].default_value = .9
        l.new(sp.outputs['Z'], mr.inputs['Value']); l.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
        e[0].position = .0; e[1].position = 1.; e.new(.28); e.new(.46); s.el = e
        dt = n.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; l.new(tc.outputs['Generated'], dt.inputs[0]); s.dir = dt.inputs[1]
        pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 9; mx = n.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = 0
        l.new(dt.outputs['Value'], mx.inputs[0]); l.new(mx.outputs[0], pw.inputs[0]); s.pow = pw.inputs[1]
        mc = n.new('ShaderNodeMix'); mc.data_type = 'RGBA'; mc.blend_type = 'ADD'; l.new(pw.outputs[0], mc.inputs[0]); l.new(r.outputs[0], mc.inputs[6]); s.sunc = mc.inputs[7]
        # stars: fine bright points high in the sky
        vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 70; l.new(tc.outputs['Generated'], vo.inputs[0]); st = n.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = .085; st.inputs['From Max'].default_value = .02; l.new(vo.outputs['Distance'], st.inputs[0])
        sm = n.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; l.new(st.outputs[0], sm.inputs[0]); s.stars = sm.inputs[1]
        m2 = n.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'ADD'; l.new(sm.outputs[0], m2.inputs[0]); l.new(mc.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (3, 3, 3.6, 1); m2.clamp_factor = False
        bg = n.new('ShaderNodeBackground'); s.str = bg.inputs[1]; o = n.new('ShaderNodeOutputWorld'); l.new(m2.outputs[2], bg.inputs[0]); l.new(bg.outputs[0], o.inputs[0])
        def sun(nm, ang): d = D.lights.new(nm, 'SUN'); d.angle = ang; ob = D.objects.new(nm, d); c.objects.link(ob); return ob
        s.key, s.rim = sun('key', .06), sun('rim', .15)
        def area(nm, size): d = D.lights.new(nm, 'AREA'); d.size = size; ob = D.objects.new(nm, d); c.objects.link(ob); return ob
        s.fill = area('fill', 6); s.kick = area('kick', 3); s.pt = []
        for i in range(2): d = D.lights.new(f'pt{i}', 'POINT'); d.shadow_soft_size = .6; ob = D.objects.new(d.name, d); c.objects.link(ob); s.pt.append(ob)

    @staticmethod
    def aim(o, pos, tgt): o.location = pos; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (tgt - pos).to_track_quat('-Z', 'Y')

    def set(s, cols, sun=(-.6, .35, -.8), sunc='#ffb056', sunp=1., power=9., strength=1., stars=0., key=(-3, 5, 6), keyc='#ffe2bd', keyp=3., rim=(3, 3, -6), rimc='#ffb37a', rimp=2.):
        for e, c in zip(s.el, cols): e.color = hexc(c) if isinstance(c, str) else c        # below, horizon, mid, top
        s.dir.default_value = V(*sun).normalized(); s.sunc.default_value = tuple(x * sunp for x in hexc(sunc)[:3]) + (1,); s.pow.default_value = power; s.str.default_value = strength * .72; s.stars.default_value = stars
        for o, p, c, w in ((s.key, key, keyc, keyp), (s.rim, rim, rimc, rimp)): s.aim(o, V(*p), V(0, 0, 0)); o.data.color = hexc(c)[:3]; o.data.energy = w
        for o in (s.fill, s.kick, *s.pt): o.data.energy = 0

    def light(s, o, pos, tgt, col, w): s.aim(o, pos, tgt); o.data.color = hexc(col)[:3]; o.data.energy = w
