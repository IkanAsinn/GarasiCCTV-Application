/* Adegan 3D. Model dan cahaya dibuat di Blender (folder blender/), di sini hanya dimuat dan digerakkan oleh scroll.
   Dua adegan digambar bertumpuk: `room` memakai cahaya yang sudah di-bake, `live` berisi benda bergerak dengan lampu realtime. */
if(window.THREE&&THREE.GLTFLoader)(async()=>{
window.scene3d=true;
/* jarak antar frame layar ini (6,9 ms di 144 Hz, 16,7 ms di 60 Hz), diukur selagi aset diunduh */
const beats=[];{let p=0;const f=t=>{if(p)beats.push(t-p);p=t;if(beats.length<60)requestAnimationFrame(f)};requestAnimationFrame(f)}
const T=THREE,RED=0xff3a2c;
const setHex=T.Color.prototype.setHex;T.Color.prototype.setHex=function(h){return setHex.call(this,h).convertSRGBToLinear()};
const mq=matchMedia('(prefers-reduced-motion: reduce)'),small=Math.min(innerWidth,screen.width)<=860;
const R=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
R.outputEncoding=T.sRGBEncoding;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.25;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.autoClear=false;R.setClearColor(0x09090a);
const room=new T.Scene,live=new T.Scene,view=new T.PerspectiveCamera(35,1,.05,60);

/* ---------- muat ---------- */
const A='assets/3d/',gl=new T.GLTFLoader,tl=new T.TextureLoader,big=!small&&R.capabilities.maxTextureSize>=4096;
const img=(n,enc=T.sRGBEncoding)=>tl.loadAsync(A+n+'.webp').then(t=>{t.flipY=false;t.encoding=enc;t.anisotropy=8;progress('tekstur',++nTex/7);return t});
let nTex=0;
/* ukuran file ditulis di sini karena server mengirimnya terkompresi, jadi totalnya tidak diketahui browser */
const glb=(n,part,size)=>gl.loadAsync(A+n,e=>progress(part,Math.min(.99,e.loaded/size))).then(g=>{progress(part,1);return g});
const NAMES=['ext','door','int','mini'];
const [garage,camGlb,ao,vegE,vegM,...maps]=await Promise.all([glb('garage.glb','garasi',6.57e6),glb('camera.glb','kamera',7.2e5),img('cam_ao',T.LinearEncoding),img('veg_ext'),img('veg_mini'),...NAMES.map(n=>img(n+(big?'':'-2k')))]);
const LM={ext:[maps[0],.5],fas:[maps[0],.5],door:[maps[1],.7],int:[maps[2],.5],mini:[maps[3],1.2],veg_ext:[vegE,.55],veg_mini:[vegM,.75]};

/* ---------- bagian yang cahayanya di-bake ---------- */
const EMIT={emit_merah:[1,.035,.02],emit_dinding:[7,5.4,3.8],emit_tabung:[5,5.2,5.6],emit_hijau:[.3,2.2,.7],emit_led:[4,.35,.2],emit_jendela:[2.6,1.35,.55]};
/* hanya pantulan yang diambil dari lingkungan; cahaya baur sudah ada di tekstur, bagian gelap juga memantul lebih sedikit */
const patch=s=>{s.fragmentShader=s.fragmentShader.replace('#include <lights_fragment_maps>',T.ShaderChunk.lights_fragment_maps.replace(/iblIrradiance \+=[^;]+;/,'')+'\n#ifdef USE_LIGHTMAP\nradiance *= smoothstep(.0,.05,dot(lightMapTexelToLinear(texture2D(lightMap,vUv2)).rgb,vec3(.34)))*.85+.15;\n#endif')};
const baked={ext:[],int:[]},part={},cache={};
const uv2=g=>{if(g.attributes.uv&&!g.attributes.uv2)g.setAttribute('uv2',g.attributes.uv)};
for(const o of [...garage.scene.children]){
 const g=part[o.name]=o,[map,k]=LM[o.name]||[],side=/ext|fas|door/.test(o.name)?'ext':'int';
 o.traverse(m=>{if(!m.isMesh)return;const s=m.material,n=s.name;uv2(m.geometry);m.matrixAutoUpdate=false;
  if(o.name==='emit_tv')return;
  m.material=cache[o.name+n]||(cache[o.name+n]=EMIT[n]?new T.MeshBasicMaterial({color:new T.Color().fromArray(EMIT[n]),toneMapped:n!=='emit_merah'}):(()=>{const q=new T.MeshStandardMaterial({color:0xffffff,roughness:s.roughness,metalness:0,lightMap:map,lightMapIntensity:k,side:/veg|door/.test(o.name)?T.DoubleSide:T.FrontSide});q.onBeforeCompile=patch;q.customProgramCacheKey=()=>'baked';baked[side].push(q);return q})());});
 room.add(g)}
const {fas,door}=part;
const back=new T.Mesh(new T.PlaneGeometry(6.98,5.6),new T.MeshBasicMaterial({color:0x050202,side:T.DoubleSide}));back.position.set(0,2.8,-.155);door.add(back);

/* papan nama: logo asli dengan huruf putih */
const lt=await tl.loadAsync('assets/img/logo-putih.png');lt.encoding=T.sRGBEncoding;lt.anisotropy=8;
const sign=new T.Mesh(new T.PlaneGeometry(2.75,2.75*166/1008),new T.MeshBasicMaterial({map:lt,transparent:true,toneMapped:false}));sign.position.set(0,3.63,.866);fas.add(sign);
const soft=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d'),r=g.createRadialGradient(64,64,0,64,64,64);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.25,'rgba(255,255,255,.35)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,128,128);return new T.CanvasTexture(c)})();
const glow=(p,x,y,z,w,h,c,o)=>{const s=new T.Sprite(new T.SpriteMaterial({map:soft,color:c,opacity:o,transparent:true,blending:T.AdditiveBlending,depthWrite:false}));s.position.set(x,y,z);s.scale.set(w,h,1);p.add(s);return s};
glow(fas,0,3.31,.5,9,.55,RED,.28);for(const x of [-4.12,4.12]){glow(room,x,2.55,.55,.9,.9,0xffb37a,.3);glow(room,x,2.15,.55,.9,.9,0xffb37a,.3)}

