// Static wordpiece embeddings. Queries and personal ranking stay on this device.
const engine6=(()=>{
 let vocab,scales,weights,pending,byId=new Map(),corpus
 const unit=v=>{let total=0;for(const x of v)total+=x*x;total=Math.sqrt(total)||1;for(let i=0;i<v.length;i++)v[i]/=total;return v}
 function encode(s){
  const vector=new Float32Array(256)
  for(const token of plain4(s).split(' ')){
   if(!token||token.length>100)continue
   let offset=0
   while(offset<token.length){
    let end=token.length,id
    while(end>offset){
     id=vocab.get((offset?'##':'')+token.slice(offset,end))
     if(id!==undefined)break
     end--
    }
    if(end===offset)break
    for(let i=0;i<256;i++)vector[i]+=weights[id*256+i]*scales[id]
    offset=end
   }
  }
  return unit(vector)
 }
 async function load(){
  if(!pending)pending=Promise.all(['tokens.json','vectors.bin'].map(async (file,i)=>{
   const r=await fetch('discovery/'+file)
   if(!r.ok)throw Error('Missing model file')
   return i?r.arrayBuffer():r.json()
  })).then(([tokens,bin])=>{
   if(bin.byteLength!==tokens.length*260)throw Error('Incomplete model')
   vocab=new Map(tokens.map((t,k)=>[t,k]));scales=new Float32Array(bin,0,tokens.length);weights=new Int8Array(bin,tokens.length*4)
  }).catch(e=>{pending=null;throw e})
  await pending
  if(corpus!==D){
   byId=new Map(D.papers.map(p=>[p.id,encode(p.en||p.title)]));corpus=D
  }
 }
 function ranked(s){
  const q=encode(s),scores=new Map()
  const rules=concepts6(s),titles=new Map(D.papers.map(p=>[p.id,plain4([p.title,p.en].join(' '))]))
  for(const [id,v] of byId){
   let sum=0
   for(let i=0;i<256;i++)sum+=q[i]*v[i]
   const name=titles.get(id)
   for(const [re,weight] of rules)if(re.test(name))sum+=weight
   scores.set(id,sum)
  }
  return scores
 }
 return {load,ranked}
})()
let dismiss6=new Set(JSON.parse(watchStorage.rwDismiss6||'[]')),taste6=[],mode6='search',ranks6=new Map(),active6='',seed6='',request6=0,rotate6=0,topic6=-1
const field6=p=>D.catalog?.[p.s]?.field??p.f[0]
function train6(){
 if(!D)return
 const raw=D.fields.map(()=>0)
 for(const p of D.papers){
  const w=dismiss6.has(p.id)?-4:saved[p.id]?4:read.has(p.id)?0.6:0
  if(w)for(const f of p.f)raw[f]+=w/Math.sqrt(p.f.length)
 }
 taste6=raw.map(x=>Math.tanh(x/9)*12)
}
function preference6(p){return p.f.reduce((a,k)=>a+(taste6[k]||0),0)/Math.max(1,p.f.length)}
function dismissPaper6(id){
 dismiss6.has(id)?dismiss6.delete(id):dismiss6.add(id)
 watchStorage.rwDismiss6=JSON.stringify([...dismiss6]);watchStorage.removeItem('rwDaily');draw()
}
function shuffle6(p){
 let h=2166136261
 for(const c of p.id+localDay()+rotate6)h=Math.imul(h^c.charCodeAt(0),16777619)
 return ((h>>>0)%1000)/1000
}
function switch6(m){
 mode6=m;topic6=-1;seed6='';active6='';ranks6.clear();request6++;$('question6').value='';$('busy6').textContent='';reset()
}
async function ask6(s,seed=''){
 s=s.trim()
 if(!s)return
 const seq=++request6
 mode6='search';seed6=seed;active6=s;ranks6=new Map()
 $('question6').value=s;$('busy6').textContent='Preparing the local search index…';limit=30;draw()
 try{
  await engine6.load()
  if(seq!==request6)return
  ranks6=engine6.ranked(bilingual8(s))
  $('busy6').textContent='Ranked by title similarity and methods terminology · Model2Vec'
 }catch{
  if(seq!==request6)return
  $('busy6').textContent='Model unavailable · Showing title word matches only'
  const words=new Set(plain4(s).split(' ').filter(t=>t.length>3))
  ranks6=new Map(D.papers.map(p=>[p.id,plain4([p.title,p.en].join(' ')).split(' ').filter(t=>words.has(t)).length]))
 }
 draw()
}
function similar6(p){
 changeView(15);topic6=-1;ask6(p.en||p.title,p.id);$('discover6').scrollIntoView({block:'start'})
}
function gaps6(){
 const totals=D.fields.map((f,i)=>{const group=D.papers.filter(p=>!p.pre&&p.f.includes(i));return {i,f,total:group.length,owned:group.filter(p=>zset.has(p.id)).length}})
 const matched=D.papers.filter(p=>zset.has(p.id)&&!p.pre).length
 if(!zset.size)return 'Import a DOI snapshot in <button onclick="changeView(14)">Zotero</button> to compare field coverage.'
 if(!matched)return 'No journal DOIs overlap with the current feed. There is too little evidence to compare fields.'
 return '<p>'+matched+' journal papers match your Zotero snapshot. Counts show matches out of recent titles in each field. This comparison covers only the feed. Overlapping fields and incomplete DOI metadata limit interpretation.</p><div class="row">'+totals.filter(t=>t.total).sort((a,b)=>a.owned/a.total-b.owned/b.total||b.total-a.total).map(t=>'<button class="'+(t.i===topic6?'on':'')+'" onclick="topic6='+t.i+';field=-1;limit=30;draw()">'+esc(t.f)+' · '+t.owned+'/'+t.total+'</button>').join('')+'</div><p>Showing papers absent from the snapshot.</p>'
}
function panel6(){
 $('discover6').hidden=view!==15;$('methods7').hidden=view!==16
 if(view===16){panel7();return}
 if(view!==15)return
 $('modes6').innerHTML=[['search','Semantic search'],['surprise','Serendipity'],['gaps','Zotero coverage'],['taste','Reading preferences']].map(([v,name])=>'<button class="'+(mode6===v?'on':'')+'" onclick="switch6(this.dataset.mode)" data-mode="'+v+'">'+name+'</button>').join('')
 $('ask6').hidden=mode6!=='search'
 const info=$('info6')
 if(mode6==='search'){
  info.innerHTML=active6?(seed6?'Similar to “'+esc(active6)+'”':'Showing up to 75 related journal titles. Similarity does not establish agreement.'):'<p>Search in English or use Turkish methods terminology. An 8 MB model runs in this browser. Try one of these searches.</p><div class="row">'+['Can an AI reproduce human decisions when coding interviews?','How do researchers reconcile conflicting qualitative and quantitative findings?','Who is missed when people refuse to answer questionnaires?','Can satellite imagery measure economic activity?'].map(t=>'<button onclick="ask6(this.textContent)">'+t+'</button>').join('')+'</div>'
 }else if(mode6==='gaps')info.innerHTML=gaps6()
 else if(mode6==='surprise')info.innerHTML='Six unread papers outside your most familiar fields. Matches use method cues, journal fields and your reading history. <button onclick="rotate6++;draw()">Another six</button>'
 else info.innerHTML='<p>Saved papers count most. Read papers count lightly. Dismissals lower similar field scores. This browser applies the changes to Recommended and future daily lists. Dismissed papers remain searchable in Latest.</p><div class="row">'+taste6.map((v,k)=>[v,k]).filter(([v])=>Math.abs(v)>.05).sort((a,b)=>b[0]-a[0]).map(([v,k])=>'<span class="badge">'+(v>0?'↑ ':'↓ ')+esc(D.fields[k])+'</span>').join('')+'</div><p>Dismissed papers in this feed are shown below. Use Undo to restore one.</p>'
}
function choose6(papers){
 if(mode6==='taste')return papers.filter(p=>dismiss6.has(p.id))
 if(mode6==='search')return papers.filter(p=>p.id!==seed6&&(ranks6.get(p.id)||0)>0).sort((a,b)=>ranks6.get(b.id)-ranks6.get(a.id))
 if(mode6==='gaps')return zset.size&&D.papers.some(p=>!p.pre&&zset.has(p.id))?papers.filter(p=>!zset.has(p.id)&&(topic6<0||p.f.includes(topic6))).sort((a,b)=>rank4(b)-rank4(a)):[]
 const familiar=new Set(taste6.map((x,i)=>[x,i]).filter(([x])=>x>0).sort((a,b)=>b[0]-a[0]).slice(0,3).map(x=>x[1]))
 return papers.filter(p=>!read.has(p.id)&&!saved[p.id]&&!dismiss6.has(p.id)&&!zset.has(p.id)&&!familiar.has(field6(p))&&!isCall(p)).map(p=>[p,shuffle6(p)+.2*!!p.signal+.15*!!angle4(p)]).sort((a,b)=>b[1]-a[1]).map(x=>x[0])
}
function finish6(items){
 if(mode6==='search')return items.slice(0,75)
 if(mode6!=='surprise')return items
 const set=new Set(),picks=[]
 for(const p of items)if(!set.has(field6(p))){set.add(field6(p));picks.push(p);if(picks.length===6)break}
 return picks
}
function note6(p){
 if(view===16)return note7(p)
 if(view===15&&mode6==='surprise')return '<div class="note4">Explore '+esc(D.fields[field6(p)])+'. '+esc(angle4(p)||'Could this design answer a question in your own field?')+'</div>'
 if([1,6].includes(view)&&preference6(p)>1)return '<small>Boosted by your reading history</small>'
 return ''
}
// Method lenses: signals are observations. Assumptions and effort are reviewer prompts.
const lenses7=[
 ['Mixed methods',/mixed.methods?|joint displays?|meta.inference|integrating qualitative/i,'How are divergent findings reconciled?','Check whether samples and constructs align across strands.','Pair a survey result with qualitative codes in a joint display.','Moderate · pandas or R and qualitative coding'],
 ['Survey methodology',/survey (?:design|mode|error|weight|quality|method|experiment|response|sampling)|synthetic respondent|non.?response|questionnaire|probability sampl|response rate|measurement (?:error|invariance)/i,'Which component of survey error is targeted?','Test frame coverage, response assumptions and measurement equivalence.','Compare weighted and unweighted estimates on a survey with design variables.','Moderate · R survey or Python statsmodels'],
 ['Computational social science',/social network|digital trace|network analy|computational social|simulation model|agent.based|social media data|text as data|topic model/i,'What social behavior does the digital measure represent?','Check platform selection, missing ties and construct validity.','Validate a sample of traces or text against independently coded observations.','Moderate to high · NetworkX or scikit-learn'],
 ['Qualitative inquiry',/thematic (?:analysis|synthesis)|qualitative (?:method|synthesis|research|analysis|coding|evidence)|grounded theory|reflexiv|ethnograph|interview method|meta.ethnogra/i,'How does interpretation move from accounts to claims?','Check the unit of analysis, context, positionality and negative cases.','Compare two interpretations of one excerpt with a reflexive memo.','Interpretive work · MAXQDA or a coding matrix'],
 ['Political methodology',/politic|election|legislative|roll.call|vot(?:e|ing)|ideal point|partisan|redistrict/i,'Which political construct is being measured or identified?','Check strategic behavior, treatment assignment and comparability across units.','Replicate on public voting data and test an alternative specification.','Moderate to high · R fixest or Python statsmodels'],
 ['International relations',/international relations|conflict|civil war|warfare|armed violence|security studies|foreign policy|diploma|sanctions?|peacekeep|battlefield|process tracing/i,'How are actors, events and cases defined?','Check source coverage, event duplication, case selection and temporal dependence.','Compare event definitions or trace a rival explanation using independent sources.','Moderate to high · pandas, R or a case evidence table'],
 ['Statistics and causality',/causal|inference|synthetic control|estimator|regression discontinuity|difference.in.difference|sensitivity analysis|missing data|bayesian|instrumental variable|matching method/i,'What parameter is the method intended to recover?','Identify the required assumptions and simulate a plausible violation.','Run a small simulation with known ground truth and compare bias and uncertainty.','High · R or Python numerical workflows'],
 ['Digital demography',/digital demograph|mobile phone data|facebook data|google trends|migration estimation|population mapping|satellite imag/i,'Can a digital signal estimate a population quantity?','Check unequal digital access, geographic scale and benchmark quality.','Compare estimates with census or survey totals for the same place and period.','Moderate to high · GeoPandas or R sf'],
 ['AI and social research',/language models?|\bllms?\b|generative ai|chatgpt|synthetic respondent|ai.assisted|machine coding|automated annotation/i,'Which human decision is delegated to the model?','Check prompt dependence, language effects and the independence of validation labels.','Benchmark on a coded sample using a confusion matrix and agreement statistics.','Moderate to high · Python and a versioned model']
]
const innovation7=/new (?:method|approach|framework|measure|estimator|model|tool)|propos(?:e|ing)|introduc(?:e|ing)|novel|extension|framework|advanc(?:e|ing)|improv(?:e|ing)|rethinking|revisiting|benchmark|validat|compar(?:ing|ison)|evaluat|sensitivity|robustness|assessment|bias correction|simulation study|tutorial|guidelines|how to/i
let methods7=new Map(),lens7=-1,paper7,seq7=0
function classify7(){
 methods7.clear()
 for(const p of D.papers){
  const title=[p.title,p.en].join(' '),ids=lenses7.map((l,i)=>l[1].test(title)?i:-1).filter(i=>i>=0)
  const cue=innovation7.test(title)
  const flag=p.signal||/method|estimat|measur|modeling|modelling|data ?set|experiment|replication|forecast|research design|machine learning|text analysis|inference|sampling|coding|annotation|identification/i.test(title)
  if(p.f.includes(12)&&(flag||cue||p.s==='1047-1987')&&!ids.includes(4)&&!ids.includes(5))ids.push(/international|conflict|peace|security|foreign policy/i.test(p.j)?5:4)
  if(p.f.includes(7)&&!ids.includes(7))ids.push(7)
  if(ids.length&&(cue||flag||ids.some(i=>[0,1,6,7,8].includes(i)))&&!isCall(p))methods7.set(p.id,{ids,cue})
 }
}
function panel7(){
 const counts=lenses7.map((_,k)=>D.papers.filter(p=>!p.pre&&methods7.get(p.id)?.ids.includes(k)).length)
 $('lenses7').innerHTML=['All methods',...lenses7.map(l=>l[0])].map((n,i)=>'<button class="'+(lens7===i-1?'on':'')+'" onclick="lens7='+(i-1)+';field=-1;limit=30;draw()">'+esc(n)+(i?' · '+counts[i-1]:'')+'</button>').join('')
}
function select7(ps){
 return ps.filter(p=>{const m=methods7.get(p.id);return m&&(lens7===-1||m.ids.includes(lens7))&&(!$('new7').checked||m.cue)})
}
function note7(p){
 const m=methods7.get(p.id)
 return '<div class="note4"><b>'+m.ids.map(i=>lenses7[i][0]).join(' · ')+'</b><br>'+lenses7[lens7<0?m.ids[0]:lens7][2]+'</div>'
}
function show7(p,network=false){
 paper7=p
 $('focusTitle').textContent=p.title
 $('focus7').showModal()
 if(network)network7(p);else assess7(p)
}
function valid7(seq){return seq===seq7&&$('focus7').open}
function checklist7(p,k){
 const l=lenses7[k],m=links4(p)[0]
 return (l?'<h3>'+l[0]+'</h3><p>'+l[2]+'</p>':'<h3>Research design</h3>')+'<b>Checks and adaptation ideas</b><p>'+esc(l?.[3]||'Check the data source, target population and evidence for the main claim.')+'</p><p>'+esc(l?.[4]||'Identify a comparable dataset and first reproduce one reported comparison.')+'</p><small>'+esc(l?.[5]||'Effort depends on the design and available data.')+' · Suggested workflow, not the authors’ software</small>'+(m?'<p>Consider for <b>'+esc(projects[m.k][0])+'</b> because the title includes '+esc(m.terms.join(' and '))+'.</p>':'')
}
async function assess7(p){
 const seq=++seq7,m=methods7.get(p.id),ids=m?.ids||[]
 $('focusBody').innerHTML='<div class="row">'+ids.map(i=>'<button onclick="document.getElementById(\'guide7\').innerHTML=checklist7(paper7,'+i+')">'+lenses7[i][0]+'</button>').join('')+'</div><div id="guide7">'+checklist7(p,ids.includes(lens7)?lens7:ids[0])+'</div><hr><div id="evidence7">Checking the deposited abstract and resource links…</div>'
 const data=await Promise.allSettled([cache.get(p.id)||fetch('https://api.crossref.org/works/'+encodeURIComponent(p.id),{signal:AbortSignal.timeout(16000)}).then(r=>r.json()).then(x=>x.message),oa4('/https://doi.org/'+encodeURI(p.id)+'?select=abstract_inverted_index')])
 if(!valid7(seq))return
 const cr=data[0].value,oa=data[1].value
 if(cr?.DOI)cache.set(p.id,cr)
 const words=[]
 for(const [word,pos] of Object.entries(oa?.abstract_inverted_index||{}))for(const index of pos)if(index<12000)words[index]=word
 const raw=cr?.abstract||words.join(' ')
 const abstract=raw.replace(/<[^>]*>/g,' ').replace(/\s+/g,' ').replace(/^\s*abstract\s*/i,'').trim()
 const sentences=abstract.split(/(?<=[.?!])\s+(?=[A-Z])/).filter(s=>s.length>35)
 const used=new Set(),rows=[]
 for(const [label,re] of [['Stated problem',/gap|challenge|problem|lack|limitation|difficult|unclear|little is known|aim|objective/i],['Proposed contribution',/we (?:develop|introduce|present|propose|extend)|novel|new method|this (?:paper|study|article) (?:proposes|introduces|develops)/i],['Data or design',/\bdata\b|sample|survey|interviews?|simulation|corpus|experiment|respondents?|participants?/i],['Assumptions or limits',/assum|caveat|limitation|restrict|caution|depend[s ] on/i],['Validation',/validat|benchmark|evaluat|performance|replicat|accuracy|agreement/i],['Code or materials',/github|open.source|replication (?:data|code)|publicly available|source code|osf\.io|zenodo/i]]){
  const sentence=sentences.find(s=>!used.has(s)&&re.test(s))
  if(sentence){used.add(sentence);rows.push('<p><b>'+label+'</b><br>'+esc(sentence)+'</p>')}
 }
 const resources=new Set((abstract.match(/https:\/\/(?:github\.com|osf\.io|zenodo\.org|dataverse\.harvard\.edu|gitlab\.com)\/[^\s<>]+/gi)||[]).map(x=>x.replace(/[.,;)]+$/,'')))
 for(const [rel,links] of Object.entries(cr?.relation||{}))if(/supplement|dataset|component/.test(rel))for(const x of links)if(x['id-type']==='doi'&&/^10\./.test(x.id))resources.add('https://doi.org/'+encodeURI(x.id))
 $('evidence7').innerHTML='<h3>Evidence from the abstract</h3>'+(abstract?'<small>Sentences selected by keywords from '+(cr?.abstract?'Crossref':'OpenAlex')+'. Check them in context. Novelty is unverified.</small>'+rows.join('')+'<details><summary>Full abstract</summary>'+esc(abstract)+'</details>':'<p>No abstract retrieved. Only title-based guidance is available.</p>')+'<h3>Replication resources</h3>'+(resources.size?[...resources].map(x=>'<p><a href="'+esc(x)+'" target="_blank" rel="noreferrer">'+esc(x)+' ↗</a></p>').join(''):'No repository or supplement link located in the available metadata. Check the publisher’s data availability statement.')+'<p>'+link5(p)+'</p>'
}
async function network7(p){
 const seq=++seq7
 $('focusBody').textContent='Looking up references and citing papers in OpenAlex…'
 try{
  const w=await oa4('/https://doi.org/'+p.id.split('/').map(encodeURIComponent).join('/')+'?select=id,referenced_works,cited_by_count')
  if(!valid7(seq))return
  const refs=w.referenced_works||[],queries=[refs.length?'openalex:'+refs.slice(0,30).map(shortId).join('%7C'):'',w.cited_by_count?'cites:'+shortId(w.id):'']
  const sides=await Promise.allSettled(queries.map(f=>f?oa4('?filter='+f+'&select=id,title,doi,publication_year,cited_by_count&per_page=30&sort=publication_date:desc'):Promise.resolve({results:[]})))
  if(!valid7(seq))return
  $('focusBody').innerHTML='<p>OpenAlex links · Up to 30 records in each direction. Select a DOI record to explore its connections.</p><div class="grid5">'+sides.map((result,i)=>'<div><h3>'+(i?'Cited by · '+w.cited_by_count:'References · '+refs.length)+'</h3>'+(result.status==='rejected'?'Could not retrieve this group.':result.value.results.map((x,k)=>'<article>'+workLink(x)+'<footer><small>'+esc(x.publication_year)+' · '+x.cited_by_count+' citations</small>'+(x.doi?'<button data-side="'+i+'" data-k="'+k+'">Explore</button>':'')+'</footer></article>').join('')||'No linked records found.')+'</div>').join('')+'</div>'
  for(const b of $('focusBody').querySelectorAll('button[data-side]'))b.onclick=()=>{
   const x=sides[b.dataset.side].value.results[b.dataset.k]
   const next={id:doi5(x.doi),title:x.title||x.id}
   if(!next.id.startsWith('10.'))return
   paper7=next;$('focusTitle').textContent=next.title;$('focus7').scrollTop=0;network7(next)
  }
 }catch{if(valid7(seq))$('focusBody').innerHTML='OpenAlex could not resolve this paper or is unavailable. '+link5(p)}
}
function concepts6(s){
 const q=plain4(s),rules=[]
 const add=(re,weight)=>rules.push([re,weight])
 if(/non ?response|refus|don t (?:respond|answer)|not (?:respond|answer)|no response|fail to (?:answer|respond)/.test(q)){
  add(/non ?response|refusal/i,.55);add(/survey|questionnaire|respondent/i,.13)
 }
 if(/mixed methods?|joint display|meta inference|qualitative.*quantitative|quantitative.*qualitative/.test(q)){
  add(/mixed method|joint display|meta inference/i,.38)
  if(/disagree|diverg|conflict|contradict|reconcil|inconsistent/.test(q))add(/diverg|disagree|conflict|contradict|discordan/i,.35)
  if(/integrat|combine|merg|reconcil/.test(q))add(/integrat|joint display|meta inference/i,.18)
 }
 if(/\b(?:ai|llm|llms|chatgpt|genai)\b|language model|artificial intelligence/.test(q)){
  add(/\b(?:ai|llms?|chatgpt|genai)\b|language model|artificial intelligence/i,.25)
  if(/coding|coders?|interview|qualitative|annotat|theme/.test(q))add(/qualitative coding|thematic analysis|ai assisted coding|qualitative data|coding|annotat|content analysis/i,.32)
  if(/human|expert|agreement|accuracy/.test(q))add(/human|agreement|benchmark|validat/i,.14)
  if(/respondent|synthetic|survey/.test(q))add(/synthetic respondents?|survey|questionnaire/i,.24)
 }
 if(/fertility|childbearing|birth rate|childlessness/.test(q))add(/fertility|childbearing|birth rate|childlessness/i,.24)
 if(/political|international relations|armed conflict/.test(q))add(/politic|international relations|conflict|warfare/i,.12)
 return rules
}
