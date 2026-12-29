/* Isi halaman, menu, monitor proyek, dan formulir. Tetap jalan walau 3D gagal dimuat. */
const $=i=>document.getElementById(i);
/* ---------- layar muat ----------
   Tiap bagian diberi bobot sesuai ukuran unduhannya. Bagian yang gagal tetap dihitung selesai supaya halaman selalu terbuka. */
const PART={halaman:6,gambar:11,garasi:60,kamera:7,tekstur:12,siap:4},got={},html=document.documentElement,behind=[...document.querySelectorAll('header,main,footer')];
let idle;
function reveal(){clearTimeout(idle);html.classList.remove('loading');behind.forEach(e=>e.inert=false)}
function progress(k,f){
 if(!html.classList.contains('loading')||f<=(got[k]||0))return;got[k]=Math.min(1,f);
 const n=Object.keys(PART).reduce((a,k)=>a+PART[k]*(got[k]||0),0),v=Math.floor(n+.001);
 $('bar').firstElementChild.style.transform=`scaleX(${n/100})`;$('bar').setAttribute('aria-valuenow',v);$('pct').textContent=v+'%';
 clearTimeout(idle);v>=100?setTimeout(reveal,250):idle=setTimeout(reveal,15000)}
const skip3d=()=>['garasi','kamera','tekstur','siap'].forEach(k=>progress(k,1));
if(html.classList.contains('loading')){behind.forEach(e=>e.inert=true);idle=setTimeout(reveal,15000);setTimeout(()=>$('skip').classList.add('on'),8000)}
$('skip').onclick=reveal;
const opened=()=>{progress('halaman',1);if(!window.scene3d)skip3d()};
document.readyState==='complete'?opened():addEventListener('load',opened);
const PROJ=[
 {f:'rumah',n:'Rumah tinggal',d:'Siapa yang datang, paket yang sampai, dan motor di carport kelihatan dari HP.',l:[['Kamera','4 titik'],['Area','Luar ruangan'],['Perekam','NVR 4 kanal'],['Akses','HP keluarga']],c:['Carport','Pagar depan']},
 {f:'toko',n:'Minimarket',d:'Kasir dan lorong rak kelihatan bersamaan, jadi lebih gampang dicek kalau ada barang yang selisih.',l:[['Kamera','6 titik'],['Area','Dalam ruangan'],['Perekam','NVR 8 kanal'],['Akses','Pemilik toko']],c:['Lorong rak','Kasir']},
 {f:'gudang',n:'Gudang',d:'Barang bisa kamu ikuti dari pintu bongkar sampai masuk rak.',l:[['Kamera','12 titik'],['Area','Rak dan bongkar muat'],['Perekam','NVR 16 kanal'],['Akses','Kepala gudang']],c:['Jalur rak','Area bongkar']},
 {f:'kantor',n:'Kantor',d:'Pintu masuk dan ruang kerja terjaga, tanpa bikin karyawan merasa diawasi terus.',l:[['Kamera','8 titik'],['Area','Lobi dan ruang kerja'],['Perekam','NVR 8 kanal'],['Akses','Admin kantor']],c:['Ruang kerja','Pintu masuk']}];
const src=(p,c)=>`assets/img/proyek/${PROJ[p].f}-${c}.jpg`,shots={};
const shotOf=(p,c)=>shots[p+'-'+c]||(shots[p+'-'+c]=Object.assign(new Image,{src:src(p,c)}));
let cur=0,cam=0;
{let n=0;const all=PROJ.flatMap((p,i)=>p.c.map((_,c)=>shotOf(i,c)));all.forEach(im=>im.decode().catch(()=>{}).then(()=>progress('gambar',++n/all.length)))}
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
const dots=fx.createPattern(grain,'repeat');
const calm=matchMedia('(prefers-reduced-motion: reduce)');
function feed(t){
 const im=shotOf(cur,cam),w=1120,h=630;if(!im.complete||!im.naturalWidth)return;
 const z=.9,u=im.naturalWidth*(1-z)*(.5+.5*Math.sin(t*.22)),v=im.naturalHeight*(1-z)*(.5+.3*Math.sin(t*.15+1));
 fx.drawImage(im,u,v,im.naturalWidth*z,im.naturalHeight*z,0,0,w,h);
 const o=calm.matches?0:Math.random()*256|0,q=calm.matches?0:Math.random()*256|0;fx.save();fx.translate(-o,-q);fx.fillStyle=dots;fx.fillRect(o,q,w,h);fx.restore()}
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
/* mode terang dan gelap */
const label=()=>{const d=html.classList.contains('gelap');$('tema').setAttribute('aria-pressed',d);$('tema').title=d?'Mode terang':'Mode gelap'};label();
$('tema').onclick=()=>{
 const swap=()=>{const d=html.classList.toggle('gelap');try{localStorage.tema=d?'gelap':'terang'}catch{}label()};
 if(calm.matches)return swap();
 if(!document.startViewTransition){html.classList.add('ganti');swap();setTimeout(()=>html.classList.remove('ganti'),450);return}
 const b=$('tema').getBoundingClientRect(),x=b.left+b.width/2,y=b.top+b.height/2,r=Math.hypot(Math.max(x,innerWidth-x),Math.max(y,innerHeight-y));
 document.startViewTransition(swap).ready.then(()=>html.animate({clipPath:[`circle(0 at ${x}px ${y}px)`,`circle(${r}px at ${x}px ${y}px)`]},{duration:650,easing:'cubic-bezier(.4,0,.2,1)',pseudoElement:'::view-transition-new(root)'})).catch(()=>{})};
$('form').onsubmit=e=>{e.preventDefault();const v=i=>$(i).value.trim();
 $('msg').textContent=`Halo Garasi CCTV, saya ${v('nama')} di ${v('lokasi')}. Saya ingin survei CCTV untuk ${v('jenis').toLowerCase()}.`+(v('pesan')?`\nArea yang ingin dipantau: ${v('pesan')}`:'');
 $('wa').href='https://wa.me/6285110519799?text='+encodeURIComponent($('msg').textContent);
 $('out').hidden=false;$('stat').textContent='Pesan baru terkirim setelah kamu menekan kirim di WhatsApp.';$('msg').focus()};
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText($('msg').textContent);$('stat').textContent='Pesan tersalin. Tempel di WhatsApp untuk mengirim.'}catch{getSelection().selectAllChildren($('msg'));$('stat').textContent='Teks sudah dipilih. Tekan Ctrl+C untuk menyalin.'}};
document.documentElement.classList.add('js');
const seen=new IntersectionObserver(es=>es.forEach(e=>e.isIntersecting&&e.target.classList.add('seen')),{rootMargin:'0px 0px -8% 0px'});
document.querySelectorAll('.rise').forEach(e=>seen.observe(e));
const secs=[...document.querySelectorAll('main>section')];
let here='',due=0;
const mark=()=>{due=0;let id='beranda';for(const s of secs)if(s.getBoundingClientRect().top<innerHeight*.45)id=s.id;if(id===here)return;here=id;document.querySelectorAll('nav a').forEach(a=>a.hash==='#'+id?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'))};
addEventListener('scroll',()=>{due||(due=requestAnimationFrame(mark))},{passive:true});mark();
