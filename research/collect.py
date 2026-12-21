"""Refresh public bibliographic metadata. Keep reading activity on the client."""
import datetime as dt, json, re, html, urllib.request, urllib.parse, time, pathlib, concurrent.futures
OUT=pathlib.Path(__file__).with_name('feed.json')
today=dt.date.today()
fields=['Social research methods','Mixed methods','Computational social science','AI & social research','Survey methodology','Text as data','Qualitative methods','Digital demography','Social theory & theory building','Sociology of science','Statistics & causal inference','Philosophy of social science','Political science & IR methods']
catalog=json.loads(OUT.with_name("journals.json").read_text())
aliases={a:s for s,x in catalog.items() for a in x['aliases']}
queries={1:'mixed methods integration joint display',3:'large language models survey responses',5:'text as data political science',7:'digital trace data migration demography',12:'methodology international relations conflict event data'}
terms=['measurement error|research design|methodolog','mixed.method|joint display|meta.inference','computational social|social media|digital trace','language model|generative ai|chatgpt|synthetic respondent|llms?\\b|artificial intelligence','survey|nonresponse|questionnaire|polling','text as data|text analysis|topic model|textual analysis|natural language processing|word embedding','qualitative|thematic synthesis|ethnograph|reflexiv','digital demograph|digital migration|digital trace|facebook data|mobile phone data|google trends','(?:social|sociological|social science|political|international relations|middle.range) theor(?:y|ies|izing|ising)|theor(?:y|ies) (?:in|of) (?:the )?social sciences?|theori[sz]ing (?:in |the )?(?:social|societ|sociolog)|(?:theory[ -](?:making|building|construction|development)|building theor(?:y|ies)|constructing theor(?:y|ies)).*(?:social science|sociolog|social research|qualitative|politic|international relations)|(?:social science|sociolog|social research|qualitative|politic|international relations).*(?:theory[ -](?:making|building|construction|development)|building theor|constructing theor)','scientometric|bibliometric|scholarly|academic writing|scientific publishing','causal inference|causal effect|difference.in.difference|regression discontinuity|bayesian','epistemolog|philosophy of social',r'politic|\belection|international relations|armed conflict|civil war|peacekeeping|diplomac|sanction|foreign policy']
method=r'method|measur|estimat|data ?set|data collection|event data|validat|inference|bias|experiment|causal|survey|replicat|coding|text as data|machine learning|research design|identification|how to|process tracing|case selection|modeling|modelling|language model|forecast|qualitative|quantitative|analysis of text'
def relevant(f,issn,t):
    if f==12 and issn!='1047-1987':
        return bool(re.search(method+'|annotation|screen.recording|sensitivity analy|synthetic control|sampling|measurement|data quality|operationaliz',t))
    if not issn and f==3:
        return bool(re.search('social science|social research|interview|annotation|qualitative|respondent|survey (response|research|data|question|method|experiment)|public opinion|thematic|human cod|content analysis|questionnaire|phenomenological|synthetic data',t))
    if not issn and f==7:
        return not re.search('organizational|knowledge loss|e-government|enterprise|cloud migration',t)
    return True
