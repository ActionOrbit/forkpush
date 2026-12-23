async function inflate(data,kind){
 let bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));
 let stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
 return new kind(await new Response(stream).arrayBuffer())
}
async function robot(canvas){
 const r=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:true});
 r.setPixelRatio(Math.min(devicePixelRatio,1.65));r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
 const s=new T.Scene(),cam=new T.PerspectiveCamera(30,1,.002,20);cam.up.set(0,0,1);
 const add=(parent,g,m,x=0,y=0,z=0)=>{let a=new T.Mesh(g,m);a.position.set(x,y,z);a.castShadow=a.receiveShadow=true;parent.add(a);return a};
 const mat=(c,metal=.12,rough=.45)=>new T.MeshStandardMaterial({color:c,metalness:metal,roughness:rough});
 const flat=c=>new T.MeshBasicMaterial({color:c});
 function light(color,x,y,z,power){
  let l=new T.DirectionalLight(color,power);l.position.set(x,y,z);l.target.position.set(.32,0,.1);s.add(l,l.target);return l
 }
 let l=light(0xfff4eb,.1,-.55,1.6,2.35);l.castShadow=true;
 Object.assign(l.shadow.camera,{near:.1,far:4,left:-.65,right:.65,top:.65,bottom:-.65});
 l.shadow.mapSize.set(2048,2048);l.shadow.normalBias=.00036;l.shadow.bias=-.000075;
 light(0x7ee6ff,.1,1,.7,2.25);light(0xc6d9ff,1,-.2,.6,.75);s.add(new T.HemisphereLight(0xebf6ff,0x5e7b9e,1.6));
 const dark=mat(0x17232c,.38),metal=mat(0x8096a6,.58),orange=mat(0xff7528,.25),green=flat(0x62f3c9);
 const mats=[mat(0xe3edf4,.28,.28),mat(0x202b36,.36),mat(0x168baa,.28)];
 const group=(parent)=>{let g=new T.Group();parent.add(g);return g};
 const links=[s],quats=[null],bodies=PANDA[0];
 for(const a of bodies){
   const b=group(links[a.parent]);b.position.fromArray(a.pos);
   b.quaternion.set(a.q[1],a.q[2],a.q[3],a.q[0]);links.push(b);quats.push(b.quaternion.clone())
 }
 await Promise.all(PANDA[1].map(async ([id,c,buf])=>{
   const vs=Float32Array.from(await inflate(buf,Int16Array),x=>x/70000);
   const geom=new T.BufferGeometry();geom.setAttribute('position',new T.Float32BufferAttribute(vs,3));geom.computeVertexNormals();
   add(links[id],geom,mats[c])
 }));
 function cyl(parent,m,x,y,z,rad,h,n=64){
   const a=add(parent,new T.CylinderGeometry(rad,rad,h,n),m,x,y,z);a.rotation.x=Math.PI/2;return a
 }
 function box(p,m,x,y,z,w,d,h,rad=.001){return add(p,new T.RoundedBoxGeometry(w,d,h,2,rad),m,x,y,z)}
 const table=mat(0x243647,.27,.54);
 box(s,dark,.302,0,-.041,1.05,.775,.065,.023);
 box(s,metal,.302,0,-.015,1.048,.77,.008,.013);
 box(s,table,.302,0,-.007,1.05,.775,.014,.006);
 for(let x of [-.18,.783])for(let y of [-.341,.341]){
   cyl(s,metal,x,y,0,.009,.002);cyl(s,dark,x,y,.001,.005,.002,6)
   cyl(s,dark,x,y,-.29,.045,.45)
 }
 cyl(s,dark,0,0,.002,.109,.006);cyl(s,metal,0,0,.006,.094,.007);
 for(let i=0;i<8;i++)cyl(s,dark,.1*Math.cos(i*Math.PI/4),.1*Math.sin(i*Math.PI/4),.007,.004,.005,6);
 for(let i=0;i<=20;i++){
   box(s,mat(0x374c5c),.23+.025*i,0,.00004,.0004,.50,.00008,0);
   box(s,mat(0x374c5c),.48,-.25+.025*i,.00004,.50,.0004,.00008,0)
 }
 for(let x of [.23,.73])for(let y of [-.25,.25]){
   box(s,green,x,y,.0002,.023,.002,.00025,0);box(s,green,x,y,.0002,.002,.023,.00025,0)
 }
 cyl(links[9],dark,0,0,.111,.011,.038);cyl(links[9],orange,0,0,.127,.0115,.006);
 cyl(links[9],metal,0,0,.154,.004,.052);cyl(links[9],orange,0,0,.18,.00475,.009);
 const block=group(s);
 const hex=cyl(block,mat(0x8ca5b6,.55,.23),0,0,.0065,.0605,.013,6);
 hex.rotation.y=Math.PI/6;
 const cap=cyl(block,mat(0xc1d3df,.46,.33),0,0,.013,.0585,.0005,6);cap.rotation.y=Math.PI/6;
 cyl(block,dark,0,0,.0134,.016,.0003);cyl(block,metal,0,0,.0137,.010,.0005);
 for(let i=0;i<6;i++)cyl(block,dark,.048*Math.cos(i*Math.PI/3),.048*Math.sin(i*Math.PI/3),.0134,.0024,.00035,6);
 box(block,orange,.0315,0,.01365,.029,.008,.0008,.0002);
 const ghost=group(s);
 for(let i=0;i<6;i++){
   let a=(i+.5)*Math.PI/3;
   const line=box(ghost,green,.0524*Math.cos(a),.0524*Math.sin(a),.0148,.0013,.0605,.0008,.0002);line.rotation.z=a
 }
 box(ghost,green,.03,0,.0148,.032,.0015,.0006);
 let az=.32,el=.39,zoom=1,detail=false,drag,prev;
 function draw(state,record){
   const w=canvas.clientWidth,h=canvas.clientHeight;
   if(!w||!h)return;
   if(!prev||prev[0]!=w||prev[1]!=h){r.setSize(w,h,false);prev=[w,h]}
   cam.aspect=w/h;
   const dst=(detail?.378:1.93)*Math.max(1,(detail?1.05:1.15)/cam.aspect)/zoom;
   let center=detail?new T.Vector3(.49,0,.017):new T.Vector3(.27,0,.284);
   cam.position.set(Math.sin(az)*Math.cos(el),-Math.cos(az)*Math.cos(el),Math.sin(el)).multiplyScalar(dst).add(center);cam.lookAt(center);cam.updateProjectionMatrix();
   bodies.forEach((a,k)=>{
     let v=links[k+1];v.quaternion.copy(quats[k+1]);
     if(a.j>=0&&a.j<7)v.rotateZ(state[6+a.j]);
     if(a.j>=7)v.position.y=a.pos[1]+state[6+a.j]
   });
   for(let [obj,data] of [[block,state],[ghost,record]]){obj.position.set(data[0],data[1],0);obj.rotation.z=data[2]}
   r.render(s,cam)
 }
 canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY,az,el];canvas.setPointerCapture(e.pointerId)};
 canvas.onpointermove=e=>{if(drag){az=drag[2]-(e.clientX-drag[0])*.009;el=Math.min(1.53,Math.max(.09,drag[3]+(e.clientY-drag[1])*.007));paint()}};
 canvas.onlostpointercapture=()=>drag=null;
 return {draw,view(v){detail=v;zoom=1;az=v?.45:.32;el=v?1.03:.39},tip(){return links[9].localToWorld(new T.Vector3(0,0,.18)).toArray()}}
}
