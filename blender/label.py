"""Atlas 8x8 label kemasan fiktif untuk rak minimarket. Pakai: python label.py <berkas.png>"""
import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = random.Random(4); C = 256; S = Image.new('RGB', (C*8, C*8)); K = 'KOPI TEH SUSU MIE SABUN ROTI BISKUIT KERIPIK GULA GARAM SARDEN SIRUP SAMPO PASTA KECAP SAOS SEREAL COKELAT WAFER MADU TEPUNG MINYAK KACANG PERMEN'.split()
PAL = [(178,32,26),(228,225,218),(28,29,32),(217,160,44),(47,107,60),(35,90,148),(198,90,34),(123,58,107),(232,217,176),(240,240,236),(24,120,130),(206,60,90),(90,50,30),(250,205,60)]
def font(n, z): return ImageFont.truetype(n, z)
for i in range(64):
    a, b, c = R.sample(PAL, 3); im = Image.new('RGB', (C, C), a); d = ImageDraw.Draw(im); t = i % 6; w = K[(i*5+i//8) % len(K)]
    if t == 0: d.rectangle((0,C*.30,C,C*.62), fill=b); d.ellipse((C*.3,C*.62,C*.7,C*.95), fill=c)
    elif t == 1: d.polygon([(0,C*.55),(C,C*.3),(C,C),(0,C)], fill=b); d.ellipse((C*.45,C*.55,C*.95,C*.98), fill=c)
    elif t == 2: d.ellipse((C*.08,C*.12,C*.92,C*.72), fill=b); d.rectangle((0,C*.82,C,C*.9), fill=c)
    elif t == 3: [d.rectangle((k*C/8,C*.7,k*C/8+C/16,C), fill=c) for k in range(8)]; d.rounded_rectangle((C*.08,C*.14,C*.92,C*.6), 18, fill=b)
    elif t == 4: d.rectangle((0,0,C,C*.16), fill=c); d.pieslice((-C*.3,C*.5,C*1.3,C*1.7), 180, 360, fill=b)
    else: d.rectangle((C*.12,0,C*.88,C), fill=b); [d.ellipse((C*.2+k*46,C*.66,C*.2+k*46+40,C*.66+40), fill=c) for k in range(4)]
    lum = lambda q: .3*q[0]+.6*q[1]+.1*q[2]; back = a if t == 4 else b; ink = max((q for q in PAL), key=lambda q: abs(lum(q)-lum(back))+(20 if q == c else 0)); z = 74
    f = font('ariblk.ttf' if i % 3 else 'impact.ttf', z)
    while d.textlength(w, font=f) > C*.74: z -= 4; f = font('ariblk.ttf' if i % 3 else 'impact.ttf', z)
    y = C*{0:.46,1:.2,2:.42,3:.37,4:.33,5:.4}[t]; 
    if t in (1,4): ink = max(PAL, key=lambda q: abs(lum(q)-lum(a)))
    d.text((C/2,y), w, font=f, fill=ink, anchor='mm'); s = font('arial.ttf', 17); d.text((C/2,y+z*.62), R.choice(['Rasa asli','Pilihan keluarga','Kualitas terbaik','Lebih hemat']), font=s, fill=ink, anchor='mm'); d.text((C*.88,C*.95), R.choice(['85 g','250 ml','500 g','1 kg','60 g']), font=s, fill=max(PAL, key=lambda q: abs(lum(q)-lum(im.getpixel((int(C*.86),int(C*.95)))))), anchor='mm')
    S.paste(im, (i%8*C, i//8*C))
S.save(sys.argv[1])
