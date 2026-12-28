"""Kamera utama, bentuknya mengacu pada bullet Hikvision DS-2CD3T87G3-LISUY (badan 91 x 89 mm, kotak sambungan 105 mm).
Skala 1 m = 3,04 satuan. Tiga node: base (diam), yaw (putar mendatar), head (menunduk); semua berputar di titik (0,0,0)."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from lib import *
def materials():
    return dict(shell=pm('shell',0xe9e9e6,.36,coat=.25), dark=pm('dark',0x0b0b0d,.34), metal=pm('metal',0xb8babd,.28,1), rubber=pm('rubber',0x0b0b0c,.75), pane=pm('pane',0x020203,.05,coat=1),
        glass=pm('glass',0xffffff,.02,trans=1), lens=pm('lens',0x1a0a18,.02,coat=1), iris=pm('iris',0x2a2b31,.3,.9), ir=pm('ir',0x35090b,.2), wled=pm('wled',0xe8d9a0,.35))
def rr(w, h, r, n=10, y=0):
    p = []
    for cx, cy_, a in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,PI/2),(-w/2+r,-h/2+r,PI),(w/2-r,-h/2+r,1.5*PI)):
        for i in range(n+1): t = a+PI/2*i/n; p.append((cx+r*math.cos(t), y+cy_+r*math.sin(t)))
    return p
def sweep(secs, mat, n=10, caps=(1,1), sharp=30):
    """secs = [(z, lebar, tinggi, radius, geser_y)] dari belakang ke depan"""
    bm = bmesh.new(); R = [[bm.verts.new((x,y,s[0])) for x, y in rr(s[1],s[2],s[3],n,s[4] if len(s) > 4 else 0)] for s in secs]; m = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(m): bm.faces.new((a[i], a[(i+1)%m], b[(i+1)%m], b[i]))
    if caps[0]: bm.faces.new(R[0][::-1])
    if caps[1]: bm.faces.new(R[-1])
    return put(bm, mat, sharp=sharp)
def build(simple=False, flip=False):
    M = materials(); S, D, X, Q = M['shell'], M['dark'], M['metal'], M['rubber']; n = 32 if simple else 88; q = 6 if simple else 14
    G[0] = 'base'
    lathe([(0,.36),(.150,.36),(.157,.357),(.160,.350),(.160,.262),(.158,.257),(.1585,.253),(.1585,.236),(.154,.229),(.146,.226),(.082,.222),(.074,.216),(.070,.205),(.066,.13),(.062,.115),(0,.115)][::-1], S, n=n)
    if not simple:
        for i in range(4): a = i*PI/2+PI/4; x, z = math.sin(a)*.118, math.cos(a)*.118; lathe([(0,.2215),(.0115,.222),(.013,.2235),(.013,.23)], X, x,0,z, 24); box(.015,.003,.0035, D, x,.2215,z, 0, rot=(0,a,0))
        for a in (PI/2, -PI/2):  # tutup lubang kabel di sisi kotak
            old = CUR[0]; CUR[0] = old @ xf((0,.306,0),(0,a,0)); lathe([(.036,.150),(.036,.170),(.034,.174),(.030,.1755),(0,.1755)], S, n=40, axis='z'); box(.052,.007,.004, D, 0,0,.1755, 0); CUR[0] = old
    G[0] = 'yaw'
    lathe([(0,-.052),(.046,-.052),(.056,-.046),(.062,-.034),(.064,-.01),(.064,.088),(.062,.096),(.056,.104),(.052,.118),(0,.118)], S, n=n)
    if not simple:
        torus(.0635,.0022, D, 0,.112,0, n=72, m=8, rot=(PI/2,0,0))
        for sx in (-1,1):
            for yy in (.055,0): lathe([(.0165,.058),(.0165,.0665),(.0145,.068),(.0095,.068),(.0085,.064),(0,.064)], X, 0,yy,0, 28, rot=(0,0,-PI/2*sx))
    G[0] = 'head'; old = CUR[0]
    if flip: CUR[0] = old @ xf((0,0,0),(0,0,PI))
    lathe([(.0,.02),(.047,.03),(.05,.04),(.05,.074),(.056,.08),(.066,.084),(.066,.112),(0,.112)], S, axis='z', n=n)
    if not simple: torus(.0505,.002, D, 0,0,.0775, n=60, m=8)
    # badan bersudut membulat
    sweep([(.098,.150,.150,.050),(.101,.176,.176,.058),(.108,.206,.206,.066),(.120,.233,.233,.072),(.138,.252,.252,.076),(.160,.260,.260,.077),(.205,.262,.262,.077)]+([] if simple else [(.2055,.258,.258,.076),(.2085,.258,.258,.076),(.209,.262,.262,.077)])+[(.598,.262,.262,.077),(.600,.258,.258,.076)], S, q)
    # bingkai depan hitam
    sweep([(.596,.250,.250,.074),(.600,.262,.262,.078),(.604,.268,.268,.080),(.640,.270,.270,.081),(.652,.268,.268,.080),(.660,.262,.262,.078),(.6645,.252,.252,.074),(.6655,.240,.240,.070)], D, q, sharp=24)
    def window(y, w, h, r):  # jendela kaca dengan bibir tipis
        sweep([(.6650,w+.016,h+.016,r+.008,y),(.6685,w+.014,h+.014,r+.007,y),(.6695,w+.010,h+.010,r+.005,y),(.6690,w+.004,h+.004,r+.002,y),(.6660,w,h,r,y)], D, q, (0,0)); sweep([(.6655,w+.002,h+.002,r,y),(.6662,w+.002,h+.002,r,y)], M['pane'], q)
    window(.036, .198, .128, .026); window(-.083, .172, .052, .020)
    # lensa F1.0 besar di balik jendela atas
    z = .6664; ly = .036
    lathe([(.0575,z),(.0575,z+.0010),(.054,z+.0016),(.050,z+.0010),(.047,z+.0004),(.040,z+.0006),(.0385,z+.0002),(0,z+.0002)][::-1], D, 0,ly,0, n, axis='z', sharp=18)
    for r_ in (.0555,.0455): torus(r_,.0009, M['iris'], 0,ly,z+.0012, n=n, m=6)
    lathe([(.0385,z+.0003),(.034,z+.0016),(.026,z+.0030),(.016,z+.0040),(.007,z+.0044),(0,z+.0045)][::-1], M['lens'], 0,ly,0, n, axis='z', sharp=80)
    # dua LED inframerah dan dua LED putih di jendela bawah
    for x, m in ((-.060,'ir'),(-.021,'wled'),(.021,'wled'),(.060,'ir')):
        lathe([(.0165,z),(.0165,z+.001),(.0145,z+.0014),(.0115,z+.0004)][::-1], M['iris'], x,-.083,0, 32, axis='z'); lathe([(.0112,z+.0004),(.0095,z+.0016),(.006,z+.0026),(0,z+.003)][::-1], M[m], x,-.083,0, 24, axis='z', sharp=80)
    for y, w, h in ((.036,.198,.128),(-.083,.172,.052)): sweep([(.6700,w+.002,h+.002,.021,y),(.6702,w+.002,h+.002,.021,y)], M['glass'], q, (0,1))
    if not simple:
        for x in (-.106,.106): cyl(.0026,.0026,.002, Q, x,-.083,.6655, 14, 0, axis='z')
        box(.075,.006,.12, S, 0,-.1325,.36, .0025); [cyl(.0065,.0065,.004, X, x,-.1355,.36, 18, axis='y') for x in (-.026,.026)]
    # pelindung matahari: membungkus atas dan separuh sisi, ujung depannya miring
    o = [p for p in rr(.280,.280,.086,q)]; o = [(x,y) for x, y in o if y >= .0]; o = sorted(o, key=lambda p: math.atan2(p[1], p[0])); o = [(o[0][0],-.022)]+o+[(o[-1][0],-.022)]
    bm = bmesh.new(); R = []
    for x, y in o:
        k = (.140-.0075)/.140; ix, iy = x*k, (y*k if y > 0 else y); f = .672+.052*max(0,(y+.022)/.162)**.8; R.append([bm.verts.new(p) for p in ((x,y,.128),(x,y,f),(ix,iy,f-.0005),(ix,iy,.128))])
    for a, b in zip(R, R[1:]):
        for i in range(4): bm.faces.new((a[i], b[i], b[(i+1)%4], a[(i+1)%4]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    e = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .8]; bmesh.ops.bevel(bm, geom=e, offset=.0022, segments=1 if simple else 3, profile=.5, affect='EDGES', clamp_overlap=True); put(bm, S, sharp=35)
    if not simple:
        box(.022,.0035,.15, D, 0,.1405,.36, .0015); lathe([(.0145,.140),(.0145,.1455),(.0125,.147),(.008,.147),(.007,.143),(0,.143)], X, 0,0,.36, 28)
        for sx in (-1,1): box(.002,.003,.44, D, sx*.1318,-.027,.40, 0)
    CUR[0] = old
if __name__ == '__main__':
    out = argv[0]; s = reset(96, (1100, 700)); build()
    obs = [join(g) for g in ('base','yaw','head')]; print('POLY', [len(o.data.polygons) for o in obs])
    if 'preview' in argv:
        world((.02,.02,.022), 1); area((-1.6,1.4,2.2),(0,0,.4), 1.2,.8, 40); area((1.6,.5,-.4),(0,.0,.3), .3,1.6, 40, (1,.12,.08)); area((.6,-.6,2.2),(0,0,.4), 1,.2, 8); area((0,2,.6),(0,0,.4), .5,2, 22)
        shot(out+'/cam.png', (-1.25,.16,1.75), (0,.07,.34), 30); shot(out+'/cam2.png', (-.12,.04,1.6), (0,0,.6), 24); sys.exit()
    world((1,1,1), 1); s.world.light_settings.distance = .12; smart(obs, .003)
    nt = bpy.data.materials['glass'].node_tree; t = nt.nodes.new('ShaderNodeBsdfTransparent'); o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(t.outputs[0], o.inputs[0])
    bake(obs, out+'/cam_ao.npy', 1024, 96, 'AO', 1.0); export(obs, ROOT+'/assets/3d/camera.glb')
