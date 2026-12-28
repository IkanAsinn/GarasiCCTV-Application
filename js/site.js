/* Isi halaman, menu, monitor proyek, dan formulir. Tetap jalan walau 3D gagal dimuat. */
const $=i=>document.getElementById(i);
const STEPS=[
 ['Survei','Titik yang tepat dulu, baru alatnya','Kami datang, melihat pintu masuk, area gelap, dan sudut yang tertutup. Kamu menerima rencana titik kamera sebelum memutuskan apa pun.',['Pemetaan sudut buta','Kamera yang sesuai untuk dalam atau luar ruangan','Perkiraan lama rekaman tersimpan']],
 ['Pemasangan','Terpasang kokoh, kabel tertata rapi','Kamera, perekam, jaringan, dan daya dipasang sebagai satu sistem. Kabelnya mengikuti garis bangunan supaya tempatmu tetap enak dilihat.',['Kamera IP atau analog','Perekam NVR atau DVR','Penataan jaringan dan daya']],
 ['Pantau dari HP','Semua kamera ada di genggamanmu','Sedang di kantor, di jalan, atau di luar kota, kamu tetap bisa mengecek. Akses juga bisa dibagi ke keluarga atau karyawan.',['Siaran langsung kapan saja','Putar ulang sesuai jam yang dicari','Akses terpisah untuk tiap orang']],
 ['Perawatan','Satu kamera mati, segera kami tangani','Kamera baru terasa penting saat rekamannya dibutuhkan. Kami memeriksa sistem baru maupun lama supaya siap di saat itu.',['Cek kamera, rekaman, dan hard disk','Perbaikan sistem yang sudah ada','Tambah atau pindah titik kamera']]];
const tick='<svg viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 11.5 4.5 4.5L18 6.5"/></svg>';
$('steps').innerHTML=STEPS.map(([k,t,p,l],i)=>`<article data-stop="s${i}"><div class="in rise"><p class="kind">${k}</p><h2>${t}</h2><p>${p}</p><ul class="ticks">${l.map(x=>`<li>${tick}<span>${x}</span></li>`).join('')}</ul></div></article>`).join('');
const PROJ=[
 {f:'rumah',n:'Rumah tinggal',d:'Tamu, paket, dan kendaraan terlihat sejak dari pagar sampai pintu depan.',l:[['Kamera','4 titik'],['Area','Luar ruangan'],['Perekam','NVR 4 kanal'],['Akses','HP keluarga']],c:['Carport','Pagar depan']},
 {f:'toko',n:'Minimarket',d:'Kasir dan lorong rak terpantau bersamaan, jadi selisih stok lebih mudah ditelusuri.',l:[['Kamera','6 titik'],['Area','Dalam ruangan'],['Perekam','NVR 8 kanal'],['Akses','Pemilik toko']],c:['Lorong rak','Kasir']},
 {f:'gudang',n:'Gudang',d:'Kamera tinggi mengikuti perjalanan barang dari pintu bongkar sampai rak.',l:[['Kamera','12 titik'],['Area','Rak dan bongkar muat'],['Perekam','NVR 16 kanal'],['Akses','Kepala gudang']],c:['Jalur rak','Area bongkar']},
 {f:'kantor',n:'Kantor',d:'Pintu masuk dan ruang kerja terjaga tanpa membuat karyawan merasa diintai.',l:[['Kamera','8 titik'],['Area','Lobi dan ruang kerja'],['Perekam','NVR 8 kanal'],['Akses','Admin kantor']],c:['Ruang kerja','Pintu masuk']}];
const src=(p,c)=>`assets/img/proyek/${PROJ[p].f}-${c}.jpg`,shots={};
const shotOf=(p,c)=>shots[p+'-'+c]||(shots[p+'-'+c]=Object.assign(new Image,{src:src(p,c)}));
let cur=0,cam=0;
$('thumbs').innerHTML=PROJ.map((p,i)=>`<button id="th${i}"><img src="${src(i,0)}" width="1280" height="720" alt="" loading="lazy">${p.n}</button>`).join('');
function show(){
 const p=PROJ[cur];$('pt').textContent=p.n;$('pd').textContent=p.d;$('camname').textContent=p.c[cam];
 $('pl').innerHTML=p.l.map(([a,b])=>`<div><dt>${a}</dt><dd>${b}</dd></div>`).join('');
 $('cams').innerHTML=p.c.map((c,i)=>`<button data-c="${i}" aria-pressed="${i===cam}">${c}</button>`).join('');
 PROJ.forEach((_,i)=>$('th'+i).setAttribute('aria-pressed',i===cur));
 const im=shotOf(cur,cam);im.complete?feed(0):im.onload=()=>feed(0)}