/* gambar proyek tampil juga di tv garasi dan di layar HP */
const tex=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.anisotropy=8;t.paint=()=>{f(c.getContext('2d'),w,h);t.needsUpdate=true};t.paint();return t};
const pic=(g,i,c,x,y,w,h)=>{const m=shotOf(i,c);if(m.complete&&m.naturalWidth){const a=w/h,b=m.naturalWidth/m.naturalHeight,sw=a>b?m.naturalWidth:m.naturalHeight*a,sh=a>b?m.naturalWidth/a:m.naturalHeight;g.drawImage(m,(m.naturalWidth-sw)/2,(m.naturalHeight-sh)/2,sw,sh,x,y,w,h)}else{g.fillStyle='#1b1b1e';g.fillRect(x,y,w,h)}};
const F='Archivo,Arial,sans-serif',rr=(g,x,y,w,h,r)=>{g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath()};
const tvT=tex(1024,576,(g,w,h)=>{g.fillStyle='#000';g.fillRect(0,0,w,h);for(let i=0;i<4;i++)pic(g,i,0,(i%2)*515,(i>>1)*291,509,285)});tvT.flipY=false;
part.emit_tv.traverse(m=>{if(m.isMesh)m.material=new T.MeshBasicMaterial({map:tvT,color:new T.Color(.85,.85,.85)})});
const phT=tex(640,1334,(g,w,h)=>{g.fillStyle='#0d0d0f';g.fillRect(0,0,w,h);g.fillStyle='#fff';g.font=`600 26px ${F}`;g.fillText('19.42',44,56);g.fillRect(552,38,44,20);
 g.font=`720 50px ${F}`;g.fillText('Kamera saya',40,148);g.fillStyle='#b9b7b5';g.font=`450 28px ${F}`;g.fillText('4 kamera aktif',40,192);
 for(let i=0;i<4;i++){const y=226+i*246;g.save();rr(g,32,y,576,228,20);g.clip();pic(g,i,0,32,y,576,228);const d=g.createLinearGradient(0,y+120,0,y+228);d.addColorStop(0,'rgba(0,0,0,0)');d.addColorStop(1,'rgba(0,0,0,.85)');g.fillStyle=d;g.fillRect(32,y,576,228);g.restore();g.fillStyle='#fff';g.font=`650 30px ${F}`;g.fillText(PROJ[i].n,56,y+204);g.fillStyle='#ff3b2e';g.beginPath();g.arc(576,y+194,9,0,7);g.fill()}
 g.fillStyle='#c8231d';rr(g,32,1218,576,76,20);g.fill();g.fillStyle='#fff';g.font=`650 30px ${F}`;g.textAlign='center';g.fillText('Putar ulang rekaman',320,1267);g.textAlign='left'});
