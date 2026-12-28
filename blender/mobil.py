"""Mobil keluarga generik (tanpa merek). Bodi dibentuk sebagai medan jarak lalu dijadikan mesh,
detail (kaca, celah pintu, lampu, gril) dilukis ke atlas yang diproyeksikan dari samping, depan, dan belakang.
Sumbu lokal sama dengan three.js: moncong ke +z, y ke atas, satuan meter."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try: from lib import *
except ModuleNotFoundError: import numpy as np   # Python biasa: hanya untuk melukis atlas
L2, HW, HT = 2.2, .875, 1.68
def _sp(P, n=24):
    P = [np.array(p, float) for p in P]; o = []; N = len(P)
    for i in range(N):
        a, b, c, d = P[i-1], P[i], P[(i+1)%N], P[(i+2)%N]
        for s in range(n): t = s/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
def _poly(px, py, V):
    d = np.full(px.shape, 1e9, np.float32); sg = np.ones(px.shape, np.float32)
    for i in range(len(V)):
        a, b = V[i], V[i-1]; ex, ey = b-a; wx, wy = px-a[0], py-a[1]; t = np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12), 0, 1)
        d = np.minimum(d, (wx-ex*t)**2+(wy-ey*t)**2); c1 = py >= a[1]; c2 = py < b[1]; c3 = ex*wy > ey*wx
        f = (c1&c2&c3)|(~c1&~c2&~c3); sg = np.where(f, -sg, sg)
    return sg*np.sqrt(d)
smax = lambda a, b, k: np.maximum(a, b)+np.maximum(k-np.abs(a-b), 0)**2/(4*k)
smin = lambda a, b, k: -smax(-a, -b, k)
LOW = [(2.16,.36),(2.2,.52),(2.17,.72),(2.06,.86),(1.75,.96),(1.2,1.04),(.3,1.06),(-1.0,1.08),(-2.0,1.09),(-2.13,1.0),(-2.17,.75),(-2.18,.5),(-2.1,.34),(-1.6,.27),(0,.24),(1.6,.26)]
CAB = [(1.32,1.0),(.95,1.2),(.42,1.5),(.12,1.61),(-.5,1.675),(-1.2,1.665),(-1.75,1.61),(-1.93,1.5),(-2.08,1.15),(-2.1,.95),(-1.0,.85),(.9,.85)]
WZ, WR = (1.36, -1.32), .325
def body(res=.0125):
    x = np.arange(-2*res, 1.02, res, np.float32); y = np.arange(.12, 1.78, res, np.float32); z = np.arange(-2.3, 2.32, res, np.float32)
    Z, Y = np.meshgrid(z, y, indexing='ij'); lo = _poly(Z, Y, _sp(LOW, 8)); cb = _poly(Z, Y, _sp(CAB, 8))
    f = np.clip((np.abs(z)-1.45)/.78, 0, 1)**2.6                       # sudut depan dan belakang membulat
    plan = HW-f*np.where(z > 0, .20, .13)
    yl = np.interp(y, [.2,.32,.5,.72,.9,1.0,1.1], [.05,.015,.004,.0,.004,.02,.06]); crease = .010*np.exp(-((y-.88)/.03)**2)-.012*np.exp(-((y-.60)/.09)**2)
    wl = plan[:,None]-yl[None]+crease[None]
    wc = np.interp(y, [.85,1.05,1.55,1.7], [.83,.80,.665,.60])[None]-np.where(z > .2, np.clip((z-.2)/1.2, 0, 1)**2*.10, 0)[:,None]-np.clip((-1.3-z)/.8, 0, 1)[:,None]**2*.07
    X = x[:,None,None]; A = np.abs(X)
    d1 = smax(lo[None], A-wl[None], .075); d2 = smax(cb[None], A-wc[None], .085); d = smin(d1, d2, .05)
    for w in WZ:                                                      # lengkung roda dan bibirnya
        r = np.sqrt((Z-w)**2+(Y-WR)**2)[None]; lip = smax(np.abs(r-.385)-.022, np.abs(A-(plan[:,None][None]+.004))-.022, .02); d = smin(d, lip+np.clip((.46-Y[None])/.12, 0, 1)*.06, .03); d = np.maximum(d, -np.maximum(r-.372, .56-A))
    d = smax(d, .20-Y[None], .03)
    import openvdb as vdb
    full = np.concatenate([d[3:][::-1], d[2:]], 0)                     # cermin kiri dan kanan (x[2] ~ 0)
    g = vdb.FloatGrid(); g.background = 1.0; g.copyFromArray(full.astype(np.float32))
    V, T, Q = g.convertToPolygons(isovalue=0.0, adaptivity=.0)
    n = d.shape[0]-3; V = np.array(V, float); P = np.stack([(V[:,0]-n)*res, y[0]+V[:,2]*res, z[0]+V[:,1]*res], 1)
    return P, [tuple(q) for q in Q]+[tuple(t) for t in T]

# ---------- atlas ----------
PX = 760; SW, SH = int(4.6*PX), int(1.8*PX); FW = int(2.0*PX); AW, AH = SW, SH*2
def atlas(paint, folder):
    """dipanggil lewat Python biasa (butuh Pillow): warna, kekasaran/logam, dan ketinggian"""
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    col = Image.new('RGB', (AW, AH), paint); orm = Image.new('RGB', (AW, AH), (0, 52, 0)); hgt = Image.new('L', (AW, AH), 128)
    c, o, h = (ImageDraw.Draw(i) for i in (col, orm, hgt)); S = lambda P: [((p[0]+2.3)*PX, (1.8-p[1])*PX) for p in P]
    F = lambda P: [((p[0]+1.0)*PX, SH+(1.8-p[1])*PX) for p in P]; B = lambda P: [((p[0]+1.0)*PX+FW, SH+(1.8-p[1])*PX) for p in P]
    def fill(P, rgb, rough, metal=0, hh=None):
        c.polygon(P, fill=rgb); o.polygon(P, fill=(0, rough, metal)); 
        if hh is not None: h.polygon(P, fill=hh)
    def line(P, w=5, hh=30, rgb=(9,9,10)): c.line(P, fill=rgb, width=w, joint='curve'); h.line(P, fill=hh, width=w+2, joint='curve'); o.line(P, fill=(0,150,0), width=w, joint='curve')
    sp = lambda P, n=16: [tuple(p) for p in _sp(P, n)]
    def off(P, k): cx = sum(p[0] for p in P)/len(P); cy = sum(p[1] for p in P)/len(P); return [(cx+(a-cx)*(1+k/max(abs(a-cx), .08)*.5), cy+(b-cy)*(1+k/max(abs(b-cy), .08))) for a, b in P]
    GL, TR = (7,8,10), (12,12,13)
    # samping: kaca, pilar, pintu
    W = [[(.98,1.075),(.46,1.42),(.16,1.535),(.12,1.535),(.12,1.075)], [(.03,1.075),(.03,1.545),(-.5,1.585),(-.92,1.58),(-.92,1.075)], [(-1.02,1.09),(-1.02,1.575),(-1.55,1.535),(-1.74,1.42),(-1.84,1.12)]]
    out = [(1.36,1.045),(1.30,1.12),(.62,1.52),(.30,1.60),(.12,1.575),(-.5,1.612),(-1.0,1.605),(-1.58,1.56),(-1.78,1.43),(-1.9,1.10),(-1.86,1.06),(-1.0,1.048)]
    fill(S(out), TR, 95, 0, 105)
    for w in W: fill(S(w), GL, 8, 0, 95)
    c.line(S([(1.10,1.052),(-1.0,1.046),(-1.88,1.058)]), fill=(150,152,156), width=8); o.line(S([(1.10,1.052),(-1.0,1.046),(-1.88,1.058)]), fill=(0,50,255), width=8)
    line(S([(1.02,1.05),(1.0,.8),(.97,.42),(.9,.33)])); line(S([(.075,1.56),(.075,1.05),(.06,.36)])); line(S([(-.97,1.6),(-.97,1.05),(-.95,.78),(-.86,.6),(-.80,.36)])); line(S([(.92,.33),(-.80,.34)]), 5)
    line(S([(1.02,1.0),(1.35,1.0),(1.75,.93),(2.0,.83)]), 4, 60); line(S([(1.78,.90),(1.76,.62),(1.74,.45)]), 4, 60); line(S([(-1.93,.98),(-1.78,.8),(-1.74,.55)]), 4, 60)
    fill(S([(1.74,.36),(-1.7,.36),(-1.7,.2),(1.74,.2)]), (16,16,17), 165, 0, 128)       # talang samping
    line(S([(-1.18,.93),(-1.18,.80),(-1.36,.80),(-1.36,.93),(-1.18,.93)]), 3, 70)
    for x0 in (-.09, -1.08+.17): 
        h.polygon(S([(x0+.0,.955),(x0+.20,.955),(x0+.20,.90),(x0,.90)]), fill=60)
    HL_S = sp([(2.3,.86),(2.05,.87),(1.74,.90),(1.72,.86),(1.95,.76),(2.3,.72)]); fill(S(HL_S), (190,198,206), 14, 0, 140); c.line(S([(2.3,.75),(1.96,.775),(1.76,.865)]), fill=(250,252,255), width=11); c.line(S(HL_S+HL_S[:1]), fill=(14,14,16), width=8)
    TL_S = sp([(-2.3,1.22),(-1.98,1.2),(-1.86,1.0),(-1.72,.93),(-1.95,.86),(-2.3,.84)]); fill(S(TL_S), (110,6,6), 16, 0, 140); c.line(S(TL_S+TL_S[:1]), fill=(14,8,8), width=7); c.line(S([(-2.3,.93),(-2.0,.93),(-1.86,.945)]), fill=(230,40,30), width=12)
    fill(S([(2.3,.36),(1.95,.40),(1.86,.3),(2.3,.2)]), (14,14,15), 160); fill(S([(-2.3,.42),(-1.9,.40),(-1.8,.2),(-2.3,.2)]), (14,14,15), 160)
    # depan
    fill(F([(-.95,1.045),(-.80,1.50),(-.6,1.555),(-.3,1.56),(.3,1.56),(.6,1.555),(.80,1.50),(.95,1.045),(.4,.998),(-.4,.998)]), TR, 90, 0, 110); fill(F([(-.755,1.03),(-.585,1.475),(-.3,1.528),(.3,1.528),(.585,1.475),(.755,1.03),(.4,1.01),(-.4,1.01)]), GL, 8, 0, 100)
    line(F([(-.80,.94),(-.62,.875),(-.3,.862),(.3,.862),(.62,.875),(.80,.94)]), 5, 40)
    gr = [(-.60,.80),(-.5,.60),(.5,.60),(.60,.80),(.3,.825),(-.3,.825)]; fill(F(gr), (8,8,9), 90, 0, 80)
    for k in range(7): yy = .62+k*.029; ww = .505+.09*k/7; c.line(F([(-ww,yy),(ww,yy)]), fill=(34,35,38), width=7); h.line(F([(-ww,yy),(ww,yy)]), fill=150, width=8)
    c.line(F(gr+gr[:1]), fill=(165,168,172), width=9); o.line(F(gr+gr[:1]), fill=(0,45,255), width=9); h.line(F(gr+gr[:1]), fill=165, width=9)
    for q in (-1,1):
        HL = sp([(q*.60,.79),(q*.66,.845),(q*.95,.875),(q*.95,.74),(q*.72,.725)]); fill(F(HL), (120,126,133), 14, 0, 140)
        for k in range(3): u = q*(.68+k*.075); vv = .79+k*.008; c.ellipse([*F([(u-.028,vv+.028)])[0], *F([(u+.028,vv-.028)])[0]], fill=(228,236,245), outline=(40,42,46), width=5)
        c.line(F([(q*.61,.775),(q*.72,.742),(q*.95,.752)]), fill=(252,253,255), width=11); c.line(F(HL+HL[:1]), fill=(12,12,14), width=8)
        fog = [(q*.62,.52),(q*.82,.55),(q*.84,.40),(q*.66,.38)]; fill(F(fog), (13,13,14), 130, 0, 90); c.ellipse([*F([(q*.735-.04,.505)])[0], *F([(q*.735+.04,.425)])[0]], fill=(200,206,212), outline=(60,62,66), width=6)
    low = [(-.56,.50),(.56,.50),(.60,.36),(-.60,.36)]; fill(F(low), (10,10,11), 120, 0, 85)
    for k in range(4): yy = .385+k*.03; c.line(F([(-.57,yy),(.57,yy)]), fill=(28,28,30), width=6); h.line(F([(-.57,yy),(.57,yy)]), fill=140, width=6)
    fill(F([(-1,.33),(1,.33),(1,.1),(-1,.1)]), (15,15,16), 165)
    pl = [(-.215,.585),(.215,.585),(.215,.475),(-.215,.475)]; fill(F(pl), (222,222,218), 95, 0, 165); c.line(F(pl+pl[:1]), fill=(20,20,20), width=5)
    # belakang
    fill(B([(-.66,1.12),(-.54,1.50),(.54,1.50),(.66,1.12)]), TR, 90, 0, 110); fill(B([(-.62,1.145),(-.515,1.475),(.515,1.475),(.62,1.145)]), GL, 8, 0, 100); c.line(B([(0,1.17),(.36,1.20)]), fill=(26,26,27), width=8)
    line(B([(-.70,1.55),(-.74,1.10),(-.66,1.0),(-.62,.55),(.62,.55),(.66,1.0),(.74,1.10),(.70,1.55)]), 5, 40)
    for q in (-1,1):
        TL = sp([(q*.60,1.02),(q*.70,1.22),(q*.95,1.24),(q*.95,.83),(q*.66,.87)]); fill(B(TL), (118,6,6), 16, 0, 145); c.line(B([(q*.65,.93),(q*.95,.92)]), fill=(235,48,34), width=14); c.line(B([(q*.70,1.0),(q*.74,1.17),(q*.95,1.19)]), fill=(200,24,20), width=11); c.line(B(TL+TL[:1]), fill=(16,8,8), width=7)
        fill(B([(q*.62,.46),(q*.8,.47),(q*.8,.425),(q*.62,.42)]), (130,10,10), 20)
    c.line(B([(-.6,.985),(.6,.985)]), fill=(165,168,172), width=13); o.line(B([(-.6,.985),(.6,.985)]), fill=(0,45,255), width=13)
    rp = [(-.27,.90),(.27,.90),(.27,.74),(-.27,.74)]; h.polygon(B(rp), fill=90); pl = [(-.215,.875),(.215,.875),(.215,.765),(-.215,.765)]; fill(B(pl), (222,222,218), 95, 0, 150); c.line(B(pl+pl[:1]), fill=(20,20,20), width=5)
    fill(B([(-1,.40),(1,.40),(1,.1),(-1,.1)]), (15,15,16), 165)
    os.makedirs(folder, exist_ok=True); col.filter(ImageFilter.GaussianBlur(.8)).save(folder+'/mobil_warna.png'); orm.filter(ImageFilter.GaussianBlur(.8)).save(folder+'/mobil_orm.png'); hgt.filter(ImageFilter.GaussianBlur(1.6)).save(folder+'/mobil_tinggi.png')

def cat(name, folder, tint=None):
    """bahan bodi: atlas + lapisan bening; `tint` mengganti warna cat saja"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    def im(f, cs='sRGB'): t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(folder+'/'+f, check_existing=True); t.image.colorspace_settings.name = cs; t.extension = 'EXTEND'; return t
    a, o, h = im('mobil_warna.png'), im('mobil_orm.png','Non-Color'), im('mobil_tinggi.png','Non-Color'); sp = N.new('ShaderNodeSeparateColor'); L.new(o.outputs[0], sp.inputs[0])
    base = a.outputs[0]
    if tint is not None:   # cat di atlas berwarna magenta murni, diganti di sini
        s2 = N.new('ShaderNodeSeparateColor'); L.new(a.outputs[0], s2.inputs[0]); k = N.new('ShaderNodeMath'); k.operation = 'SUBTRACT'; L.new(s2.outputs[0], k.inputs[0]); L.new(s2.outputs[1], k.inputs[1])
        k2 = N.new('ShaderNodeMath'); k2.operation = 'MINIMUM'; k3 = N.new('ShaderNodeMath'); k3.operation = 'SUBTRACT'; L.new(s2.outputs[2], k3.inputs[0]); L.new(s2.outputs[1], k3.inputs[1]); L.new(k.outputs[0], k2.inputs[0]); L.new(k3.outputs[0], k2.inputs[1])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*lin(tint), 1); L.new(k2.outputs[0], mx.inputs[0]); L.new(a.outputs[0], mx.inputs[6]); base = mx.outputs[2]
        c2 = N.new('ShaderNodeMath'); c2.operation = 'MULTIPLY'; c2.inputs[1].default_value = 1; L.new(k2.outputs[0], c2.inputs[0]); L.new(c2.outputs[0], b.inputs['Coat Weight'])
    L.new(base, b.inputs['Base Color']); L.new(sp.outputs[1], b.inputs['Roughness']); L.new(sp.outputs[2], b.inputs['Metallic']); b.inputs['Coat Roughness'].default_value = .03
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .012; L.new(h.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    MATS[name] = dict(col=(1,1,1), rough=.2, metal=0); return m
_mesh = {}
def mobil(x, y, z, ry, s, folder, tint=0xd9dadb, name='cat', steer=0, res=.0125):
    old = CUR[0]; CUR[0] = old @ xf((x,y,z), (0,ry,0), s); mat = cat(name, folder, tint); obs = []
    P, F = _mesh.get(res) or _mesh.setdefault(res, body(res)); me = bpy.data.meshes.new('bodi'); me.from_pydata([tuple(p) for p in P], [], F); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for _ in range(3): bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update(); uv = bm.loops.layers.uv.new('src')
    for f in bm.faces:
        n = f.normal; c = f.calc_center_median(); fr = c.z > 0
        inner = min(Vector((0,c.y-WR,c.z-w)).length for w in WZ) < .371 or n.y < -.75
        endv = abs(n.z) > abs(n.x)*(.5 if c.y < .62 else 1.0) and (c.y < 1.0 if fr else True) and abs(c.z) > 1.7 or (fr and c.y > 1.0 and n.z > .25 and abs(n.x) < .62) or (not fr and c.z < -1.6 and n.z < -.3 and abs(n.x) < .75)
        roof = n.y > .80 and not (fr and c.y > 1.03 and n.z > .3)
        for l in f.loops:
            p = l.vert.co
            if inner: u = (2.9*PX/AW*0+(0+2.3)*PX/AW, 1-(1.8-.28)*PX/AH)
            elif roof: u = ((-.5+2.3)*PX/AW, 1-(1.8-.7)*PX/AH) if c.y > 1.2 else ((p.x+1)*PX/AW, 1-(SH+(1.8-min(p.y,.99))*PX)/AH)
            elif endv: u = (((p.x if fr else -p.x)+1)*PX/AW+(0 if fr else FW/AW), 1-(SH+(1.8-p.y)*PX)/AH)
            else: u = ((p.z+2.3)*PX/AW, 1-(1.8-p.y)*PX/AH)
            l[uv].uv = u
    bpy.data.meshes.remove(me); obs.append(put(bm, mat, sharp=48))
    blk = pm('mb_hitam',0x0b0b0c,.55); tyre = pm('mb_ban',0x101011,.82,var=.2,scale=20); alloy = pm('mb_velg',0xa4a7ab,.24,.9); disc = pm('mb_cakram',0x55575a,.35,.8); chrome = pm('mb_krom',0xc8cacd,.12,1)
    for sx in (-1,1):
        for w in WZ:
            o2 = CUR[0]; CUR[0] = o2 @ xf((sx*.765,WR,w), (0,(steer if w > 0 else 0),0)) @ xf((0,0,0),(0,sx*PI/2,0))   # +z lokal = keluar
            R = WR; lathe([(.215,-.10),(.235,-.105),(.29,-.108),(R-.018,-.098),(R-.004,-.08),(R,-.05),(R,.05),(R-.004,.08),(R-.018,.098),(.29,.108),(.235,.105),(.215,.09)], tyre, n=72, axis='z')
            for k in (-.045,-.015,.015,.045): torus(R+.0005, .0035, blk, 0,0,k, 72, 6)
            lathe([(.05,-.02),(.205,-.03),(.222,-.09),(.226,-.09),(.226,.098),(.214,.1),(.206,.08),(.2,.0),(.2,-.03)], alloy, n=72, axis='z'); cyl(.15,.15,.02, disc, 0,0,0, 48, axis='z'); lathe([(0,.07),(.03,.07),(.042,.055),(.045,.03),(0,.03)], alloy, n=32, axis='z')
            for k in range(5):
                a = k/5*2*PI
                for q in (-.16,.16):
                    e0, e1 = Vector((math.cos(a+q*.7)*.035, math.sin(a+q*.7)*.035, .058)), Vector((math.cos(a+q*1.25)*.208, math.sin(a+q*1.25)*.208, .076)); d = e1-e0
                    box(d.length,.021,.028, alloy, *((e0+e1)/2), .007, rot=(0,-math.atan2(d.z, math.hypot(d.x,d.y)),math.atan2(d.y,d.x)))
                cyl(.007,.007,.014, disc, math.cos(a+.63)*.028,math.sin(a+.63)*.028,.07, 6, axis='z')
            CUR[0] = o2
        # spion dan gagang pintu
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.transform(Matrix.Diagonal((.20,.135,.10,1))); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.045, segments=5, profile=.5, affect='EDGES'); l = bm.loops.layers.uv.new('src')
        for f in bm.faces:
            for q in f.loops: q[l].uv = ((-.5+2.3)*PX/AW, 1-(1.8-.7)*PX/AH)
        put(bm, mat, (sx*.985,1.115,.80), (0,-sx*.15,0)); box(.16,.10,.012, chrome, sx*.985,1.115,.747, .02, rot=(0,-sx*.15,0)); box(.12,.03,.07, blk, sx*.87,1.06,.81, .012)
        for hz in (.17,-.77): box(.022,.026,.19, chrome, sx*.885,.93,hz, .010)
    box(.006,.004,.004, blk, 0,1.7,-1.5, 0); extr([(0,0),(.02,.0),(-.12,.085),(-.13,.08)], .012, blk, 0,1.655,-1.45, .003, rot=(0,-PI/2,0))
    CUR[0] = old
if __name__ == '__main__':
    if 'bpy' not in globals(): atlas((255,0,255), sys.argv[1])
    elif len(argv):
        f = argv[0]; s = reset(48, (1280,720)); mobil(0,0,0,0,1,f); box(30,.1,30, pm('lt',0x3a3a3c,.5,var=.3,scale=2), 0,-.05,0, 0); world((.35,.42,.55), .8); area((4,6,4),(0,.6,0),5,5,700); area((-6,3,2),(0,.8,0),2,5,300)
        shot(f+'/mobil-a.png',(3.6,1.9,4.6),(0,.72,0),38); shot(f+'/mobil-b.png',(-3.9,1.7,-4.2),(0,.75,0),38); shot(f+'/mobil-c.png',(6.4,1.0,0),(0,.8,0),32)
