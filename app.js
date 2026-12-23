'use strict';
const $=id=>document.getElementById(id),$$=s=>[...document.querySelectorAll(s)],L=LAB,
mint='#70f4cf',amber='#ffab67',violet='#b2a7fe',muted='#9bb0bf',slate='#344856';
const titles=['关节位置','速度前馈','目标停推'],plus=v=>v>0?'+'+v:''+v;
let c=1,j=162,tick=0,scene,buf,model='joint',run=true,begin=0,speed=.25,loop=true,detail=false,threshold=5;
function frame(k=j,policy=c,i=tick){let x=((k*3+policy)*81+i)*15;return buf.subarray(x,x+15)}
function status(k,policy){const [xy,ang]=L.stats[k][policy];return (xy>threshold?1:0)+(ang>threshold?2:0)}
function activate(q,i){$$(q).forEach((v,k)=>v.classList.toggle('on',k===i))}
function make(id,label,fn){let b=document.createElement('button');b.innerHTML=label;b.onclick=fn;$(id).append(b);return b}
function stroke(g,pts,col,w=3,close=false){
 g.beginPath();pts.forEach(([x,y],k)=>k?g.lineTo(x,y):g.moveTo(x,y));if(close)g.closePath();g.strokeStyle=col;g.lineWidth=w;g.stroke()
}
function dot(g,x,y,r,col){g.fillStyle=col;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
function chart(){
 const g=$('chart').getContext('2d');g.clearRect(0,0,1140,540);
 g.font='22px monospace';g.fillStyle='#70f4cf08';g.fillRect(294,52,218,404);
 for(let i=0;i<5;i++){let y=52+i*101;stroke(g,[[80,y],[1100,y]],slate,1.5);g.fillStyle=muted;g.fillText(-i*10+'°',12,y+8);g.fillText(i*200+' ms',70+i*238,506)}
 g.setLineDash([6,6]);stroke(g,[[590,42],[590,456]],muted,2);g.setLineDash([]);
 for(let [path,col] of [[L.real,mint],[L[model],amber]]){
   let pts=path.map((q,i)=>[80+12.75*i,52-(q[2]-L.real[0][2])*578.69]);
   stroke(g,pts,col,5);dot(g,...pts[80],7,col)
 }
 g.fillStyle=muted;g.fillText('拟合',340,110);g.fillText('后段检验',810,110)
}
function fit(i){
 model=['nominal','xy','joint'][i];activate('#models button',i);
 const [mm,deg]=[[3.4552,16.1992],[2.6914,7.9797],[2.3363,1.1425]][i];
 $('mm').textContent=mm.toFixed(2)+' mm';$('deg').textContent=deg.toFixed(2)+'°';chart()
}
;['固定参数','只拟合位置','联合拟合位置与转角'].forEach((v,i)=>make('models',v+'<span>0'+(i+1)+'</span>',()=>fit(i)));fit(2);
const xyOf=(h,e)=>(h+24)/2*13+(e+12)/2;
function map(){
 const g=$('map').getContext('2d');g.clearRect(0,0,1000,545);let count=0;
 for(let k=0;k<325;k++){
   let x=40*Math.floor(k/13)+1,y=40*(12-k%13)+12;
   const code=status(k,c);if(!code)count++;
   g.fillStyle=[mint,amber,violet,slate][code];g.beginPath();g.roundRect(x,y,35,35,5);g.fill();
   if(k===162)dot(g,x+17,y+17,5,'#07141c');
   if(k===j){dot(g,x+17,y+17,19,'#fff');dot(g,x+17,y+17,14,'#10202b');dot(g,x+17,y+17,6,'#fff')}
 }
 const [h,e]=L.spread[j];
 $('hv').textContent='偏转 '+plus(h)+'°';$('ev').textContent='行程 '+plus(e)+' mm';
 $('score').textContent=count+' / 325 通过';
 $('limit').textContent=threshold+' mm / '+threshold+'°';
 $('ends').innerHTML=titles.map((v,i)=>'<div class="'+(i===c?'active':'')+'"><b>'+v+'</b><span>'+L.stats[j][i][0].toFixed(2)+' mm</span><span>'+L.stats[j][i][1].toFixed(2)+'°</span><span>'+(status(j,i)?'超差':'通过')+'</span></div>').join('');
 $('disagree').textContent='同一推杆指令在 12 组候选模型中，预测终点最远相隔 '+L.spread[j][4].toFixed(2)+' mm，角度跨度 '+L.spread[j][3].toFixed(2)+'°。'+(c===2?(L.stopped[j]?'本次触发停推。':'本次未触发停推。'):'');
 activate('#policies button',c);$$('[data-p]').forEach(el=>el.classList.toggle('on',el.dataset.p===[h,e].join(',')))
}
function plan(){
 const g=$('plan').getContext('2d');
 g.clearRect(0,0,980,530);
 const pt=([x,y])=>[460+(x-.46)*3470,270-y*3470];
 for(let i=-10;i<=10;i++){
  stroke(g,[[460+i*69.4,0],[460+i*69.4,530]],'#1b2d39',1.5);
  stroke(g,[[0,270+i*69.4],[980,270+i*69.4]],'#1b2d39',1.5)
 }
 const shape=(p,col,dashed=false)=>{
   let [x,y]=pt(p),a=-p[2];
   const ring=Array.from({length:6},(_,i)=>[x+210*Math.cos(a+i*Math.PI/3),y+210*Math.sin(a+i*Math.PI/3)]);
   if(dashed)g.setLineDash([10,8]);stroke(g,ring,col,4,true);g.setLineDash([]);
   if(!dashed){g.fillStyle=col+'14';g.fill()}
   stroke(g,[[x,y],[x+174*Math.cos(a),y+174*Math.sin(a)]],col,5)
 };
 shape(L.real[tick],mint,true);
 const q=frame();shape(q,amber);
 for(let v of L.cloud[j])dot(g,...pt(v),6,violet);
 const path=Array.from({length:tick+1},(_,k)=>pt(frame(j,c,k).slice(3,5)));
 stroke(g,path,'#eff6fa',5);dot(g,...path[tick],17,'#f6f7f9');dot(g,...path[tick],9,'#607b90');
 g.fillStyle=muted;g.font='20px monospace';g.fillText('TOP  /  XY',24,40);g.fillText('20 mm',35,490);stroke(g,[[34,505],[103.4,505]],muted,3)
}
function paint(){
 if(!buf)return;
 scene?.draw(frame(),L.real[tick]);plan();
 $('seek').value=$('local').value=tick;$('clock').textContent=$('localtime').textContent=String(tick*10).padStart(3,'0')+' ms';
 $('play').textContent=run?'Ⅱ':'▶';
}
function advance(now){
 if(run&&buf){
  if(!begin)begin=now;
  let i=Math.floor(Math.max(0,now-begin)*speed/10);
  if(i>92){if(loop){begin=now;i=0}else run=false}
  if(tick!==Math.min(80,i)||!run){tick=Math.min(i,80);paint()}
 }
 requestAnimationFrame(advance)
}
function replay(repeat=false){tick=0;begin=0;run=true;loop=repeat;paint()}
function choose(k){j=k;map();replay()}
$('play').onclick=()=>{if(run){run=false;paint()}else{if(tick===80)tick=0;run=true;loop=false;begin=performance.now()-tick*10/speed;paint()}};
$('rerun').onclick=()=>replay();
$('seek').oninput=$('local').oninput=e=>{run=false;tick=Number(e.target.value);paint()};
$('slow').onclick=()=>{speed=speed===1?.125:speed*2;$('slow').textContent=speed+'×';begin=performance.now()-tick*10/speed};
function setCam(d){detail=d;scene?.view(d);activate('.toggle button',d?1:0);paint()}
$('wide').onclick=()=>setCam(false);$('close').onclick=()=>setCam(true);$('reset').onclick=()=>setCam(detail);
$('in3d').onclick=()=>{setCam(true);$('stage').scrollIntoView({block:'center'});replay()};
function hit(e){
 const r=$('map').getBoundingClientRect(),h=Math.max(0,Math.min(24,Math.floor(25*(e.clientX-r.left)/r.width))),v=Math.max(0,Math.min(12,Math.floor(((e.clientY-r.top)/r.height*545-12)/40)));
 choose(h*13+12-v)
}
$('map').onpointerdown=e=>{$('map').setPointerCapture(e.pointerId);hit(e)};
$('map').onpointermove=e=>{if(e.buttons===1)hit(e)};
$('map').onkeydown=e=>{let v={ArrowUp:1,ArrowDown:-1,ArrowRight:13,ArrowLeft:-13}[e.key];if(!v)return;e.preventDefault();if(j+v>=0&&j+v<325&&(Math.abs(v)===13||Math.floor(j/13)===Math.floor((j+v)/13)))choose(j+v)};
$('tol').oninput=e=>{threshold=Number(e.target.value);map()};
titles.forEach((v,i)=>make('policies',v,()=>{c=i;choose(j)}));
$$('[data-p]').forEach(el=>el.onclick=()=>{c=1;choose(xyOf(...el.dataset.p.split(',').map(Number)))});
function rank(i){
 activate('#ranks button',i);
 let [,tr,err]=L.ranks[i];
 $('ranking').innerHTML='<div>控制器<span>跟踪误差</span><span>通过数</span><span>网格占比</span></div>'+titles.map((name,v)=>'<div><b>'+name+'</b><span>'+err[v].toFixed(2)+' mm</span><span style="display:flex;align-items:center;gap:8px"><i style="width:'+tr[v]*1.8+'%"></i>'+tr[v]+'</span><span>'+(tr[v]/3.25).toFixed(1)+'%</span></div>').join('')
}
;L.ranks.forEach(([v],i)=>make('ranks',(v===8?'补测 ':'模型 ')+v,()=>rank(i)));rank(0);map();
$('showfilm').onclick=()=>{run=false;paint();$('film').showModal();let v=$('film').querySelector('video');v.currentTime=0;v.play()};
$('film').onclose=()=>$('film').querySelector('video').pause();$('exit').onclick=()=>$('film').close();
const u=new URLSearchParams(location.search);
if(u.has('branch')&&/^\d{1,3}$/.test(u.get('branch'))&&+u.get('branch')<325){
 j=Number(u.get('branch'));
 if(/^[012]$/.test(u.get('mode')))c=Number(u.get('mode'));
 if(/^([2-9]|10)$/.test(u.get('tol')))threshold=Number(u.get('tol'));
 $('tol').value=threshold;map()
}
$('share').onclick=async()=>{
 const url=new URL(location.href);url.search=new URLSearchParams({branch:j,mode:c,tol:threshold});url.hash='lab';
 try{await navigator.clipboard.writeText(url.href);$('share').textContent='已复制链接';setTimeout(()=>$('share').textContent='复制当前实验链接',1800)}
 catch{window.prompt('复制实验链接',url.href)}
};
Promise.all([robot($('canvas')).catch(()=>null),inflate(L.motion,Float32Array)]).then(([s,a])=>{
 scene=s;buf=a;$('loading').hidden=!!s;
 if(!s){$('stage').classList.add('fallback');$('loading').innerHTML='此浏览器无法显示 3D 模型。<br><a href="ForkPush.mp4">观看对照短片 ↗</a>　<a href="#lab">查看俯视回放 ↓</a>';$('in3d').hidden=true}
 paint();new ResizeObserver(paint).observe($('canvas'));requestAnimationFrame(advance)
}).catch(e=>{$('loading').textContent='请用支持 WebGL 2 的 Chrome 打开。'+e.message;console.error(e)})

function plotForce(){
 const g=$('forcecurve').getContext('2d');
 g.font='22px monospace';
 for(let v=0;v<=10;v+=2){
  g.fillStyle=muted;g.fillText(v+' N',0,309-v*27);stroke(g,[[72,302-v*27],[976,302-v*27]],slate,1)
 }
 for(let i=0;i<5;i++){g.fillStyle=muted;g.fillText(i*200+' ms',70+i*210,343)}
 for(let [c,col] of [[1,amber],[2,violet],[0,mint]]){
   stroke(g,L.forces.map((a,i)=>[72+(7+i*3)*1.13,302-27*a[c]]),col,3.4)
 }
}
plotForce()
