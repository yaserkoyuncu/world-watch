// The reading desk is isolated from report filters, summaries and storage.
(() => {
'use strict';
const root=document.getElementById('opinion'), el=id=>document.getElementById('op-'+id);
const esc=value=>String(value??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const contexts={
 'Responsible Statecraft':['Military restraint','Publisher statement','The magazine favours diplomacy and restraint in US foreign policy and publishes writers across the political spectrum.','https://responsiblestatecraft.org/donate/'],
 'Social Europe':['Equality and sustainability','Publisher statement','Social Europe names equality, sustainability and freedom as guiding principles for its coverage of democracy and public policy.','https://www.socialeurope.eu/mission-statement'],
 'Global Taiwan Institute':['Closer US–Taiwan ties','Publisher statement','The institute aims to strengthen Taiwan’s international relationships, especially with the United States.','https://globaltaiwan.org/about-us/'],
 'BESA Center':['Israeli security research','Institutional context','This policy institute describes itself as nonpartisan and focuses on Israeli security, foreign policy and regional stability.','https://besacenter.org/about/mission/'],
 'China Leadership Monitor':['Independent research','Publisher statement','The journal describes its approach to Chinese politics as independent research based on public sources.','https://www.prcleader.org/about'],
 'The Conversation':['Academic journalism','Publisher statement','The editorial charter emphasises independent reporting informed by research.','https://theconversation.com/uk/charter'],
 'LSE European Politics':['Academic analysis','Institutional context','The LSE blog publishes research and expert commentary on European institutions, policies and politics.','https://blogs.lse.ac.uk/europpblog/about-europp/'],
 'Times of Israel Blogs':['Guest commentary','Publisher statement','The publisher explicitly assigns responsibility for blog opinions to the individual contributors.','https://blogs.timesofisrael.com/another-long-war-would-be-a-strategic-gift-to-iran/'],
 'Pekingnology':['China-based newsletter','Publisher statement','The founder describes the publication as an English-language newsletter based in mainland China.','https://www.pekingnology.com/about'],
 'RIAC':['State-linked think tank','Institutional context','The Russian International Affairs Council was established under a Russian presidential decree. Contributors write in their own capacity.','https://russiancouncil.ru/en/about/'],
 'Riddle Russia':['Independent analysis','Publisher statement','Riddle describes its mission as independent analysis of Russia and publishes in both Russian and English.','https://ridl.io/about-riddle-2/'],
 'The Moscow Times':['Independent press','Publisher statement','The Moscow Times describes itself as an independent newsroom covering Russia.','https://www.themoscowtimes.com/page/moscow-times'],
 'Carnegie Politika':['Policy research','Institutional context','The Carnegie Russia Eurasia Center studies domestic politics and international affairs across the region.','https://carnegieendowment.org/russia-eurasia/about-carnegie-russia-eurasia-center?center=russia-eurasia'],
 'The Guardian':['Liberal','Publisher statement','The Guardian identifies liberal values as part of its editorial mission. This is a UK usage.','https://www.theguardian.com/about/journalism'],
 'IPS Journal':['Social democratic','Publisher statement','IPS states a commitment to social democracy while publishing different views.','https://www.ips-journal.eu/index.php?L=0&id=320'],
 'The American Conservative':['Conservative','Publisher statement','The outlet describes its conservatism and a preference for restraint in foreign policy. This does not imply Republican Party affiliation.','https://www.theamericanconservative.com/about-us/'],
 'JNS':['Pro-Israel','Editorial assessment','JNS describes its mission as challenging coverage it considers misleading about Israel. This is a reading of that mission, not an endorsement of any government.','https://www.jns.org/about-jns'],
 'China Daily':['Chinese state media','Institutional context','The US Congressional-Executive Commission on China identifies China Daily as state-run.','https://www.cecc.gov/publications/commission-analysis/government-white-paper-on-internet-claims-free-speech-protected'],
 'Al Jazeera':['Lean left','External rating','AllSides rates the outlet’s online news on a US scale. This does not rate this commentary or its contributor.','https://www.allsides.com/news-source/al-jazeera-media-bias']
};
const TURKISH='Türkçe Analiz';
const watchKeys={'Russia Watch':'russia',[TURKISH]:'turkish'};
const trTopics={'Political economy':'Politik iktisat','Central Asia':'Orta Asya',Iran:'İran',Iraq:'Irak',Israel:'İsrail',China:'Çin',Russia:'Rusya',Ukraine:'Ukrayna',US:'ABD',EU:'Avrupa Birliği',Lebanon:'Lübnan',Syria:'Suriye',Taiwan:'Tayvan',Hormuz:'Hürmüz',UN:'BM',Energy:'Enerji',Diplomacy:'Diplomasi','North Korea':'Kuzey Kore',Gaza:'Gazze','World order':'Dünya düzeni',Sudan:'Sudan',Canada:'Kanada',Europe:'Avrupa'};
const trTopic=t=>trTopics[t]||t;
const fold=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replaceAll('ı','i');
const sections=['Latest',TURKISH,'Columns','Conflicts','Global Perspectives','China Watch','Russia Watch','Compare','Authors','Interviews','Saved','History'];
const conflicts=['Iran','Gaza','Ukraine','Taiwan','Sudan','Lebanon','Syria','Hormuz'];
const russiaTopics=['Domestic politics','Political economy','Public opinion','Foreign policy','Ukraine','Türkiye','Iran','China'];
const topics=[
 ['Iran','Can military pressure change Tehran’s course?','jop2','ir0','Yakoby focuses on the danger of waiting for regime change. Zarif argues that outside military intervention has deepened insecurity.','Would either solution protect both Israel and the Gulf states?'],
 ['Iran','Would a longer war help Israel?','toi2','jop2','Sagir warns of the costs of a drawn-out campaign. Yakoby stresses the danger of leaving nuclear questions unresolved.','How much risk does each author attach to waiting? Note the dates of their assessments.'],
 ['Iran','What leverage does Iran retain?','ab0','c026','Aslani discusses control over shipping. Sun explains why Beijing has reasons to limit its involvement.','When does pressure on trade turn into diplomatic support?'],
 ['China','What does Beijing stand to lose?','cs0','c026','Chen questions US success. Sun examines the choices China faces even if Washington has fallen short.','Does a setback for Washington necessarily benefit Beijing?'],
 ['Russia','What keeps Russia’s political elite together?','rurd3','c68','Pertsev describes growing fatigue and the distance between official claims and daily life. Boll-Palievskaya argues that loyalty can bind a new generation of officials even without a common ideology.','Can confidence in a leader decline while loyalty to the system remains intact?'],
 ['Russia','How fragile is Putin’s political system?','rucp2','rucp3','Stanovaya sees the machinery of government weakening. Prokopenko explains how powerful insiders can disagree while remaining loyal to Putin.','Which signs would distinguish a struggle for influence from a split in the ruling elite?'],
 ['Russia','Can Russia keep financing the war?','rurd2','rumt3','Inozemtsev examines what the government postponed to keep the economy stable. Shelin tests earlier economic forecasts against the record.','Which costs are visible today and which might appear only in a future budget?'],
 ['Russia','How far can Moscow and Ankara cooperate?','ruri0','ruri3','Vernigora examines specific regional disputes. Trenin discusses the broader relationship from Moscow’s perspective. Both pieces appeared at RIAC.','Which disagreements can the two governments keep separate from trade?'],
 ['Taiwan','How is Taiwan’s position changing?','t22','t20','Dotson looks at electoral returns. Chan considers military budgets and economic capacity.','What can local elections tell us about support for a larger defence budget?'],
 ['Technology','Who shares in the gains from AI?','bdate','c023','Milanovic focuses on asset ownership. Thornton studies workers’ experiences in China.','Which risks would broader ownership address, and which would remain?'],
 ['Democracy','Where does political change begin?','gu1','c67','Freedland looks for signs of democratic recovery. Mudde examines how the mainstream can make the far right more influential.','Which changes depend on voters, and which on political leaders?']
];
const key='ww_opinion_v1';
let local={saved:[],history:[],hidden:[]};
try{Object.assign(local,JSON.parse(localStorage.getItem(key)||'{}'))}catch{}
const persist=()=>{try{localStorage.setItem(key,JSON.stringify(local))}catch{el('date').textContent='Storage unavailable · session only'}};
const queryParams=new URLSearchParams(location.search);
let articles=[],tab=Object.keys(watchKeys).find(t=>watchKeys[t]===queryParams.get('watch'))||'Latest',limit=18,author='',pair=[],pending=false,ready=false,selected='',feed={};
const opts=(list,name,active)=>'<option value="">'+name+'</option>'+[...new Set(list)].sort().map(x=>`<option ${x===active?'selected':''}>${esc(x)}</option>`).join('');
const link=(u,t)=>`<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(t)} ↗</a>`;
const day=s=>new Date(s+'T12:00:00').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'});
const byId=id=>articles.find(r=>r.id===id);
const idOf=r=>articles.indexOf(r);
const pairs=()=>topics.filter(t=>byId(t[2])&&byId(t[3]));
const optionIds=['topic','lens','source','angle','position','confidence'];
const unknown='Insufficient evidence';
const positions=r=>r.assessment.orientation||r.assessment.stance?[r.assessment.orientation,r.assessment.stance].filter(Boolean):[unknown];
el('filters').insertAdjacentHTML('beforeend',`<div class="op-eval-controls">
  <select id="op-position" aria-label="Article orientation or geopolitical stance"></select>
  <select id="op-confidence" aria-label="Confidence in article interpretation"></select>
  <span>Outlet and author labels describe the source. Article labels describe the argument. Context gives the region or field. Confidence applies to the article reading.</span>
</div>`);
function prepare(r,reviews){
  if(r.language==='TR')return r;
  const a=reviews[r.url]||r.assessment||{confidence:'Low',method:'Unassessed',basis:'No article-level evidence is available yet.'};
  const author=a.author||(/^editor\d+$/i.test(r.author)?'Byline unconfirmed':r.author);
  return {...r,author,kind:a.kind||r.kind,assessment:a};
}
function badges(r){
  const a=r.assessment;
  const badge=(type,name,value)=>value?`<span class="op-badge op-badge-${type}"><b>${name}</b> ${esc(value)}</span>`:'';
  const authorTag=a.authorLabel&&a.authorEvidence&&/^https:\/\//i.test(a.authorProof||'')?a.authorLabel:'';
  return `<div class="op-badges" role="group" aria-label="Perspectives and affiliations">
    ${badge('outlet','Outlet',contexts[r.source]?.[0])}
    ${badge('author','Author',authorTag)}
    ${badge('orientation',a.confidence==='Low'?'Article · tentative':'Article',a.orientation)}
    ${badge('stance',a.confidence==='Low'?'Stance · tentative':'Stance',a.stance)}
    ${!a.orientation&&!a.stance?badge('unassigned','Article','Unclassified'):''}
    ${badge('context','Context',r.lens)}
  </div>`;
}
function assessment(r,open){
  const a=r.assessment;
  const field=(name,value)=>`<dt>${name}</dt><dd>${esc(value||unknown)}</dd>`;
  const proof=(url,label)=>/^https:\/\//i.test(url||'')?link(url,label):'';
  return `<details class="op-assessment" ${open?'open':''}>
    <summary>Article evidence <span>${esc(a.confidence)} confidence</span></summary>
    <dl>${field('Political orientation',a.orientation)}
    ${field('Geopolitical stance',a.stance)}
    ${field('Analytical lens',a.lens)}
    ${field('Author role or affiliation',a.affiliation||'Unverified')}</dl>
    <p><b>Why this reading?</b> ${esc(a.basis)}</p>
    ${a.authorEvidence&&a.authorProof?`<p><b>Author background</b> ${esc(a.authorEvidence)} ${proof(a.authorProof,'Source')}</p>`:''}
    <div class="op-method">${esc(a.method==='Editorial assessment'?'AI assessment':a.method)} · Confidence in interpretation</div>
    <div class="op-proof">${link(r.url,'Original text')} ${proof(a.authorSource,'Author background')} ${proof(a.bylineSource,'Byline')}</div>
  </details>`;
}
function filteredBase(){
  let items=articles.filter(a=>!local.hidden.includes(a.url));
  if(!['Saved','History','Compare'].includes(tab))items=items.filter(a=>(a.language==='TR')===(tab===TURKISH));
  if(tab==='Saved')items=items.filter(a=>local.saved.includes(a.url));
  if(tab==='History')items=local.history.map(u=>items.find(a=>a.url===u)).filter(Boolean);
  if(tab==='Interviews')items=items.filter(a=>['Interview','Expert discussion'].includes(a.kind));
  if(tab==='Columns')items=items.filter(a=>a.kind==='Column');
  if(tab==='Conflicts')items=items.filter(a=>a.tags.some(t=>conflicts.includes(t)));
  if(tab==='Russia Watch')items=items.filter(a=>a.tags.includes('Russia'));
  if(tab==='China Watch')items=items.filter(a=>a.tags.includes('China'));
  if(author)items=items.filter(a=>a.author===author);
  return items;
}
const resetButton=el('filters').querySelector('[data-reset]');
resetButton.insertAdjacentHTML('beforebegin','<select hidden id="op-expert" aria-label="Uzman seçin"></select>');
el('filters').insertAdjacentHTML('beforeend','<div hidden class="op-tr-filter" id="op-tr-filter"><select id="op-line" aria-label="Yazıdaki bakış açısı"></select><select id="op-outlook" aria-label="Yayın çizgisi"></select><select id="op-period" aria-label="Yayın dönemi"><option value="">Tüm dönemler</option><option value="recent">Son bir yıl</option><option value="archive">Arşiv · bir yıldan eski</option></select></div>');
function reset(){
  el('search').value='';limit=18;
  const rows=filteredBase(),tr=tab===TURKISH;
  el('expert').hidden=!tr;
  el('tr-filter').hidden=!tr;
  el('line').innerHTML=opts(rows.map(r=>r.perspective).filter(Boolean),'Tüm bakış açıları');
  el('outlook').innerHTML=opts(rows.map(r=>r.outletInfo?.[0]).filter(Boolean),'Tüm yayın çizgileri');
  el('period').value='';
  el('expert').innerHTML=opts(tr?rows.map(r=>r.author):[],'Tüm uzmanlar');
  el('angle').hidden=tr;
  el('filters').querySelector('.op-eval-controls').hidden=tr;
  resetButton.textContent=tr?'Sıfırla':'Reset';
  el('search').placeholder=tr?'Yazar, ülke veya konu ara':'Search titles, authors and ideas';
  el('search').setAttribute('aria-label',tr?'Türkçe analizlerde ara':'Search opinions');
  el('topic').innerHTML=opts(rows.flatMap(r=>r.tags).filter(t=>tab!=='Conflicts'||conflicts.includes(t)),'All topics');
  if(tr){
    const topics=[...new Set(rows.flatMap(r=>r.tags))].sort((a,b)=>trTopic(a).localeCompare(trTopic(b),'tr'));
    el('topic').innerHTML='<option value="">Tüm konular</option>'+topics.map(t=>'<option value="'+esc(t)+'">'+esc(trTopic(t))+'</option>').join('');
  }
  el('lens').innerHTML=opts(rows.map(r=>r.lens),tr?'Tüm uzmanlık alanları':'All perspectives');
  el('source').innerHTML=opts(rows.map(r=>r.source),tr?'Tüm yayınlar':'All outlets');
  el('angle').innerHTML=opts(rows.map(r=>contexts[r.source]?.[0]).filter(Boolean),'All outlet labels');
  el('position').innerHTML=opts(rows.flatMap(positions),'All article positions');
  el('confidence').innerHTML=opts(rows.map(r=>r.assessment.confidence),'All confidence levels');
}
function change(name,who=''){
  if(watchKeys[name]||watchKeys[tab]){
    const u=new URL(location.href);
    if(watchKeys[name]){u.searchParams.set('view','opinion');u.searchParams.set('watch',watchKeys[name]);u.searchParams.delete('category')}
    else u.searchParams.delete('watch');
    history.replaceState(history.state,'',u);
  }
  tab=name;author=who;reset();render();
  if(root.classList.contains('active'))window.scrollTo({top:0,behavior:'instant'});
}
function evidence(r){
  const info=contexts[r.source];
  if(!info)return '';
  const [label,basis,why,proof]=info;
  return `<details><summary>Outlet evidence</summary><p><b>${esc(label)} · ${esc(basis)}</b> · ${esc(why)} ${link(proof,'Evidence')}</p></details>`;
}
function turkishCard(r,comparing){
  const i=idOf(r),saved=local.saved.includes(r.url),read=local.history.includes(r.url);
  const date=d=>new Date(d+'T12:00:00').toLocaleDateString('tr-TR',{day:'numeric',month:'long',year:'numeric'});
  const profile=/^https:\/\//i.test(r.proof)?link(r.proof,r.proof===r.url?'Yazıdaki özgeçmiş':'Uzmanlık kaynağı'):'';
  const outlet=r.outletInfo;
  const chip=(type,key,value)=>value?'<span class="op-badge op-badge-'+type+'"><b>'+key+'</b> '+esc(value)+'</span>':'';
  return `<article lang="tr" class="op-story op-turkish">
    <div class="op-meta"><span class="op-label">${esc(r.source)}${r.archive?' · ARŞİV':''}</span><span>${date(r.date)} · TR${r.minutes?' · '+Number(r.minutes)+' dk':''}</span></div>
    <h3><a href="${esc(r.url)}" data-read="${i}" target="_blank" rel="noopener noreferrer">${esc(r.title)}</a></h3>
    <div class="op-badges">
      ${chip('outlet','Yayın',outlet?.[0])}
      ${chip('author','Yazar',r.role)}
      ${chip('orientation','Yazı',r.perspective)}
      ${chip('context','Uzmanlık',r.lens)}
      ${r.stance?`<span class="op-badge op-badge-stance"><b>Yazının tezi</b> ${esc(r.stance)}</span>`:''}
    </div>
    <div class="op-credits"><button data-tr-author="${i}">${esc(r.author)}</button><span>${esc(r.tags.map(trTopic).join(' · '))}</span></div>
    ${r.note?`<p>${esc(r.note)}</p>`:''}
    <div class="op-bio">${esc(r.bio)} ${profile}</div>
    ${outlet&&/^https:\/\//.test(outlet[2])?'<details class="op-outlet-proof"><summary>Yayın çizgisinin kaynağı</summary><p>'+esc(outlet[1])+' '+link(outlet[2],'Kaynak')+(outlet[3]?.startsWith('https://')?' · '+link(outlet[3],'Sınıflandırma'):'')+'</p></details>':''}
    ${r.perspective||r.stance?'<details><summary>Yazı etiketi · Orta güven</summary><p>Etiket yukarıda özetlenen savın yorumudur. Yazarın parti üyeliğini veya kişisel görüşlerinin tümünü göstermez. '+link(r.url,'Yazıyı incele')+'</p></details>':''}
    <div class="op-links">
      <a href="${esc(r.url)}" data-read="${i}" target="_blank" rel="noopener noreferrer">${read?'Tekrar oku':'Tam metin'} ↗</a>
      <button data-save="${i}" aria-pressed="${saved}">${saved?'Kaydedildi ✓':'Kaydet'}</button>
      ${comparing?'':`<button data-pair="${i}">Karşılaştır</button>`}
    </div>
    <details class="op-access"><summary>Erişim kontrolü</summary><p>${r.verified?date(r.verified)+' tarihinde açık metin bulundu. ':''}Yayıncı erişim koşullarını değiştirebilir.</p><button data-hide="${i}">Bağlantıyı gizle</button></details>
  </article>`;
}
function card(r,comparing=false){
  if(r.language==='TR')return turkishCard(r,comparing);
  const i=idOf(r),saved=local.saved.includes(r.url),read=local.history.includes(r.url);
  return `<article class="op-story">
    <div class="op-meta"><span class="op-label">${esc(r.kind)}</span><span>${day(r.date)} · ${esc(r.language)}${r.minutes?' · ~'+Number(r.minutes)+' min':''}</span></div>
    <h3><a data-read="${i}" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.title)}</a></h3>
    ${badges(r)}
    <div class="op-credits"><button data-author="${i}">${esc(r.author)}</button><span>${esc(r.source)}</span></div>
    <div class="op-small">${esc(r.tags.slice(0,3).join(' / '))}</div>
    ${evidence(r)}
    ${assessment(r,comparing)}
    ${r.note?'<p>'+esc(r.note)+'</p>':''}
    <div class="op-links"><a data-read="${i}" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${read?'Reopen':'Read full text'} ↗</a>
      <button data-save="${i}" aria-pressed="${saved}">${saved?'Saved ✓':'Save'}</button>
      ${comparing?'':`<button data-pair="${i}">Compare</button>`}
    </div>
    <details class="op-access"><summary>Access check</summary><p>${feed.checked?.[r.url]?'Article text detected on '+day(feed.checked[r.url]):'Open text reviewed on 28 Dec 2026'}. If the publisher now requires payment, you can hide this link locally.</p><button data-hide="${i}">Hide link</button></details>
  </article>`;
}
function lead(t){
  return `<div class="op-lead"><div><span class="op-kicker">Reading pair &nbsp; / &nbsp; ${t[0]}</span>
    <h2>${t[1]}</h2><button class="op-primary" data-duo="${topics.indexOf(t)}">Compare perspectives →</button></div>
    <div>${t.slice(2,4).map(id=>byId(id)).map(r=>`<div class="op-voice"><b>${esc(r.author)}</b> · ${esc(r.source)}<p>${esc(r.note)}</p></div>`).join('')}</div></div>`;
}
function comparison(rows){
  const pool=rows.filter(r=>!selected||r.tags.includes(selected));
  const shortcuts=pairs().filter(t=>t.slice(2,4).every(id=>pool.includes(byId(id))));
  const topicList=rows.flatMap(r=>r.tags).filter(t=>rows.filter(r=>r.tags.includes(t)).length>1);
  if(!pool.length&&rows.length){selected='';return comparison(rows)}
  if(!pool.includes(pair[0]))pair[0]=pool[0];
  if(!pool.includes(pair[1])||pair[0]===pair[1])pair[1]=pool.find(r=>r!==pair[0]);
  const exact=shortcuts.find(t=>t.slice(2,4).every(id=>pair.includes(byId(id))));
  return `<div class="op-row"><h2>Compare perspectives</h2><select id="op-pool" aria-label="Comparison topic" style="max-width:250px">${opts(topicList,'All topics',selected)}</select></div>
    <div class="op-choice">${shortcuts.map(t=>`<button data-duo="${topics.indexOf(t)}" aria-pressed="${t===exact}">${t[1]}</button>`).join('')}</div>
    ${exact?`<div class="op-prompt"><b>World Watch · Reading guide</b><p>${exact[4]} ${exact[5]}</p></div>`:'<p class="op-note">Choose two pieces. Compare their sources, dates and arguments.</p>'}
    <div class="op-compare">${[0,1].map(k=>pair[k]?`<div><select aria-label="Article ${k+1}" data-side="${k}">${pool.map(r=>`<option value="${idOf(r)}" ${pair[k]===r?'selected':''}>${esc(r.author+' — '+r.title)}</option>`).join('')}</select>${card(pair[k],true)}</div>`:'<p>Another article is needed for comparison.</p>').join('')}</div>`;
}
function choose(t){
  pair=t.slice(2,4).map(byId);selected=t[0];change('Compare');
}
function render(){
  el('menu').innerHTML=sections.map((s,i)=>`<button data-section="${i}" aria-pressed="${s===tab}">${s}</button>`).join('');
  el('filters').hidden=tab==='Compare';
  const base=filteredBase(), output=el('results');
  const [topic,lens,source,angle,position,confidence]=optionIds.map(id=>el(id).value);
  const query=fold(el('search').value.trim()),expert=el('expert').value;
  const line=el('line').value,outlook=el('outlook').value,period=el('period').value;
  const rows=base.filter(r=>(!line||r.perspective===line)&&(!outlook||r.outletInfo?.[0]===outlook)&&(!period||!!r.archive===(period==='archive'))&&(!topic||r.tags.includes(topic))&&(!lens||r.lens===lens)&&(!source||r.source===source)&&(!angle||contexts[r.source]?.[0]===angle)&&
    (!position||positions(r).includes(position))&&(!confidence||r.assessment.confidence===confidence)&&
    (!expert||r.author===expert)&&(!query||fold([r.role,r.perspective,r.outletInfo?.[0],r.title,r.author,r.note,r.lens,r.source,contexts[r.source]?.[0],r.assessment.authorLabel,r.assessment.affiliation,r.assessment.lens,r.assessment.basis,...positions(r),...r.tags,...(r.language==='TR'?r.tags.map(trTopic):[]),(!r.assessment.orientation&&!r.assessment.stance)?'Unclassified':''].join(' ')).includes(query)));
  const t=pairs().find(t=>t.slice(2,4).every(id=>rows.includes(byId(id))));
  el('feature').innerHTML=(tab==='Latest'||tab==='Russia Watch')&&t&&!query&&!topic&&!lens&&!source&&!angle&&!position&&!confidence?lead(t):'';
  if(tab===TURKISH){
    el('feature').innerHTML='<div lang="tr" class="op-tr-intro"><div><h2>Türkçe dış politika analizleri</h2><p>Akademisyenler, diplomatlar ve bölge uzmanlarından özgün Türkçe yazılar. Yayın çizgisi, yazarın belgelenmiş görevi veya bağlantısı ve yazının savı ayrı değerlendirilir. Etiketi olmayan yazılar için siyasi yönelim çıkarımı yapılmamıştır.</p></div><strong>'+new Set(base.map(r=>r.author)).size+' uzman · '+base.length+' yazı</strong></div>';
  }
  if(tab===TURKISH&&!query&&!expert&&!topic&&!lens&&!source&&!line&&!outlook&&!period){
    const shortcuts=[['mi','um','Ankara’nın dış politikası'],['bo','gu','ABD ve Çin'],['oz','ke','İsrail’in yeni hükümeti'],['ogz','ozd','NATO ve güvenlik']];
    const buttons=shortcuts.map(([a,b,label])=>{
      const find=k=>base.find(r=>r.expert===k&&(a!=='ogz'||r.tags.includes('NATO'))&&(a!=='bo'||r.tags.includes('China')));
      const x=find(a),y=find(b);
      return x&&y?'<button data-tr-duo="'+idOf(x)+','+idOf(y)+'">'+label+' ↗</button>':'';
    }).join('');
    if(buttons)el('feature').insertAdjacentHTML('beforeend','<div class="op-choice"><b>Karşılaştır</b>'+buttons+'</div>');
  }
  if(tab==='Compare'){
    output.innerHTML=comparison(base);return;
  }
  const headings={[TURKISH]:'Yazılar','Russia Watch':'Russian politics, economy & foreign affairs','Latest':'Latest writing','China Watch':'Chinese politics & foreign affairs','Global Perspectives':'Perspectives by publication or contributor','Interviews':'Written interviews & expert discussions','History':'Reading history','Saved':'Saved reading'};
  let cards=rows.map(r=>[r]);
  if(tab==='Authors'||tab==='Global Perspectives'){
    const key=tab==='Authors'?'author':'lens';
    cards=[...new Set(rows.map(r=>r[key]))].sort().map(x=>rows.filter(r=>r[key]===x));
  }
  const count=cards.length,shown=cards.slice(0,limit);
  const extra=tab==='History'?'<button data-clear>Clear history</button>':'';
  output.innerHTML=`<div class="op-row"><h2>${esc(author||headings[tab]||tab)} <span class="op-small">${count}</span></h2><div>${extra} ${author?'<button data-section="authors">All authors</button>':''}</div></div>`;
  if(tab===TURKISH)output.innerHTML+='<div class="op-choice">'+['Türkiye','Iran','Israel','Russia','China','US','EU','NATO','Iraq'].filter(tag=>base.some(r=>r.tags.includes(tag))).map(tag=>'<button data-tag="'+tag+'" aria-pressed="'+(topic===tag)+'">'+trTopic(tag)+'</button>').join('')+'</div>';
  if(tab==='Conflicts'||tab==='Russia Watch')output.innerHTML+='<div class="op-choice">'+(tab==='Russia Watch'?russiaTopics:conflicts).filter(tag=>base.some(r=>r.tags.includes(tag))).map(tag=>`<button data-tag="${tag}" aria-pressed="${topic===tag}">${tag}</button>`).join('')+'</div>';
  if(tab==='Global Perspectives')output.innerHTML+='<p class="op-note">Context may refer to a guest, an outlet or a field of expertise. Open Outlet evidence for the source behind each outlet label.</p>';
  if(!count){
    output.innerHTML+=`<p class="op-prompt">${tab===TURKISH?(base.length?'Eşleşme bulunamadı. Filtreleri sıfırlayın.':'Şu an erişimi doğrulanmış yazı yok.'):base.length?'No matches. Reset the filters to see all entries.':tab==='Saved'?'Use Save on any article to keep it here.':tab==='History'?'Opened articles will appear here.':'No accessible articles in this view yet.'}</p>`;
  }else if(tab==='Authors'){
    output.innerHTML+='<div class="op-grid">'+shown.map(group=>`<button class="op-author" data-author="${idOf(group[0])}"><strong>${esc(group[0].author)}</strong><span>${esc([...new Set(group.map(a=>a.source))].join(' · '))} · ${group.length}</span>${esc(group[0].title)}</button>`).join('')+'</div>';
  }else if(tab==='Global Perspectives'){
    output.innerHTML+=shown.map(g=>`<div class="op-row"><h3>${esc(g[0].lens)}</h3>${g.length>3?`<button data-lens="${idOf(g[0])}">View all ${g.length} →</button>`:''}</div><div class="op-grid">${g.slice(0,3).map(r=>card(r)).join('')}</div>`).join('');
  }else output.innerHTML+='<div class="op-grid">'+shown.map(g=>card(g[0])).join('')+'</div>';
  if(limit<count)output.innerHTML+='<button data-more class="op-more">'+(tab===TURKISH?'Daha fazla göster':'Show more')+'</button>';
}
el('filters').addEventListener('input',()=>{limit=18;render()});
root.addEventListener('change',e=>{
  if(e.target.id==='op-pool'){selected=e.target.value;render()}
  if(e.target.hasAttribute('data-side')){
    const k=+e.target.dataset.side, next=articles[+e.target.value];
    if(pair[1-k]===next)pair[1-k]=pair[k];
    pair[k]=next;render();
  }
});
root.addEventListener('click',e=>{
  const b=e.target.closest('button,a');if(!b)return;
  const d=b.dataset;
  if('section' in d){
    if(d.section==='authors')change('Authors');
    else if(sections[d.section]==='Compare'&&tab==='Russia Watch'&&pairs().some(t=>t[0]==='Russia'))choose(pairs().find(t=>t[0]==='Russia'));
    else if(sections[d.section]==='Compare'&&!pair.length&&pairs().length)choose(pairs()[0]);
    else change(sections[d.section]);
  }else if('trDuo' in d){pair=d.trDuo.split(',').map(i=>articles[+i]);selected='';change('Compare')}
  else if('duo' in d)choose(topics[d.duo]);
  else if('pair' in d){
    const r=articles[d.pair], matches=articles.filter(x=>x!==r&&!local.hidden.includes(x.url));
    selected='';pair=[r,matches.find(x=>x.source!==r.source&&r.tags.some(t=>x.tags.includes(t)))||matches[0]];change('Compare');
  }else if('trAuthor' in d){
    const who=articles[d.trAuthor].author;
    change(TURKISH);el('expert').value=who;render();
  }else if('author' in d)change('Latest',articles[d.author].author);
  else if('read' in d){
    const u=articles[d.read].url;
    local.history=[u,...local.history.filter(x=>x!==u)].slice(0,300);persist();
    b.closest('article').querySelector('.op-links a').textContent=articles[d.read].language==='TR'?'Tekrar oku ↗':'Reopen ↗';
  }else if('save' in d){
    const u=articles[d.save].url;
    local.saved=local.saved.includes(u)?local.saved.filter(x=>x!==u):[u,...local.saved];persist();render();
    root.querySelector('[data-save="'+d.save+'"]')?.focus({preventScroll:true});
  }else if('hide' in d){
    local.hidden.push(articles[d.hide].url);persist();change(tab,author);
  }else if('restore' in d){local.hidden=[];persist();change(tab,author)}
  else if('clear' in d){local.history=[];persist();render()}
  else if('reset' in d)change(tab);
  else if('tag' in d){el('topic').value=el('topic').value===d.tag?'':d.tag;limit=18;render()}
  else if('lens' in d){change('Latest');el('lens').value=articles[d.lens].lens;render()}
  else if('more' in d){limit+=18;render()}
  else if('retry' in d)window.openOpinionDesk();
  root.querySelector('[data-restore]').hidden=!local.hidden.length;
});
async function get(path){
  const response=await fetch('opinion/'+path+'.json',{cache:'no-cache'});
  if(!response.ok)throw Error(path);
  return response.json();
}
window.openOpinionDesk=async()=>{
  if(pending||ready)return;
  pending=true;
  try{
    const [picks,current,reviews]=await Promise.all([get('picks'),get('feed'),get('assessments').catch(()=>({}))]);
    feed=current;
    const excluded=new Set(feed.hidden),seen=new Set();
    articles=[...picks.filter(r=>r.language!=='TR'),...feed.items,...(feed.turkish||[]).filter(r=>r.language==='TR'&&r.bio&&r.proof&&r.verified)].filter(r=>{
      if(!/^https:\/\//i.test(r.url)||seen.has(r.url)||excluded.has(r.url)||/\b(?:members?|subscribers?)[\s-]+only\b/i.test(r.title))return false;
      seen.add(r.url);return true;
    }).map(r=>prepare(r,reviews)).sort((a,b)=>b.date.localeCompare(a.date));
    el('date').textContent=feed.updated?'Checked '+new Date(feed.updated).toLocaleString([],{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}):'Selected reading · 28 Dec 2026';
    reset();render();ready=true;
    root.querySelector('[data-restore]').hidden=!local.hidden.length;
  }catch(error){
    el('results').innerHTML='<p>Could not load the opinion collection. <button data-retry>Retry</button></p>';
    console.warn(error);
  }finally{pending=false}
};
if(new URLSearchParams(location.search).get('view')==='opinion'||location.hash==='#opinion')goView('opinion');
})();
