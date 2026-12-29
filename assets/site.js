{
const $=i=>document.getElementById(i),R=(x,y,w,h,f,o='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${o}/>`,
T=(x,y,s,f,o='')=>`<text x="${x}" y="${y}" fill="${f}" ${o}>${s}</text>`,
range=n=>[...Array(n).keys()];

/* language: every English string on the page has its Korean text here */
const KO=window.KO;
const before=[],after=[]; // what each page redraws when the language changes, before and after the text is translated
let lang='en';
function translate(){
 const ko=lang=='ko',w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,x=>x.parentElement.closest('script,#lang,#tonnes,#crates,[data-own]')?2:1);
 while(w.nextNode()){const x=w.currentNode,now=x.data.trim();if(!now)continue;
  if(x.shown!==x.data)x.en=x.data;
  const en=x.en.trim();x.data=ko&&KO[en]?KO[en]:x.en;x.shown=x.data}
 document.querySelectorAll('img[alt]').forEach(e=>{e.dataset.en??=e.alt;e.alt=ko&&KO[e.dataset.en]||e.dataset.en});
 document.querySelectorAll('[aria-label]').forEach(e=>{e.dataset.en??=e.getAttribute('aria-label');e.setAttribute('aria-label',ko&&KO[e.dataset.en]||e.dataset.en)});
}
function setLang(l){
 lang=l;document.documentElement.lang=l;document.title=document.body.dataset['title'+(l=='ko'?'Ko':'En')];
 const b=$('lang');b.textContent=l=='ko'?'English':'한국어';b.lang=l=='ko'?'en':'ko';
 before.forEach(f=>f());translate();after.forEach(f=>f());
 // email buttons open a message with the subject and a short outline filled in
 document.querySelectorAll('a[data-topic]').forEach(a=>{const ko=l=='ko',t=ko?KO[a.dataset.topic]:a.dataset.topic,
  body=ko?'성함과 소속:\r\n나라와 지역:\r\n내용:\r\n':'Name and organisation:\r\nCountry and region:\r\nMessage:\r\n';
  a.href=a.href.split('?')[0]+'?subject='+encodeURIComponent((ko?'[새싹 홀딩스] ':'[Saessak Holdings] ')+t)+'&body='+encodeURIComponent(body)});
 // every link inside the site carries the language, so moving between directories keeps it
 document.querySelectorAll('a[data-in]').forEach(a=>a.href=a.getAttribute('href').split('#')[0]+(l=='ko'?'#ko':''));
}

/* menu */
$('menu').onclick=()=>{const o=$('nav').classList.toggle('open');$('menu').setAttribute('aria-expanded',o)};
const shut=k=>document.querySelectorAll('#nav details[open]').forEach(d=>{if(d!=k)d.open=false});
$('nav').onclick=e=>{const s=e.target.closest('summary');if(s)shut(s.parentElement);if(e.target.closest('a')){shut();$('nav').classList.remove('open');$('menu').setAttribute('aria-expanded',false)}};
document.addEventListener('click',e=>{if(!e.target.closest('#nav'))shut()});
document.addEventListener('keydown',e=>{const d=e.key=='Escape'&&document.querySelector('#nav details[open]');if(d){shut();d.querySelector('summary').focus()}});

const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;

/* technology/ */
if($('farm')){
/* farm section in lines: 72 tiers per shaft, 8 per day of growth; three pairs of columns at the real spacing */
const H=8.2,TOP=16,DAY=8*H,SX=30,X0=190,colX=c=>X0+SX*(Math.floor(c/2)*4.3+(c%2)*1.2),XE=colX(5)+SX*.8;
const floors=[[0,8,'#8b8f8d','Day 1','Seeded'],[8,16,'#5d6f86','Days 2–3','In the dark'],[24,16,'#7ba38a','Days 4–5','First light'],[40,16,'#3f8a58','Days 6–7','Full light'],[56,16,'#14563a','Days 8–9','Dry, harvest']];
const pen=(d,c,w=1)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}"/>`;
// one path per floor and column; the first path is the next bundle of 8, seeded and inserted together
const rows=(c,from,k)=>range(k).map(i=>`M${colX(c).toFixed(1)} ${(TOP+(from+i+.8)*H).toFixed(1)}h${SX*.8}`).join('');
let s='<defs><clipPath id="c"><rect x="0" y="'+TOP+'" width="600" height="'+72*H+'"/></clipPath></defs>';
s+=floors.map(([a,k,f,d,l])=>pen(`M0 ${TOP+a*H}H${XE+20}`,'#b9b2a6')+T(0,TOP+a*H+25,d,'','class="d"')+T(0,TOP+a*H+48,l,'')).join('');
s+='<g clip-path="url(#c)">'+range(6).map(c=>'<g class="col">'+pen(rows(c,-8,8),floors[0][2],1.4)+floors.map(([a,k,f])=>pen(rows(c,a,k),f,1.4)).join('')+'</g>').join('')+'</g>';
s+=pen(range(6).map(c=>`M${colX(c)-2} ${TOP}v${72*H}M${colX(c)+SX*.8+2} ${TOP}v${72*H}`).join(''),'#a89f90',.7)+pen(`M0 ${TOP+72*H}H${XE+20}`,'#1d1d1b',1.8);
$('farm').setAttribute('viewBox',`0 0 ${XE+20} ${TOP+72*H+4}`);$('farm').innerHTML=s;
let n=0;after.push(tally);
function tally(){if(n)$('tally').textContent=lang=='ko'?`${n}번째 수확: 샤프트마다 아래에서 8단을 반출하고, 새로 파종한 8단 묶음을 위에 한꺼번에 넣었습니다. 계획된 샤프트 400개 전체로는 재배판 3,200개, 약 4톤이며 내일도 같은 양을 수확합니다.`:`Harvest ${n}: eight tiers leave the bottom of each shaft, and a newly seeded bundle of eight goes in together at the top. Across the planned 400 shafts that is 3,200 trays, about 4 tonnes, and the same again tomorrow.`}
function harvest(){
 n++;tally();
 if(calm||!document.body.animate)return;
 $('harvest').disabled=true;
 const o={easing:'cubic-bezier(.45,0,.3,1)',duration:2200};
 const all=[...document.querySelectorAll('.col')].map((g,k)=>g.animate([{transform:'none'},{transform:`translateY(${DAY}px)`}],{...o,fill:'none'}).finished);
 Promise.all(all).finally(()=>$('harvest').disabled=false);
}
$('harvest').onclick=harvest;
}

