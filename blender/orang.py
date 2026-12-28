"""Orang untuk gambar proyek, dibuat dengan add-on MPFB (MakeHuman, aset CC0).
Pakai: blender -b -P orang.py -- <folder keluaran> <nama,nama|semua>   (MPFB harus terpasang di profil Blender yang dipakai)
Tiap orang disimpan sebagai <nama>.blend, sudah berpose, menghadap +z three.js."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import importlib
D = lambda *v: (C3.to_3x3() @ Vector(v)).normalized()
def berdiri(): return dict(upperarm_l=(.2,-1,.0), upperarm_r=(-.2,-1,.0), lowerarm_l=(.05,-1,.25), lowerarm_r=(-.05,-1,.25), thigh_l=(.07,-1,.0), thigh_r=(-.07,-1,.02), calf_l=(.04,-1,-.04), calf_r=(-.04,-1,-.05))
def jalan(k=1): a, b = ('l','r') if k > 0 else ('r','l'); s = 1 if k > 0 else -1; return {f'thigh_{a}':(.03*s,-1,.42), f'calf_{a}':(.03*s,-1,.10), f'foot_{a}':(.1*s,-.25,1), f'thigh_{b}':(-.03*s,-1,-.18), f'calf_{b}':(-.03*s,-.9,-.62), f'foot_{b}':(-.1*s,-.9,.75), f'upperarm_{a}':(.17*s,-1,-.35), f'lowerarm_{a}':(.05*s,-1,.10), f'upperarm_{b}':(-.17*s,-1,.28), f'lowerarm_{b}':(-.02*s,-.85,.62), 'spine_01':(0,1,.03)}
def duduk(): return dict(spine_01=(0,1,.10), spine_02=(0,1,.12), spine_03=(0,1,.16), neck_01=(0,1,.35), head=(0,1,.16), thigh_l=(.14,-.06,1), thigh_r=(-.14,-.06,1), calf_l=(.02,-1,-.06), calf_r=(-.03,-1,.12), foot_l=(.1,-.3,1), foot_r=(-.1,-.3,1), upperarm_l=(.22,-1,.42), upperarm_r=(-.22,-1,.42), lowerarm_l=(-.16,-.10,1), lowerarm_r=(.16,-.10,1), hand_l=(-.05,-.14,1), hand_r=(.05,-.14,1))
def mix(a, **k): a = dict(a); a.update(k); return a
P = {   # jenis kelamin, umur, otot, berat, tinggi, kulit, rambut, pakaian (nama atau (nama, warna, kecerahan)), pose
 'pulang':   (1.,.52,.5,.55,.55,'middleage_asian_male','short01',[('namuhekam_male_polo_shirt',0xc9cdd0,1.6),('cortu_cargo_pants',0xc9b48e,2.6),'shoes02'], jalan(1)),
 'tamu':     (0.,.45,.45,.45,.62,'young_asian_female','long01',[('toigo_fisherman_sweater',0xe9dcc6,1.5),('toigo_wool_pants',0x4a4c55,1),'toigo_ballet_flats'], mix(berdiri(), upperarm_r=(-.12,-1,.35), lowerarm_r=(.25,.55,.8), hand_r=(.2,.8,.5), neck_01=(0,1,.35), head=(0,1,.38))),
 'pembeli1': (0.,.42,.45,.52,.6,'middleage_asian_female','ponytail01',[('toigo_basic_tucked_t-shirt',0x5f8f86,1.3),('toigo_wool_pants',0xb9a88c,2.2),'shoes05'], mix(berdiri(), upperarm_r=(-.25,-.55,.85), lowerarm_r=(-.02,.22,1), hand_r=(.05,.1,1), head=(-.05,1,.1))),
 'pembeli2': (1.,.45,.5,.55,.56,'young_asian_male','short04',['male_casualsuit03','shoes01'], jalan(-1)),
 'kasir':    (0.,.42,.45,.48,.62,'young_asian_female','ponytail01',[('toigo_basic_tucked_t-shirt',0xb3261f,1.2),('toigo_wool_pants',0x3a3a40,1),'toigo_ballet_flats'], mix(berdiri(), upperarm_l=(.2,-1,.35), lowerarm_l=(-.12,-.12,1), upperarm_r=(-.2,-1,.3), lowerarm_r=(.1,-.02,1), neck_01=(0,1,.25), head=(0,1,.25))),
 'bayar':    (1.,.62,.45,.62,.5,'middleage_asian_male','short02',['male_casualsuit01','shoes03'], mix(berdiri(), upperarm_r=(-.15,-.9,.6), lowerarm_r=(.08,.12,1), head=(0,1,.12))),
 'gudang1':  (1.,.45,.6,.52,.56,'young_asian_male','short04',[('namuhekam_male_polo_shirt',0x32466e,1.0),('cortu_cargo_pants',0xffffff,1),'shoes03'], mix(jalan(1), spine_01=(0,1,.18), spine_02=(0,1,.22), upperarm_l=(.12,-.8,.7), upperarm_r=(-.12,-.8,.7), lowerarm_l=(-.02,-.18,1), lowerarm_r=(.02,-.18,1), hand_l=(0,.1,1), hand_r=(0,.1,1), head=(0,1,-.02))),
 'gudang2':  (1.,.55,.55,.62,.52,'middleage_asian_male','short01',[('namuhekam_male_polo_shirt',0x32466e,1.0),('cortu_cargo_pants',0xffffff,1),'shoes03'], mix(berdiri(), upperarm_l=(.12,-1,.35), lowerarm_l=(-.35,.12,1), upperarm_r=(-.2,-.95,.45), lowerarm_r=(.4,.25,.8), neck_01=(0,1,.32), head=(0,1,.35))),
 'kerja1':   (1.,.45,.5,.5,.55,'young_asian_male','short04',['male_casualsuit03','shoes01'], duduk()),
 'kerja2':   (0.,.42,.45,.45,.7,'young_asian_female','long01',[('toigo_fisherman_sweater',0x6d7f95,1.3),('toigo_wool_pants',0x3c3d44,1),'toigo_ballet_flats'], duduk()),
 'kerja3':   (1.,.6,.45,.6,.52,'middleage_asian_male','short02',['male_casualsuit01','shoes03'], mix(duduk(), upperarm_l=(.3,-.9,.5), lowerarm_l=(-.45,.65,.6), hand_l=(-.3,.8,.3), head=(-.12,1,.08))),
 'jalan1':   (0.,.5,.45,.52,.6,'middleage_asian_female','ponytail01',['female_elegantsuit01','toigo_ballet_flats'], mix(jalan(1), upperarm_l=(.12,-1,.12), lowerarm_l=(-.5,.05,.8), hand_l=(-.4,.2,.7))),
}
def warnai(o, col, gain, sat=0.0):
    """ganti warna kain/rambut: tekstur dibuat abu-abu dulu, lalu dikalikan warna"""
    for sl in o.material_slots:
        nt = sl.material.node_tree
        for l in [l for l in nt.links if l.to_socket.name == 'Base Color' and l.to_node.type == 'BSDF_PRINCIPLED']:
            src, dst = l.from_socket, l.to_socket; h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = gain
            x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*lin(col),1)
            nt.links.new(src, h.inputs['Color']); nt.links.new(h.outputs[0], x.inputs[6]); nt.links.new(x.outputs[2], dst)
def longgar(me, k):
    """kembangkan atasan sedikit supaya celana tidak tembus"""
    N = [v.normal.copy() for v in me.vertices]
    for v, n in zip(me.vertices, N): v.co += n*k
def cari(root, nama, ext):
    for d, _, f in os.walk(root):
        for q in f:
            if q.lower() == nama.lower()+ext: return os.path.join(d, q)
    raise FileNotFoundError(nama+ext)
def buat(nama):
    B = 'bl_ext.user_default.mpfb.'; HS = importlib.import_module(B+'services.humanservice').HumanService; TS = importlib.import_module(B+'services.targetservice').TargetService; LS = importlib.import_module(B+'services.locationservice').LocationService
    data = LS.get_user_data(); g, age, mus, wei, hei, skin, hair, wear, pose = P[nama]; md = TS.get_default_macro_info_dict()
    md.update(gender=g, age=age, muscle=mus, weight=wei, height=hei, proportions=.6, cupsize=.4, firmness=.5); md['race'] = dict(asian=.9, caucasian=.05, african=.05)
    bpy.ops.object.select_all(action='DESELECT'); h = HS.create_human(macro_detail_dict=md, scale=.1); h.name = nama
    rig = HS.add_builtin_rig(h, 'game_engine'); HS.set_character_skin(cari(data+'/skins', skin, '.mhmat'), h, skin_type='ENHANCED_SSS')
    ass = [('eyes','high-poly','Eyes'), ('eyebrows','eyebrow001' if g > .5 else 'eyebrow009','Eyebrows'), ('eyelashes','eyelashes02','Eyelashes'), ('hair',hair,'Hair')]+[('clothes',w,'Clothes') for w in wear]
    for sub, n, t in ass:
        n, *w = n if isinstance(n, tuple) else (n,); o = HS.add_mhclo_asset(cari(data+'/'+sub, n, '.mhclo'), h, asset_type=t, subdiv_levels=1, material_type='MAKESKIN')
        if w: warnai(o, *w)
        elif sub in ('hair','eyebrows'): warnai(o, 0x5a4a42, .55, .5)
    # pose: arahkan tiap tulang ke vektor tujuan
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='POSE'); pb = rig.pose.bones; R3 = rig.matrix_world.to_3x3().inverted()
    order = ['spine_01','spine_02','spine_03','neck_01','head']+[f'{b}_{q}' for q in 'lr' for b in ('clavicle','upperarm','lowerarm','hand','thigh','calf','foot')]
    for n in order:
        if n not in pose: continue
        b = pb[n]; bpy.context.view_layer.update(); cur = (b.tail-b.head).normalized(); q = cur.rotation_difference((R3 @ D(*pose[n])).normalized()); T = Matrix.Translation(b.head); b.matrix = T @ q.to_matrix().to_4x4() @ T.inverted() @ b.matrix
    rnd = random.Random(nama); 
    for b in pb:
        if b.name.split('_')[0] in ('index','middle','ring','pinky') and '_0' in b.name: b.rotation_mode = 'XYZ'; b.rotation_euler = (math.radians(rnd.uniform(14,26)), 0, 0)
    bpy.context.view_layer.update(); bpy.ops.object.mode_set(mode='OBJECT')
    obs = [h]+[o for o in bpy.data.objects if o.type == 'MESH' and o != h and (o.parent in (rig, h))]; out = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in obs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world); longgar(me, .011) if any(k in o.name for k in ('fisherm','namuhekam')) else None; n = bpy.data.objects.new(nama+'_'+o.name[:20], me); out.append(n)
    low = min(v.co.z for o in out for v in o.data.vertices)
    for o in out: o.data.transform(Matrix.Translation((0,0,-low))); bpy.context.scene.collection.objects.link(o); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    for o in obs+[rig]: bpy.data.objects.remove(o)
    return out
def muat(folder, nama, x, y, z, ry=0, s=1):
    """tempatkan salinan orang di adegan; koordinat three.js"""
    if 'org_'+nama not in bpy.data.collections:
        with bpy.data.libraries.load(f'{folder}/{nama}.blend') as (a, b): b.objects = list(a.objects)
        c = bpy.data.collections.new('org_'+nama); [c.objects.link(o) for o in b.objects if o]
    e = bpy.data.objects.new(nama, None); e.instance_type = 'COLLECTION'; e.instance_collection = bpy.data.collections['org_'+nama]; e.matrix_world = C3 @ CUR[0] @ xf((x,y,z),(0,ry,0),s) @ C3.inverted(); bpy.context.scene.collection.objects.link(e); return e
def mini(folder, nama, x, y, z, ry, s, warna, faces=2600):
    """versi ringan untuk miniatur: bentuk disederhanakan, satu warna per bagian"""
    with bpy.data.libraries.load(f'{folder}/{nama}.blend') as (a, b): b.objects = [o for o in a.objects if 'eyelash' not in o and 'high-poly' not in o]
    n = sum(len(o.data.polygons) for o in b.objects)
    for o in b.objects:
        bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d','DECIMATE'); m.ratio = min(1, faces/n); sel([o]); bpy.ops.object.modifier_apply(modifier='d')
        o.data.transform(C3 @ CUR[0] @ xf((x,y,z),(0,ry,0),s) @ C3.inverted()); o.data.materials.clear()
        k = next((k for k in warna if k in o.name), None); o.data.materials.append(pm('org_'+(f'{nama}_{k}' if k else 'kulit'), warna[k] if k else 0xc08a66, .7)); o.name = 'mini_org'
        for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
        for p in o.data.polygons: p.use_smooth = True
        GROUPS.setdefault(G[0], []).append(o)
if __name__ == '__main__':
    out = argv[0]; os.makedirs(out, exist_ok=True); names = list(P) if argv[1] == 'semua' else argv[1].split(',')
    for n in names:
        s = reset(32, (420, 760)); bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb'); o = buat(n)
        z = max(v.co.z for q in o for v in q.data.vertices); print('ORANG', n, 'tinggi %.2f' % z, [q.name for q in o])
        bpy.data.libraries.write(f'{out}/{n}.blend', set(o), compress=True)
        world((.5,.55,.62), .7); area((2.5,3,3),(0,1,0),1.5,1.5,160); box(6,.02,6, pm('lt',0x55565a,.7), 0,-.01,0, 0); shot(f'{out}/{n}.png', (1.3,1.7,3.4), (0,.88,0), 32)
