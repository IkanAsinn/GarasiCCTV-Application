"""Garasi, pintu gulung, miniatur rumah. Cahaya di-bake; keluaran satu GLB dan tekstur per grup."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from lib import *; from props import *; from aset import tex; import camera, mobil, orang
KRJ, ORG = os.environ['KERJA'], os.environ['ORANG']
DW, DH = 7, 3.3; SL = .165; NS = 34
s = reset(64, (1200, 750)); out = argv[0]; cmd = argv[1]
black = pm('hitam',0x141416,.45,var=.3,scale=4); steel = pm('baja',0x2a2b2e,.35,var=.3,scale=9); redp = pm('merah',0xb51812,.35,var=.25,scale=6)
# ---------- luar ----------
G[0] = 'ext'
pl = pm('plester',0x2b2b2e,.8,var=.45,scale=1.1,bump=.35,bscale=22,dark=0x161618)
con = pm('beton',0x57575a,.42,var=.75,scale=.9,bump=.12,bscale=30,dark=0x1f1f22)
def wall(x0,x1,y0,y1,z):   # panel fasad dengan nat
    nx = max(1, round((x1-x0)/1.5)); ny = max(1, round((y1-y0)/1.65))
    for i in range(nx):
        for j in range(ny):
            w=(x1-x0)/nx; h=(y1-y0)/ny; box(w-.014,h-.014,.12, pl, x0+w*(i+.5), y0+h*(j+.5), z, .006)
    box(x1-x0,y1-y0,.05, black, (x0+x1)/2,(y0+y1)/2, z-.05, 0)
wall(-9.5,-DW/2-.14,0,3.3,.26); wall(DW/2+.14,9.5,0,3.3,.26)
for sx in (-1,1):
    box(.14,DH+.05,.5, steel, sx*(DW/2+.07),DH/2,.14, .008); box(.035,DH,.09, steel, sx*(DW/2-.02),DH/2,-.02, .004)
    for k in range(5): cyl(.014,.014,.012, steel, sx*(DW/2+.07),.4+k*.66,.395, 6, axis='z')
nx, nz = 9, 5
for i in range(nx):
    for j in range(nz): box(19/nx-.012,.1,11/nz-.012, con, -9.5+19/nx*(i+.5),-.05,.0+11/nz*(j+.5), .006)
box(19,.05,11, black, 0,-.09,5.5, 0); box(DW,.012,.12, pm('parit',0x0c0c0d,.5), 0,.0,.45, 0)
for i in range(60): box(.05,.02,.1, steel, -DW/2+.06+i*.1185,.0,.45, .004, seg=1)
# tong, tanaman, kotak panel di samping pintu
box(.36,.52,.14, steel, 4.5,1.35,.39, .012); box(.03,.09,.02, black, 4.62,1.35,.47, .004); tube([(4.5,1.6,.39),(4.5,3.3,.39)], .014, steel, smooth=False)
for px in (-4.9,5.6):
    lathe([(0,0),(.24,0),(.26,.02),(.31,.55),(.33,.57),(.33,.6),(.29,.6),(.28,.52),(0,.52)], black, px,0,.85, 48)
# lampu dinding
for sx in (-1,1):
    box(.09,.3,.1, black, sx*4.12,2.35,.4, .01); box(.06,.004,.07, pm('emit_dinding',0xffe6cf,.3,emit=18), sx*4.12,2.502,.41, 0); box(.06,.004,.07, pm('emit_dinding'), sx*4.12,2.198,.41, 0)
G[0] = 'veg_ext'; leafd = pm('daun_gelap',0x24401f,.5,var=.5,scale=9)
for px in (-4.9,5.6):
    r = random.Random(3); quads([(px+r.gauss(0,.17),.62+abs(r.gauss(.32,.22)),.85+r.gauss(0,.17)) for _ in range(420)], .17, leafd, 4)
G[0] = 'fas'
box(19,3.2,.12, pl, 0,DH+.62+1.6,.26, .006); box(DW+.9,.62,.62, black, 0,DH+.33,.55, .012); box(DW+.9,.03,.66, steel, 0,DH+.655,.55, .006); box(19,.62,.12, pl, 0,DH+.32,.25, .004)
box(DW+.5,.012,.03, pm('emit_merah',0xff1d10,.3,emit=14), 0,DH+.016,.36, 0); box(DW+.5,.03,.05, steel, 0,DH+.035,.36, .003)
# ---------- pintu ----------
G[0] = 'door'
def doorpaint():
    m = pm('cat_pintu',0xa81410,.36,var=.32,scale=1.6,bump=.05,bscale=90,stretch=(1,1,.22),dark=0x4a0705); return m
dp = doorpaint(); prof = [(0,0),(.010,.010),(.030,.030),(.043,.058),(.046,.082),(.043,.106),(.030,.134),(.010,.150),(0,.154),(-.012,SL),(-.03,SL),(-.03,0)]
for i in range(NS):
    bm = bmesh.new(); a = [bm.verts.new((-DW/2+.01,y,z)) for z,y in prof]; b = [bm.verts.new((DW/2-.01,y,z)) for z,y in prof]
    for k in range(len(prof)-1): bm.faces.new((a[k], b[k], b[k+1], a[k+1]))
    put(bm, dp, (0,i*SL,-.12), sharp=40)
box(DW-.04,.1,.075, black, 0,.05,-.105, .008); box(DW-.04,.03,.05, pm('karet',0x080808,.9), 0,-.0,-.105, .004)
for x in (-1,1): box(.16,.028,.035, steel, x*.9,.32,-.045, .008); box(.02,.05,.03, steel, x*.9-.07,.32,-.06, .004); box(.02,.05,.03, steel, x*.9+.07,.32,-.06, .004)
box(.13,.18,.02, steel, 0,.75,-.07, .008); cyl(.022,.022,.02, pm('kuningan',0x9c8a62,.3), 0,.77,-.055, 24, axis='z')
# ---------- dalam ----------
G[0] = 'int'
wl = pm('dinding',0x6a6a6d,.85,var=.25,scale=1.2,bump=.15,bscale=30); wd = pm('dinding_bawah',0x1b1b1d,.5,var=.25,scale=2); fl = pm('lantai',0x4a4a4d,.22,var=.7,scale=1.1,dark=0x232326)
box(9,.08,7.3, fl, 0,-.04,-3.55, 0)
def shell(w, x, z, ry):
    old = CUR[0]; CUR[0] = old @ xf((x,0,z),(0,ry,0)); box(w,2.7,.08, wl, 0,2.4,0, 0); box(w,1.05,.09, wd, 0,.525,0, 0); box(w,.05,.1, redp, 0,1.07,0, .004); box(w,.1,.11, black, 0,.05,0, .006); CUR[0] = old
shell(8.4,0,-7,0); shell(7,-4.2,-3.5,PI/2); shell(7,4.2,-3.5,-PI/2)
box(8.5,.08,7.3, pm('plafon',0x2a2a2d,.8), 0,3.78,-3.55, 0)
for z in (-1.3,-3.4,-5.5): box(8.4,.2,.12, steel, 0,3.64,z, .006)
for x in (-2,2):
    box(.14,.05,4.6, black, x,3.5,-3.6, .008); box(.1,.01,4.5, pm('emit_tabung',0xf4f7ff,.3,emit=9), x,3.472,-3.6, 0)
    for z in (-1.8,-5.4): tube([(x,3.52,z),(x,3.76,z)], .006, steel, smooth=False)
tube([(-4.1,3.3,-6.9),(4.1,3.3,-6.9)], .02, steel, smooth=False); tube([(-3.3,3.3,-6.9),(-3.3,2.72,-6.9)], .016, steel, smooth=False)
# rak kiri belakang
wood = pm('kayu',0x7a5433,.55,var=.6,scale=2.2,stretch=(.35,8,8),bump=.05,bscale=30,dark=0x3a2316)
for y in (.55,1.25,1.95,2.65): box(3.5,.045,.52, wood, -2.1,y,-6.62, .006); box(3.5,.05,.03, black, -2.1,y-.01,-6.36, .004)
for x in (-3.84,-2.1,-.36):
    for z in (-6.86,-6.38): box(.045,2.95,.045, black, x,1.47,z, .004)
r = random.Random(7); i = 0
for y in (.573,1.273,1.973,2.673):
    x = -3.72
    while x < -.75:
        w = r.uniform(.26,.46); h = r.uniform(.2,.42)
        if y > 1.9 and y < 2 and x > -2.3: break
        if -2.35 < x+w and x < -1.95: x = -2.03
        k = r.random()
        if k < .62: carton(x+w/2,y,-6.62,w-.03,h,.36,r.uniform(-.06,.06),i)
        elif k < .8: box(w-.05,h*.7,.34, redp, x+w/2,y+h*.35,-6.62, .012); box(w-.03,.03,.36, black, x+w/2,y+h*.7,-6.62, .008)
        else: box(w-.05,h*.8,.34, black, x+w/2,y+h*.4,-6.62, .012); box(w*.5,h*.3,.002, pm('label'), x+w/2,y+h*.4,-6.449, 0) if 'label' in bpy.data.materials else None
        x += w+.02; i += 1
# kamera pajangan di rak
def shelfcam(x,y,z,ry,sc=.62):
    old, g = CUR[0], G[0]; CUR[0] = old @ xf((x,y,z),(0,ry,0),sc) @ xf((0,.36,0),(0,0,PI)); camera.build(True, True)
    for n in ('base','yaw','head'): GROUPS['int'] += GROUPS.pop(n)
    CUR[0] = old; G[0] = g
for q in range(3): shelfcam(-1.72+q*.42,1.973,-6.72,-.25+q*.1)
# rak server
box(.75,2.1,.7, black, 2.95,1.05,-6.55, .012); box(.62,1.9,.02, pm('kaca_rak',0x0c0c0e,.08), 2.95,1.08,-6.19, .004)
for k in range(9):
    y = .35+k*.19; box(.56,.14,.02, steel, 2.95,y,-6.175, .004)
    for q in range(6): box(.012,.012,.004, pm('emit_hijau',0x37ff7a,.3,emit=5) if (q+k)%5 else pm('emit_led',0xff2a1c,.3,emit=6), 2.76+q*.028,y+.02,-6.163, 0)
    for q in range(10): box(.018,.018,.006, black, 2.95+q*.024,y,-6.164, 0)
# tv
box(2.0,1.15,.05, black, 1.15,2.1,-6.9, .012); G[0] = 'emit_tv'; plane(1.92,1.08, pm('emit_layar',0x8090a0,.2,emit=.9), 1.15,2.1,-6.872, uv=True); G[0] = 'int'
# gulungan kabel, tangga, papan alat, kotak alat
for a in range(3):
    for k in range(5): torus(.17+.012*(k%3),.014, (redp, pm('karet'), pm('kabel_putih',0xc9c9c6,.5))[a], -4.06+k*.02,2.15,-2.3-a*.6, 40, 8, rot=(0,PI/2,0))
    cyl(.012,.012,.16, steel, -4.08,2.33,-2.3-a*.6, 12, axis='x')
old = CUR[0]; CUR[0] = old @ xf((3.95,0,-3.6),(0,-PI/2,.0)) @ xf((0,0,0),(-.13,0,0))
for x in (-.23,.23): box(.03,2.9,.07, pm('alu',0x9b9da1,.35,var=.2), x,1.45,0, .006)
for k in range(9): box(.46,.03,.045, pm('alu'), 0,.28+k*.31,0, .006)
CUR[0] = old
box(.03,1.1,1.7, pm('papan',0x202022,.7), 4.13,1.95,-5.6, .006)
for k in range(6): z = -6.25+k*.26; box(.02,.28+.05*(k%3),.03, steel, 4.09,1.95,z, .006); box(.03,.13,.045, redp, 4.09,1.74-.02*(k%3),z, .012)
box(.62,.3,.32, redp, -3.45,.15,-1.6, .015); box(.63,.03,.33, black, -3.45,.3,-1.6, .008); tube([(-3.62,.31,-1.6),(-3.6,.38,-1.6),(-3.3,.38,-1.6),(-3.28,.31,-1.6)], .012, steel)
for k,(x,z,w,h) in enumerate([(3.3,-1.5,.6,.45),(3.35,-1.52,.45,.32),(3.2,-2.2,.5,.4),(-3.5,-5.2,.6,.5)]): carton(x, .45 if k==1 else 0, z, w, h, .45, k*.3, k+1)
# meja
box(3.1,.06,2.3, wood, 0,.905,-3.5, .008); box(2.9,.09,.05, black, 0,.83,-2.45, .004); box(2.9,.09,.05, black, 0,.83,-4.55, .004)
for x in (-1.4,1.4):
    for z in (-2.45,-4.55): box(.08,.87,.08, black, x,.435,z, .006)
    box(.05,.05,2.0, black, x,.2,-3.5, .004)
# ---------- miniatur ----------
G[0] = 'mini'; CUR[0] = xf((0,.945,-3.5),(0,0,0),.82)
MT = dict(base=pm('dasar',0x0e0e10,.3), putih=pm('m_putih',0xd9d6d0,.75,var=.12,scale=9,bump=.05,bscale=150), arang=pm('m_arang',0x2a2a2d,.7,var=.2,scale=14), genteng=pm('m_genteng',0x3a3234,.55,var=.5,scale=30,dark=0x1a1718), kayu=tex('laminate_floor_02',.15,0xd09a68), aspal=tex('clean_asphalt',.2,0x9c9ca0), semen=tex('concrete_tiles_02',.17,gain=1.25), kaca=pm('kaca_mini',0x1a1d22,.05), nyala=pm('emit_jendela',0xffb765,.4,emit=3.2), rumput=tex('leafy_grass',.17,0x9fb878), merah=redp, hitam=black)
W,A,J,K = MT['putih'],MT['arang'],MT['genteng'],MT['kayu']
box(2.34,.05,1.79, MT['base'], 0,.025,0, .012); box(2.27,.02,1.72, MT['rumput'], 0,.06,0, .004)
box(2.27,.012,.33, MT['aspal'], 0,.072,.7, .002); box(2.27,.02,.05, MT['semen'], 0,.074,.522, .003)
for k in range(9): box(.13,.003,.014, pm('marka',0xd8d4c8,.7), -1.02+k*.255,.0785,.7, 0)
for k in range(4): 
    for j in range(5): box(.128,.012,.086, MT['semen'], .325+k*.131,.074,.07+j*.09+.03, .003)
for j in range(5): box(.16,.012,.065, MT['semen'], -.2,.074,.125+j*.085, .006)
# badan utama
def window(x,y,z,w,h,ry=0,lit=True,mull=1):
    o = CUR[0]; CUR[0] = o @ xf((x,y,z),(0,ry,0)); t=.012
    box(w,h,.006, MT['nyala'] if lit else MT['kaca'], 0,0,-.004, 0)
    for sx in (-1,1): box(t,h+t,.022, MT['hitam'], sx*w/2,0,.004, .002)
    for sy in (-1,1): box(w+t,t,.022, MT['hitam'], 0,sy*h/2,.004, .002)
    for k in range(mull): box(.008,h,.014, MT['hitam'], -w/2+w*(k+1)/(mull+1),0,.003, .001)
    if lit: box(w*.98,h*.98,.002, pm('kaca_bening',0x20140a,.05,trans=.9), 0,0,.003, 0) if 0 else None
    box(w+.05,.01,.035, MT['semen'], 0,-h/2-.012,.012, .002); CUR[0] = o
box(.98,.46,.72, W, -.22,.3,-.28, .004); box(.985,.05,.725, A, -.22,.09,-.28, .003)
box(.3,.46,.03, K, -.2,.3,.088, .002)
for k in range(15): box(.012,.45,.012, K, -.342+k*.0203,.3,.107, .002, seg=1)
box(.13,.27,.02, MT['hitam'], -.2,.205,.112, .003); box(.1,.24,.012, K, -.2,.205,.12, .002); box(.007,.05,.012, pm('m_logam',0xa9abb0,.3), -.162,.2,.13, .002)
window(-.52,.35,.081,.2,.17); window(.1,.35,.081,.2,.17); window(-.711,.33,-.28,.26,.16,-PI/2); window(-.22,.33,-.641,.34,.16,PI,False)
for sgn in (-1,1):   # atap pelana dengan genteng
    ang = math.atan2(.27,.42); n = 11; ln = math.hypot(.46,.296)
    for k in range(n):
        t = (k+.5)/n; zc = -.28+sgn*(.46-.46*t); yc = .54+.296*t
        for q in range(30): box(.0355,.012,ln/n*1.25, J, -.77+.0365*q+.018,yc+.012+.0025*(q%2),zc, .0045, rot=(sgn*ang+sgn*.07,0,0), seg=1)
    box(1.1,.02,ln, A, -.22,.54+.148,-.28+sgn*.23, .003, rot=(sgn*ang,0,0)); box(1.12,.03,.014, MT['hitam'], -.22,.54,-.28+sgn*.468, .003); tube([(-.78,.528,-.28+sgn*.48),(.34,.528,-.28+sgn*.48)], .011, MT['hitam'], 8, False)
for k in range(24): cyl(.016,.016,.05, J, -.75+k*.0465,.85,-.28, 12, .003, axis='x')
for x in (-.71,.27): extr([(-.36,0),(.36,0),(0,.235)], .012, W, x,.53,-.28, rot=(0,PI/2,0))
# garasi samping
box(.56,.36,.62, A, .54,.25,-.26, .004); box(.66,.03,.74, W, .54,.445,-.25, .004); box(.62,.014,.7, A, .54,.463,-.25, .003); box(.42,.29,.03, MT['hitam'], .54,.215,.045, .002)
for k in range(12): box(.4,.021,.014, redp, .54,.085+k*.0235,.062, .004)
for x in (.29,.79): box(.022,.38,.022, MT['hitam'], x,.26,.09, .002)
window(.821,.3,-.3,.24,.12,PI/2)
box(.13,.07,.1, MT['semen'], .74,.5,-.42, .006); cyl(.04,.04,.09, pm('m_logam'), .45,.515,-.45, 24)
for x in (.42,.66): box(.03,.012,.03, MT['nyala'], x,.422,.07, .002)
# pagar
for x0,x1 in ((-1.1,-.3),(-.1,.2),(.86,1.1)):
    box(x1-x0,.06,.035, W, (x0+x1)/2,.1,.49, .003); n = int((x1-x0)/.021)
    for k in range(n): box(.007,.1,.007, MT['hitam'], x0+.012+k*.021,.175,.49, .001, seg=1)
    box(x1-x0,.01,.012, MT['hitam'], (x0+x1)/2,.224,.49, .002)
    for x in (x0,x1): box(.036,.18,.045, W, x,.155,.49, .003); box(.044,.012,.053, A, x,.25,.49, .002)
for sx in (-1.105,1.105): box(.02,.13,1.3, W, sx,.13,-.17, .003)
box(2.23,.13,.02, W, 0,.13,-.83, .003)
mobil.mobil(.55,.081,.275,0,.098,KRJ,0x9c1510,'cat_mobil',res=.035)
orang.mini(ORG,'pulang',.17,.082,.30,.5,.098,{'namuhekam':0xd5d2ca,'cortu':0x3a4250,'short01':0x14100e,'shoes':0x2a2422,'eyebrow':0x14100e})
orang.mini(ORG,'tamu',-.2,.08,.62,PI-.2,.098,{'fisherm':0x3f6f74,'wool':0x26262b,'long01':0x14100e,'ballet':0x17130f,'eyebrow':0x14100e})
for x,z in ((-.62,.3),(-.45,.22)): box(.16,.02,.06, A, x,.078,z, .004)
for x in (-1.06,): cyl(.006,.008,.42, MT['hitam'], x,.28,.55, 12); box(.1,.01,.022, MT['hitam'], x+.05,.49,.55, .003); box(.06,.003,.016, MT['nyala'], x+.065,.484,.55, 0)
G[0] = 'veg_mini'; lf = pm('daun',0x3c6a26,.55,var=.6,scale=25,dark=0x1b3512); bk = pm('batang',0x4c3a2a,.9)
r = random.Random(1)
def free(x,z): return not (-.73<x<.28 and -.66<z<.1) and not (.24<x<.84 and -.6<z<.52) and not (-.3<x<-.1 and z>.05) and z<.49 and abs(x)<1.09 and z>-.82
quads([p for p in ((r.uniform(-1.1,1.1),.068,r.uniform(-.82,.49)) for _ in range(15000)) if free(p[0],p[2])], .022, lf, 2, blade=True)
def hedge(x,z,w,d,h,n): quads([(x+r.uniform(-w/2,w/2),.07+r.uniform(.2,1)*h,z+r.uniform(-d/2,d/2)) for _ in range(n)], .024, lf, 5)
hedge(-.5,.15,.32,.06,.07,350); hedge(.1,.15,.2,.06,.07,250); hedge(-.7,.42,.7,.05,.08,600); hedge(1.0,.3,.06,.35,.09,350)
for x,z,q in ((-.95,.18,.42),(-.95,-.5,.52),(.98,-.55,.48),(-.02,.33,.24)): tree(x,.065,z,q,lf,bk,int(q*100),2000,leafsize=.068)
CUR[0] = Matrix.Identity(4)
# ---------- cahaya ----------
ext = [area((2.4,5.4,5.2),(1.2,1.7,0),2.2,1.2,360,(1,.95,.9)), area((-6,3.4,6),(-1.5,1.6,0),.8,2.4,110,(.9,.94,1))]
for sx in (-1,1):
    ext += [spot((sx*4.12,2.55,.52),(sx*4.12,5,.40),55,95,1,.03,(1,.84,.68)), spot((sx*4.12,2.15,.52),(sx*4.12,0,.42),70,95,1,.03,(1,.84,.68))]
ext += [area((0,DH-.01,.34),(0,0,.02),DW,.03,26,(1,.07,.03))]
inn = [area((x,3.46,-3.6),(x,0,-3.6),.1,4.5,85,(.96,.98,1)) for x in (-2,2)]+[area((0,3.2,-2.6),(0,.9,-3.6),.5,.3,38,(1,.95,.88),1.6), area((-2.1,2.62,-6.33),(-2.1,0,-6.6),3.3,.03,7,(1,.1,.05)), area((1.15,2.1,-6.85),(1.15,1.9,-4),1.8,1,9,(.8,.88,1))]
jend = [area((x,.945+.35*.82,-3.5+.085*.82),(x*1.2,.945,-3.5+.6),.17,.14,.25,(1,.62,.3)) for x in (-.43,.08)]
def mode(which):
    for o in ext: o.hide_render = which == 'int'
    for o in inn+jend: o.hide_render = which == 'ext'
    for o in GROUPS['door']: o.hide_render = which == 'int'
    world((.012,.012,.014) if which == 'ext' else (.03,.03,.034), 1)
if cmd == 'preview':
    s.cycles.samples = 48
    mode('ext'); G[0]='x'; CUR[0] = xf((0,2.852,.5),(0,-.5,0),1.3); camera.build(); CUR[0] = Matrix.Identity(4)
    (argv[2:] == ['mini']) or shot(out+'/hero.png',(-.75,2.5,3.9),(0,2.72,.9)); (argv[2:] == ['mini']) or shot(out+'/wide.png',(1.4,1.9,10.6),(0,2.05,0)); mode('int'); (argv[2:] == ['mini']) or shot(out+'/inside.png',(-.5,1.85,.4),(0,1.5,-5)); shot(out+'/s0.png',(-1.9,2.75,-.15),(0,1.12,-3.45)); shot(out+'/s2.png',(.5,2.0,-1),(.12,1.2,-3.3)); sys.exit()
for g in list(GROUPS): join(g)
print('POLY', {g: len(o[0].data.polygons) for g, o in GROUPS.items()})
O = lambda *g: [GROUPS[x][0] for x in g]
KEYS = [((-.75,2.5,3.9),(0,2.72,.9)),((.9,1.9,4.9),(0,2.55,.8)),((1.4,1.9,10.6),(0,2.05,0)),((.9,1.75,8.6),(0,1.85,-1)),((-.5,1.85,.4),(0,1.5,-5)),((-1.9,2.75,-.15),(0,1.12,-3.45)),((.75,2,-.35),(.02,1.22,-3.5)),((.5,2,.3),(.12,1.42,-3.2)),((1.9,2.7,-.2),(0,1.12,-3.45)),((1.2,2.9,-.1),(0,1.12,-3.45)),((-1.4,1.8,7),(0,2.1,0)),((-.8,2.5,4),(0,2.7,.9))]
def path(a, b, st=4):
    r = []
    for (p,t),(p2,t2) in zip(KEYS[a:b-1], KEYS[a+1:b]):
        for i in range(st):
            f = i/st; P = Vector(p).lerp(Vector(p2),f); T = Vector(t).lerp(Vector(t2),f); r += [tuple(T+(P-T)*m) for m in (1,1.3,1.7)]
    return r
hide_unseen(O('ext','fas','door'), O('ext','door'), path(0,5,2)+path(9,12,2)); hide_unseen(O('int','mini'), O('int','mini'), [v for v in path(2,11) if v[1] < 3.6])
smart(O('ext','fas'), .0008); smart(O('int'), .0006); smart(O('mini'), .0008, boost=('cat_mobil','org_','mb_velg','mb_ban'), k=1.8); smart(O('door'), .0004, 80)
for g in ('veg_ext','veg_mini'): griduv(GROUPS[g][0])
q = float(argv[2]) if len(argv) > 2 else 1; S = lambda n: int(n*q)
mode('ext'); bake(O('ext','fas'), out+'/ext.npy', S(4096), 200, peak=.5); bake(O('door'), out+'/door.npy', S(4096), 128, peak=.7); bake(O('veg_ext'), out+'/veg_ext.npy', 256, 128, peak=.3)
mode('int'); bake(O('int'), out+'/int.npy', S(4096), 256, peak=.5); bake(O('mini'), out+'/mini.npy', S(4096), 256, peak=1.2); bake(O('veg_mini'), out+'/veg_mini.npy', 1024, 128, peak=.4)
drop_hidden(O('ext','fas','door','int','mini')); export([o[0] for o in GROUPS.values()], ROOT+'/assets/3d/garage.glb')