/* technology/descent/ */
if($('cut')){
/* one descent: q.out = lowest frame on the conveyor, q.sup = support raised, q.open = latches open, q.col = tiers descended, q.gap = lowest frame separated */
const P=108,GAP=14,frame=(y,c)=>`<g transform="translate(190 ${y})">`+range(14).map(k=>`<path d="M${18+k*15.7} 0v${-34-(k*7)%9}" stroke="#3f8a58" stroke-width="1.6"/><circle cx="${18+k*15.7}" cy="${-34-(k*7)%9}" r="3" fill="#3f8a58"/>`).join('')+R(0,0,240,22,'#fff','stroke="#1d1d1b" stroke-width="1.5"')+R(-11,16,262,6,'#1d1d1b')+R(6,22,12,86,'#fff','stroke="#1d1d1b" stroke-width="1.2"')+R(222,22,12,86,'#fff','stroke="#1d1d1b" stroke-width="1.2"')+'</g>';
const mark=(x,y,t)=>`<circle cx="${x}" cy="${y}" r="18" style="fill:var(--ink)"/><text class="m" x="${x}" y="${y+7}" style="fill:var(--bg)">${t}</text>`;
$('cut').innerHTML='<defs><clipPath id="cc"><rect x="140" y="0" width="340" height="600"/></clipPath></defs>'
 +R(158,0,12,566,'#55534d')+R(450,0,12,404,'#55534d')+R(100,690,590,10,'#55534d')
 +R(452,538,244,12,'#55534d')+range(9).map(k=>`<circle cx="${468+k*28}" cy="562" r="8" fill="#fff" stroke="#1d1d1b" stroke-width="1.2"/>`).join('')
 +R(500,574,10,116,'#55534d')+R(656,574,10,116,'#55534d')
 +'<g id="sup"><path d="M124 545H190" stroke="#55534d" stroke-width="8"/><rect id="supbar" x="190" y="538" width="240" height="14" rx="2"/><rect x="302" y="552" width="16" height="136" fill="#fff" stroke="#1d1d1b" stroke-width="1.2"/></g>'
 +R(284,570,52,120,'#55534d')+R(196,556,14,134,'#fff','stroke="#1d1d1b" stroke-width="1.2"')+R(410,556,14,134,'#fff','stroke="#1d1d1b" stroke-width="1.2"')
 +'<path id="wire" fill="none" stroke="#8f8b82" stroke-width="3"/><circle cx="103" cy="250" r="21" fill="none" stroke="#8f8b82" stroke-width="6"/><rect id="cw" x="58" width="48" height="66" rx="4" fill="#55534d"/>'
 +'<g id="low">'+frame(430,'#6c9a5b')+'</g><g clip-path="url(#cc)"><g id="next">'+frame(308,'#6c9a5b')+'</g><g id="upper">'+[200,92,-16,-124].map(y=>frame(y,'#6c9a5b')).join('')+'</g></g>'
 +'<path id="la" d="M150 330h40v14h-28z"/><path id="lb" d="M470 330h-40v14h28z"/>'
 +'<g id="arrow" fill="none" style="stroke:var(--brass)" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"></g>'
 +'<path d="M424 212L520 170M462 337H520" fill="none" style="stroke:var(--ink)" stroke-width="2.5"/>'+mark(528,166,'A')+mark(528,337,'B')+mark(236,580,'C')+mark(310,632,'D')+'<g id="em">'+mark(82,0,'E')+'</g>'+mark(583,618,'F');
const rest={out:0,sup:0,open:0,col:0,gap:0},stop=[{...rest,out:1},{out:1,sup:1,open:0,col:0,gap:0},{out:1,sup:1,open:1,col:.55,gap:0},{out:1,sup:1,open:0,col:1,gap:1}],arrows=['M500 480h110m-26-24 26 24-26 24','M390 512v-70m-24 24 24-24 24 24','M610 190v110m-26-26 26 26 26-26',''];
let q={...stop[0]},stage=0,run=0;
function drawCut(){
 const y=-q.sup*(P+GAP)+q.col*P+q.gap*GAP,set=(i,x,v)=>$(i).setAttribute('transform',`translate(${x} ${v})`),onSup=q.open>.5;
 set('sup',0,y);set('upper',0,q.col*P);set('next',0,q.col*P+q.gap*GAP);set('low',q.out*254,0);
 $('low').style.opacity=stage<1?1:.0;
 $('wire').setAttribute('d',`M124 ${541+y}V250M82 250V${330-y}`);$('cw').setAttribute('y',330-y);$('em').setAttribute('transform',`translate(0 ${364-y})`);
 set('la',-q.open*24,0);set('lb',q.open*24,0);
 for(const i of ['la','lb'])$(i).style.fill=onSup?'#8f8b82':'var(--brass)';
 $('supbar').style.fill=onSup?'var(--brass)':'#8f8b82';
}
function stepTo(k,from,ms=1300){
 stage=k;const id=++run,a={...(from||(k?stop[k-1]:rest))},b=stop[k];
 document.querySelectorAll('#cycle button').forEach((e,j)=>e.setAttribute('aria-pressed',j==k));
 $('arrow').innerHTML=arrows[k]?`<path d="${arrows[k]}"/>`:'';
 return new Promise(done=>{
  if(calm){q={...b};drawCut();return done(id==run)}
  let t0;const f=t=>{if(id!=run)return done(false);t0??=t;const u=Math.min(1,(t-t0)/ms),e=u*u*(3-2*u);
   for(const n in b)q[n]=a[n]+(b[n]-a[n])*e;
   if(k==2){q.open=Math.min(1,e*4);q.col=.55*Math.max(0,(e-.25)/.75)}
   if(k==3){q.col=.55+.45*Math.min(1,e/.6);q.open=1-Math.min(1,e/.6)**3;q.gap=Math.max(0,(e-.7)/.3)}
   drawCut();u<1?requestAnimationFrame(f):done(true)};
  requestAnimationFrame(f)});
}
$('cycle').onclick=e=>{const b=e.target.closest('button');if(b)stepTo([...document.querySelectorAll('#cycle button')].indexOf(b))};
$('cycleplay').onclick=async()=>{for(let k=0;k<4;k++){if(!await stepTo(k,null,1700))return;const id=run;await new Promise(d=>setTimeout(d,calm?1500:700));if(id!=run)return}};
$('arrow').innerHTML=`<path d="${arrows[0]}"/>`;drawCut();
}

