"""Isi layar monitor kantor dan mesin kasir. Pakai: python layar.py <folder>"""
import sys, random
from PIL import Image, ImageDraw
R = random.Random(2); d0 = sys.argv[1]
for i in range(3):
    im = Image.new('RGBA', (960,540), (238,240,243,255)); d = ImageDraw.Draw(im); d.rectangle((0,0,960,34), fill=(38,42,50)); d.rectangle((0,34,150,540), fill=(222,225,230))
    for k in range(9): d.rounded_rectangle((16,56+k*44,16+R.randint(60,115),70+k*44), 4, fill=(150,156,166))
    if i == 0:
        for r in range(18):
            for c in range(7): d.rectangle((160+c*113,46+r*27,268+c*113,70+r*27), fill=(255,255,255) if r else (206,214,226)); d.rectangle((166+c*113,54+r*27,166+c*113+R.randint(20,88),61+r*27), fill=(96,104,118))
    elif i == 1:
        d.rounded_rectangle((170,54,940,300), 8, fill=(255,255,255)); y = 240; P = []
        for k in range(24): y += R.randint(-26,20); y = max(90,min(280,y)); P.append((190+k*32,y))
        d.line(P, fill=(196,40,32), width=5); [d.rounded_rectangle((170+k*262,318,415+k*262,520), 8, fill=(255,255,255)) for k in range(3)]; [d.rectangle((190+k*262+b*26,505-R.randint(20,150),208+k*262+b*26,505), fill=(70,96,140)) for k in range(3) for b in range(8)]
    else:
        d.rounded_rectangle((250,50,850,540), 4, fill=(255,255,255)); d.rectangle((300,80,620,98), fill=(40,44,52)); [d.rectangle((300,120+k*20,300+(500 if k%6 else 260)-R.randint(0,40),127+k*20), fill=(120,126,136)) for k in range(20)]
    im.save(f'{d0}/layar{i}.png')
im = Image.new('RGBA', (740,520), (24,28,36,255)); d = ImageDraw.Draw(im); d.rectangle((0,0,740,56), fill=(176,32,26)); [d.rounded_rectangle((20+c*110,76+r*106,118+c*110,168+r*106), 8, fill=[(60,86,130),(70,120,84),(170,120,40),(90,70,120)][(r+c)%4]) for r in range(4) for c in range(4)]; d.rectangle((474,76,720,500), fill=(240,241,243)); [d.rectangle((488,92+k*30,488+R.randint(80,150),102+k*30), fill=(90,96,106)) for k in range(10)]; d.rectangle((488,430,706,484), fill=(40,140,76)); im.save(d0+'/pos.png')
