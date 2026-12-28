"""Model dan tekstur Poly Haven (CC0) untuk gambar proyek. AS[0] = folder unduhan: <AS>/<nama>/<nama>.blend"""
from lib import *
AS = [os.environ.get('ASET_PH', '')]
def tex(name, size, tint=None, bump=.4, rough=1.0, sat=1.0, gain=1.0, key=None, rot=0, rmin=0):
    """bahan ubin kotak dari peta foto; `size` = lebar satu petak dalam meter"""
    key = key or f'{name}_{size}_{tint}'
    if key in bpy.data.materials: return bpy.data.materials[key]
    d = f'{AS[0]}/{name}/textures'; fs = os.listdir(d); pick = lambda *k: next((f'{d}/{f}' for q in k for f in fs if q in f), None)
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1/size,)*3; mp.inputs['Rotation'].default_value = (0,0,rot); L.new(g.outputs['Position'], mp.inputs[0])
    def im(p, cs):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True); t.image.colorspace_settings.name = cs; t.projection = 'BOX'; t.projection_blend = .05; L.new(mp.outputs[0], t.inputs[0]); return t
    c = im(pick('_diff_','_diffuse','_col'), 'sRGB').outputs[0]
    h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = gain; L.new(c, h.inputs['Color']); c = h.outputs[0]
    if tint is not None:
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*lin(tint),1); L.new(c, x.inputs[6]); c = x.outputs[2]
    L.new(c, b.inputs['Base Color'])
    r = pick('_rough')
    if r: q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = rough; q.inputs[2].default_value = rmin; q.use_clamp = True; L.new(im(r,'Non-Color').outputs[0], q.inputs[0]); L.new(q.outputs[0], b.inputs['Roughness'])
    p = pick('_disp','_height')
    if p and bump: bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02*size; L.new(im(p,'Non-Color').outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    MATS[key] = dict(col=(.5,)*3, rough=.6, metal=0); return m
def _col(name, parts):
    key = name+':'+','.join(parts)
    if key in bpy.data.collections: return bpy.data.collections[key]
    with bpy.data.libraries.load(f'{AS[0]}/{name}/{name}.blend') as (a, b):
        b.objects = [o for o in a.objects if (any(o == p or (p.endswith('*') and o.startswith(p[:-1])) for p in parts) if parts else not o.startswith(('wdg','hlp','hook')))]
    c = bpy.data.collections.new(key); obs = [o for o in b.objects if o and o.type == 'MESH']; have = set(obs)
    tmp = bpy.data.collections.new('tmp'); bpy.context.scene.collection.children.link(tmp); [tmp.objects.link(o) for o in b.objects if o]; bpy.context.view_layer.update()
    for o in obs:
        M = o.matrix_world.copy(); o.parent = None; o.matrix_world = M; c.objects.link(o); o.hide_render = False
    bpy.context.scene.collection.children.unlink(tmp); bpy.data.collections.remove(tmp)
    if parts:   # beberapa model berisi varian yang berjajar: pusatkan
        P = [o.matrix_world @ Vector(v) for o in obs for v in o.bound_box]; mn = [min(p[i] for p in P) for i in range(3)]; mx = [max(p[i] for p in P) for i in range(3)]; c.instance_offset = ((mn[0]+mx[0])/2, (mn[1]+mx[1])/2, 0 if mn[2] < .05 else mn[2])
    return c
def ph(name, x, y, z, ry=0, s=1, parts=()):
    c = _col(name, tuple(parts)); e = bpy.data.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = c
    e.matrix_world = C3 @ CUR[0] @ xf((x,y,z),(0,ry,0),s) @ C3.inverted(); bpy.context.scene.collection.objects.link(e); return e
def langit(name, k=1, rot=0):
    w = bpy.context.scene.world; nt = w.node_tree; N = nt.nodes; L = nt.links; b = next(n for n in N if n.type == 'BACKGROUND'); b.inputs[1].default_value = k
    t = N.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(f'{AS[0]}/{name}/{name}.exr'); m = N.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value = (0,0,rot); c = N.new('ShaderNodeTexCoord')
    L.new(c.outputs['Generated'], m.inputs[0]); L.new(m.outputs[0], t.inputs[0]); L.new(t.outputs[0], b.inputs[0])
def sebar(name, parts, pts, seed=1, s=(.8,1.3)):
    r = random.Random(seed)
    for p in pts: ph(name, *p, r.uniform(0,6.28), r.uniform(*s), (parts[r.randrange(len(parts))],))
def genteng(w, d, x, y, z, rot, mat_name='clay_roof_tiles_02', size=2.5, tint=None, h=.05):
    """bidang atap yang benar-benar timbul mengikuti peta ketinggian"""
    p = f'{AS[0]}/{mat_name}/textures'; im = bpy.data.images.load(f'{p}/'+next(f for f in os.listdir(p) if '_disp' in f), check_existing=True); W, H = im.size; a = np.empty(W*H*im.channels, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, im.channels)[...,0]; a = (a-a.min())/(a.max()-a.min())
    nx, ny = int(w/.02), int(d/.02); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); V = []
    for j in range(ny+1):
        for i in range(nx+1): u, v = i/nx*w, j/ny*d; V.append(bm.verts.new((u-w/2, v, a[int(v/size*H)%H, int(u/size*W)%W]*h)))
    for j in range(ny):
        for i in range(nx):
            k = j*(nx+1)+i; f = bm.faces.new((V[k],V[k+1],V[k+nx+2],V[k+nx+1]))
            for l, (q, t) in zip(f.loops, ((i,j),(i+1,j),(i+1,j+1),(i,j+1))): l[uv].uv = (q/nx*w/size, t/ny*d/size)
    key = 'atap_'+mat_name
    if key not in bpy.data.materials:
        m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{p}/'+next(f for f in os.listdir(p) if '_diff' in f)); q = nt.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; q.inputs[7].default_value = (*(lin(tint) if tint else (1,1,1)),1)
        nt.links.new(t.outputs[0], q.inputs[6]); nt.links.new(q.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .75
    return put(bm, bpy.data.materials[key], (x,y,z), rot, sharp=80)
