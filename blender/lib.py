"""Alat bantu bersama. Semua koordinat memakai sumbu three.js (y ke atas, z ke depan)."""
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Matrix, Vector, Euler
PI = math.pi
C3 = Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))   # three -> blender
CUR = [Matrix.Identity(4)]
GROUPS = {}
G = ['static']
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def reset(samples=128, res=(960, 540)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    s.cycles.device = 'GPU'; s.cycles.samples = samples; s.cycles.use_denoising = True
    s.cycles.max_bounces = 6; s.cycles.sample_clamp_indirect = 6; s.cycles.caustics_reflective = False
    s.render.resolution_x, s.render.resolution_y = res
    s.view_settings.view_transform = 'AgX'
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True
    GROUPS.clear(); CUR[0] = Matrix.Identity(4)
    return s
def world(c, k):
    b = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND')
    b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = k

def lin(h):
    f = lambda v: v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
    return tuple(f(((h >> s) & 255)/255) for s in (16, 8, 0))

# ---------- material ----------
MATS = {}
def pm(name, col=0x888888, rough=.5, metal=0, var=0, scale=3, bump=0, bscale=60, emit=0, dark=None, stretch=(1,1,1), trans=0, coat=0):
    """Principled dengan variasi noise: `var` mencampur ke warna `dark`, `bump` memberi tekstur halus."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    c = lin(col) if isinstance(col, int) else col
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08
    if trans: b.inputs['Transmission Weight'].default_value = trans
    if emit: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
    MATS[name] = dict(col=c, rough=rough, metal=metal)
    if var or bump:
        geo = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
        L.new(geo.outputs['Position'], mp.inputs[0])
    if var:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .62
        L.new(mp.outputs[0], n.inputs['Vector'])
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .34; r.color_ramp.elements[1].position = .68
        d = lin(dark) if isinstance(dark, int) else (dark or tuple(v*.35 for v in c))
        r.color_ramp.elements[0].color = (*[a*(1-var)+q*var for a, q in zip(c, d)], 1); r.color_ramp.elements[1].color = (*c, 1)
        L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = min(1, rough*1.35); mr.inputs['To Max'].default_value = rough*.8
        L.new(n.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], b.inputs['Roughness'])
    if bump:
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bscale; n2.inputs['Detail'].default_value = 5
        L.new(mp.outputs[0], n2.inputs['Vector'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02
        L.new(n2.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m
def imgmat(name, path, rough=.4, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    nt.links.new(t.outputs[1], b.inputs['Alpha'])
    if emit: nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    MATS[name] = dict(col=(1,1,1), rough=rough, metal=0); return m

# ---------- geometri ----------
def xf(pos=(0,0,0), rot=(0,0,0), scale=1):
    return Matrix.Translation(Vector(pos)) @ Euler(rot).to_matrix().to_4x4() @ (Matrix.Scale(scale, 4) if not isinstance(scale, tuple) else Matrix.Diagonal((*scale, 1)))
def put(bm, mat, pos=(0,0,0), rot=(0,0,0), scale=1, name='o', sharp=32, g=None):
    bm.normal_update(); bm.transform(C3 @ CUR[0] @ xf(pos, rot, scale)); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(sharp))
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    GROUPS.setdefault(g or G[0], []).append(o); return o
def box(w, h, d, mat, x=0, y=0, z=0, r=.004, rot=(0,0,0), seg=2, **k):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.transform(Matrix.Diagonal((w, h, d, 1)))
    if r: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(r, min(w,h,d)*.45), segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    return put(bm, mat, (x,y,z), rot, **k)
def plane(w, h, mat, x=0, y=0, z=0, rot=(0,0,0), uv=False, **k):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0))]; f = bm.faces.new(vs)
    if uv:
        l = bm.loops.layers.uv.new('UVMap')
        for lp, c in zip(f.loops, ((0,0),(1,0),(1,1),(0,1))): lp[l].uv = c
    return put(bm, mat, (x,y,z), rot, **k)
def lathe(prof, mat, x=0, y=0, z=0, n=48, axis='y', a0=0, a1=2*PI, rot=None, **k):
    """prof = [(radius, tinggi)] dari bawah ke atas; axis 'z' menghadap depan."""
    bm = bmesh.new(); full = abs(a1-a0-2*PI) < 1e-5; m = n if full else n+1; rows = []
    for r, h in prof:
        if r < 1e-6: rows.append([bm.verts.new((0,h,0))]*m)
        else: rows.append([bm.verts.new((r*math.sin(a0+(a1-a0)*i/n), h, r*math.cos(a0+(a1-a0)*i/n))) for i in range(m)])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i+1) % m; q = []
            for v in (a[i], a[j], b[j], b[i]):
                if v not in q: q.append(v)
            if len(q) > 2: bm.faces.new(q)
    return put(bm, mat, (x,y,z), rot or {'y':(0,0,0),'z':(PI/2,0,0),'x':(0,0,-PI/2)}[axis], **k)
def cyl(r1, r2, h, mat, x=0, y=0, z=0, n=32, b=.003, **k):
    b = min(b, h*.4, min(r1, r2)*.4); p = [(0,-h/2),(r1-b,-h/2),(r1-b*.3,-h/2+b*.3),(r1,-h/2+b),(r2,h/2-b),(r2-b*.3,h/2-b*.3),(r2-b,h/2),(0,h/2)]
    return lathe(p, mat, x, y, z, n, **k)
def ball(r, mat, x=0, y=0, z=0, n=24, **k):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n//2, radius=r); return put(bm, mat, (x,y,z), **k)
def torus(R, r, mat, x=0, y=0, z=0, n=48, m=10, rot=(0,0,0), **k):
    bm = bmesh.new(); vs = [[bm.verts.new(((R+r*math.cos(b))*math.cos(a), (R+r*math.cos(b))*math.sin(a), r*math.sin(b))) for b in [j/m*2*PI for j in range(m)]] for a in [i/n*2*PI for i in range(n)]]
    for i in range(n):
        for j in range(m): bm.faces.new((vs[i][j], vs[(i+1)%n][j], vs[(i+1)%n][(j+1)%m], vs[i][(j+1)%m]))
    return put(bm, mat, (x,y,z), rot, **k)
def extr(pts, depth, mat, x=0, y=0, z=0, r=0, rot=(0,0,0), seg=2, **k):
    """poligon di bidang xy (berlawanan jarum jam), ditebalkan sepanjang z, terpusat."""
    bm = bmesh.new(); a = [bm.verts.new((px,py,-depth/2)) for px, py in pts]; b = [bm.verts.new((px,py,depth/2)) for px, py in pts]
    bm.faces.new(a[::-1]); bm.faces.new(b); n = len(pts)
    for i in range(n): bm.faces.new((a[i], a[(i+1)%n], b[(i+1)%n], b[i]))
    if r: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z) < 1e-6], offset=r, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    return put(bm, mat, (x,y,z), rot, **k)
def tube(pts, r, mat, n=10, smooth=True, res=10, **k):
    P = [Vector(p) for p in pts]; path = []
    if smooth and len(P) > 2:
        Q = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
        for i in range(1, len(Q)-2):
            for s in range(res):
                t = s/res; a, b, c, d = Q[i-1:i+3]
                path.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
        path.append(P[-1])
    else: path = P
    bm = bmesh.new(); rings = []; up = Vector((.13,.97,.21)).normalized()
    for i, p in enumerate(path):
        d = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized(); u = d.cross(up).normalized(); w = d.cross(u); up = u.cross(d) if u.length else up
        rings.append([bm.verts.new(p+(u*math.cos(a)+w*math.sin(a))*r) for a in [j/n*2*PI for j in range(n)]])
    for a, b in zip(rings, rings[1:]):
        for j in range(n): bm.faces.new((a[j], a[(j+1)%n], b[(j+1)%n], b[j]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return put(bm, mat, sharp=50, **k)
def quads(centers, size, mat, seed=1, up=.0, blade=False, **k):
    """daun (blade=False) atau rumput: kumpulan bidang kecil acak."""
    rnd = random.Random(seed); bm = bmesh.new()
    for c in centers:
        s = size*rnd.uniform(.6, 1.3)
        if blade:
            a = rnd.uniform(0, PI); u = Vector((math.cos(a), 0, math.sin(a)))*s*.12; t = Vector((rnd.uniform(-.35,.35), 1, rnd.uniform(-.35,.35)))*s; c = Vector(c)
            bm.faces.new([bm.verts.new(p) for p in (c-u, c+u, c+t+u*.3, c+t-u*.3)])
        else:
            q = Euler((rnd.uniform(-1.1,1.1), rnd.uniform(0,6.3), rnd.uniform(-1.1,1.1))).to_matrix(); c = Vector(c)
            bm.faces.new([bm.verts.new(c+q@Vector(p)*s) for p in ((-.5,0,-.2),(0,.06,-.5),(.5,0,.1),(0,.06,.5))])
    return put(bm, mat, **k)
def tree(x, y, z, s, leaf, bark, seed=0, n=900, g=None, leafsize=.1):
    rnd = random.Random(seed); tips = []
    tube([(x,y,z),(x+.02*s,y+.35*s,z),(x-.01*s,y+.75*s,z+.02*s)], .035*s, bark, g=g)
    for i in range(6):
        a = i*2.4+seed; h = rnd.uniform(.4,.7); e = (x+math.cos(a)*.3*s, y+(h+.28)*s, z+math.sin(a)*.3*s); tube([(x,y+h*s,z),((x+e[0])/2,y+(h+.2)*s,(z+e[2])/2), e], .013*s, bark, n=6, g=g); tips.append(e)
    tips.append((x,y+1.12*s,z)); c = []
    for i in range(n):
        t = tips[i % len(tips)]; d = Vector((rnd.gauss(0,1), rnd.gauss(0,.8), rnd.gauss(0,1))).normalized()*.27*s*rnd.uniform(.55,1)**.5; c.append(Vector(t)+d)
    quads(c, leafsize*s, leaf, seed, g=g)

# ---------- lampu dan kamera ----------
def area(pos, at, w, h, power, col=(1,1,1), spread=PI):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = w; l.size_y = h; l.energy = power; l.color = col; l.spread = spread
    o = bpy.data.objects.new('a', l); m = CUR[0]; p = C3 @ (m @ Vector(pos)); q = C3 @ (m @ Vector(at)); o.location = p; o.rotation_euler = (q-p).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def spot(pos, at, power, ang=60, blend=.6, r=.04, col=(1,1,1)):
    l = bpy.data.lights.new('s', 'SPOT'); l.spot_size = math.radians(ang); l.spot_blend = blend; l.energy = power; l.shadow_soft_size = r; l.color = col
    o = bpy.data.objects.new('s', l); p = C3 @ (CUR[0] @ Vector(pos)); q = C3 @ (CUR[0] @ Vector(at)); o.location = p; o.rotation_euler = (q-p).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def shot(path, pos, at, fov=35, exposure=0):
    """fov vertikal seperti three.js"""
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); c.clip_start = .02; o = bpy.data.objects.new('c', c); s.collection.objects.link(o)
    p = C3 @ Vector(pos); q = C3 @ Vector(at); o.location = p; o.rotation_euler = (q-p).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
    s.view_settings.exposure = exposure; s.render.filepath = path; s.render.image_settings.file_format = 'JPEG' if path.endswith('jpg') else 'PNG'; s.render.image_settings.quality = 92
    bpy.ops.render.render(write_still=True)

# ---------- gabung, uv, bake, ekspor ----------
def sel(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
def join(g):
    obs = GROUPS[g]; sel(obs)
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = g; GROUPS[g] = [o]; return o
def hide_unseen(obs, occ, views):
    """Tandai bidang yang tidak pernah terlihat dari jalur kamera, supaya tidak memakan tempat di tekstur dan berkas."""
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for o in occ:
        k = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[i+k for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, fs); V = [C3 @ Vector(v) for v in views]
    for o in obs:
        me = o.data; n = 0
        for p in me.polygons:
            c = p.center; pts = [c]+[c.lerp(me.vertices[i].co, .92) for i in list(p.vertices)[:8]]
            if p.area > .3: pts += [c.lerp(me.vertices[i].co, f) for i in list(p.vertices)[:8] for f in (.3,.6)]
            ok = False
            for v in V:
                if (v-c).dot(p.normal) <= 0: continue
                for q in pts:
                    d = v-q; L = d.length; d /= L; h = t.ray_cast(q+p.normal*.0004+d*.0006, d, L)
                    if h[0] is None: ok = True; break
                if ok: break
            p.hide = not ok; n += ok
        print('TERLIHAT', o.name, n, '/', len(me.polygons))
def drop_hidden(obs):
    for o in obs:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.hide], context='FACES'); bm.to_mesh(o.data); bm.free()
def smart(obs, margin=.0015, angle=66, boost=(), k=2.0):
    """UV 'LM' untuk bake; lapisan 'src' (tekstur sumber) dipertahankan sampai ekspor. Bahan di `boost` dapat ruang lebih besar."""
    for o in obs:
        for l in [l.name for l in o.data.uv_layers if l.name != 'src']: o.data.uv_layers.remove(o.data.uv_layers[l])
        u = o.data.uv_layers.new(name='LM'); u.data.foreach_set('uv', [0.0]*len(u.data)*2); o.data.uv_layers.active = u
        if 'src' in o.data.uv_layers: o.data.uv_layers['src'].active_render = True
    sel(obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    if boost:
        for o in obs:
            u = o.data.uv_layers['LM'].data; ix = {i for i, m in enumerate(o.data.materials) if m and m.name.startswith(tuple(boost))}
            for p in o.data.polygons:
                if p.material_index in ix:
                    for i in p.loop_indices: u[i].uv = u[i].uv*k
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=False, scale=True, margin=margin, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    for o in obs:   # bidang tersembunyi tidak ikut dibuka
        u = o.data.uv_layers['LM'].data
        for p in o.data.polygons:
            if p.hide:
                for i in p.loop_indices: u[i].uv = (0, 0)
def griduv(o):
    """tiap bidang kecil dapat satu sel; dipakai daun dan rumput"""
    me = o.data
    for l in list(me.uv_layers): me.uv_layers.remove(l)
    uv = me.uv_layers.new(name='LM'); n = len(me.polygons); c = math.ceil(math.sqrt(n)); k = [(.2,.2),(.8,.2),(.8,.8),(.2,.8)]
    for i, p in enumerate(me.polygons):
        for j, li in enumerate(p.loop_indices): uv.data[li].uv = ((i % c+k[j%4][0])/c, (i//c+k[j%4][1])/c)
def bake(obs, path, size, samples, kind='DIFFUSE', peak=2.0, h=None):
    """Simpan warna x cahaya sebagai sRGB 8 bit; nilai linear dibagi `peak`."""
    s = bpy.context.scene; h = h or size; img = bpy.data.images.new('bk', size, h, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Linear Rec.709'
    for o in obs:
        for m in {x.material for x in o.material_slots}:
            nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; n.name = 'BAKE'
            for q in nt.nodes: q.select = False
            n.select = True; nt.nodes.active = n
    sel(obs); s.cycles.samples = samples; s.render.bake.margin = 6; s.render.bake.margin_type = 'EXTEND'; s.render.bake.use_clear = True
    kw = dict(pass_filter={'DIRECT','INDIRECT','COLOR'}) if kind == 'DIFFUSE' else {}
    bpy.ops.object.bake(type=kind, **kw)
    a = np.empty(size*h*4, np.float32); img.pixels.foreach_get(a); a = a.reshape(h, size, 4)[..., :3]
    print('BAKE', path, 'p50 %.3f p99 %.3f max %.2f' % (np.percentile(a, 50), np.percentile(a, 99), a.max()))
    a = np.clip(a/peak, 0, 1); a = np.where(a <= .0031308, a*12.92, 1.055*np.power(np.maximum(a, 1e-8), 1/2.4)-.055)
    np.save(path, (a[::-1]*255+.5).astype(np.uint8))
    for o in obs:
        for m in {x.material for x in o.material_slots}:
            for n in [n for n in m.node_tree.nodes if n.name.startswith('BAKE')]: m.node_tree.nodes.remove(n)
    bpy.data.images.remove(img)
def export(obs, path):
    for m in bpy.data.materials:
        if m.name in MATS and m.node_tree:
            d = MATS[m.name]; nt = m.node_tree; nt.nodes.clear(); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); u = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0], u.inputs[0])
            b.inputs['Base Color'].default_value = (*d['col'], 1); b.inputs['Roughness'].default_value = d['rough']; b.inputs['Metallic'].default_value = d['metal']
    for o in obs:
        if len(o.data.polygons) < 60000 and not o.name.startswith('veg'):
            w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True
    for o in obs:
        if 'src' in o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers['src'])
    sel(obs); bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_animations=False, export_tangents=False, export_vertex_color='NONE')
    print('GLB', path, os.path.getsize(path)//1024, 'KB', {o.name: len(o.data.polygons) for o in obs})
