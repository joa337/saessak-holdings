/* Look up a word: short explanations first, then the public field dictionary. Runs in the visitor's browser. */
(()=>{
const box=document.getElementById('words');if(!box)return;
const root=box.dataset.root,ver=box.dataset.v,ko=()=>document.documentElement.lang=='ko',L=(e,k)=>ko()?k:e;
const h=(t,a={},...c)=>{const e=document.createElement(t);for(const k in a)k=='class'?e.className=a[k]:e.setAttribute(k,a[k]);e.append(...c.filter(x=>x!=null));return e};
const G=[ // [search words, English title, Korean title, English text, Korean text]
['lot batch 로트','LOT','LOT (로트)','Crates of one variety sown on the same day in the same module. Every record follows this number from seed to sale.','같은 날 같은 모듈에 파종한 한 품종의 크레이트 묶음입니다. 종자부터 판매까지 모든 기록이 이 번호를 따라갑니다.'],
['crate tray 크레이트 재배판 판','Crate','크레이트 (재배판)','The tray the plants grow in. It enters at the top of a shaft and leaves at the bottom.','작물이 자라는 판입니다. 샤프트 위로 들어가 아래로 나옵니다.'],
['shaft 샤프트','Shaft','샤프트','A vertical column of stacked crates that descends as the lowest crates are harvested.','크레이트가 층층이 쌓인 수직 기둥입니다. 맨 아래를 수확하면 전체가 내려옵니다.'],
['module 모듈','Module','모듈','A block of shafts run together. SS modules have 20 columns and 20 rows of shafts.','함께 운영하는 샤프트 묶음입니다. SS 모듈은 가로 20줄, 세로 20줄입니다.'],
['ss microgreens 새싹 마이크로그린','SS','SS','The module type for microgreens. Eight tiers are harvested at a time, nine days after sowing.','마이크로그린(새싹)용 모듈입니다. 파종 9일 뒤 한 번에 8단씩 수확합니다.'],
['cs leafy salad 엽채 샐러드 상추','CS','CS','The module type for salad and leafy greens. One, two or three tiers are harvested at a time.','샐러드와 엽채류용 모듈입니다. 한 번에 1단, 2단 또는 3단씩 수확합니다.'],
['hub 거점 허브','Hub','거점','A production site that serves its own region. Nine are planned in Korea.','자기 권역에 공급하는 생산 거점입니다. 한국에 9곳을 계획하고 있습니다.'],
['germination 발아 발아율','Germination rate','발아율','The share of seeds that sprout. It is tested for each seed lot and counted again on day 3.','씨앗 중 싹이 튼 비율입니다. 종자 로트마다 시험하고 3일째에 다시 셉니다.'],
['dark stage 암흑','Dark stage','암흑 단계','The first three days after sowing, when crates stay without light so the seeds germinate evenly.','파종 후 첫 3일입니다. 고르게 싹트도록 빛 없이 둡니다.'],
['grade quality 등급 품질','Quality grade','품질 등급','A, B, C or X, set at inspection from the yield and the share of defects. X is not sold as food.','검사할 때 수확량과 불량 비율로 A, B, C, X를 정합니다. X는 식품으로 팔지 않습니다.'],
['yield harvest 수확 수확량','Yield per crate','크레이트당 수확량','Harvested weight divided by the number of crates. The planning value for microgreens is 1.3 kg.','수확한 무게를 크레이트 수로 나눈 값입니다. 마이크로그린의 계획값은 1.3kg입니다.'],
['recipe 레시피 재배법','Production recipe','재배 레시피','Target temperature, humidity, light and carbon dioxide for each growth stage of a variety.','품종의 생육 단계마다 정한 온도, 습도, 빛, 이산화탄소의 목표값입니다.'],
['setpoint 설정값 목표값','Setpoint','설정값','A target the controller holds, always with a lower and an upper limit. AI may only suggest values inside them.','제어 장치가 맞추는 목표값입니다. 항상 하한과 상한이 있고, AI는 그 안에서만 제안합니다.'],
['ppfd light 빛 조명 광량','PPFD','PPFD (광량)','Photosynthetic photon flux density: how much usable light reaches the plants each second.','광합성에 쓰이는 빛이 1초 동안 작물에 얼마나 닿는지를 나타냅니다.'],
['olap 다차원','OLAP','OLAP','A multidimensional way to store data, so one harvest can be viewed by hub, variety, day or recipe.','다차원 데이터베이스 방식입니다. 같은 수확을 거점, 품종, 날짜, 레시피별로 볼 수 있습니다.'],
['dimension 차원','Dimension','차원','What a record is about: which hub, variety, module or day. There are 82.','기록이 무엇에 관한 것인지 나타냅니다. 거점, 품종, 모듈, 날짜 등 82개가 있습니다.'],
['fact 사실 팩트','Fact','사실 (Fact)','What happened, with a number: one harvest, one sale, one reading. There are 40 tables.','무슨 일이 있었는지를 숫자로 남긴 기록입니다. 수확 한 번, 판매 한 건, 측정 한 번이며 표가 40개입니다.'],
['amr robot 로봇','AMR','AMR','Autonomous mobile robot. It places new crates into the shafts and picks boxes in the logistics center.','스스로 움직이는 로봇입니다. 새 크레이트를 샤프트에 놓고, 물류센터에서 상자를 고릅니다.'],
['wave 웨이브 배송','Delivery wave','배송 웨이브','A group of orders picked and sent together. Fresh food and bread never share one.','함께 골라 함께 보내는 주문 묶음입니다. 신선식품과 빵은 섞지 않습니다.'],
['synthetic 가상','Synthetic data','가상 데이터','Data made by a simulator, not measured on a farm. Every record says which kind it is.','농장에서 잰 값이 아니라 시뮬레이터가 만든 값입니다. 모든 기록에 실제인지 가상인지 표시합니다.']];
const TR={'수확량':'yield','수확':'harvest','파종':'sow','종자':'seed','씨앗':'seed','발아율':'germination','발아':'germination','온도':'temperature','습도':'humidity','조명':'light','빛':'light','물':'water','관수':'irrigation','배지':'substrate','소독':'sanit','위생':'hygiene','오염':'contam','곰팡이':'mould','불량':'defect','품질':'quality','등급':'grade','재고':'stock','주문':'order','판매':'sales','매출':'sales','가격':'price','원가':'cost','비용':'cost','배송':'delivery','물류':'logistics','창고':'warehouse','상자':'box','포장':'packag','차량':'vehicle','매장':'store','주방':'kitchen','메뉴':'menu','레시피':'recipe','빵':'bread','계란':'egg','닭':'bird','계사':'house','양계':'poultry','비료':'fertilizer','사료':'feed','거점':'hub','모듈':'module','샤프트':'shaft','크레이트':'crate','재배판':'crate','품종':'variety','작물':'crop','센서':'sensor','제어':'control','경보':'alarm','설비':'equipment','고장':'fail','로봇':'AMR','에너지':'energy','전기':'electric','예측':'predict','결정':'decision','승인':'approv','수요':'demand','고객':'customer','공급업체':'supplier','직원':'employee','날짜':'date','로트':'LOT','생육':'growth','키':'height','무게':'weight','이동':'transfer','폐기':'waste'};
const q=h('input',{type:'search',id:'tryq',autocomplete:'off',maxlength:'60'}),hits=h('div',{class:'hits','aria-live':'polite'}),lab=h('label',{for:'tryq'}),chips=h('div',{class:'chips'});let D=null,load=null,more=false;
const dict=()=>load??=fetch(root+'context/dictionary.json?v='+ver).then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>D=d.tables).catch(()=>{load=null;D=false}).then(find);
const KIND={MEASURED:['measured','측정값'],OBSERVED:['observed','관찰값'],PLANNED:['planned','계획값'],SETPOINT:['target','목표값'],TRANSACTION:['business record','거래 기록'],DERIVED:['calculated','계산값'],PREDICTION:['AI prediction','AI 예측'],DECISION:['AI decision','AI 결정'],COMMAND:['command','명령'],CONTROL_RESULT:['control result','제어 결과']};
function find(){const s=q.value.trim().toLowerCase();if(!s){hits.replaceChildren();return}
 const g=G.filter(r=>(r[0]+' '+r[1]+' '+r[2]).toLowerCase().split(/[\s()]+/).some(w=>w&&(w.startsWith(s)||s.length>2&&w.includes(s)))).slice(0,3);
 const terms=s.split(/\s+/).map(w=>(TR[w]??TR[Object.keys(TR).find(k=>w.startsWith(k))]??w).toLowerCase());
 const c=g.map(r=>h('div',{class:'hit'},h('b',{},L(r[1],r[2])),h('p',{},L(r[3],r[4]))));
 if(D===null){dict();c.push(h('p',{class:'note'},L('Loading the field dictionary…','필드 사전을 불러오는 중입니다…')))}
 else if(D===false){D=null;c.push(h('p',{class:'note'},L('The field dictionary could not be loaded. Check the connection and type again.','필드 사전을 불러오지 못했습니다. 연결을 확인하고 다시 입력해 주세요.')))}
 else{const f=[];for(const t of D)for(const x of t.fields){const n=x.name.replaceAll('_',' ').toLowerCase(),m=(x.meaning||'').toLowerCase();if(terms.every(w=>n.includes(w)||m.includes(w)))f.push([(terms.every(w=>n.includes(w))?0:2)+(/PK|FK|NK/.test(x.key||'')?1:0),t,x])}
  f.sort((a,b)=>a[0]-b[0]);const show=f.slice(0,more?30:6);
  if(f.length)c.push(h('p',{class:'k'},L(`${f.length} ${f.length>1?'fields':'field'} in the data model`,`데이터 구조의 관련 항목 ${f.length}개`+' (설명은 영어)')));
  for(const [,t,x] of show){const k=KIND[x.value_class];c.push(h('div',{class:'fld'},h('b',{lang:'en'},x.name.replaceAll('_',' ')),h('p',{lang:'en'},x.meaning||''),h('span',{},[t.name.replace(/^(Dim|Fact)_/,'').replaceAll('_',' '),x.unit,k&&L(...k)].filter(Boolean).join(' · '))))}
  if(f.length>show.length&&!more){const b=h('button',{type:'button',class:'again'},L('Show more','더 보기'));b.onclick=()=>{more=true;find()};c.push(b)}
  if(!f.length&&!g.length)c.push(h('p',{},L('Nothing found. Try one word, such as yield, seed or grade.','찾지 못했습니다. 수확량, 종자, 등급처럼 한 단어로 찾아보세요.')))}
 hits.replaceChildren(...c)}
q.oninput=()=>{more=false;find()};q.onfocus=()=>{if(!D)dict()};
function words(){lab.textContent=L('Look up a word','용어 찾기');q.placeholder=L('For example: LOT, germination, setpoint','예: 로트, 발아율, 설정값');
 chips.replaceChildren(...[['LOT','로트'],['Shaft','샤프트'],['Yield','수확량'],['Setpoint','설정값']].map(p=>{const b=h('button',{type:'button'},L(...p));b.onclick=()=>{q.value=b.textContent;more=false;find()};return b}))}

box.append(lab,q,chips,hits);
const draw=()=>{words();find()};new MutationObserver(draw).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});draw();
})();
