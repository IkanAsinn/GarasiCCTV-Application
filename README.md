# GarasiCCTV-Application

Website Garasi CCTV: satu halaman statis berbahasa Indonesia dengan adegan 3D yang bergerak mengikuti scroll.

## Menjalankan

```
python -m http.server 8000
```

Lalu buka http://localhost:8000. Membuka `index.html` langsung dari folder tidak bisa memuat model 3D.

## Isi folder

- `index.html`, `css/site.css`, `js/site.js`: isi halaman, tampilan, dan formulir
- `js/scene.js`: adegan 3D (three.js r128)
- `assets/3d`: model dan cahaya hasil Blender
- `assets/img`: logo dan gambar contoh proyek
- `blender/`: skrip pembuat aset 3D

## Deploy

Setiap push ke `main` menjalankan `.github/workflows/deploy.yml`: image dibangun dan diuji, disimpan di `ghcr.io/ikanasinn/garasicctv-application`, lalu Dokploy menarik dan menjalankannya. Bisa juga dijalankan manual dari tab Actions.

Pengaturan sekali di awal:

- GitHub: variable `DOKPLOY_URL` (tanpa garis miring di akhir), secret `DOKPLOY_API_KEY`, dan package di GHCR dibuat Public
- Dokploy: domain aplikasi memakai port `80`. Provider Docker dan image-nya diatur otomatis oleh workflow

## Membuat ulang aset 3D

Butuh Blender 5.2 dan Python dengan numpy serta Pillow. `<out>` adalah folder sementara.

Aset luar yang dipakai, semuanya CC0 dan tidak disimpan di repo:

- Model, tekstur, dan langit dari https://polyhaven.com (nama aset tercantum di `blender/sites.py` dan `blender/garage.py`), disimpan sebagai `<ph>/<nama>/<nama>.blend`
- Add-on MPFB dari https://extensions.blender.org/add-ons/mpfb/ dan paket aset dari https://static.makehumancommunity.org untuk membuat orang: `hair01.zip`, `makehuman_system_assets.zip`, `pants01.zip`, `poses01.zip`, `shirts01.zip`, `shoes01.zip`, `skins01.zip`, `skins02.zip`, `suits01.zip`. Isi paket diekstrak ke folder `mpfb/data` milik add-on

Atur `ASET_PH=<ph>`, `ORANG=<orang>`, dan `KERJA=<kerja>` sebelum menjalankan `garage.py` dan `sites.py`.

```
python blender/label.py <kerja>/label.png
python blender/layar.py <kerja>
python blender/mobil.py <kerja>
blender -b -P blender/orang.py -- <orang> semua
blender -b --factory-startup -P blender/camera.py -- <out>
blender -b --factory-startup -P blender/garage.py -- <out> bake 1
blender -b --factory-startup -P blender/sites.py -- <out> rumah 160 01
python blender/tekstur.py <out>
```