const repaint=()=>{tvT.paint();phT.paint();poke()};
PROJ.forEach((_,i)=>shotOf(i,0).addEventListener('load',repaint));

/* ---------- pantulan: dipotret dari dalam adegan yang sudah jadi ---------- */
let envE,envI;
{const pm=new T.PMREMGenerator(R),tm=R.toneMapping;R.toneMapping=T.NoToneMapping;
 const cap=(pos,extra)=>{const rt=new T.WebGLCubeRenderTarget(256,{type:T.HalfFloatType,format:T.RGBAFormat}),c=new T.CubeCamera(.05,40,rt);c.position.set(...pos);const add=extra.map(([w,h,x,y,z,col])=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color().fromArray(col),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(...pos);room.add(m);return m});c.update(R,room);add.forEach(m=>room.remove(m));const e=pm.fromCubemap(rt.texture).texture;rt.dispose();return e};
 envE=cap([0,2.3,1.6],[[1.5,1.1,-2.6,1.9,4.2,[4.5,4.4,4.6]],[2.6,1.3,2.6,5.2,5.2,[9,8.6,8]],[.5,2.8,-4.4,2.7,3.2,[5,5.1,5.4]],[1.6,.35,.6,1.4,5.5,[2,2,2.1]]]);door.visible=false;envI=cap([0,1.75,-2.6],[]);door.visible=true;R.toneMapping=tm;pm.dispose()}
baked.ext.forEach(m=>{m.envMap=envE;m.envMapIntensity=m.side===T.DoubleSide?.95:.55});baked.int.forEach(m=>{m.envMap=envI;m.envMapIntensity=.75});
/* permukaan kasar nyaris tidak memantul, jadi pantulannya tidak perlu dihitung */
for(const m of [...baked.ext,...baked.int])if(m.roughness>.6)m.envMap=null;

/* ---------- lampu untuk benda bergerak ---------- */
const key=new T.DirectionalLight(0xfff4ea,1.25);key.position.set(2.5,5.6,5.4);key.target.position.set(0,2.5,.6);key.castShadow=true;key.shadow.mapSize.set(512,512);key.shadow.radius=5;key.shadow.bias=-.0006;key.shadow.normalBias=.006;Object.assign(key.shadow.camera,{left:-1.5,right:1.5,top:1.5,bottom:-1.5,near:1,far:12});live.add(key,key.target);
const rim=new T.PointLight(0xff2a1a,1.5,3.2,2);rim.position.set(.7,3.0,.05);live.add(rim);const fill=new T.DirectionalLight(0xdfe8ff,.22);fill.position.set(-5,2.6,4);live.add(fill);

/* ---------- kamera ---------- */
const bump=tex(256,256,(g,w,h)=>{const d=g.createImageData(w,h);for(let i=0;i<d.data.length;i+=4){d.data[i]=d.data[i+1]=d.data[i+2]=110+Math.random()*60;d.data[i+3]=255}g.putImageData(d,0,0)});bump.wrapS=bump.wrapT=T.RepeatWrapping;bump.repeat.set(7,7);bump.encoding=T.LinearEncoding;
const camMats=(env,shadow)=>{const P=(c,r,m,o)=>new T.MeshPhysicalMaterial({color:c,roughness:r,metalness:m,envMap:env,side:T.DoubleSide,...(shadow&&r>.1?{aoMap:ao,aoMapIntensity:.9}:{}),...o});return{
 shell:P(0xe4e4e1,.36,0,{clearcoat:.3,clearcoatRoughness:.3,...(shadow?{bumpMap:bump,bumpScale:.00025}:{})}),dark:P(0x0c0c0e,.32,0),metal:P(0xc4c6c9,.26,1),rubber:P(0x111112,.8,0),iris:P(0x3a3b44,.28,.9),pane:P(0x020203,.05,0),
 ir:P(0x4a0d0d,.18,0,{emissive:new T.Color(1,.03,.02),emissiveIntensity:.4}),wled:P(0xe8d9a0,.35,0),lens:P(0x7a63d8,.05,.9,{clearcoat:1,clearcoatRoughness:.02,envMapIntensity:2.4}),
 glass:new T.MeshStandardMaterial({color:0x000000,roughness:.03,metalness:0,envMap:env,envMapIntensity:.8,transparent:true,blending:T.AdditiveBlending,depthWrite:false})}};
