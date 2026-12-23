'use strict';
const $=id=>document.getElementById(id),$$=s=>[...document.querySelectorAll(s)],L=LAB,
mint='#008977',amber='#ed702e',violet='#785bdf',muted='#52607a',slate='#d7deeb';
const titles=['Position','Feedforward','Goal stop'],plus=v=>v>0?'+'+v:''+v;
let c=1,j=124,tick=0,scene,buf,model='joint',run=!matchMedia('(prefers-reduced-motion: reduce)').matches,begin=0,speed=.25,loop=true,detail=false,threshold=5;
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
 g.font='22px monospace';g.fillStyle='#324ae110';g.fillRect(294,52,218,404);
 for(let i=0;i<5;i++){let y=52+i*101;stroke(g,[[80,y],[1100,y]],slate,1.5);g.fillStyle=muted;g.fillText(-i*10+'°',12,y+8);g.fillText(i*200+' ms',80+i*240,506)}
 g.setLineDash([6,6]);stroke(g,[[590,42],[590,456]],muted,2);g.setLineDash([]);
 for(let [path,col] of [[L.real,mint],[L[model],amber]]){
   let pts=path.map((q,i)=>[80+12.75*i,52-(q[2]-L.real[0][2])*578.69]);
   stroke(g,pts,col,5);dot(g,...pts[80],7,col)
 }
 g.fillStyle=muted;g.fillText('Fit',382,110);g.fillText('Continuation',743,110)
}
function fit(i){
 model=['nominal','xy','joint'][i];activate('#models button',i);
 const [mm,deg]=[[3.4552,16.1992],[2.6914,7.9797],[2.3363,1.1425]][i];
 $('mm').textContent=mm.toFixed(2)+' mm';$('deg').textContent=deg.toFixed(2)+'°';chart()
}
;['Fixed parameters','Position only','Position and yaw'].forEach((v,i)=>make('models',v+'<span>0'+(i+1)+'</span>',()=>fit(i)));fit(2);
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
 $('hv').textContent='Heading '+plus(h)+'°';$('ev').textContent='Stroke '+plus(e)+' mm';
 $('score').textContent=count+' / 325 pass';
 $('limit').textContent=threshold+' mm / '+threshold+'°';
 $('ends').innerHTML=titles.map((v,i)=>'<div class="'+(i===c?'active':'')+'"><b>'+v+'</b><span>'+L.stats[j][i][0].toFixed(2)+' mm</span><span>'+L.stats[j][i][1].toFixed(2)+'°</span><span>'+(status(j,i)?'miss':'pass')+'</span></div>').join('');
 $('disagree').textContent='The 12 prescribed-path models span '+L.spread[j][4].toFixed(2)+' mm in endpoint distance and '+L.spread[j][3].toFixed(2)+'° in yaw.'+(c===2?(L.stopped[j]?' Stop triggered.':' Stop never triggered.'):'');
 $('branchInfo').textContent=titles[c].toUpperCase()+'  /  '+plus(h)+'°  '+plus(e)+' mm';
 let p=L.stats[j][0],f=L.stats[j][1];
 $('caseTitle').textContent=['Both reach the goal','Feedforward recovers the push','Only position control succeeds','Both miss the goal'][(status(j,0)?1:0)+(status(j,1)?2:0)];
 $('caseText').textContent='Switching from position control to feedforward changes tool error from '+p[2].toFixed(2)+' to '+f[2].toFixed(2)+' mm. The block’s final position error goes from '+p[0].toFixed(2)+' to '+f[0].toFixed(2)+' mm and yaw error from '+p[1].toFixed(2)+'° to '+f[1].toFixed(2)+'°.';
 activate('#policies button',c);$$('[data-p]').forEach(el=>el.classList.toggle('on',el.dataset.p===[h,e].join(',')))
}
function plan(){
 const g=$('plan').getContext('2d');
 g.clearRect(0,0,980,530);
 const pt=([x,y])=>[460+(x-.46)*3470,270-y*3470];
 for(let i=-10;i<=10;i++){
  stroke(g,[[460+i*69.4,0],[460+i*69.4,530]],'#243453',1.5);
  stroke(g,[[0,270+i*69.4],[980,270+i*69.4]],'#243453',1.5)
 }
 const shape=(p,col,dashed=false)=>{
   let [x,y]=pt(p),a=-p[2];
   const ring=Array.from({length:6},(_,i)=>[x+210*Math.cos(a+i*Math.PI/3),y+210*Math.sin(a+i*Math.PI/3)]);
   if(dashed)g.setLineDash([10,8]);stroke(g,ring,col,4,true);g.setLineDash([]);
   if(!dashed){g.fillStyle=col+'14';g.fill()}
   stroke(g,[[x,y],[x+174*Math.cos(a),y+174*Math.sin(a)]],col,5)
 };
 shape(L.real[tick],'#63f6ce',true);
 const q=frame();shape(q,amber);
 for(let v of L.cloud[j])dot(g,...pt(v),6,'#b4abff');
 const path=Array.from({length:tick+1},(_,k)=>pt(frame(j,c,k).slice(3,5)));
 stroke(g,path,'#eff6fa',5);dot(g,...path[tick],17,'#f6f7f9');dot(g,...path[tick],9,'#607b90');
 g.fillStyle='#c0cff2';g.font='20px monospace';g.fillText('TOP  /  XY',24,40);g.fillText('20 mm',35,490);stroke(g,[[34,505],[103.4,505]],muted,3)
}
function paint(){
 if(!buf)return;
 scene?.draw(frame(),L.real[tick]);plan();lens();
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
function setCam(d){detail=d;document.querySelector('.lens').hidden=d;scene?.view(d);activate('.toggle button',d?1:0);paint()}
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
 $('ranking').innerHTML='<div>Controller<span>Tool MAE</span><span>Passes</span><span>Grid share</span></div>'+titles.map((name,v)=>'<div><b>'+name+'</b><span>'+err[v].toFixed(2)+' mm</span><span style="display:flex;align-items:center;gap:8px"><i style="width:'+tr[v]*1.8+'%"></i>'+tr[v]+'</span><span>'+(tr[v]/3.25).toFixed(1)+'%</span></div>').join('')
}
;L.ranks.forEach(([v],i)=>make('ranks','Fit '+v,()=>rank(i)));rank(0);map();
$('showfilm').onclick=()=>{resumeMovie=run;run=false;paint();$('film').showModal();let v=$('film').querySelector('video');v.currentTime=0;v.play()};
let resumeMovie=false;$('film').onclose=()=>{$('film').querySelector('video').pause();if(resumeMovie)replay(true)};$('exit').onclick=()=>$('film').close();
const u=new URLSearchParams(location.search);
if(u.has('branch')&&/^\d{1,3}$/.test(u.get('branch'))&&+u.get('branch')<325){
 j=Number(u.get('branch'));
 if(/^[012]$/.test(u.get('mode')))c=Number(u.get('mode'));
 if(/^([2-9]|10)$/.test(u.get('tol')))threshold=Number(u.get('tol'));
 $('tol').value=threshold;map()
}
$('share').onclick=async()=>{
 const url=new URL(location.href);url.search=new URLSearchParams({branch:j,mode:c,tol:threshold});url.hash='lab';
 try{await navigator.clipboard.writeText(url.href);$('share').textContent='Link copied';setTimeout(()=>$('share').textContent='Copy replay link ↗',1800)}
 catch{window.prompt('Copy replay link',url.href)}
};
Promise.all([robot($('canvas')).catch(()=>null),inflate(L.motion,Float32Array)]).then(([s,a])=>{
 scene=s;buf=a;$('loading').hidden=!!s;
 if(!s){$('stage').classList.add('fallback');$('loading').innerHTML='WebGL unavailable. <br><a href="ForkPush.mp4">Watch film ↗</a> <a href="#lab">Overhead view ↓</a>';$('in3d').hidden=true}
 paint();new ResizeObserver(paint).observe($('canvas'));requestAnimationFrame(advance)
}).catch(e=>{$('loading').textContent='Please use a browser with WebGL 2. '+e.message;console.error(e)})