def clean(s):return ' '.join(html.unescape(re.sub('<[^>]*>',' ',s)).split())
strong=r'process tracing|case selection|measurement (?:error|invariance|validity)|causal (?:inference|identification)|sensitivity analysis|mixed.methods?|joint displays?|meta.inference|estimators?|synthetic control|difference.in.difference|regression discontinuity|survey (?:method|design|sampling|mode|experiment|weight)|non.response|nonresponse|sampling bias|text as data|topic model|annotation|intercoder|inter.rater|data quality|research design|methodolog|data ?sets?|data collection|replicat|benchmark|validation|statistical power|measurement of|how to measure|measuring|reliability|bias correction|robustness|identification strateg|missing data|survey error|sample size|thematic synthesis|thematic analysis|qualitative (?:synthesis|method|research)|evidence synthesis'
social=r'politic|social scien|survey|public opinion|qualitative|interview|respondent|social media|discourse|misinformation|demograph|migration|fertility|population|election|conflict|international relations|public policy|academic writing|citation|ethnogra|sociolog|annotation|social network|partisan|media bias|news|census|questionnaire'
def classify(t,f,s,pre=False):
    hits={i for i,p in enumerate(terms) if re.search(p,t)}
    signature=re.search(strong,t)
    if 12 in hits and not re.search(method,t):hits.remove(12)
    if 7 in hits and (not relevant(7,'',t) or not re.search('demograph|population|mobility|migration|fertility|mortality',t)):hits.remove(7)
    if 3 in hits and not re.search(social+'|human cod|synthetic data|generative ai in research',t):hits.remove(3)
    if not relevant(f,s,t):return
    if re.search(r'\ba survey (?:on|of)\b|: (?:a |an )?(?:comprehensive )?survey\b',t) and not re.search('respondent|questionnaire|polling|panelist|nonresponse',t):
        hits.discard(4)
        if f==4:return
    if pre:
        if f==4 and not re.search('survey (?:design|weight|mode|data|panel|quality|error|method|research)|panelist|nonresponse|non-response|questionnaire|respondent|polling|sampling',t):return
        if f in (1,6) and not re.search('methodolog|reflexiv|framework|research design|joint display|synthesis|integration|coding|thematic|triangulat|saturation|meta.inference|ethnograph|qualitative (?:data|research|method)|mixed.methods (?:design|research)|epistemolog|researcher|data analysis|language model|guidance',t):return
        if f==10 and re.search('vaccine|patients|clinical|cancer|tumou?r|therapy|disease',t) and not re.search('estimators?|sensitivity|identification|assumptions|missing data',t):return
    if pre or not s:
        if f not in hits and not (f==12 and signature and re.search('politic|international relations|conflict',t)):return
        if f==5 and not re.search(social,t):return
        if pre and not (signature or (re.search(social,t) and re.search(method+'|digital trace|computational social|language model|text as data|survey|digital demograph',t))):return
    if catalog.get(s,{}).get('focus') and not (signature or (re.search(social,t) and re.search(method+'|natural language|computational|digital trace|text anal|topic model',t))):return
    if f==12 and s!='1047-1987' and not (signature or re.search('bias|measur|coding|modeling|modelling|inference|estimat|machine learning|forecast|survey design|language model|identification|new data|event data|text analy|qualitative|quantitative|sampling',t)):return
    if f==7 and 7 not in hits:return
    if f==3 and not re.search(social+'|synthetic data|human cod',t):return
    if signature and f in (0,1,4,6,10,12):hits.add(0)
    return sorted(hits|{f}),signature.group(0) if signature else ''
def parse(x,f,issn,pre=False):
    title=clean((x.get('title') or [''])[0])
    doi=x.get('DOI','').lower()
    journal=clean((x.get('container-title') or [''])[0])
    if pre:
        if x.get('subtype')!='preprint':return
        journal=clean((x.get('institution') or [{}])[0].get('name') or x.get('publisher') or 'Preprint')
    if not title or not journal or not doi.startswith('10.') or re.search('corrigendum|erratum|front matter|back matter|^correction|^editorial|^reviewers|^book review|^retraction',title,re.I):return
    dates=[v['date-parts'][0] for k in ('published-online','published','published-print','posted') if (v:=x.get(k)) and len(v['date-parts'][0])==3]
    if not dates:return
    date=dt.date(*min(dates))
    if not 0<=(today-date).days<=120:return
    t=title.lower()
    decision=classify(t,f,issn,pre)
    if not decision:return
    fs,signal=decision
    if not pre and not issn:issn=next((aliases[i] for i in x.get('ISSN',[]) if i in aliases),'')
    people=x.get('author',[])
    authors=[' '.join(filter(None,[a.get('given'),a.get('family') or a.get('name')])) for a in people]
    orcids=[a['ORCID'].split('/')[-1] for a in people if a.get('ORCID')]
    return dict(ris=[", ".join(filter(None,[a.get("family") or a.get("name"),a.get("given")])) for a in people],names=authors,orcids=orcids,s=issn,id=doi,title=title,j=journal,a=', '.join(authors[:4])+(' et al.' if len(authors)>4 else ''),d=str(date),f=fs,signal=signal,pre=pre)
import json,urllib.request,urllib.parse,time,os
def enrich(papers,limit=12):
    records={p['id']:p for p in papers}
    ids=sorted(records,key=lambda i:records[i].get('oaChecked',''))
    ids=[i for i in ids if not records[i].get('oaChecked') or (today-dt.date.fromisoformat(records[i]['oaChecked'])).days>=14]
    for k in range(0,min(limit*40,len(ids)),40):
        batch=ids[k:k+40]
        args={'filter':'doi:'+'|'.join(batch),'select':'doi,best_oa_location,locations','per_page':50}
        if os.getenv('OPENALEX_API_KEY'):args['api_key']=os.environ['OPENALEX_API_KEY']
        try:
            with urllib.request.urlopen('https://api.openalex.org/works?'+urllib.parse.urlencode(args),timeout=12) as r:
                items=json.load(r)['results']
            for x in items:
                doi=(x.get('doi') or '').lower().removeprefix('https://doi.org/')
                if doi not in records:continue
                p=records[doi]
                locations=[l for l in [x.get('best_oa_location'),*x.get('locations',[])] if l and l.get('is_oa')]
                for field,key in [('pdf_url','pdf'),('landing_page_url','open')]:
                    link=next((l[field] for l in locations if (l.get(field) or '').startswith('https://')),None)
                    if link:p[key]=link
                    else:p.pop(key,None)
            for i in batch:records[i]['oaChecked']=str(today)
            print('OpenAlex',k,len(items),flush=True)
        except Exception as e:
            print('OpenAlex unavailable',type(e).__name__,getattr(e,'code',None),flush=True)
            if getattr(e,'code',None) in [403,429]:break