/* lensa hampir datar di balik kaca, jadi normalnya dibuat cembung supaya pantulannya melengkung seperti kaca asli */
camGlb.scene.traverse(m=>{if(!m.isMesh||m.material.name!=='lens')return;const p=m.geometry.attributes.position,n=m.geometry.attributes.normal;for(let i=0;i<p.count;i++){const x=p.getX(i)/.0385,y=(p.getY(i)-.036)/.0385,l=Math.hypot(x,y,.55);n.setXYZ(i,-x/l,-y/l,-.55/l)}});
function bullet(M,sh){
 const root=new T.Group,yaw=new T.Group,head=new T.Group;root.add(yaw);yaw.add(head);
 for(const [n,p] of [['base',root],['yaw',yaw],['head',head]]){const o=camGlb.scene.getObjectByName(n).clone();o.traverse(m=>{if(m.isMesh){uv2(m.geometry);const k=m.material.name;m.material=M[k]||M.shell;m.castShadow=sh&&k!=='glass';m.receiveShadow=sh&&k!=='glass'}});p.add(o)}
 return{root,yaw,head}}
const HM=camMats(envE,true),hero=bullet(HM,true);hero.root.scale.setScalar(1.3);hero.root.position.set(0,2.852,.5);live.add(hero.root);
const irs=[-.06,.06].map(x=>glow(hero.head,x,-.083,.685,.075,.075,RED,.5));
const arm=new T.Mesh(new T.CylinderGeometry(.06,.06,.6,40).rotateX(Math.PI/2),HM.shell);arm.position.set(0,3.26,.2);live.add(arm);
const shade=new T.Mesh(new T.PlaneGeometry(4,4),new T.ShadowMaterial({opacity:.62,color:0x140000}));shade.position.set(-.2,2.2,-.068);shade.receiveShadow=true;live.add(shade);

/* ---------- miniatur: kamera kecil, area pandang, kabel, HP ---------- */
const D=new T.Group;D.position.set(0,.945,-3.5);D.scale.setScalar(.82);live.add(D);
const MM=camMats(envI,false),NV=new T.Vector3(.2,.2,.125),std=(c,r,m)=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m,envMap:envI});
const nvr=new T.Mesh(new T.BoxGeometry(.075,.1,.04),std(0x1b1b1e,.4,.2));nvr.position.copy(NV);D.add(nvr);const nled=glow(D,NV.x+.02,NV.y+.03,NV.z+.024,.05,.05,0x4dff88,1);
const cableM=std(0xd8241d,.35,0);
const minis=[[.54,.36,.1,0,.46],[-.745,.458,.13,-.75,.6],[.85,.36,-.2,1.5,.32],[-.745,.458,-.68,-1.75,.46]].map(([x,y,z,r,len],i)=>{
 const g=new T.Group;g.position.set(x,y,z);D.add(g);const turn=new T.Group;turn.rotation.y=r;g.add(turn);
 const b=bullet(MM,false);b.root.scale.setScalar(.2);b.head.rotation.x=.45;turn.add(b.root);
 const h=y-.082,n=.17,f=n+len,a=.1,c=.1+len*.46,geo=new T.BufferGeometry;geo.setAttribute('position',new T.Float32BufferAttribute([0,-.05,.125, -a,-h,n, a,-h,n, c,-h,f, -c,-h,f],3));geo.setIndex([0,1,2,0,2,3,0,3,4,0,4,1,1,2,3,1,3,4]);
 const mat=new T.MeshBasicMaterial({color:RED,transparent:true,opacity:.16,side:T.DoubleSide,depthWrite:false,toneMapped:false}),cone=new T.Mesh(geo,mat);turn.add(cone);
 const eg=new T.LineSegments(new T.EdgesGeometry(geo),new T.LineBasicMaterial({color:RED,transparent:true,opacity:.8,toneMapped:false}));cone.add(eg);
 const top=x>0?.476:.552,ex=x>0?Math.min(x,.84):x,zf=.21,pts=[[x,y+.06,z],[ex,top,z],[ex,top,x>0?.128:zf],...(x>0?[[NV.x+.12,top,.128],[NV.x+.02,top,.2]]:[[NV.x+.02,top,zf]]),[NV.x+.02,NV.y+.05,NV.z]].map(p=>new T.Vector3(...p)),cp=new T.CurvePath;for(let k=0;k<pts.length-1;k++)if(pts[k].distanceTo(pts[k+1])>.001)cp.add(new T.LineCurve3(pts[k],pts[k+1]));
 const cable=new T.Mesh(new T.TubeGeometry(cp,140,.006,8),cableM);cable.position.z=.004*i;D.add(cable);
 return{g,turn,r,cone,mat,eg,cable,n:cable.geometry.index.count,i}});