function plotForce(){
 const g=$('forcecurve').getContext('2d');
 g.font='22px monospace';
 for(let v=0;v<=10;v+=2){
  g.fillStyle=muted;g.fillText(v+' N',0,309-v*27);stroke(g,[[72,302-v*27],[976,302-v*27]],slate,1)
 }
 for(let i=0;i<5;i++){g.fillStyle=muted;g.fillText(i*200+' ms',72+i*209,343)}
 for(let [c,col] of [[1,amber],[2,violet],[0,mint]]){
   stroke(g,L.forces.map((a,i)=>[72+(7+i*3)*1.13,302-27*a[c]]),col,3.4)
 }
}
plotForce()

function lens(){
 const g=$('lens').getContext('2d');
 g.clearRect(0,0,336,336);
 for(let i=0;i<336;i+=37){
  stroke(g,[[0,i],[336,i]],'#2b3c60',1);
  stroke(g,[[i,0],[i,336]],'#2b3c60',1)
 }
 const point=a=>[168+(a[0]-.495)*1800,168-a[1]*1800];
 for(let k=0;k<325;k+=13){
  stroke(g,[0,20,30,40,50,60,80].map(i=>point(frame(k+12,c,i))),'#9baff344',1.5)
 }
 for(let [a,col,fill] of [[frame(),'#ff883e',true],[L.real[tick],'#71ffd5',false]]){
  const [x,y]=point(a);
  g.save();g.translate(x,y);g.rotate(-a[2]);
  if(!fill)g.setLineDash([10,7]);
  stroke(g,Array.from({length:6},(_,i)=>[109*Math.cos(i*Math.PI/3),109*Math.sin(i*Math.PI/3)]),col,4,true);
  if(fill){g.fillStyle='#e96325cf';g.fill();dot(g,0,0,19,'#182646');dot(g,0,0,10,'#889dc8')}
  stroke(g,[[22,0],[94,0]],col,6);g.restore()
 }
 const path=Array.from({length:tick+1},(_,i)=>point(frame(j,c,i).slice(3,5)));
 stroke(g,path,'white',4);dot(g,...path[tick],10,'white');
}
let family='gain',horizon=0;
function showSweep(){
 const fit=$('fitChoice').value, rows=SWEEPS[family][fit], idx=['gain','delay','pose'].indexOf(family);
 activate('#family button',idx);activate('#timeChoice button',horizon);
 const at=k=>rows[k][horizon],getGain=k=>SWEEPS.gain[fit][k][horizon];
 const labels=['Gain','Delay','Offset'], third=['Tool MAE','Stops','Retained'];
 let lines='<div class="srow"><span>'+labels[idx]+'</span><span>Passes / 325</span><span>'+third[idx]+'</span></div>';
 for(let [k,v] of Object.entries(rows)){
   let [g,y,a]=k.split('|').map(Number);
   const name=[Number(k).toFixed(2)+'×',k+' ms',(g?'FF':'P')+'  '+(y?plus(y)+' mm':plus(a)+'°')][idx];
   const end=[v[2].toFixed(2)+' mm',v[4],v[5+horizon]+' / '+(idx===2?getGain(g+'.0'):0)][idx];
   lines+='<div class="srow"><span>'+name+'</span><span><i style="width:'+v[horizon]*1.05+'%"></i>'+v[horizon]+'</span><span>'+end+'</span></div>'
 }
 $('sweepGrid').innerHTML=lines;
 $('legend').textContent=['Tool MAE averages probe distance from the command over the first 800 ms.','Stops counts how often the hold rule triggered. A trigger can still end in a miss.','P denotes position control and FF denotes feedforward. Retained counts originally successful commands that still pass.'][idx];
 $('question').textContent=['Does the best tracking gain win?','How fast must feedback arrive?','Which pushes survive a reset error?'][idx];
 $('sample').textContent=['11,375','8,125','13,000'][idx]+' RUNS  /  FIT '+fit;
 if(idx===0){
  $('finding').textContent='At '+(horizon?'1,200':'800')+' ms, full feedforward passes '+at('1.0')+' commands and position control passes '+at('0.0')+'. Extending the hold changes '+rows['0.0'][3]+' position-control pass labels and '+rows['1.0'][3]+' full-feedforward labels.';
 }else if(idx===1){
  $('finding').textContent='With immediate pose feedback, '+at('0')+' commands pass. A 20 ms delay gives '+at('20')+' passes. The same controller without the stop rule passes '+getGain('1.0')+'.';
 }else{
  const total=getGain('1.0');
  $('finding').textContent='Of '+total+' nominal feedforward successes, '+rows['1|2|0'][5+horizon]+' survive a +2 mm shift. A −2 mm shift preserves '+rows['1|-2|0'][5+horizon]+'. Other commands can enter the passing set.';
 }
 $('protocol').textContent=['We scale the velocity term from zero to 1.5× in quarter steps, keeping the bias compensation fixed.','Every 10 ms, the controller checks a delayed block pose. Inside 3.5 mm and 3.5°, it holds the latest commanded waypoint.','We shift the block along the world Y axis or rotate it about its center before the push. The probe path and goal stay fixed.'][idx];
 $('download').href=family+'.csv';resetMaps();
}
;['Gain','Stop latency','Initial pose'].forEach((name,i)=>make('family',name,()=>{family=['gain','delay','pose'][i];showSweep()}));
;['800 ms','1,200 ms'].forEach((name,i)=>make('timeChoice',name,()=>{horizon=i;showSweep()}));
$('fitChoice').onchange=showSweep;showSweep();