/* crops used by the planner and the order screen: the seven SS and four CS-02 varieties of DIM-007, named as on the AI Experience page.
   Barley sprouts are not in DIM-007; they appear only in the planner's Bakery week mix, for the bread */
const crop={r:['Red radish','#a5606c'],d:['Daikon radish','#c2b8a0'],b:['Broccoli','#3f8a58'],p:['Green pea','#8fb49a'],s:['Black oil sunflower','#8a7340'],c:['Red cabbage','#5d6f86'],w:['Buckwheat','#b58d5f'],g:['Barley sprouts','#6b7d4e'],l:['Green leaf lettuce'],m:['Red leaf lettuce'],o:['Romaine'],k:['Curly kale']};

/* technology/capacity/ */
if($('grid')){
const mixes={'Bibimbap':{r:6,b:5,c:4,p:3,w:2},'Salad':{p:7,b:5,c:4,r:3,w:1},'Bakery week':{g:9,b:4,p:4,r:3}};
let mix='Bibimbap',grp=4;
/* plan view in metres: columns stand in pairs (0.4 gap), 2.3 walkway between pairs; rows 1.8 apart in groups of 5, 4.35 between groups */
const M=14,SW=.8*M,SD=1.2*M,gx=c=>M*(Math.floor(c/2)*4.3+(c%2)*1.2),gy=r=>M*(45.45-r*1.8-Math.floor(r/5)*3.75); // row 1 is at the bottom
$('mixes').innerHTML=Object.keys(mixes).map(k=>`<button type="button" data-m="${k}">${k}</button>`).join('');
$('groups').innerHTML=[1,2,3,4].map(k=>`<button type="button" data-g="${k}">${k}</button>`).join('');
before.push(plan);
function plan(){
 const cols=Object.entries(mixes[mix]).flatMap(([k,v])=>Array(v).fill(k));
 $('grid').innerHTML=cols.map((k,c)=>range(20).map(r=>{const on=r<grp*5;return `<rect x="${gx(c).toFixed(1)}" y="${gy(r).toFixed(1)}" width="${SW}" height="${SD}" rx="1.5" fill="${on?crop[k][1]:'none'}" stroke="${on?crop[k][1]:'#b9b5ac'}" stroke-width="1.4"/>`}).join('')).join('')+[1,2,3,4].map(g=>T(-26,gy(g*5-3)+20,g,g<=grp?'#1d1d1b':'#a9a59c','text-anchor="middle" font-size="28" font-weight="500"')).join('');
 $('crates').textContent=(grp*800).toLocaleString('en-US');
 $('tonnes').textContent=lang=='ko'?`하루 재배판 수, 약 ${grp}톤`:`trays a day, about ${grp} ${grp>1?'tonnes':'tonne'}`;
 $('mix').innerHTML=Object.entries(mixes[mix]).map(([k,v])=>`<li><span>${crop[k][0]}</span><i style="width:${v/9*100}%;background:${crop[k][1]}"></i><b>${(v*grp*40).toLocaleString('en-US')}</b></li>`).join('');
 document.querySelectorAll('[data-m]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===mix));
 document.querySelectorAll('[data-g]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.g===grp));
 translate();
}
$('mixes').onclick=e=>{if(e.target.dataset.m){mix=e.target.dataset.m;plan()}};
$('groups').onclick=e=>{if(e.target.dataset.g){grp=+e.target.dataset.g;plan()}};
}

/* technology/crops/: plants drawn on one ground line */
if($('croplist')){
const lf=(x,y,l,w,a,f)=>`<path transform="translate(${x} ${y}) rotate(${a})" d="M0 0C${-w} ${-l*.35} ${-w} ${-l*.85} 0 ${-l}C${w} ${-l*.85} ${w} ${-l*.35} 0 0ZM0 0V${-l*.8}" fill="#fff" stroke="#2f5d45" stroke-width="1.2"/>`;
const art=[
 range(13).map(k=>{const x=24+k*16,h=46+(k*17)%22,c='';return `<path d="M${x} 200v${-h}" stroke="#2f5d45" stroke-width="1.2"/>`+lf(x,202-h,20,9,-58,c)+lf(x,202-h,20,9,58,c)}).join(''),
 range(6).map(k=>{const x=30+k*36;return lf(x,200,86,15,-20,'#4a7d5a')+lf(x,200,96,16,3,'#7ba566')+lf(x,200,78,14,24,'#93b56b')}).join(''),
 range(2).map(k=>{const x=66+k*108;return [-62,62,-40,40,-18,18,0].map((a,j)=>lf(x,200,120-Math.abs(a)*.4,28,a,['#35614a','#35614a','#55835a','#55835a','#3f8a58','#3f8a58','#b5ca8a'][j])).join('')}).join(''),
 [-80,80,-58,58,-36,36,-14,14,0].map((a,j)=>lf(120,200,168-Math.abs(a)*.5,40,a,j<2?'#2c5441':j<4?'#3f6d50':j<6?'#66935c':j<8?'#93b56b':'#c5d69d')).join('')];
$('croplist').innerHTML=[['9 days','Microgreens',8],['21 days','Baby leaf',3],['31 days','Leafy greens',2],['61 days','Long-growing greens',1]].map((c,i)=>`<article><svg viewBox="0 0 240 200" aria-hidden="true">${art[i]}</svg><h3>${c[1]}</h3><b>${c[0]}</b><p class="soft">${c[2]} ${c[2]>1?'tiers':'tier'} harvested per shaft each day</p></article>`).join('');

}

/* technology/quality/: priorities */
if($('rank'))$('rank').innerHTML=['Quality','Production stability','Simple processes','Resource efficiency','Economics'].map((t,i)=>`<li style="width:${100-i*11}%">${t}</li>`).join('');

/* technology/videos/: titles as they appear on YouTube, in both languages */
if($('films'))$('films').innerHTML=[['From Modular Agricultural Manufacturing to Autonomous Agriculture – AI and Physical AI','11:03'],['Gravity-Descent Vertical Farm: Structure, Descent Control, Quality Loop and Resource Cycle (SS · CS)','7:13'],['Saessak Holdings | Production, Closed Loop & Our Own Distribution · Poultry Farm Drawings','6:08'],['Gravity-Descent Growing Shaft | Sprouts & Salad Greens · Concept Animation','2:50'],['Gravity-Descent Stacked Cultivation for Salad Leafy Greens: A Motorless Vertical Farm','4:39'],['Gravity-Descent Stacked Cultivation: A Motorless Vertical Sprout Farm (Patent Pending)','3:29']].map(([t,d])=>`<span lang="en">${t.replace('&','&amp;')}<i>${d}</i></span>`).join('');

/* business/order/ */
if($('goods')){
before.push(goods);
/* order screen: 5 kg boxes from Gongju. Varieties are planned, prices are to be announced, nothing is sent */
$('area').insertAdjacentHTML('beforeend',['Gongju','Sejong','Daejeon','Nonsan','Cheonan','Asan','Dangjin','Yesan','Hongseong','Buyeo'].map(c=>`<option value="${c}">${c}</option>`).join(''));
const kinds=[['Microgreens (SS)','Grown in nine days.',['r','d','b','p','s','c','w']],['Salad greens (CS-02)','Grown in 31 days. This module is under study.',['l','m','o','k']]],items=kinds.flatMap(g=>g[2]),cart={};
$('goods').innerHTML=kinds.map(([t,n,ks])=>`<div><h2>${t}</h2><p>${n}</p><ul>`+ks.map(k=>`<li><div><h3>${crop[k][0]}</h3><p>5 kg box, price to be announced</p></div><div class="qty"><button type="button" data-k="${k}" data-d="-1" data-own>−</button><output data-own data-q="${k}"></output><button type="button" data-k="${k}" data-d="1" data-own>+</button></div></li>`).join('')+'</ul></div>').join('');
function goods(){
 const ko=lang=='ko',n=items.reduce((a,k)=>a+(cart[k]||0),0);
 document.querySelectorAll('[data-q]').forEach(e=>e.textContent=cart[e.dataset.q]||0);
 document.querySelectorAll('[data-d]').forEach(e=>{const q=cart[e.dataset.k]||0,en=crop[e.dataset.k][0],up=e.dataset.d>0;e.disabled=up?q>98:!q;
  e.dataset.en=`${up?'Add':'Remove'} one box: ${en}`;KO[e.dataset.en]=`${KO[en]} 한 상자 ${up?'더하기':'빼기'}`;e.setAttribute('aria-label',ko?KO[e.dataset.en]:e.dataset.en)});
 $('okg').textContent=ko?`${n}상자, ${n*5}kg`:`${n} ${n==1?'box':'boxes'}, ${n*5} kg`;
}
$('goods').onclick=e=>{const b=e.target.closest('[data-d]');if(b){cart[b.dataset.k]=Math.min(99,Math.max(0,(cart[b.dataset.k]||0)+ +b.dataset.d));goods()}};

}

/* business/network/ */
if($('axes')){
const ax={'West axis':[['Paju',5.12],['Hwaseong',6.54],['Gongju',2.04],['Namwon',5.6]],'East axis':[['Pocheon',2.01],['North Yeoju',3.84],['Sangju',2.23],['Gyeongju',1.91],['Miryang',7.6]]};
$('axes').innerHTML=Object.entries(ax).map(([t,h])=>`<div><h3>${t}, north to south</h3><div>${h.map(([c,p])=>`<div class="hub${c=='Gongju'?' first':''}"><u></u><div><span>${c}${c=='Gongju'?', first hub':''}</span><div class="bar" style="width:${p/7.6*100}%"></div></div><b>${p.toFixed(1)}</b></div>`).join('')}</div></div>`).join('');

}

/* start in English, unless the link ends in #ko */
const wanted=()=>/^#(ko|en)$/.test(location.hash)?location.hash.slice(1):null;
setLang(wanted()||'en');
addEventListener('hashchange',()=>wanted()&&setLang(wanted()));
$('lang').onclick=()=>{setLang(lang=='ko'?'en':'ko');try{history.replaceState(null,'',lang=='ko'?'#ko':location.pathname+location.search)}catch{}};
}

/* visit count, public site only */
if(/^(www\.)?saessakholdings\.com$/.test(location.hostname)){
const g=document.createElement('script');
g.async=true;
g.dataset.goatcounter='https://saessak.goatcounter.com/count';
g.src='https://gc.zgo.at/count.js';
document.body.append(g);
}