const phone=new T.Group;D.add(phone);
{const slab=(w,h,d,r,b)=>{const s=new T.Shape,x=w/2,y=h/2;s.moveTo(-x+r,-y);s.absarc(x-r,-y+r,r,-Math.PI/2,0);s.absarc(x-r,y-r,r,0,Math.PI/2);s.absarc(-x+r,y-r,r,Math.PI/2,Math.PI);s.absarc(-x+r,-y+r,r,Math.PI,Math.PI*1.5);const g=new T.ExtrudeGeometry(s,{depth:d-2*b,bevelSize:b,bevelThickness:b,bevelOffset:-b,bevelSegments:4,curveSegments:16});g.translate(0,0,-d/2+b);return[g,s]};
 const add=(g,m,x,y,z)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);phone.add(o);return o};
 add(slab(.54,1.1,.05,.075,.012)[0],std(0x8d9095,.25,1),0,0,0);add(slab(.522,1.082,.053,.068,.004)[0],std(0x08080a,.08,0),0,0,0);
 const sg=new T.ShapeGeometry(slab(.494,1.054,.02,.056,.001)[1],16),p=sg.attributes.position,u=sg.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/.494+.5,p.getY(i)/1.054+.5);
 add(sg,new T.MeshBasicMaterial({map:phT,toneMapped:false}),0,0,.0272);add(new T.CylinderGeometry(.011,.011,.001,24).rotateX(Math.PI/2),new T.MeshBasicMaterial({color:0}),0,.497,.0278);
 for(const [y,h] of [[.2,.12],[.02,.07]])add(new T.BoxGeometry(.008,h,.016),std(0x8d9095,.25,1),.271,y,0)}

/* ---------- pose per bagian, digerakkan oleh scroll ----------
 p posisi, t arah pandang, door, yaw/pitch kamera, x/y geser subjek, cams, cable, phone, fault */
const base={door:0,yaw:0,pitch:0,cams:0,cable:0,phone:0,fault:0,lift:0};
const K={
 hero:{p:[-.55,2.4,3.45],t:[-.24,2.62,.75],yaw:-.62,pitch:.16,x:.21,y:0,mx:.14,my:.28,mk:1.5,lift:1},
 leave:{p:[.9,1.9,4.9],t:[0,2.6,.8],yaw:.5,pitch:.25,x:.21,y:0,mx:0,my:.12,mk:1.2,lift:1},
 wide:{p:[1.4,1.9,10.6],t:[0,2.05,0],yaw:.2,pitch:.35,x:.23,y:0,mx:0,my:-.23,mk:1.35},
 open:{p:[.9,1.75,8.6],t:[0,1.85,-1],door:1,yaw:.1,pitch:.4,x:.23,y:0,mx:0,my:-.23,mk:1.35},
 inside:{p:[-.5,1.85,.4],t:[0,1.5,-5],door:1,yaw:0,pitch:.4,x:.23,y:0,mx:0,my:-.23,mk:1.2},
 s0:{p:[-1.9,2.75,-.15],t:[0,1.12,-3.45],door:1,cams:1,x:-.23,y:0,mx:0,my:-.22,mk:1.12},
 s1:{p:[.75,2.0,-.35],t:[.02,1.22,-3.5],door:1,cams:1,cable:1,x:-.23,y:0,mx:0,my:-.22,mk:1.12},
 s2:{p:[.5,2.0,.3],t:[.12,1.42,-3.2],door:1,cams:1,cable:1,phone:1,x:-.23,y:0,mx:0,my:-.22,mk:1.12},
 s3a:{p:[1.9,2.7,-.2],t:[0,1.12,-3.45],door:1,cams:1,cable:1,fault:1,x:-.23,y:0,mx:0,my:-.22,mk:1.12},
 s3:{p:[1.2,2.9,-.1],t:[0,1.12,-3.45],door:1,cams:1,cable:1,fault:0,x:-.23,y:0,mx:0,my:-.22,mk:1.12},
 back:{p:[-1.4,1.8,7],t:[0,2.1,0],door:.8,yaw:.6,pitch:.3,x:.23,y:0,mx:0,my:-.2,mk:1.3},
 contact:{p:[-1.1,2.35,3.5],t:[-.15,2.62,.75],yaw:-.3,pitch:.16,x:.23,y:0,mx:0,my:-.2,mk:1.25}};
