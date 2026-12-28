"""Ubah hasil bake (.npy) menjadi WebP. Pakai: python blender/tekstur.py <folder-bake>"""
import sys, os, numpy as np
from PIL import Image
src = sys.argv[1]; dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', '3d')
for n, q in dict(ext=82, door=80, int=82, mini=84, veg_ext=85, veg_mini=85, cam_ao=80).items():
    im = Image.fromarray(np.load(f'{src}/{n}.npy')); im.save(f'{dst}/{n}.webp', quality=q, method=6)
    if im.width >= 4096: im.resize((2048, 2048), Image.LANCZOS).save(f'{dst}/{n}-2k.webp', quality=q, method=6)
for f in sorted(os.listdir(dst)): print(f, os.path.getsize(f'{dst}/{f}')//1024, 'KB')