function resetMaps(){
 const r=$('fitChoice').value, ctrl=$('controllerChoice').value, offset=$('offsetChoice').value;
 const key=ctrl+'|'+offset;
 const orig=offset==='0|0'?SWEEPS.gain[r][ctrl+'.0']:SWEEPS.pose[r][key];
 const clear=SWEEPS.clearance[r][key];
 const A=orig[orig.length-2+horizon],B=clear[7+horizon];
 let shared=0;
 for(let [id,str,color] of [['origMap',A,amber],['clearMap',B,violet]]){
  let g=$(id).getContext('2d');g.clearRect(0,0,1000,520);
  for(let i=0;i<325;i++){
   let same=A[i]==='1'&&B[i]==='1';
   if(same&&id==='origMap')shared++;
   g.fillStyle=same?mint:str[i]==='1'?color:slate;
   g.beginPath();g.roundRect(40*Math.floor(i/13)+2,40*(12-i%13)+2,35,35,5);g.fill()
  }
 }
 $('nA').textContent=orig[horizon]+' / 325 pass';
 $('nB').textContent=clear[horizon]+' / 325 pass';
 const changed=orig[horizon]+clear[horizon]-2*shared;
 $('pairNote').textContent=shared+' commands pass in both setups. Changing the approach flips '+changed+' outcomes. Each cell uses the same heading and stroke as the playground. The paths coincide from 150 ms onward.';
}
$('controllerChoice').onchange=$('offsetChoice').onchange=resetMaps;