let CW=1,CH=1,stops=[],S=null,projTop=0,projBot=0,ratio=0,every=1,solid=[];
const inner=['int','mini','veg_mini','emit_tv'].map(k=>part[k]);
const flat=k=>{const o={...base,...K[k]},n=CW<=860,m=n?o.mk*Math.max(1,.62/(CW/CH)*.9):Math.max(1,1.5/(CW/CH));const q=o.p.map((v,i)=>o.t[i]+(v-o.t[i])*m);return[...q,...o.t,o.door,o.yaw,o.pitch,n?o.mx:o.x,n?o.my:o.y,o.cams,o.cable,o.phone,o.fault,n?o.lift:0]};
const maxRatio=()=>Math.min(devicePixelRatio||1,CW<=860?1.75:2);
function measure(){
 CW=innerWidth;CH=$('stage').clientHeight;R.setPixelRatio(ratio||maxRatio());R.setSize(CW,CH);
 const y=scrollY,H=innerHeight,top=k=>document.querySelector(`[data-stop=${k}]`).getBoundingClientRect().top+y,a=top('about'),b=top('about2'),c=top('contact'),s=[0,1,2,3].map(i=>top('s'+i));
 stops=[[0,'hero'],[a-H*.85,'leave'],[a-H*.1,'wide'],[a+H*.4,'open'],[b,'inside'],[s[0],'s0'],[s[0]+H*.25,'s0'],[s[1],'s1'],[s[1]+H*.2,'s1'],[s[2],'s2'],[s[2]+H*.2,'s2'],[s[3]-H*.25,'s3a'],[s[3]+H*.05,'s3'],[c-H*1.05,'back'],[c-H*.05,'contact']].map(([v,k])=>[v,flat(k)]);
 const r=$('proyek').getBoundingClientRect();projTop=r.top+y;projBot=r.bottom+y;
 solid=[...document.querySelectorAll(CW>860?'.panel,#proyek':'.in,#proyek')].map(e=>{const b=e.getBoundingClientRect();return[b.left,b.right,b.top+y,b.bottom+y]})}
/* hanya gambar bagian layar yang tidak tertutup panel; ada jarak aman karena halaman bisa bergeser sebelum frame berikutnya */
function clip(y){
 const m=CH*.35,w=document.documentElement.clientWidth;let x0=0,x1=CW,y0=0,y1=CH;
 for(const [l,r,t,b] of solid){const above=t<=y-m,below=b>=y+CH+m;
  if(l<=1&&r>=w-1){if(below)y1=Math.min(y1,t-y+m);if(above)y0=Math.max(y0,b-y-m)}
  else if(above&&below){if(l<=1)x0=Math.max(x0,r-1);else x1=Math.min(x1,l+1)}}
 R.setScissor(x0,CH-Math.max(y0,y1),Math.max(1,x1-x0),Math.max(1,y1-y0))}
