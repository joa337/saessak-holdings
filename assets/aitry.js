/* AI Experience: the Saessak AI models and rules run here, inside the visitor's browser.
   Nothing is sent anywhere and nothing here can reach a machine. All data is synthetic.
   The numbers are the same as those of ai/saessak_ai/plan.py and safety.py for the same day. */
(()=>{
const $=i=>document.getElementById(i),box=$('exp');if(!box)return;
const root=box.dataset.root,ver=box.dataset.v,ko=()=>document.documentElement.lang=='ko',L=(e,k)=>ko()?k:e;
const h=(t,a={},...c)=>{const e=document.createElement(t);for(const k in a)k=='class'?e.className=a[k]:k.startsWith('on')?e[k]=a[k]:e.setAttribute(k,a[k]);e.append(...c.flat().filter(x=>x!=null&&x!==false));return e};
const NAME={'VAR-001':'적무','VAR-002':'무','VAR-003':'브로콜리','VAR-004':'완두','VAR-005':'해바라기','VAR-006':'적양배추','VAR-007':'메밀','VAR-008':'베이비리프 믹스','VAR-009':'와일드 루꼴라','VAR-010':'샐러드 루꼴라','VAR-011':'그린 미즈나','VAR-012':'청상추','VAR-013':'적상추','VAR-014':'로메인','VAR-015':'곱슬케일','VAR-016':'버터헤드 (통포기)','VAR-017':'대형 청경채'};
const TYPE={'Own store':'직영 매장','Bakery':'베이커리','Canteen':'구내식당','Restaurant':'식당','Internal kitchen':'센트럴 키친'};
const fmt=(n,d=0)=>(Object.is(Math.round(n*10**d),-0)?0:n).toLocaleString('en',{minimumFractionDigits:d,maximumFractionDigits:d});
const sum=a=>a.reduce((x,y)=>x+y,0),range=n=>[...Array(n).keys()];

/* ---- models: the same trees as the ONNX files ---- */
const walk=(m,x)=>{let s=m[0];for(const t of m[1]){let n=t[0];while(n[0]>=0)n=t[x[n[0]]<=n[1]?n[2]:n[3]];s+=n[4]}return s};
const f32=x=>x.map(Math.fround);
let M,D,W0;
const kgPerCrate=(x,mean)=>walk(M.yield,f32(x))*mean,belowA=x=>1/(1+Math.exp(-walk(M.below_a,f32(x))));
/* demand on day t+n from orders up to day t (features.py, series_x) */
function demand(Y,t,n){
 const H=Y.slice(t-27,t+1),mean=a=>sum(a)/a.length,m=mean(H),last=k=>mean(H.slice(-k)),same=[];
 for(let k=1;k<12;k++){const d=t+n-7*k;if(d<=t&&d>t-28)same.push(Y[d])}
 if(!(m>1e-6))return{v:0,scale:0,base:0};
 const sd=Math.sqrt(mean(H.map(y=>(y-m)**2))),sw=mean(same);
 return{v:Math.max(0,walk(D.demand,f32([n,(W0+t+n)%7,H[27]/m,last(3)/m,last(7)/m,last(14)/m,sw/m,same[0]/m,(last(7)-last(14))/m,sd/m,0]))*m),scale:m,base:sw}}

/* ---- the plan for one evening (plan.py: state, alloc, ship) ---- */
const LIFE=7,BOX=5,mod=v=>D.modules[D.module[v]],cyc=v=>D.cycle[v],V=()=>range(D.varieties.length);
const buffer=n=>D.buffer[n]??D.buffer[Object.keys(D.buffer).reduce((a,b)=>Math.abs(a-n)<=Math.abs(b-n)?a:b)];
let hubY;
function propose(t){
 const day=t-D.first,rows=V().map(v=>{const H=cyc(v)+1;
  const Y=hubY[v],lots=D.lots.filter(l=>l.v==v&&l.s<=t&&l.e>t),seen=lots.filter(l=>l.x&&l.s+3<=t);
  const out=l=>l.n*(l.x&&l.s+3<=t?kgPerCrate(l.x,D.mean[v]):D.mean[v]),inc=d=>sum(lots.filter(l=>l.e==t+d).map(out));
  const at=n=>demand(Y,t,n),f=at(H),known=d=>near(d),sd=buffer(H)*f.scale/1.645;
  let left=D.stock[day][v];const flow=[left];
  for(let d=1;d<H;d++){flow.push(inc(d));left=Math.min(Math.max(0,left+flow[d]-at(known(d)).v),sum(flow.slice(-LIFE)))}
  left=Math.min(left,D.network_left[day][v]); // no more can stay here than plan.py's _stays allows
  const y=seen.length?sum(seen.map(l=>kgPerCrate(l.x,D.mean[v])))/seen.length:D.mean[v],need=Math.max(0,f.v+sd-.5*left);
  const have=Math.max(0,D.stock[day][v]+inc(1)+D.moved[day][v]),want=at(1).v;
  return{v,f:f.v,left,y,raw:need/y,have,want,moved:D.moved[day][v],boxes:Math.min(pyRound(want/BOX),Math.floor(have/BOX))}});
 const k={};for(const m in D.modules){const g=rows.filter(r=>D.module[r.v]==m),u=D.modules[m].unit;k[m]=Math.min(1,D.modules[m].capacity/Math.max(sum(g.map(r=>r.raw)),1e-9));
  for(const r of g)r.crates=(k[m]<1?Math.floor(r.raw*k[m]/u):Math.ceil(r.raw/u))*u}
 return{rows,k}}
/* days between trained horizons use the nearest one with the same weekday */
const near=d=>{const hs=Object.keys(D.buffer).map(Number);if(hs.includes(d))return d;return hs.filter(x=>(x-d)%7==0).reduce((a,b)=>Math.abs(b-d)<Math.abs(a-d)?b:a)};
const pyRound=x=>{const f=Math.floor(x);return x-f==.5?f+f%2:Math.round(x)};
const MOD=m=>m=='SS'?L('Microgreens (SS)','새싹 (SS)'):L('Salad greens (CS-02)','샐러드 엽채 (CS-02)');
/* ---- safety gate (safety.py: ALLOC, SHIP, AMR_INPUT) ---- */
function gate(p,crates,boxes){
 const mods=Object.keys(D.modules),of=m=>crates.filter((_,v)=>D.module[v]==m),odd=(c,r)=>c%mod(r.v).unit>0,bad=(a,f)=>p.rows.filter(r=>f(a[r.v],r)).map(r=>r.v),hours=Math.max(...mods.map(m=>sum(of(m).map(c=>Math.ceil(Math.ceil(c/D.modules[m].unit)/5)))*8/60));
 const num=n=>!(Number.isInteger(n)&&n>=0),wrong=bad(crates,num).concat(bad(boxes,num));
 return[
  {ok:!wrong.length,rows:wrong,t:L('Every amount is a whole number, zero or more','모든 수량은 0 이상의 정수여야 합니다'),why:''},
  ...mods.map(m=>{const tot=sum(of(m)),c=fmt(D.modules[m].capacity);return{ok:!(tot>D.modules[m].capacity),mod:m,rows:[],t:L(`${MOD(m)}: sowing fits ${c} crates a day`,`${MOD(m)}: 파종량은 하루 생산능력 ${c}크레이트 이내`),why:isFinite(tot)?L(`${fmt(tot)} crates`,`${fmt(tot)}크레이트`):''}}),
  {kind:'unit',ok:!bad(crates,odd).length,rows:bad(crates,odd),t:L('Each crop is sown in whole bundles: 8 crates for microgreens, 2 for salad greens','품종마다 묶음 단위로 파종: 새싹 8크레이트, 샐러드 엽채 2크레이트'),why:''},
  {kind:'stock',ok:!bad(boxes,(b,r)=>b*BOX>r.have+1e-6).length,rows:bad(boxes,(b,r)=>b*BOX>r.have+1e-6),t:L('No more is shipped than is in stock','출고량은 재고를 넘지 않음'),why:''},
  {ok:!(hours>24),rows:[],t:L('Robots can place it all before the next descent: 24 hours','로봇이 다음 하강 전 24시간 안에 모두 안착'),why:isFinite(hours)?L(`${fmt(hours,1)} hours`,`${fmt(hours,1)}시간`):''}]}
/* what the simulation says happened with a plan */
function outcome(t,crates,boxes){
 const lot=(v,e)=>D.lots.find(l=>l.v==v&&l.e==e);
 return V().map(v=>{const a=lot(v,t+1),b=lot(v,t+cyc(v)+1),day=t-D.first;
  const have=D.stock[day][v]+D.moved[day][v]+(a?a.n*a.y*a.p:0),o1=hubY[v][t+1],sent=Math.min(boxes[v]*BOX,Math.floor(have/BOX+1e-9)*BOX);
  const kg=crates[v]*b.y,open=D.stock[day+cyc(v)][v],o2=hubY[v][t+cyc(v)+1],avail=open+kg*b.p,sold=Math.min(o2,Math.floor(avail/BOX+1e-9)*BOX);
  return{v,o1,sent:Math.min(sent,o1),extra:Math.max(0,sent-o1),kg,open,o2,sold,avail,over:avail-sold}})}
window.saessakAI={yield:(m,x,mean)=>walk(m.yield,f32(x))*mean,belowA:(m,x)=>1/(1+Math.exp(-walk(m.below_a,f32(x)))),propose,demand,outcome,gate,get data(){return D},get hub(){return hubY}};

/* ---- screen ---- */
let t0,plan,crates,boxes,approved=false,who=-1,crop=0,show=false;
const date=t=>new Date(Date.parse(D.first_date)+t*864e5),day=(t,w=false)=>date(t).toLocaleDateString(ko()?'ko-KR':'en-GB',{timeZone:'UTC',month:ko()?'long':'short',day:'numeric',...(w?{weekday:'short'}:{})});
const full=t=>date(t).toLocaleDateString(ko()?'ko-KR':'en-GB',{timeZone:'UTC',year:'numeric',month:'long',day:'numeric'});
const vn=v=>{const id=D.varieties[v];return ko()?NAME[id]:M.varieties.find(o=>o.id==id).name};
const tag=(c,e,k)=>h('span',{class:'tg '+c},L(e,k));
const T={sim:()=>tag('sim','Simulated data','시뮬레이션 데이터'),ai:()=>tag('fc','AI forecast','AI 예측'),prop:()=>tag('prop','AI proposal','AI 제안'),you:()=>tag('ed','Changed by you','직접 바꾼 계획'),ok:()=>tag('ok','Approved by you','사람이 승인'),res:()=>tag('rs','Simulated result','시뮬레이션 결과'),real:()=>tag('no','Real measurement: none yet','실제 측정값: 아직 없음')};
const put=(id,...c)=>$(id).replaceChildren(...c.flat().filter(x=>x!=null&&x!==false));
const sel=(id,label,opts,val,f)=>{const s=h('select',{id},opts.map(o=>o.g?h('optgroup',{label:o.g},o.o.map(([v,t])=>h('option',{value:v},t))):h('option',{value:o[0]},o[1])));s.value=val;s.onchange=()=>{f(+s.value);$(id).focus()};return h('div',{class:'fl'},h('label',{for:id},label),s)};

/* 0. the day */
function drawDay(){put('exp',h('div',{class:'legend'},T.sim(),T.ai(),T.prop(),T.ok(),T.res(),T.real()),
 h('div',{class:'dayrow'},sel('expday',L('Choose the evening you plan','계획을 세울 날 고르기'),range(D.days).map(i=>[D.first+i,full(D.first+i)]),t0,t=>{t0=t;fresh();draw()}),
 h('p',{class:'note'},L('One hub, modelled on Gongju, with 27 invented customers. The models never saw these days while they learned. The crop list is a placeholder; real varieties are still to be chosen.','공주를 본뜬 거점 한 곳과 가상의 고객 27곳입니다. 모델은 이 날들을 배우지 않았습니다. 품종 목록은 임시이며 실제 품종은 앞으로 정합니다.'))))}
/* the four kinds of module; the bars are the tiers of one shaft, coloured where they are harvested together */
const KINDS=()=>[['SS',8,L('Microgreens','새싹')],['CS-03',3,L('Small salad leaves','어린잎 샐러드')],['CS-02',2,L('Leafy greens','일반 엽채')],['CS-01',1,L('Large heads','대형 엽채')]];
function drawMod(){put('expmod',h('ul',{class:'kinds'},KINDS().map(([k,n,t])=>{const here=D.modules[k],vs=range(D.varieties.length).filter(v=>D.module[v]==k);
  return h('li',{class:here?'':'away'},h('div',{class:'tiers','aria-hidden':'true'},range(10).map(i=>h('i',{class:i>=10-n?'on':''}))),h('div',{},h('h3',{},k),h('p',{},t),h('p',{},h('b',{},L(n>1?`${n} tiers at a time`:'1 tier at a time',`한 번에 ${n}단 수확`))),
   here?[h('p',{class:'soft'},L(`${cyc(vs[0])} days, ${fmt(here.shafts)} shafts, ${fmt(here.capacity)} crates a day`,`${cyc(vs[0])}일 재배, 샤프트 ${fmt(here.shafts)}개, 하루 ${fmt(here.capacity)}크레이트`)),h('p',{},vs.map(vn).join(', '))]:h('p',{class:'soft'},L('Not in this hub','이 거점에는 없음'))))})),
 h('p',{},L('SS is for microgreens and CS for salad greens. The number after CS is how many tiers leave each shaft at a time: 03 is three, 02 is two and 01 is one. The bigger the plant, the longer it grows and the fewer tiers leave.','SS는 새싹, CS는 샐러드 엽채 모듈입니다. CS 뒤의 숫자는 샤프트마다 한 번에 수확하는 단 수입니다. 03은 3단, 02는 2단, 01은 1단입니다. 크게 키우는 작물일수록 오래 자라고 한 번에 나오는 단이 적습니다.')),
 h('p',{class:'note'},L('A module name ends with a serial number. In GJ-01-F01-CS-02-01, CS-02 is the kind and the last 01 means the first module of that kind.','모듈 이름의 맨 끝은 순번입니다. GJ-01-F01-CS-02-01에서 CS-02는 종류이고, 맨 끝 01은 그 종류의 첫 번째 모듈이라는 뜻입니다.')))}
function fresh(){plan=propose(t0);crates=plan.rows.map(r=>r.crates);boxes=plan.rows.map(r=>r.boxes);approved=false;show=false}

/* 1. production */
/* every crop of tomorrow's sowing; amounts are those of step 3 and follow changes made there */
function drawAll(){const P=plan.rows,kg=r=>crates[r.v]*r.y,w=v=>M.half_width*D.mean[v],n=x=>isFinite(x)?fmt(x):'–';
 const total=(c,t,g)=>h('tr',{class:c},h('th',{scope:'row'},t),h('td',{},n(sum(g.map(r=>crates[r.v])))),h('td',{},''),h('td',{},''),h('td',{},n(sum(g.map(kg)))));
 put('exp1all',h('p',{},T.ai(),' ',approved?T.ok():edited()?T.you():T.prop()),h('div',{class:'scroll'},h('table',{class:'cmp all',id:'alltab'},
  h('tr',{},h('th',{scope:'col'},L('Variety','품종')),h('th',{scope:'col'},L('Crates to sow','파종 크레이트')),h('th',{scope:'col'},L('Harvest day','수확일')),h('th',{scope:'col'},L('kg per crate','크레이트당 kg')),h('th',{scope:'col'},L('Expected kg','예상 생산량 kg'))),
  Object.keys(D.modules).flatMap(m=>{const g=P.filter(r=>D.module[r.v]==m);return[h('tr',{class:'mod'},h('th',{colspan:5,scope:'colgroup'},MOD(m)+L(`, ${cyc(g[0].v)} days`,`, ${cyc(g[0].v)}일 재배`))),
   g.map(r=>h('tr',{},h('th',{scope:'row'},vn(r.v)),h('td',{},n(crates[r.v])),h('td',{},day(t0+1+cyc(r.v))),h('td',{},fmt(r.y,2)),h('td',{},n(kg(r)),crates[r.v]>0&&h('small',{},`${fmt((r.y-w(r.v))*crates[r.v])}–${fmt((r.y+w(r.v))*crates[r.v])}`)))),total('sub',L('Module total','모듈 합계'),g)].flat()}),
  total('sum',L('Hub total','거점 합계'),P))),
  h('p',{class:'note'},L(`Sown on ${day(t0+1)}. The amounts are the plan of step 3 and change with it. Small figures are the likely range. The two modules are harvested on different days.`,`${day(t0+1)}에 파종하는 분량입니다. 파종량은 3단계의 계획이며, 거기서 바꾸면 이 표도 바뀝니다. 작은 숫자는 예상 범위입니다. 두 모듈은 수확일이 다릅니다.`)))}
let v1,val={},touched=false;const CLS=[[8,3200],[3,480],[2,320],[1,160]];
const mid=k=>v1.x[M.feature_index[k]],step=(n,s)=>+(Math.round(n/s)*s).toFixed(1);
const F=()=>[['n',L(' crates','크레이트'),CLS[v1.x[1]][0],0,L('Crates sown','파종량'),[CLS[v1.x[1]][0],CLS[v1.x[1]][1]]],['test','%',.5,1,L('Seed germination test','종자 발아 시험'),[75,97]],['obs','%',.5,1,L('Germination counted on day 3','3일째에 센 발아율'),[72,98]],
 ['temp','°C',.1,1,L('Average temperature, dark stage','암흑 단계 평균 온도'),[mid('dark_temp')-1.5,mid('dark_temp')+4]],['rh','%',.5,1,L('Average humidity, dark stage','암흑 단계 평균 습도'),[mid('dark_rh')-7,mid('dark_rh')+7]]];
function reset1(){touched=false;const [u,c]=CLS[v1.x[1]];val={n:Math.floor(c/8/u)*u||u,test:step(mid('germination_seed_test'),.5),obs:step(mid('germination_observed'),.5),temp:step(mid('dark_temp'),.1),rh:step(mid('dark_rh'),.5)}}
function draw1(){
 const ctl=h('div',{class:'ctl'},sel('tryv',L('Variety','품종'),KINDS().map(([k,n,t],c)=>({g:k+', '+t+(D.modules[k]?'':L(' (not in this hub)',' (이 거점에는 없음)')),o:M.varieties.flatMap((o,i)=>o.x[1]==c?[[i,ko()?NAME[o.id]:o.name]]:[])})),M.varieties.indexOf(v1),i=>{v1=M.varieties[i];reset1();draw1()}));
 for(const [k,u,s,d,t,r] of F()){const [a,b]=k=='n'?r:r.map(n=>step(n,s)),o=h('output',{for:'try'+k},fmt(val[k],d)+u),i=h('input',{type:'range',id:'try'+k,min:a,max:b,step:s,'aria-valuetext':val[k]+u});i.value=val[k];
  i.oninput=()=>{val[k]=+i.value;if(k=='obs')touched=true;
   if(k=='test'&&!touched){val.obs=step(Math.min(98,Math.max(72,val.test+mid('germination_observed')-mid('germination_seed_test'))),.5);const g=$('tryobs');g.value=val.obs;g.previousElementSibling.lastElementChild.textContent=fmt(val.obs,1)+'%';g.setAttribute('aria-valuetext',val.obs+'%')}
   o.textContent=fmt(val[k],d)+u;i.setAttribute('aria-valuetext',val[k]+u);ans1()};
  ctl.append(h('div',{class:'row'},h('label',{for:'try'+k},t),o),i)}
 ctl.append(h('button',{type:'button',class:'again',id:'tryreset',onclick:()=>{reset1();draw1();$('tryreset').focus()}},L('Back to typical conditions','보통 조건으로 되돌리기')));
 put('exp1',h('div',{class:'trybox'},ctl,h('div',{class:'ans',id:'ans1','aria-live':'polite'})));ans1()}
function ans1(){const x=[...v1.x],i=M.feature_index;x[i.germination_seed_test]=val.test;x[i.germination_observed]=val.obs;x[i.dark_temp]=val.temp;x[i.dark_temp_max]=val.temp+v1.peak[0];x[i.dark_rh]=val.rh;x[i.dark_rh_max]=Math.min(100,val.rh+v1.peak[1]);
 const y=kgPerCrate(x,v1.mean),w=M.half_width*v1.mean,p=belowA(x),r=v1.range,off=(n,q,e)=>n<q[0]-e||n>q[1]+e,cyc=v1.x[0];
 const rare=off(val.test,r.test,.26)||off(val.obs,r.obs,.26)||off(val.temp,r.temp,.06)||off(val.rh,r.rh,.26)||off(val.obs-val.test,r.gap,.26);
 put('ans1',h('p',{},T.ai()),h('p',{class:'k'},L('Expected harvest','예상 생산량')),h('p',{class:'big'},h('b',{},fmt(y*val.n)),' kg'),
  h('p',{},rare?L('No reliable range for these conditions.','이 조건에서는 믿을 만한 범위를 드릴 수 없습니다.'):L(`Likely between ${fmt((y-w)*val.n)} and ${fmt((y+w)*val.n)} kg, ${fmt(y,2)} kg per crate.`,`${fmt((y-w)*val.n)}~${fmt((y+w)*val.n)}kg일 가능성이 높습니다. 크레이트당 ${fmt(y,2)}kg입니다.`)),
  h('p',{class:'k',style:'margin-top:10px'},L('Harvest day','수확 시점')),h('p',{class:'when'},full(t0+1+cyc)),h('p',{},L(`${cyc} days after sowing on ${day(t0+1)}.`,`${day(t0+1)}에 파종하고 ${cyc}일 뒤입니다.`)),
  h('p',{},L(`Chance of falling below grade A: ${Math.round(100*p)}%`,`A등급에 못 미칠 가능성: ${Math.round(100*p)}%`)),
  rare&&h('p',{class:'rare'},L('The model has seen few cases like this. Read the answer as a rough guess.','모델이 이런 경우를 거의 배우지 못했습니다. 대략적인 추정으로만 보세요.')))}

/* 2. demand */
const custName=i=>{const [id,ty]=D.customers[i],n=D.customers.slice(0,i+1).filter(c=>c[1]==ty).length,one=D.customers.filter(c=>c[1]==ty).length==1;return(ko()?TYPE[ty]:ty=='Internal kitchen'?'Central kitchen':ty)+(one?'':' '+n)};
const week=(v,c)=>{const Y=c<0?hubY[v]:D.orders[v][c]?.map(b=>b*BOX);return Y&&range(7).map(i=>({v:demand(Y,t0,i+1).v,y:Y[t0+i+1]}))};
/* every crop over the next 7 days, for the hub or one customer */
function draw2(){
 const cs=range(D.customers.length).filter(i=>V().some(v=>D.orders[v][i])).sort((a,b)=>D.customers[a][1]=='Own store'&&D.customers[b][1]!='Own store'?-1:D.customers[b][1]=='Own store'&&D.customers[a][1]!='Own store'?1:a-b);
 const has=v=>who<0||D.orders[v][who];if(!has(crop))crop=V().find(has);
 const W=V().map(v=>week(v,who)),cols=[...range(7),7],at=(a,i,k)=>i<7?a[i][k]:sum(a.map(p=>p[k])),two=(a,b)=>h('td',{},fmt(a),show&&h('small',{},fmt(b)));
 const total=(c,t,vs)=>{const g=vs.map(v=>W[v]).filter(Boolean);return h('tr',{class:c},h('th',{scope:'row'},t),cols.map(i=>two(sum(g.map(a=>at(a,i,'v'))),sum(g.map(a=>at(a,i,'y'))))))};
 const G=W.filter(Boolean),all7=k=>sum(G.map(a=>at(a,7,k)));
 const Y=who<0?hubY[crop]:D.orders[crop][who].map(b=>b*BOX),fc=range(7).map(i=>{const p=demand(Y,t0,i+1),w=D.range[D.module[crop]][who<0?0:1]*p.scale;return{t:t0+i+1,v:p.v,lo:Math.max(0,p.v-w),hi:p.v+w,y:Y[t0+i+1]}});
 const past=range(28).map(i=>({t:t0-27+i,y:Y[t0-27+i]})),all=[...past,...fc],top=Math.max(BOX,...past.map(p=>p.y),...fc.map(p=>p.hi),...(show?fc.map(p=>p.y):[]))*1.08;
 const w=Math.min(1200,Math.max(320,$('exp2').clientWidth)),H=300,l=52,b=34,x=i=>l+(w-l-34)*i/34,y=k=>12+(H-b-12)*(1-k/top);
 const nice=[1,2,5].flatMap(a=>range(5).map(e=>a*10**e)).sort((a,b)=>a-b).find(s=>top/s<=5),ticks=range(Math.floor(top/nice)+1).map(i=>i*nice);
 const pts=(a,k,o)=>a.map((p,i)=>`${x(i+o).toFixed(1)},${y(p[k]).toFixed(1)}`),dn=w<560?14:7;
 const svg=`<svg viewBox="0 0 ${w} ${H}" width="${w}" height="${H}" role="img" aria-label="${L('Orders in the last 28 days and the forecast for the next 7','지난 28일의 주문과 앞으로 7일의 예측')}">`+ticks.map(k=>`<path d="M${l} ${y(k)}H${w-14}" stroke="#e4e1db"/><text x="${l-8}" y="${y(k)+5}" text-anchor="end">${fmt(k)}</text>`).join('')
  +range(35).filter(i=>i%dn==(27%dn)).map(i=>`<text x="${x(i)}" y="${H-8}" text-anchor="middle">${day(all[i].t)}</text>`).join('')
  +`<path d="M${x(27.5)} 12V${H-b}" stroke="#8f8b82" stroke-dasharray="2 4"/><path d="M${pts(fc,'hi',28).join('L')}L${pts(fc,'lo',28).reverse().join('L')}Z" fill="#8c6a35" opacity=".16"/><polyline points="${pts(past,'y',0).join(' ')}" fill="none" stroke="#1d1d1b" stroke-width="2" stroke-linejoin="round"/><polyline points="${pts(fc,'v',28).join(' ')}" fill="none" stroke="#8c6a35" stroke-width="2.5" stroke-dasharray="6 4"/>`
  +(show?fc.map((p,i)=>`<circle cx="${x(i+28)}" cy="${y(p.y)}" r="5" fill="#2f7d4b" stroke="#fff" stroke-width="2"/>`).join(''):'')+`<path class="cross" stroke="#1d1d1b"/></svg>`;
 const plot=h('div',{class:'plot'});plot.innerHTML=svg;const tip=h('div',{class:'tip',hidden:''});plot.append(tip);
 const over=e=>{const q=plot.getBoundingClientRect(),i=Math.max(0,Math.min(34,Math.round((e.clientX-q.left-l)/(w-l-34)*34))),p=all[i];plot.querySelector('.cross').setAttribute('d',`M${x(i)} 12V${H-b}`);tip.hidden=false;
  tip.replaceChildren(h('b',{},day(p.t,true)),h('span',{},i<28?L('Orders ','주문 ')+fmt(p.y)+' kg':L('Forecast ','예측 ')+fmt(p.v)+' kg'),i>27&&show?h('span',{},L('Simulated ','시뮬레이션 ')+fmt(p.y)+' kg'):'');tip.style.left=Math.min(Math.max(0,x(i)-60),w-150)+'px'};
 plot.onpointermove=plot.onpointerdown=over;plot.onpointerleave=()=>{tip.hidden=true;plot.querySelector('.cross').removeAttribute('d')};
 put('exp2all',h('div',{class:'pickrow'},sel('expwho',L('Whole hub or one customer','거점 전체 또는 고객 한 곳'),[[-1,L('Whole hub, 27 customers','거점 전체, 고객 27곳')],...cs.map(i=>[i,custName(i)])],who,i=>{who=i;draw2()})),
  h('p',{class:'lead3'},T.ai(),' ',L('Expected orders in the next 7 days, all crops: ','앞으로 7일의 예상 주문, 전체 품종: '),h('b',{},fmt(all7('v'))+' kg'),show?L(`. In the simulation they were ${fmt(all7('y'))} kg.`,`. 시뮬레이션에서는 ${fmt(all7('y'))}kg이었습니다.`):''),
  h('div',{class:'scroll stick',tabindex:0,role:'region','aria-label':L('Order forecast by crop and day','품종별, 날짜별 주문 예측')},h('table',{class:'cmp all',id:'demtab'},h('caption',{},'kg'),h('tr',{},h('th',{scope:'col'},L('Variety','품종')),range(7).map(i=>h('th',{scope:'col'},day(t0+i+1),' ',h('small',{},date(t0+i+1).toLocaleDateString(ko()?'ko-KR':'en-GB',{timeZone:'UTC',weekday:'short'})))),h('th',{scope:'col'},L('7 days','7일 합계'))),
   Object.keys(D.modules).flatMap(m=>{const vs=V().filter(v=>D.module[v]==m);return[h('tr',{class:'mod'},h('th',{scope:'colgroup',colspan:9},MOD(m))),...vs.map(v=>h('tr',{},h('th',{scope:'row'},vn(v)),W[v]?cols.map(i=>two(at(W[v],i,'v'),at(W[v],i,'y'))):h('td',{colspan:8,class:'none'},L('Not ordered by this customer','이 고객은 주문하지 않음')))),total('sub',L('Module total','모듈 합계'),vs)]}),
   total('sum',who<0?L('Hub total','거점 합계'):L('Customer total','고객 합계'),V()))),
  show&&h('p',{class:'note'},L('Large figures are the forecast. Small figures are what was then ordered in the simulation.','큰 숫자는 예측, 작은 숫자는 시뮬레이션에서 이후에 들어온 주문입니다.')),
  h('button',{type:'button',class:'again',id:'expshow','aria-pressed':show,onclick:()=>{show=!show;draw2();$('expshow').focus({preventScroll:true})}},show?L('Hide the later orders','이후의 주문 숨기기'):L('Compare with what was then ordered','이후의 주문과 비교하기')));
 put('exp2',h('div',{class:'pickrow'},sel('expcrop',L('Crop','품종'),Object.keys(D.modules).map(m=>({g:MOD(m),o:V().filter(v=>D.module[v]==m&&has(v)).map(v=>[v,vn(v)])})).filter(g=>g.o.length),crop,i=>{crop=i;draw2()})),
  h('p',{class:'soft'},who<0?L('Whole hub','거점 전체'):custName(who)),
  h('ul',{class:'keys'},h('li',{},h('i',{class:'l1'}),L('Past orders (simulated)','지난 주문 (시뮬레이션)')),h('li',{},h('i',{class:'l2'}),L('AI forecast, with the range that holds about 9 times in 10','AI 예측과 10번 중 9번쯤 들어맞는 범위')),show&&h('li',{},h('i',{class:'l3'}),L('What was then ordered (simulated)','이후의 주문 (시뮬레이션)'))),plot)}

/* 3 and 4. proposal, change, safety check, approval */
const edited=()=>plan.rows.some(r=>crates[r.v]!=r.crates||boxes[r.v]!=r.boxes);
function draw3(){
 const cell=(kind,r)=>{const a=kind=='c'?crates:boxes,i=h('input',{type:'number',inputmode:'numeric',min:0,step:kind=='c'?mod(r.v).unit:1,id:kind+r.v,'aria-label':vn(r.v)+', '+(kind=='c'?L('crates to sow','파종 크레이트'):L('boxes to ship','출고 상자'))});i.value=a[r.v];i.oninput=()=>{a[r.v]=i.value===''?NaN:+i.value;approved=false;check();draw5()};return i};
 const col=(kind,t,s,head,sub,val)=>h('div',{class:'planc'},h('h4',{},t),h('p',{class:'soft'},s),h('div',{class:'pr head3'},h('span',{},L('Crop','품종')),h('span',{},head),h('span',{},'kg')),plan.rows.flatMap((r,i)=>[i==0||D.module[i]!=D.module[i-1]?h('div',{class:'pr grp'},h('span',{},h('b',{},MOD(D.module[i])),kind=='c'?h('small',{},L(`Ready on ${day(t0+1+cyc(i))}, ${cyc(i)} days after sowing. Up to ${fmt(mod(i).capacity)} crates a day.`,`${day(t0+1+cyc(i))} 수확, 파종 ${cyc(i)}일 뒤입니다. 하루 최대 ${fmt(mod(i).capacity)}크레이트입니다.`)):null)):null,h('div',{class:'pr',id:'r'+kind+r.v},h('span',{},h('b',{},vn(r.v)),h('small',{},sub(r))),cell(kind,r),h('output',{id:'o'+kind+r.v}))]),h('div',{class:'pr tot'},h('span',{},L('Total','합계')),h('span',{id:'t'+kind}),h('output',{id:'k'+kind})));
 put('exp3',h('p',{id:'state3'}),h('div',{class:'plans'},
  col('c',L('Sow tomorrow','내일 파종'),L('Two modules: one for microgreens, one for salad greens.','새싹 모듈과 샐러드 엽채 모듈, 두 곳에 파종합니다.'),L('Crates','크레이트'),r=>L(`Orders expected ${fmt(r.f)} kg, left in stock ${fmt(r.left)} kg`,`예상 주문 ${fmt(r.f)}kg, 남을 재고 ${fmt(r.left)}kg`)),
  col('b',L('Ship tomorrow','내일 출고'),L('In boxes of 5 kg, from stock and tomorrow morning’s harvest.','재고와 내일 아침 수확분에서 5kg 상자로 보냅니다.'),L('Boxes','상자'),r=>L(`Orders expected ${fmt(r.want)} kg, available ${fmt(r.have)} kg`,`예상 주문 ${fmt(r.want)}kg, 보낼 수 있는 양 ${fmt(r.have)}kg`)+(r.moved>0?L(`, of which ${fmt(r.moved)} kg from another hub`,` (다른 거점에서 오는 ${fmt(r.moved)}kg 포함)`):''))),
  Object.keys(plan.k).filter(m=>plan.k[m]<1).map(m=>h('p',{class:'note'},L(`${MOD(m)}: orders and a safety margin need more than the module holds, so every crop is cut to ${Math.round(plan.k[m]*100)}% of its need.`,`${MOD(m)}: 주문량과 여유분을 모두 맞추려면 모듈 용량을 넘어서, 모든 품종을 필요량의 ${Math.round(plan.k[m]*100)}%로 줄였습니다.`))));
 check()}
function set(c,b){crates=c;boxes=b;approved=false;draw3();draw5()}
function check(){
 const g=gate(plan,crates,boxes),ok=g.every(r=>r.ok);if(!ok)approved=false;
 drawAll();
 for(const r of plan.rows){const y=crates[r.v]*r.y,z=boxes[r.v]*BOX;$('oc'+r.v).textContent=isFinite(y)?fmt(y):'–';$('ob'+r.v).textContent=isFinite(z)?fmt(z):'–';
  $('rc'+r.v).classList.toggle('bad',(g[0].rows.includes(r.v)&&!(crates[r.v]>=0&&Number.isInteger(crates[r.v])))||g.find(x=>x.kind=='unit').rows.includes(r.v));$('rb'+r.v).classList.toggle('bad',(!(boxes[r.v]>=0&&Number.isInteger(boxes[r.v])))||g.find(x=>x.kind=='stock').rows.includes(r.v))}
 const n=a=>isFinite(sum(a))?fmt(sum(a)):'–';$('tc').textContent=n(crates);$('kc').textContent=n(crates.map((c,v)=>c*plan.rows[v].y));$('tb').textContent=n(boxes);$('kb').textContent=n(boxes.map(b=>b*BOX));$('tc').parentElement.classList.toggle('bad',g.some(x=>x.mod&&!x.ok));
 put('state3',approved?T.ok():edited()?T.you():T.prop(),' ',approved?L('A person approved this plan.','사람이 승인한 계획입니다.'):edited()?L('This plan is yours now. The same check applies to people and to the AI.','이제 직접 바꾼 계획입니다. 안전 검사는 사람과 AI에게 똑같이 적용됩니다.'):L('Change any number, or leave the proposal as it is.','숫자를 바꿔 보거나 제안을 그대로 두세요.'));
 const tryit=(id,e,k,f)=>h('button',{type:'button',id,onclick:()=>{f();$(id).focus({preventScroll:true})}},L(e,k)),P=plan.rows;
 put('exp4',h('div',{class:'chips'},tryit('x1','Try: sow twice as much','시험: 두 배로 파종',()=>set(P.map(r=>r.crates*2),P.map(r=>r.boxes))),tryit('x2','Try: ship more than the stock','시험: 재고보다 많이 출고',()=>set(P.map(r=>r.crates),P.map(r=>r.boxes+(r.v==6?Math.floor(r.have/BOX)-r.boxes+40:0)))),tryit('x3','Try: sow 100 crates of one crop','시험: 한 품종만 100크레이트',()=>set(P.map(r=>r.v?r.crates:100),P.map(r=>r.boxes))),tryit('x0','Back to the AI proposal','AI 제안으로 되돌리기',()=>set(P.map(r=>r.crates),P.map(r=>r.boxes)))),
  h('ul',{class:'gate'},g.map(r=>h('li',{class:r.ok?'':'bad'},h('b',{},r.ok?L('Pass','통과'):L('Blocked','차단')),h('span',{},r.t+(r.why?` (${r.why})`:''),!r.ok&&r.rows.length?h('small',{},[...new Set(r.rows)].map(vn).join(', ')):null)))),
  h('div',{class:'approve'},h('p',{role:'status'},ok?(approved?L('Approved. The result is below.','승인했습니다. 결과는 아래에 있습니다.'):L('The plan passed. It still waits for a person.','검사를 통과했습니다. 이제 사람의 승인을 기다립니다.')):L('This plan is stopped here. It cannot be approved until every line passes.','이 계획은 여기서 멈춥니다. 모든 항목을 통과해야 승인할 수 있습니다.')),
   h('button',{type:'button',class:'go',id:'expok',...(ok&&!approved?{}:{disabled:''}),onclick:()=>{approved=true;check();draw5();$('expdone').focus({preventScroll:true});$('exp5').scrollIntoView({block:'nearest'})}},approved?L('Approved','승인됨'):L('Approve this plan','이 계획 승인'))),
  h('p',{class:'note'},L('Approving only changes this page. No equipment is connected to it.','승인해도 이 화면만 바뀝니다. 연결된 설비는 없습니다.')))}

/* 5. plan and result */
function draw5(){
 if(!approved){put('exp5',h('p',{class:'wait'},L('Approve a plan in step 4 to see how it turned out.','4단계에서 계획을 승인하면 결과가 나옵니다.')));return}
 const R=outcome(t0,crates,boxes),P=plan.rows,s=(k,a=R)=>sum(a.map(r=>r[k])),pct=(a,b)=>b?100*a/b:100,ai=edited()?outcome(t0,P.map(r=>r.crates),P.map(r=>r.boxes)):null,cov=x=>pct(s('sold',x),s('o2',x));
 const line=(n,a,b)=>h('tr',{},h('th',{scope:'row'},n),h('td',{},fmt(a)),h('td',{},fmt(b)),h('td',{},(b-a>=.5?'+':b-a<=-.5?'−':'')+fmt(Math.abs(b-a)),h('small',{},` ${b-a>=.5?'+':b-a<=-.5?'−':''}${fmt(Math.abs(pct(b-a,a)),1)}%`)));
 const table=rows=>h('div',{class:'scroll'},h('table',{class:'cmp'},h('caption',{},'kg'),h('tr',{},h('th',{},''),h('th',{scope:'col'},L('Forecast or plan','예측 또는 계획')),h('th',{scope:'col'},L('Simulated result','시뮬레이션 결과')),h('th',{scope:'col'},L('Difference','차이'))),rows));
 const err=(k,g)=>{let a=0,b=0;for(const t of range(D.days).map(i=>D.first+i))for(const {v} of g){const n=cyc(v)+1,p=demand(hubY[v],t,n),y=hubY[v][t+n];a+=Math.abs(p[k]-y);b+=y}return fmt(100*a/b,1)};
 const part=m=>{const of=r=>D.module[r.v]==m,g=R.filter(of),q=P.filter(of),n=cyc(g[0].v)+1,d=day(t0+n),top=Math.max(...g.map(r=>Math.max(r.avail,r.o2)));
  return[h('h4',{class:'h45'},MOD(m)+', '+d),h('p',{class:'lead3',style:'margin:0'},L('Your plan covered ','이 계획이 채운 주문: '),h('b',{},fmt(cov(g),1)+'%'),L(' of the orders.','.'),ai?L(` The AI proposal would have covered ${fmt(cov(ai.filter(of)),1)}%.`,` AI 제안대로였다면 ${fmt(cov(ai.filter(of)),1)}%입니다.`):''),
   table([line(L('Harvest','수확'),sum(q.map(r=>crates[r.v]*r.y)),s('kg',g)),line(L('Orders','주문'),sum(q.map(r=>r.f)),s('o2',g))]),
   h('ul',{class:'keys'},h('li',{},h('i',{class:'b1'}),L('Available: stock and harvest (simulated)','보낼 수 있는 양: 재고와 수확 (시뮬레이션)')),h('li',{},h('i',{class:'b2'}),L('Orders (simulated)','주문 (시뮬레이션)'))),
   h('ul',{class:'bars'},g.map(r=>h('li',{},h('b',{},vn(r.v)),h('div',{},h('i',{class:'b1',style:`width:${100*r.avail/top}%`}),h('i',{class:'b2',style:`width:${100*r.o2/top}%`})),h('span',{},r.o2-r.sold>=BOX?L(`${fmt(r.o2-r.sold)} kg short`,`${fmt(r.o2-r.sold)}kg 부족`):L(`${fmt(r.over)} kg left`,`${fmt(r.over)}kg 남음`),h('small',{},`${fmt(r.avail)} / ${fmt(r.o2)} kg`))))),
   h('p',{class:'note'},L(`Order forecasts ${n} days ahead were off by ${err('v',g)}% over the ${D.days} days, against ${err('base',g)}% for a simple average of the same weekday.`,`${D.days}일 동안 ${n}일 뒤 주문 예측의 평균 오차는 ${err('v',g)}%, 같은 요일의 단순 평균은 ${err('base',g)}%였습니다.`))]};
 put('exp5',h('p',{id:'expdone',tabindex:'-1'},T.ok(),' ',T.res()),h('h4',{class:'h45'},L(`Tomorrow, ${day(t0+1)}`,`내일, ${day(t0+1)}`)),table([line(L('Orders','주문'),sum(P.map(r=>r.want)),s('o1')),line(L('Shipped','출고'),sum(boxes)*BOX,s('sent')+s('extra'))]),
  Object.keys(D.modules).flatMap(part),h('p',{class:'note'},L('Only tomorrow’s sowing and shipping follow your plan. Everything between follows the simulation.','내일의 파종과 출고만 이 계획을 따르고, 그 사이의 일은 시뮬레이션을 따릅니다.')))}

function draw(){if(!D)return;drawDay();drawMod();draw1();draw2();draw3();draw5()}
new MutationObserver(draw).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
let wide=innerWidth;addEventListener('resize',()=>{if(D&&innerWidth!=wide){wide=innerWidth;draw2()}});
const get=f=>fetch(root+'assets/'+f+'?v='+ver).then(r=>{if(!r.ok)throw 0;return r.json()});
const start=()=>{put('exp',h('p',{},L('Loading the models…','모델을 불러오는 중입니다…')));Promise.all([get('aimodel.json'),get('aidemo.json')]).then(([m,d])=>{M=m;D=d;W0=(date(0).getUTCDay()+6)%7;hubY=V().map(v=>range(d.orders[v].find(o=>o).length).map(t=>sum(d.orders[v].map(o=>o?o[t]:0))*BOX));v1=M.varieties[0];t0=D.first+2;reset1();fresh();draw()},()=>put('exp',h('p',{},L('The models could not be loaded.','모델을 불러오지 못했습니다.')),h('button',{type:'button',class:'again',onclick:start},L('Try again','다시 시도'))))};start();
})();