searches=list(queries.items())+[(8,'social theory'),(8,'theory building social sciences'),(8,'sociological theory'),(8,'theory construction social research'),(7,'digital demography'),(7,'mobile phone data migration'),(5,'topic modeling political discourse'),(3,'LLM qualitative coding'),(12,'process tracing international relations')]
preprints=[(4,'survey methodology'),(12,'political methodology'),(2,'computational social science'),(6,'qualitative research'),(10,'causal inference'),(7,'digital demography'),(1,'mixed methods'),(5,'text as data'),(3,'language models social science')]
def extract(job,items):
    f,s,q,pre=job
    papers=[]
    for x in items:
        try:
            p=parse(x,f,s,pre)
            if p:papers.append(p)
        except (KeyError,TypeError,ValueError,IndexError,AttributeError):continue
    return [catalog[s]['name'] if s else ('Preprints · ' if pre else '')+q,s,len(papers),str(today)],papers
def fetch(job):
    f,s,q,pre=job
    url='https://api.crossref.org/'+('journals/'+s+'/' if s else '')+'works?'
    params={'filter':f'from-pub-date:{today-dt.timedelta(days=120)},until-pub-date:{today},type:'+('posted-content' if pre else 'journal-article'),'rows':25 if s else 60}
    if not pre:params['select']='title,DOI,container-title,author,published,published-online,published-print,ISSN'
    if s:params.update(sort='published',order='desc')
    else:params['query.title']=q
    for n in range(2):
        time.sleep(.6+2*n)
        try:
            req=urllib.request.Request(url+urllib.parse.urlencode(params),headers={'User-Agent':'ResearchWatch/3.0 (https://yaserkoyuncu.github.io/world-watch/research/)'})
            with urllib.request.urlopen(req,timeout=12) as r:return extract(job,json.load(r)['message']['items'])
        except Exception as e:print(s or q,type(e).__name__,flush=True)
    row,_=extract(job,[])
    row[2]=None
    return row,[]
def merge(records,p):
    prev=records.get(p['id'],{})
    p['f']=sorted(set(p['f']+prev.get('f',[])))
    p['seen']=prev.get('seen',str(today))
    p['s']=p['s'] or prev.get('s','')
    for key in ('pdf','open','oaChecked'):
        if key in prev:p[key]=prev[key]
    records[p['id']]=p
def publish(records,sources,cycle):
    papers=[]
    versions=set()
    for p in sorted(records.values(),key=lambda p:(p['d'],p['id']),reverse=True):
        if p.get('pre'):
            key=(re.sub(r'\W+','',p['title'].casefold()),(p.get('names') or [''])[0].casefold())
            if key in versions:continue
            versions.add(key)
        papers.append(p)
    data=dict(updated=dt.datetime.now(dt.timezone.utc).isoformat(),fields=fields,catalog=catalog,cycle=cycle,sources=sources,papers=papers)
    temp=OUT.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    temp.replace(OUT)
def main():
    old=json.loads(OUT.read_text()) if OUT.exists() else {}
    cycle=old.get('cycle',0)
    prior={r[1]:r for r in old.get('sources',[]) if r[1] in catalog}
    records={p['id']:p for p in old.get('papers',[]) if p['d']>=str(today-dt.timedelta(days=120))}
    # Core journals run at every scheduled update. Other journals rotate in four groups.
    jobs=[(x['field'],s,'',False) for n,(s,x) in enumerate(catalog.items()) if x['core'] or n%4==cycle or s not in prior]
    jobs+=[(f,'',q,False) for f,q in searches]+[(f,'',q,True) for f,q in preprints]
    topics=[]
    ok=0
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        for row,papers in pool.map(fetch,jobs):
            if row[1]:prior[row[1]]=row
            else:topics.append(row)
            ok+=row[2] is not None
            for p in papers:merge(records,p)
    if ok<len(jobs)*.65 or not records:raise RuntimeError('Insufficient coverage, retaining previous feed')
    enrich(records.values())
    publish(records,[prior[s] for s in catalog]+topics,(cycle+1)%4)
if __name__=='__main__':main()