/* monitor: gambar bergeser pelan seperti kamera PTZ, ditambah bintik sensor */
const fx=$('feed').getContext('2d'),grain=document.createElement('canvas');grain.width=grain.height=256;
{const g=grain.getContext('2d'),d=g.createImageData(256,256);for(let i=0;i<d.data.length;i+=4){d.data[i]=d.data[i+1]=d.data[i+2]=Math.random()*255;d.data[i+3]=20}g.putImageData(d,0,0)}
const calm=matchMedia('(prefers-reduced-motion: reduce)');
function feed(t){
 const im=shotOf(cur,cam),w=1120,h=630;if(!im.complete||!im.naturalWidth)return;
 const z=.9,u=im.naturalWidth*(1-z)*(.5+.5*Math.sin(t*.22)),v=im.naturalHeight*(1-z)*(.5+.3*Math.sin(t*.15+1));
 fx.drawImage(im,u,v,im.naturalWidth*z,im.naturalHeight*z,0,0,w,h);
 const o=calm.matches?0:Math.random()*256|0,q=calm.matches?0:Math.random()*256|0;fx.save();fx.translate(-o,-q);fx.fillStyle=fx.createPattern(grain,'repeat');fx.fillRect(o,q,w,h);fx.restore()}
let feedOn=false,last=0;new IntersectionObserver(e=>feedOn=e[0].isIntersecting).observe($('feed'));
const loop=t=>{requestAnimationFrame(loop);if(feedOn&&!calm.matches&&t-last>40){last=t;feed(t/1000)}};requestAnimationFrame(loop);
PROJ.forEach((_,i)=>$('th'+i).onclick=()=>{cur=i;cam=0;show()});
$('cams').onclick=e=>{const b=e.target.closest('button');if(!b)return;cam=+b.dataset.c;show();$('cams').children[cam].focus()};
show();
const clock=()=>{const d=new Date,z=n=>String(n).padStart(2,'0');$('clock').textContent=`${z(d.getDate())}/${z(d.getMonth()+1)}/${d.getFullYear()} ${z(d.getHours())}:${z(d.getMinutes())}:${z(d.getSeconds())}`};clock();setInterval(clock,1000);
const setMenu=o=>{$('nav').classList.toggle('open',o);$('menu').setAttribute('aria-expanded',o);$('menu').setAttribute('aria-label',o?'Tutup menu':'Buka menu')};
$('menu').onclick=()=>setMenu(!$('nav').classList.contains('open'));
$('nav').onclick=()=>setMenu(false);
addEventListener('keydown',e=>{if(e.key==='Escape'&&$('nav').classList.contains('open')){setMenu(false);$('menu').focus()}});
$('form').onsubmit=e=>{e.preventDefault();const v=i=>$(i).value.trim();
 $('msg').textContent=`Halo Garasi CCTV, saya ${v('nama')} di ${v('lokasi')}. Saya ingin survei CCTV untuk ${v('jenis').toLowerCase()}.`+(v('pesan')?`\nArea yang ingin dipantau: ${v('pesan')}`:'');
 $('wa').href='https://wa.me/6285110519799?text='+encodeURIComponent($('msg').textContent);
 $('out').hidden=false;$('stat').textContent='Pesan baru terkirim setelah kamu menekan kirim di WhatsApp.';$('msg').focus()};
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText($('msg').textContent);$('stat').textContent='Pesan tersalin. Tempel di WhatsApp untuk mengirim.'}catch{getSelection().selectAllChildren($('msg'));$('stat').textContent='Teks sudah dipilih. Tekan Ctrl+C untuk menyalin.'}};
document.documentElement.classList.add('js');
const seen=new IntersectionObserver(es=>es.forEach(e=>e.isIntersecting&&e.target.classList.add('seen')),{rootMargin:'0px 0px -8% 0px'});
document.querySelectorAll('.rise').forEach(e=>seen.observe(e));
const secs=[...document.querySelectorAll('main>section')];
const mark=()=>{let id='beranda';for(const s of secs)if(s.getBoundingClientRect().top<innerHeight*.45)id=s.id;document.querySelectorAll('nav a').forEach(a=>a.hash==='#'+id?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'))};
addEventListener('scroll',mark,{passive:true});mark();