function target(y){
 let i=0;while(i<stops.length-1&&stops[i+1][0]<=y)i++;const A=stops[i],B=stops[i+1];if(!B)return A[1].slice();
 let k=Math.max(0,Math.min(1,(y-A[0])/(B[0]-A[0]||1)));if(mq.matches)return(k<.5?A:B)[1].slice();k=k*k*(3-2*k);return A[1].map((v,j)=>v+(B[1][j]-v)*k)}
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
let mx=0,my=0,lx=0,ly=0;addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5}},{passive:true});
const look=new T.Vector3;
function pose(s,t,still){
 const [px,py,pz,tx,ty,tz,dr,yaw,pit,ox,oy,cams,cab,ph,ft,lf]=s;
 fas.position.y=lf*2.2;arm.visible=lf>.02;
 view.position.set(px,py,pz);view.lookAt(look.set(tx,ty,tz));view.aspect=CW/CH;view.setViewOffset(CW,CH,-ox*CW,-oy*CH,CW,CH);
 door.position.y=dr*3.4;door.visible=dr<.995;shade.material.opacity=.62*cl(1-dr*5);shade.visible=dr<.2;
 hero.root.visible=pz>1.3;
 hero.yaw.rotation.y=yaw+lx*.7+(still?0:Math.sin(t*.5)*.06);hero.head.rotation.x=pit+ly*.4;irs.forEach(m=>m.material.opacity=still?.45:.42+.2*Math.sin(t*2.2));
 D.visible=dr>.05;for(const o of inner)o.visible=dr>.001;
 for(const m of minis){const k=cl(cams*4-m.i),on=m.i===1?1-ft:1;m.g.visible=k>.001;m.g.scale.setScalar(Math.max(.001,k*(1+.25*Math.sin(k*Math.PI))));m.turn.rotation.y=m.r+(still?0:Math.sin(t*.6+m.i*1.7)*.16*on);m.cone.visible=on>.03;m.mat.opacity=.16*on;m.eg.material.opacity=.8*on;
  m.cable.geometry.setDrawRange(0,Math.floor(m.n*cl(cab*1.9-m.i*.3)/3)*3);m.cable.visible=cab>.01}
 nvr.visible=cab>.05;nled.visible=cab>.8;phone.visible=ph>.01;phone.scale.setScalar(Math.max(.001,ph));phone.position.set(.5,.05+ph*.62,.95+(1-ph)*.3);phone.rotation.set(-.1,-.12+(1-ph)*2.2,still?0:Math.sin(t*.8)*.015)}
const clk=new T.Clock;let tt=0,need=2,tick=0;
function poke(){need=2}
function frame(){
 requestAnimationFrame(frame);if(document.hidden||++tick%every)return;const dt=Math.min(clk.getDelta(),.05),still=mq.matches;if(!still)tt+=dt;
 const y=scrollY,g=target(y);if(!S)S=g;const moved=S.some((v,i)=>Math.abs(v-g[i])>.0005),e=still?1:1-Math.exp(-dt*9);for(let i=0;i<S.length;i++)S[i]+=(g[i]-S[i])*e;
 lx+=((still?0:mx)-lx)*.06;ly+=((still?0:my)-ly)*.06;
 if(y>=projTop&&y+innerHeight<=projBot)return;if(still&&!moved&&need<=0)return;need--;
 pose(S,tt,still);clip(y);draw()}
function draw(){R.clear();R.render(room,view);R.render(live,view)}
/* ukur waktu gambar perangkat ini, lalu pilih resolusi dan ritme frame yang bisa dijaga tetap rata */
function tune(){
 const g=R.getContext(),px=new Uint8Array(4),done=()=>{draw();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px)};
 const cost=()=>Math.max(...['hero','s1'].map(k=>{pose(flat(k),0,true);done();done();const t=performance.now();for(let i=0;i<6;i++)done();return(performance.now()-t)/6}));
 const beat=beats.length>20?beats.slice().sort((a,b)=>a-b)[beats.length>>1]:16.7;
 ratio=maxRatio();let c=cost();while(c>11&&ratio>.8){ratio=Math.max(.8,ratio*.85);R.setPixelRatio(ratio);c=cost()}
 every=beat<10&&c>beat*.8?2:1}
measure();repaint();
let rw=innerWidth,rh=innerHeight;new ResizeObserver(()=>{measure();poke();rw=innerWidth;rh=innerHeight}).observe(document.querySelector('main'));addEventListener('resize',()=>{if(innerWidth!==rw||Math.abs(innerHeight-rh)>120){rw=innerWidth;rh=innerHeight;measure();poke()}});
document.fonts&&document.fonts.ready.then(()=>{measure();repaint()});
mq.addEventListener('change',poke);
R.domElement.addEventListener('webglcontextlost',()=>$('stage').classList.remove('on'));
$('stage').append(R.domElement);
/* gambar tiap pose sekali di balik layar muat, supaya scroll pertama tidak tersendat */
for(const [,s] of stops){pose(s,0,true);draw()}
tune();R.setScissorTest(true);frame();$('stage').classList.add('on');progress('siap',1);
})().catch(e=>{console.error(e);skip3d()});
