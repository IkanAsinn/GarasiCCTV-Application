"""Delapan gambar contoh proyek, dirender dari sudut kamera CCTV.
Pakai: blender -b --factory-startup -P sites.py -- <keluaran> <rumah|toko|gudang|kantor> <sampel> <kamera 0/1/01>
Lingkungan: ASET_PH = folder Poly Haven, ORANG = folder hasil orang.py, KERJA = folder atlas mobil dan label."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; from props import carton; from aset import *; import mobil, orang
out, which = argv[0], argv[1]; smp = int(argv[2]) if len(argv) > 2 else 64; only = [int(v) for v in argv[3]] if len(argv) > 3 else [0,1]
ORG, KRJ = os.environ['ORANG'], os.environ['KERJA']; s = reset(smp, (1280,720)); s.cycles.max_bounces = 8; G[0] = 'a'; rnd = random.Random(5); LAMPU = []
blk = pm('hitam',0x18181a,.42,var=.15,scale=6); wht = pm('putih',0xdcdad5,.55,var=.08,scale=2); red = pm('merah',0xa81c15,.35,var=.12,scale=5); stl = pm('baja',0x8b8e93,.32,.8,var=.2,scale=8); alu = pm('alu',0xa9abaf,.28,.9)
lampu = pm('emit_l',0xfff6ea,.3,emit=11); kaca = pm('kaca_bening',0xf2f7f7,.02,trans=1)
W_ = lambda t=0xf4f1ea, **k: tex('painted_plaster_wall', 2.0, t, bump=.25, sat=.25, gain=1.25, **k)
CAT = lambda n, c: pm('cat_'+n, c, .62, var=.05, scale=1.3, bump=.10, bscale=420)
def pelana(w, d, x, y, z, a, wall):
    """dinding segitiga dan sisi belakang atap; z = garis talang depan"""
    h = d*math.sin(a); b = d*math.cos(a)
    for q in (-1,1): extr([(-b,0),(b,0),(0,h-.12)], .16, wall, x+q*(w/2-.75),y-.05,z-b, rot=(0,PI/2,0))
    CUR.append(CUR[0]); CUR[0] = CUR[0] @ xf((x,y,z-2*b),(0,PI,0)); box(w,.05,d, pm('atap_blk',0x6b3f33,.8), 0,h/2,-b/2, 0, rot=(a,0,0)); CUR[0] = CUR.pop()
def org(n, x, z, ry, y=0, s=1): orang.muat(ORG, n, x, y, z, ry, s)
def kayu(name, size=1.7, **k): return tex('laminate_floor_02', size, **k)
if which == 'rumah':
    asp = tex('clean_asphalt',2.1,0xb8b8bc,rough=.8); pav = tex('concrete_tiles_02',1.83,gain=.95); con = tex('concrete_floor_02',2,gain=.9); grs = tex('leafy_grass',2,0xa9c27e,gain=1.0); wal = W_(); bat = tex('brick_wall_006',2.4,0x9a938c,sat=.4,bump=.8); jati = kayu('k',2.2,tint=0xc08a5e)
    box(60,.05,60, grs, 0,-.045,0, 0); box(60,.05,7, asp, 0,-.03,11.6, 0); box(60,.16,.22, con, 0,.0,8.0, .02); box(60,.06,1.2, pav, 0,.0,7.35, .01); box(60,.16,.22, con, 0,0,15.2, .02); box(5.6,.09,9.6, pav, 1.2,.0,2.3, .012); box(2.4,.10,1.2, pav, -2.6,.01,-2.0, .012)
    # rumah
    box(11.4,3.5,6, wal, -1.8,1.75,-5.7, .02); box(3.4,3.5,.10, bat, -5.75,1.75,-2.66, .006); box(11.5,.35,.1, con, -1.8,.17,-2.66, .01)
    genteng(13.4,4.6,-1.8,3.28,-1.75,(-(PI/2-.45),0,0), tint=0xa88f84); pelana(13.4,4.6,-1.8,3.28,-1.75,.45,wal); box(13.4,.2,.05, blk, -1.8,3.30,-1.74, .006); box(13.3,.03,1.1, wht, -1.8,3.22,-2.25, 0); tube([(-8.5,3.32,-1.66),(4.9,3.32,-1.66)], .055, blk, 12, False)
    for x in (-8.3,): tube([(x,3.3,-1.7),(-7.6,3.0,-2.6),(-7.6,.1,-2.6)], .04, wht, 12, False)
    def jendela(x, w, y=1.75, h=1.5):
        CUR[0] = xf((0,0,.125)); box(w,h,.02, blk, x,y,-2.76, 0)
        k = pm('gorden',0xe8d3b0,.9,var=.15,scale=9); bm = bmesh.new(); V = [[bm.verts.new((-w/2+w*i/90, yy, .035*math.sin(i*.62)+.012*math.sin(i*1.7))) for i in range(91)] for yy in (-h/2,h/2)]; [bm.faces.new((V[0][i],V[0][i+1],V[1][i+1],V[1][i])) for i in range(90)]; put(bm, k, (x,y,-2.715), sharp=80)
        nt = k.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (1,.62,.28,1); b.inputs['Emission Strength'].default_value = .5
        box(w,h,.01, kaca, x,y,-2.67, 0); [box(.07,h+.14,.13, blk, x+a,y,-2.64, .006) for a in (-w/2,0,w/2)]; [box(w+.14,.07,.13, blk, x,y+a,-2.64, .006) for a in (-h/2,h/2)]; box(w+.3,.06,.26, con, x,y-h/2-.07,-2.58, .008); CUR[0] = Matrix.Identity(4)
    jendela(-5.75,2.0); 
    box(1.25,2.5,.16, blk, -2.6,1.3,-2.66, .008); box(1.05,2.32,.08, jati, -2.6,1.24,-2.58, .008); [box(1.0,.014,.012, blk, -2.6,.3+k*.29,-2.535, 0) for k in range(8)]; box(.035,.7,.05, alu, -2.2,1.2,-2.5, .01); box(.12,.2,.03, blk, -1.75,1.35,-2.62, .01); box(1.0,.02,.6, pm('keset',0x3c332a,.95,var=.4,scale=40,bump=.5,bscale=300), -2.6,.07,-2.0, .006)
    dr = pm('cat_pintu',0x74160f,.38,var=.3,scale=2); [box(4.2,.115,.045, dr, 1.35,.12+i*.122,-2.62, .014) for i in range(22)]; box(4.5,.2,.18, blk, 1.35,2.86,-2.6, .01); [box(.1,2.8,.16, blk, 1.35+a,1.4,-2.6, .006) for a in (-2.18,2.18)]
    # kanopi carport: rangka baja dan plafon kayu
    for x in (-1.35,3.95): box(.14,2.95,.14, blk, x,1.47,3.0, .008); box(.24,.02,.24, blk, x,.06,3.0, .004)
    box(5.9,.2,6.1, blk, 1.3,3.02,.42, .012); [box(5.7,.02,.142, jati, 1.3,2.912,-2.5+i*.15, .003) for i in range(40)]
    for x in (.1,2.6):
        for z in (-1.2,1.4): cyl(.055,.055,.012, lampu, x,2.9,z, 24); spot((x,2.88,z),(x,0,z),150,130,.9,.05,(1,.78,.52))
    # pagar dan gerbang
    for x0,x1 in ((-9.5,-1.9),(4.25,9.5)):
        box(x1-x0,.7,.16, wal, (x0+x1)/2,.35,6.6, .008); box(x1-x0,.05,.24, con, (x0+x1)/2,.72,6.6, .008)
        for i in range(int((x1-x0)/.11)): box(.018,1.05,.034, blk, x0+.08+i*.11,1.27,6.6, .003, seg=1)
        for y in (.85,1.72): box(x1-x0,.035,.045, blk, (x0+x1)/2,y,6.6, .004)
    for x in (-1.9,4.25): box(.42,2.05,.42, bat, x,1.02,6.6, .01); box(.5,.07,.5, con, x,2.08,6.6, .01); box(.16,.16,.16, lampu, x,2.2,6.6, .02); box(.19,.02,.19, blk, x,2.29,6.6, .004); LAMPU.append(area((x,2.6,6.6),(x,0,6.6),.3,.3,34,(1,.76,.48)))
    for i in range(38): box(.018,1.62,.034, blk, 4.6+i*.11,.95,6.85, .003, seg=1)
    [box(4.3,.05,.05, blk, 6.6,y,6.85, .004) for y in (.16,1.74)]
    for x in (-9.6,8.2): box(.16,2.4,16, wal, x,1.2,-1.2, .01); box(.24,.05,16, con, x,2.42,-1.2, .008)
    box(40,2.6,.16, wal, 0,1.3,-10.5, .01); box(40,.05,.24, con, 0,2.62,-10.5, .008)
    for x,h,t in ((-17,3.6,0xd9c9a6),(16.5,4.4,0xbfc7cc)): box(10,h,7, W_(t), x,h/2,-6, .02); genteng(11,4.4,x,h,-1.9,(-(PI/2-.5),0,0), tint=0x9a8a84); pelana(11,4.4,x,h,-1.9,.5,W_(t))
    box(60,2.3,.18, W_(0xe2dccd), 0,1.15,17.2, .01); box(60,.06,.28, con, 0,2.32,17.2, .01)
    for x,h,t in ((-13,5.2,0xe6ddcb),(1,3.7,0xcdd4d6),(14,5.6,0xd8c4b0)): box(9.5,h,7, W_(t), x,h/2,22.5, .02); genteng(10.8,4.6,x,h-.1,18.4,(-(PI/2-.5),0,0), tint=0xa58c80) if 0 else None; CUR[0] = xf((x,0,22.5),(0,PI,0)); genteng(10.8,4.8,0,h-.05,4.1,(-(PI/2-.5),0,0), tint=0x9a857b); pelana(10.8,4.8,0,h-.05,4.1,.5,W_(t)); [box(1.4,1.3,.02, pm('emit_j2',0xffb868,.4,emit=1.6), a,h-1.6,3.52, 0) for a in (-2.4,1.8)]; [box(1.5,.05,.06, blk, a,h-1.6,3.55, 0) for a in (-2.4,1.8)]; CUR[0] = Matrix.Identity(4)
    for x in (-7,9): ph('street_lamp_01',x,.05,15.9,PI/2 if 0 else 0,1.5); LAMPU.append(area((x,5.6,15.7),(x,0,14),.5,.5,420,(1,.72,.42)))
    # tanaman
    for n,x,z,sc,ry in (('island_tree_01',-7.6,3.6,1.0,.4),('tree_small_02',6.6,3.2,.95,2.0),('island_tree_02',-12.5,-9.5,1.7,1),('jacaranda_tree',9,-15,.62,2),('island_tree_01',-19,20,1.5,3),('jacaranda_tree',9,30,.6,1),('island_tree_01',5.5,19.5,1.3,5)): ph(n,x,0,z,ry,sc,(n+'_LOD1',))
    for i in range(9): ph('shrub_02',-8.7+i*.62+rnd.uniform(-.1,.1),.0,5.95,rnd.uniform(0,6),.42,('shrub_02_%s_LOD0'%'bcd'[i%3],))
    for i in range(6): ph('shrub_02',4.9+i*.6,.0,5.95,rnd.uniform(0,6),.42,('shrub_02_%s_LOD0'%'bcd'[i%3],))
    for i in range(7): ph('shrub_01',-7.3+i*.5,.0,-2.25,rnd.uniform(0,6),1.5,('shrub_01_%s_LOD2'%'ghi'[i%3],))
    ph('planter_box_01',-4.25,.05,-2.2,0,.9); ph('calathea_orbifolia_01',-4.25,.36,-2.2,1,.8,('calathea_orbifolia_01_e',)); ph('calathea_orbifolia_01',-4.05,.36,-2.2,3,.9,('calathea_orbifolia_01_b',)); ph('potted_plant_02',-1.55,.06,-2.2,1,.95); ph('potted_plant_01',-3.6,.06,-2.15,2.2,.95)
    lawn = lambda n: [(x,0,z) for x,z in ((rnd.uniform(-9.4,-1.7),rnd.uniform(-1.9,6.3)) if rnd.random() < .66 else (rnd.uniform(4.05,8),rnd.uniform(-2.4,6.3)) for _ in range(n)) if not (x > -3.9 and z < -1.3 and x < 0)]
    sebar('grass_bermuda_01',['grass_bermuda_01_seedling_d']+['grass_bermuda_01_small_%s'%c for c in 'abcdef'],lawn(15000),2,(1.2,2.2)); sebar('grass_medium_02',['grass_medium_02_b','grass_medium_02_c','grass_medium_02_d'],lawn(4200),3,(.35,.8))
    ph('power_box_01',3.75,1.5,-2.62,0,.9); tube([(4.3,3.0,-2.62),(4.3,1.0,-2.62)], .02, stl, 8, False)
    langit('qwantani_dusk_2_puresky', .30, 2.4); area((-1.9,3.1,-1.9),(-2.4,0,-2),.3,.3,60,(1,.78,.5)); 
    cams = [((3.55,2.62,8.1),(-.75,.95,-1.0),52,1.0),((-1.15,2.72,-2.2),(1.7,.35,6.2),62,1.1)]
    def isi(i):
        mobil.mobil(1.75,.045,.55,0,1,KRJ,0xb9bcc0)
        if i == 0: org('pulang',-.75,2.7,.35,.045)
        else: org('tamu',-.35,4.6,PI+.25,.045); org('pulang',3.35,4.9,PI+.6,.045)
elif which == 'toko':
    lb = bpy.data.materials.new('label'); lb.use_nodes = True; nt = lb.node_tree; b_ = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = bpy.data.images.load(KRJ+'/label.png'); nt.links.new(t_.outputs[0], b_.inputs['Base Color']); b_.inputs['Roughness'].default_value = .3; b_.inputs['Coat Weight'].default_value = .3
    cell = lambda c, u, v: ((c%8+.02+.96*u)/8, 1-(c//8+1-(.02+.96*v))/8); PRO = {}
    def produk(kind, c):
        if (kind,c) in PRO: return PRO[kind,c]
        r = random.Random(c*7+len(kind)); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
        def ring(prof, n=20, band=None):
            R = [[bm.verts.new((q*math.sin(i/n*2*PI),h,q*math.cos(i/n*2*PI))) for i in range(n)] for q,h in prof]
            for k,(A,B) in enumerate(zip(R,R[1:])):
                for i in range(n):
                    j = (i+1)%n; f = bm.faces.new((A[i],A[j],B[j],B[i])); f.smooth = True
                    for l,(a,bb) in zip(f.loops,((i,k),(i+1,k),(i+1,k+1),(i,k+1))): h = prof[bb][1]; l[uv].uv = cell(c,(a/n*2+.5)%1.0001 if 0 else abs(((a/n*2+.5)%2)-0) if a/n*2+.5 < 1 else min(1,max(0,a/n*2+.5-1 if a/n*2+.5 <= 2 else a/n*2+.5-2)),(h-band[0])/(band[1]-band[0])) if band and band[0] <= min(prof[k][1],prof[k+1][1]) and max(prof[k][1],prof[k+1][1]) <= band[1] else cell(c,.03,.03)
            f = bm.faces.new(R[-1]); [setattr(l[uv],'uv',cell(c,.03,.97)) for l in f.loops]
        if kind == 'kotak':
            w,h,d = r.uniform(.09,.17),r.uniform(.17,.28),r.uniform(.05,.09); bmesh.ops.create_cube(bm,size=1,calc_uvs=False); bm.transform(Matrix.Translation((0,h/2,0))@Matrix.Diagonal((w,h,d,1)))
            for f in bm.faces:
                for l in f.loops: p = l.vert.co; l[uv].uv = cell(c,(p.x*(1 if f.normal.z>0 else -1))/w+.5,p.y/h) if abs(f.normal.z)>.5 else (cell(c,.03+.1*(p.z/d+.5),p.y/h) if abs(f.normal.x)>.5 else cell(c,.05,.05))
        elif kind == 'kaleng': q,h = .037,r.choice((.11,.14)); w = 2*q; d = w; ring([(q*.93,0),(q,.005),(q,h-.006),(q*.94,h),(q*.9,h-.004)],20,(.004,h-.005))
        elif kind == 'botol': q,h = r.uniform(.034,.045),r.uniform(.22,.29); w = 2*q; d = w; ring([(q*.8,0),(q,.01),(q,h*.18),(q,h*.60),(q*.96,h*.66),(q*.45,h*.84),(q*.38,h*.88),(q*.42,h*.885),(q*.42,h)],20,(h*.17,h*.61))
        else:   # kantong
            w,h,d = r.uniform(.14,.19),r.uniform(.2,.27),.07; N = 9
            for sd in (1,-1):
                V = [[bm.verts.new((w*(i/N-.5)*(1-.05*math.sin(j/N*PI)),h*j/N,sd*d*.5*(max(0,math.sin(i/N*PI))**.5)*(max(0,math.sin(min(1,max(0,(j/N-.06)/.88))*PI))**.55)+.004*math.sin(i*2.1+j*1.3))) for i in range(N+1)] for j in range(N+1)]
                for j in range(N):
                    for i in range(N):
                        f = bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i])[::sd]); f.smooth = True
                        for l,(a,bb) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))[::sd]): l[uv].uv = cell(c,a/N if sd > 0 else 1-a/N,bb/N)
        me = bpy.data.meshes.new('pr'); bm.transform(C3); bm.to_mesh(me); bm.free(); me.materials.append(lb); PRO[kind,c] = (me,w,h,d); return PRO[kind,c]
    def taruh(me, x, y, z, ry): o = bpy.data.objects.new('pr', me); o.matrix_world = C3 @ CUR[0] @ xf((x,y,z),(0,ry,0)) @ C3.inverted(); bpy.context.scene.collection.objects.link(o)
    def deret(x0, x1, y, z, hmax, ry=0, dep=3):
        """isi satu ambalan (sumbu x lokal), menghadap +z lokal"""
        x = x0+.02
        while x < x1-.1:
            kd = rnd.choice(('kotak','kotak','kaleng','botol','kantong')); me,w,h,d = produk(kd, rnd.randrange(64))
            if h > hmax: continue
            n = rnd.randint(2,5)
            for _ in range(n):
                if x+w > x1: break
                e = rnd.random() < .05
                for q in range(dep):
                    if not (e and q == 0): taruh(me, x+w/2, y, z-q*(d+.012)+rnd.uniform(-.006,.006)-d/2, rnd.uniform(-.06,.06))
                    if kd == 'kaleng' and h < .13 and hmax > .27 and not e: taruh(me, x+w/2, y+h+.001, z-q*(d+.012)-d/2, rnd.uniform(-.2,.2))
                x += w+rnd.uniform(.006,.014)
            x += .02
    rk = pm('rak',0xe6e5e1,.35,var=.05); ht = pm('harga',0xf3f1ea,.5); lis = pm('lis',0xb3201a,.3)
    def gondola(ln, sides=(1,-1), h=1.72, lv=5):
        box(ln,h,.04, rk, 0,h/2,0, .003); box(ln,.13,.96 if len(sides)>1 else .5, blk, 0,.065,0 if len(sides)>1 else .24, .006)
        for sd in sides:
            old = CUR[0]; CUR[0] = old @ xf((0,0,0),(0,0 if sd > 0 else PI,0)); st = (h-.14)/lv
            for l in range(lv):
                y = .15+l*st; dp = .46 if l == 0 else .40; box(ln,.022,dp, rk, 0,y-.011,dp/2+.02, .003); box(ln,.042,.012, lis, 0,y-.006,dp+.026, .002)
                for k in range(int(ln/.34)): box(.07,.034,.002, ht, -ln/2+.2+k*.34+rnd.uniform(-.04,.04),y-.005,dp+.034, 0)
                deret(-ln/2+.02, ln/2-.02, y, dp, st-.05)
            CUR[0] = old
        for a in (-1,1): box(.03,h+.02,.95 if len(sides)>1 else .46, rk, a*(ln/2+.015),h/2,0 if len(sides)>1 else .23, .004)
    box(12.4,.1,10.4, pm('nat',0x8d8a84,.8), 0,-.056,0, 0); ub = [pm('ubin%d'%i,c,.09,var=.10,scale=1.6) for i,c in enumerate((0xd3d0c9,0xcdcac3,0xd8d5cf))]; [box(.597,.012,.597, ub[(i*7+j*3+i*j)%3], -5.7+i*.6,-.006,-4.8+j*.6, .0015, seg=1) for i in range(20) for j in range(17)]
    dn = CAT('toko',0xdedbd3); box(12,3.2,.1, dn, 0,1.6,-5.05, 0); box(12,3.2,.1, dn, 0,1.6,5.05, 0); box(.1,3.2,10, dn, -6.05,1.6,0, 0); box(.1,3.2,10, dn, 6.05,1.6,0, 0); box(12,.12,.02, blk, 0,.06,-4.99, 0); box(12,.34,.03, lis, 0,2.86,-4.98, .004); box(.03,.34,10, lis, 5.985,2.86,0, .004)
    for i in range(20):
        for j in range(17): box(.592,.02,.592, pm('plf',0xd8d7d2,.95,var=.1,scale=60,bump=.3,bscale=260), -5.7+i*.6,3.22,-4.8+j*.6, .003, seg=1)
    for x in (-3.9,-.3,3.3):
        for z in (-3.6,-1.2,1.2,3.6): box(1.17,.02,.57, lampu, x,3.205,z, .002); box(1.2,.03,.03, wht, x,3.2,z+.3, .003); box(1.2,.03,.03, wht, x,3.2,z-.3, .003); area((x,3.18,z),(x,0,z),1.15,.55,46,(1,.97,.92))
    for x in (-3.55,-1.0,1.55): CUR[0] = xf((x,0,-.9),(0,PI/2,0)); gondola(6.0)
    CUR[0] = xf((-5.98,0,-.6),(0,PI/2,0)); gondola(8.4,(1,),2.2,6); CUR[0] = Matrix.Identity(4)
    # lemari pendingin
    for i in range(5):
        x = -4.6+i*1.3; box(1.28,2.35,.06, blk, x,1.17,-4.95, 0); [box(.05,2.35,.72, blk, x+a,1.17,-4.62, .006) for a in (-.62,.62)]; box(1.28,.2,.76, blk, x,.1,-4.6, .01); box(1.28,.34,.78, lis, x,2.33,-4.6, .01); box(.9,.02,.12, lampu, x,2.14,-4.4, 0); area((x,2.1,-4.38),(x,.6,-4.62),1.1,.12,14,(.86,.93,1))
        for l in range(5): y = .3+l*.36; box(1.18,.014,.56, alu, x,y,-4.62, .003); old = CUR[0]; CUR[0] = xf((x,0,-4.4)); deret(-.57,.57,y+.008,.03,.31,dep=2); CUR[0] = old
        box(1.12,1.86,.012, kaca, x,1.19,-4.255, 0); [box(.035,1.95,.04, alu, x+a,1.19,-4.25, .005) for a in (-.58,.58)]; [box(1.19,.035,.04, alu, x,1.19+a,-4.25, .005) for a in (-.95,.95)]; box(.022,.5,.035, blk, x+.5,1.2,-4.21, .008)
    # kasir
    wd = kayu('m',1.6,tint=0xd2a77c); box(.85,.92,3.2, wht, 3.95,.46,1.9, .008); [box(.02,.86,.19, wd, 3.52,.47,.4+k*.2, .003) for k in range(16)]; box(.98,.045,3.34, pm('meja_atas',0x2a2a2c,.22,var=.3,scale=30), 3.95,.945,1.9, .01)
    sc = imgmat('emit_pos', KRJ+'/pos.png', .2, 1.6); box(.40,.29,.025, blk, 4.0,1.29,1.25, .008, rot=(0,PI/2,0)); plane(.37,.26, sc, 4.02,1.29,1.25, rot=(0,PI/2,0), uv=True); box(.05,.22,.05, blk, 4.0,1.07,1.25, .008); box(.24,.015,.22, blk, 4.0,.975,1.25, .005); box(.42,.11,.44, blk, 4.05,1.02,1.95, .012); box(.16,.13,.2, blk, 4.1,1.03,2.5, .02); box(.08,.001,.16, wht, 3.98,1.10,2.5, 0, rot=(0,0,.5)); box(.08,.045,.17, blk, 3.62,.99,1.55, .012, rot=(0,0,-.3)); CUR[0] = xf((3.66,0,3.0),(0,-PI/2,0)); deret(-.4,.4,.97,.03,.2,dep=1); CUR[0] = Matrix.Identity(4)
    for k in range(3): taruh(produk('kotak',k*9+3)[0],3.72,.968,.55+k*.17,-PI/2+k*.4)
    CUR[0] = xf((5.98,0,1.6),(0,-PI/2,0)); gondola(4.6,(1,),2.5,7); CUR[0] = Matrix.Identity(4); ph('cardboard_box_01',5.3,0,4.5,.4,1)
    langit('empty_warehouse_01',.12); cams = [((-5.6,2.95,4.75),(-.2,.55,-1.9),64,.12),((.75,2.95,4.75),(4.45,.9,1.35),60,.12)]
    def isi(i): 
        org('kasir',4.95,1.35,-PI/2)
        if i == 0: org('pembeli1',-2.15,.9,PI/2-.15); org('pembeli2',.3,2.7,PI-.35); org('bayar',2.95,1.6,PI/2)
        else: org('bayar',2.85,1.45,PI/2-.1); org('pembeli2',2.4,-1.2,.25)
elif which == 'gudang':
    lt = tex('hangar_concrete_floor',4.2,0xffffff,bump=.12,rough=.5,gain=1.7,rmin=.05); box(20,.1,26, lt, 0,-.05,0, 0); sg = tex('corrugated_iron_02',2.7,0xdfe3e6,sat=.1,gain=1.9,bump=.9)
    box(18,8,.1, sg, 0,4,-11.05, 0); box(18,8,.1, sg, 0,4,12, 0); box(.1,8,24, sg, -9.05,4,0, 0); box(.1,8,24, sg, 9.05,4,0, 0); box(18,1.1,.12, W_(0xb9bcbf), 0,.55,-10.98, .01); box(.12,1.1,24, W_(0xb9bcbf), 8.98,.55,0, .01); box(18,.1,24, pm('atap',0x3a3c40,.8), 0,8,0, 0)
    for z in range(-10,12,4):
        for x in (-8.8,8.8): box(.22,8,.3, stl, x,4,z, .01)
        box(18,.4,.2, stl, 0,7.2,z, .01); [tube([(-9+i*1.5,7.4,z),(-8.25+i*1.5,7.9,z),(-7.5+i*1.5,7.4,z)], .03, stl, 6, False) for i in range(12)]
    bir = pm('biru_rak',0x1f3f78,.4,var=.2,scale=8); org_ = pm('oranye',0xc4471a,.4,var=.2,scale=8); ky = kayu('p',1.2,tint=0xc9a176,rough=1.4); film = pm('film',0xcfd6da,.12,trans=.0); film.node_tree.nodes; 
    b_ = next(n for n in film.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b_.inputs['Alpha'].default_value = .22
    bpy.context.scene.cycles.transparent_max_bounces = 16
    KD = tex('cardboard_box_01',1,key='x') if 0 else None
    def palet(x,y,z,ry=0):
        old = CUR[0]; CUR[0] = old @ xf((x,y,z),(0,ry,0)); [box(.1,.022,1.2, ky, -.45+i*.15,.133,0, .003) for i in range(7)]; [box(1.0,.022,.1, ky, 0,.111,a, .003) for a in (-.55,0,.55)]; [box(.1,.08,.1, ky, a,.06,c, .004) for a in (-.45,0,.45) for c in (-.55,0,.55)]; [box(.1,.02,1.2, ky, a,.01,0, .003) for a in (-.45,0,.45)]; CUR[0] = old
    kr = [tex('cardboard_box_01',.9,t,key=f'krd{i}',bump=0) if 0 else pm(f'krd{i}',t,.88,var=.22,scale=4,bump=.06,bscale=90) for i,t in enumerate((0xa87f52,0x9a7147,0xb48d60))]; lk = pm('lakban2',0xb99a66,.28); cet = pm('cetak',0x3a2c20,.9); stk = pm('stiker',0xe6e4df,.5)
    def dus(x,y,z,w,h,d,i):
        c = CUR[0]; CUR[0] = c @ xf((x,y,z),(0,rnd.uniform(-.025,.025),0)); box(w,h,d, kr[i%3], 0,h/2,0, .008); box(w*1.002,.002,.055, lk, 0,h+.0005,0, 0); [box(.003,.07,.055, lk, a*w/2*1.004,h-.035,0, 0) for a in (-1,1)]
        for f in (0,PI/2,PI,-PI/2):
            o = CUR[0]; dd = d if f in (0,PI) else w; ww = w if f in (0,PI) else d; CUR[0] = o @ xf((0,0,0),(0,f,0))
            if (i+int(f*2))%2: box(.12,.085,.002, stk, ww*.2,h*.62,dd/2+.001, 0); [box(.004+.004*(k%2),.045,.001, cet, ww*.2-.045+k*.011,h*.62,dd/2+.0025, 0) for k in range(9)]
            else: [box(.05,.05,.001, cet, -ww*.3+k*.075,h*.3,dd/2+.001, 0) for k in range(2)]; box(ww*.45,.02,.001, cet, 0,h*.72,dd/2+.001, 0)
            CUR[0] = o
        CUR[0] = c
    def muatan(x,y,z,ny=None,i=0,wrap=None):
        palet(x,y,z); ny = ny or rnd.randint(2,4); h = rnd.choice((.27,.31,.35)); k = rnd.randrange(3)
        for a in range(2):
            for b in range(3):
                for c in range(ny):
                    if c == ny-1 and rnd.random() < .22: continue
                    dus(x-.25+a*.5,y+.145+c*h,z-.4+b*.4,.49,h-.004,.39,k+(a+b+c)%2)
        if (rnd.random() < .4 if wrap is None else wrap): box(1.03,h*ny,1.23, film, x,y+.15+h*ny/2,z, .03)
    MU = []
    for v in range(9):
        a0 = set(bpy.context.scene.collection.objects); muatan(0,0,0,(4,3,2,3,4,2,3,4,2)[v],wrap=v in (1,4,6)); c = bpy.data.collections.new('mu%d'%v)
        for o in set(bpy.context.scene.collection.objects)-a0: bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
        MU.append(c)
    def taruh(x,y,z,v=None): e = bpy.data.objects.new('mu', None); e.instance_type = 'COLLECTION'; e.instance_collection = MU[rnd.choice(v or range(9))]; e.matrix_world = C3 @ xf((x,y,z),(0,rnd.choice((0,PI))+rnd.uniform(-.015,.015),0)) @ C3.inverted(); bpy.context.scene.collection.objects.link(e)
    for x in (-7.4,-3.0,1.4):
        for z in range(-9,7,3):
            for a in (-.5,.5): box(.1,5.6,.08, bir, x+a,2.8,z, .006); [box(.012,.03,.082, blk, x+a+(.045 if a>0 else -.045),.3+k*.15,z, 0) for k in range(34)]; box(.16,.012,.14, bir, x+a,.006,z, .002)
            [tube([(x-.5,y,z),(x+.5,y+.65,z)] if k%2 else [(x+.5,y,z),(x-.5,y+.65,z)], .016, bir, 6, False) for k,y in enumerate((.3,.95,1.6,2.25,2.9,3.55,4.2,4.85))]
        for y in (1.75,3.5):
            for a in (-.5,.5): box(.05,.13,15, org_, x+a,y,-1.5, .006)
        for bay in range(5):
            for q in (-.72,.72):
                z = -7.5+bay*3+q
                for y in (0,1.82,3.57):
                    if rnd.random() < .93: taruh(x,y,z,None if y < 3 else (1,2,3,5,6,8))
    yl = pm('garis',0xd0a21c,.5,var=.35,scale=14,dark=0x7a6a3a)
    for x in (-6.3,-4.1,-1.9,.3,2.5): box(.09,.004,16, yl, x,.002,-1.5, 0)
    # pintu bongkar, truk palet, barang datang
    for x in (5.6,): [box(3.6,.095,.04, stl, x,.06+i*.1,-10.9, .012) for i in range(38)]; [box(.2,4.1,.2, yl if 0 else pm('kun',0xd0a21c,.5), x+a,2.05,-10.85, .01) for a in (-1.95,1.95)]; [box(.205,.18,.205, blk, x+a,.35+k*.45,-10.85, 0) for a in (-1.95,1.95) for k in range(9)]; box(4.2,.5,.5, stl, x,4.2,-10.75, .02)
    def trukpalet(x,z,ry):
        o = CUR[0]; CUR[0] = o @ xf((x,0,z),(0,ry,0)); [box(.16,.055,1.15, org_, a,.11,.55, .012) for a in (-.2,.2)]; box(.56,.32,.2, org_, 0,.27,-.1, .02); cyl(.05,.05,.32, stl, 0,.42,-.12, 20); [cyl(.09,.09,.05, blk, a,.09,-.12, 24, axis='x') for a in (-.06,.06)]; [cyl(.04,.04,.09, blk, a,.04,1.0, 20, axis='x') for a in (-.2,.2)]; tube([(0,.45,-.14),(0,.85,-.28),(0,1.15,-.40)], .02, org_, 12); torus(.09,.016, blk, 0,1.24,-.435, rot=(-.35,0,0)); CUR[0] = o
    trukpalet(5.9,1.6,.35); muatan(5.35,0,-6.2,4,wrap=True); muatan(6.7,0,-6.3,3); muatan(7.5,0,-3.9,3,wrap=False); muatan(4.0,0,7.4,2,wrap=False); ph('hand_truck',8.35,0,.6,-PI/2,1); ph('industrial_storage_cart',-.8,0,2.0,PI/2,.8) if 0 else None
    for i,(x,z) in enumerate(((7.9,2.6),(7.95,3.15),(7.45,2.8))): ph('cardboard_box_01',x,0,z,i*.7,1.25)
    for x,z in ((-5.2,-8),(-5.2,-3),(-5.2,2),(-5.2,7),(-.8,-8),(-.8,-3),(-.8,2),(-.8,7),(5.6,-7.5),(5.6,-2.5),(5.6,2.5),(5.6,7.5)): ph('hanging_industrial_lamp',x,6.9,z,0,1.25); cyl(.2,.2,.02, lampu, x,5.32,z, 32); LAMPU.append(spot((x,5.25,z),(x,0,z),520,135,.8,.22,(1,.95,.87)))
    [area((x,7.6,0),(x,0,0),1.2,20,1500,(.93,.96,1)) for x in (-5.2,-.8,5.6)]; cams = [((-1.35,5.0,9.7),(-.95,.75,-1.0),50,.55),((7.6,4.9,9.6),(4.6,.6,-1.4),56,.55)]
    def isi(i):
        if i == 0:
            CUR[0] = xf((-.75,0,.6),(0,PI-.05,0)); ph('industrial_storage_cart',0,0,.95,PI/2,.72); [dus(-.17+a*.36,.62*.0+.23,.75+b*.42,.34,.28,.38,a+b) for a in range(2) for b in range(2)]; CUR[0] = Matrix.Identity(4); org('gudang1',-.75,.72,PI-.05); org('gudang2',-1.55,-4.4,-PI/2+.3)
        else: org('gudang2',4.55,.2,.9); org('gudang1',5.55,.62,.35)
elif which == 'kantor':
    kp = tex('dirty_carpet',1.2,0x9fa3ab,sat=.2,gain=2.0,bump=.6); box(13.2,.1,11.2, kp, 0,-.05,0, 0); dn = CAT('kantor',0xdbd8d0)
    box(13,3,.1, dn, 0,1.5,5.55, 0); box(.1,3,11, dn, -6.55,1.5,0, 0); box(.1,3,4.2, dn, 6.55,1.5,-3.4, 0); box(.1,3,2.8, dn, 6.55,1.5,4.1, 0); box(.1,.55,4, dn, 6.55,2.72,.7, 0)
    box(.0+13,.8,.12, dn, 0,.4,-5.55, 0); box(13,.35,.12, dn, 0,2.82,-5.55, 0); box(6.86,3,.12, dn, 3.12,1.5,-5.55, 0); box(.24,3,.12, dn, -6.47,1.5,-5.55, 0)
    for i in range(22):
        for j in range(19): box(.592,.02,.592, pm('plf',0xd8d7d2,.95,var=.1,scale=60,bump=.3,bscale=260), -6.3+i*.6,3.01,-5.4+j*.6, .003, seg=1)
    for x in (-4.5,-2.1,.3,2.7,5.1):
        for z in (-3.6,-.9,1.8): box(.57,.02,1.17, lampu, x,2.995,z, .002); area((x,2.97,z),(x,0,z),.55,1.15,42,(1,.97,.93))
    # jendela dengan kerai
    for i in range(3):
        x = -5.35+i*2.05; box(1.95,1.85,.01, kaca, x,1.72,-5.55, 0); [box(.05,1.95,.1, blk, x+a,1.72,-5.5, .004) for a in (-1,0,1)]; [box(2.05,.05,.1, blk, x,1.72+a,-5.5, .004) for a in (-.95,.95)]; [box(1.9,.003,.05, wht, x,2.6-q*.045,-5.42, 0, rot=(.55,0,0)) for q in range(20)]; [tube([(x+a,2.65,-5.42),(x+a,1.7,-5.42)], .002, wht, 4, False) for a in (-.7,.7)]
    wd = kayu('m',1.6,tint=0xc9976a); [box(.045,2.95,.05, wd, .35+i*.09,1.48,-5.44, .004) for i in range(66)]; box(6.1,2.95,.02, blk, 3.3,1.48,-5.47, 0)
    jr = pm('jaring',0x1b1c1f,.8,bump=.6,bscale=900); pl = pm('plastik_kursi',0x1d1e20,.4)
    def kursi(x,z,ry,h=.47):
        o = CUR[0]; CUR[0] = o @ xf((x,0,z),(0,ry,0))
        def bantal(w,d,t,mat,f,**k):
            bm = bmesh.new(); N = 12; T = []
            for sd in (1,-1):
                V = [[bm.verts.new(f(u:=i/N*2-1, v:=j/N*2-1, sd*t/2*max(0,1-abs(u)**6)**.5*max(0,1-abs(v)**6)**.5, w, d)) for i in range(N+1)] for j in range(N+1)]; [bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i])[::sd]) for j in range(N) for i in range(N)]
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, mat, sharp=70, **k)
        rd = lambda u,v: (u*(1-.12*v*v), v*(1-.10*u*u))
        bantal(.5,.48,.075,jr,lambda u,v,t,w,d: (rd(u,v)[0]*w/2, h+t-.03*(1-u*u)*0-.035*max(0,v)**3, rd(u,v)[1]*d/2))
        bantal(.46,.60,.035,jr,lambda u,v,t,w,d: (rd(u,v)[0]*w/2*(1-.10*max(0,v)), h+.40+rd(u,v)[1]*d/2, -.25-.07*v-.05*(1-u*u)+t+.035*math.exp(-((v+.45)/.3)**2)))
        tube([(0,h-.05,-.05),(0,h-.03,-.24),(0,h+.15,-.32),(0,h+.45,-.33)], .022, pl, 10); cyl(.028,.028,h-.14, alu, 0,h/2+.05,0, 20); cyl(.045,.05,.12, pl, 0,.15,0, 20); box(.2,.05,.24, pl, 0,h-.055,0, .015)
        for a in range(5): q = a/5*2*PI+.3; tube([(0,.12,0),(math.sin(q)*.17,.10,math.cos(q)*.17),(math.sin(q)*.3,.075,math.cos(q)*.3)], .02, pl, 8); [cyl(.028,.028,.02, blk, math.sin(q)*.3+k*math.cos(q)*.018,.028,math.cos(q)*.3-k*math.sin(q)*.018, 16, rot=(0,q,PI/2)) for k in (-1,1)]
        for a in (-1,1): tube([(a*.2,h-.05,.0),(a*.3,h-.02,.0),(a*.315,h+.12,-.02),(a*.31,h+.2,-.02)], .015, pl, 8); box(.075,.028,.27, pl, a*.31,h+.215,.0, .012)
        CUR[0] = o
    lay = [imgmat('emit_scr%d'%i, KRJ+'/layar%d.png'%i, .15, 1.0) for i in range(3)]; mt = tex('laminate_floor_02',2.4,0xf3efe8,sat=.12,gain=1.75,bump=.05,key='mejaputih')
    def meja(x,z,ry,i):
        o = CUR[0]; CUR[0] = o @ xf((x,0,z),(0,ry,0)); box(1.6,.028,.75, mt, 0,.735,0, .004); [box(.05,.72,.05, blk, a,.36,b, .006) for a in (-.74,.74) for b in (-.32,.32)]; [box(.05,.05,.6, blk, a,.695,0, .004) for a in (-.74,.74)]; box(1.5,.3,.02, pm('sekat',0x44474d,.95,bump=.4,bscale=700), 0,.92,-.36, .006)
        for k,a in enumerate((-.29,.29)): box(.55,.325,.018, blk, a,1.12,-.17, .006, rot=(0,-a*.6,0)); plane(.535,.30, lay[(i+k)%3], a*(1-.0)+(-.011*(-a*.6)),1.122,-.1605, rot=(0,-a*.6,0), uv=True); tube([(a,1.05,-.19),(a,.95,-.215),(a*.4,.86,-.22),(a*.4,.755,-.22)], .014, pl, 8)
        box(.22,.012,.16, pl, 0,.755,-.21, .005); box(.43,.016,.13, pl, -.02,.758,.12, .005)
        for r_ in range(4): [box(.024,.007,.022, blk, -.20+q*.0285+r_*.004,.768,.085+r_*.026, .003, seg=1) for q in range(14)]
        box(.058,.026,.1, pl, .32,.76,.13, .012); g = red if i%2 else wht; lathe([(0,0),(.036,0),(.04,.09),(.037,.09),(.033,.008),(0,.008)], g, -.58,.75,.05, 28); torus(.024,.005, g, -.622,.797,.05, 20, 8); cyl(.034,.034,.002, pm('kopi',0x1a0d06,.1), -.58,.825,.05, 24, 0)
        for q in range(3): box(.21,.004+.003*q,.297, wht, .6,.752+q*.006,.04, .001, rot=(0,.12*q-.1,0))
        box(.007,.007,.14, red, .45,.753,.06, .003, rot=(0,.6,0)); CUR[0] = o
    D = [(-4.7,-3.2,0),(-3.0,-3.2,1),(-1.3,-3.2,2),(-4.7,-.2,3),(-3.0,-.2,4),(-1.3,-.2,5)]
    for x,z,i in D: meja(x,z,0,i); ph('potted_plant_04',x+.68,.75,z-.24,i,1) if i in (1,3,5) else None; ph('desk_lamp_arm_01',x-.68,.75,z-.2,.6+i,.75) if i in (0,4) else None
    for x,z,i in D: kursi(x+(.0 if i in (1,3,5) else rnd.uniform(-.2,.2)),z+(.62 if i in (1,3,5) else .85),PI+(0 if i in (1,3,5) else rnd.uniform(-.8,.8)))
    ph('drawer_cabinet',-6.2,0,2.6,PI/2,.8); ph('potted_plant_02',-6.2,1.5,2.6,1,.7); 
    # lobi: resepsionis, sofa, pintu kaca
    box(2.3,1.08,.6, wd, 4.0,.54,-3.5, .008); box(2.42,.04,.72, pm('meja_atas',0x2a2a2c,.22,var=.3,scale=30), 4.0,1.1,-3.5, .008); box(2.2,.02,.02, pm('emit_led2',0xff3a24,.3,emit=4), 4.0,.05,-3.19, 0); box(.5,.3,.02, blk, 4.3,1.3,-3.62, .006); kursi(4.0,-4.35,0); ph('potted_plant_04',3.1,1.12,-3.45,1,1.2)
    [box(.07,2.45,.09, blk, 6.5,1.22,a, .006) for a in (-1.25,.2,1.65,2.68)]; box(.07,.08,3.95, blk, 6.5,2.45,.7, .006); [box(.012,2.35,w, kaca, 6.5,1.2,c, 0) for c,w in ((-.52,1.4),(.92,1.4),(2.16,.98))]; [tube([(6.42,.8,a),(6.42,1.5,a)], .016, alu, 12, False) for a in (.36,)]; box(.03,.18,.1, blk, 6.47,1.25,1.9, .01); box(.004,.02,.05, pm('emit_led',0x37ff7a,.3,emit=5), 6.452,1.29,1.9, 0)
    box(8,.1,14, tex('concrete_tiles_02',1.83,gain=.8), 10.6,-.06,0, 0); [ph('shrub_02',8.6+rnd.uniform(-.2,.5),0,-2.5+i*.9,i,.9,('shrub_02_%s_LOD0'%'bcd'[i%3],)) for i in range(6)]; ph('island_tree_01',11.5,0,1,1,1,('island_tree_01_LOD1',)); box(26,.1,12, tex('leafy_grass',2), -1,-2.6,-14, 0); [ph('island_tree_01',-6+i*3.6,-2.6,-12-i%2*2,i,1.15,('island_tree_01_LOD1',)) for i in range(3)]
    ph('sofa_02',5.72,0,4.0,-PI/2,1); ph('modern_arm_chair_01',3.9,0,4.75,PI,.95); box(.9,.04,.55, wd, 4.55,.38,3.6, .008); [box(.04,.36,.04, blk, 4.55+a,.18,3.6+b, .004) for a in (-.4,.4) for b in (-.22,.22)]; [box(.21,.008,.28, (red,wht)[k], 4.45+k*.22,.405+k*.001,3.6, .001, rot=(0,.3*k,0)) for k in range(2)]
    ph('potted_plant_01',6.1,0,-1.9,1,1.15); ph('pachira_aquatica_01',-6.0,0,4.6,1,1.0,('pachira_aquatica_01_leaves_d','pachira_aquatica_01_bark_d')); ph('potted_plant_01',-6.1,0,-4.9,3,1.2); lathe([(0,0),(.19,0),(.24,.36),(.22,.36),(.2,.3),(0,.3)], blk, -6.0,0,4.6, 48)
    langit('evening_road_01_puresky',.9,1.0); area((0,.3,1),(0,3,1),9,7,150,(1,.96,.9)); cams = [((1.7,2.72,3.7),(-3.3,.45,-1.9),58,.3),((-.2,2.72,4.4),(5.0,.75,-.9),58,.3)]
    def isi(i): 
        org('kerja1',-3.0,-3.2+.60,PI,.03); org('kerja2',-4.7,-.2+.60,PI,.03); org('kerja3',-1.3,-.2+.60,PI,.03)
        org('jalan1',(.35 if i == 0 else 4.3),(-1.4 if i == 0 else .6),(.5 if i == 0 else -PI/2-.3))
        if i: org('bayar',4.7,-2.75,PI+.2)
st0 = random.getstate()
for i in only:
    before = set(bpy.data.objects); isi(i); shot(out+f'/{which}-{i}.png', *cams[i])
    for o in set(bpy.data.objects)-before:
        if o.users_scene: bpy.data.objects.remove(o)
