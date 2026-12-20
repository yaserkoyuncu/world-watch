"""Refresh public bibliographic metadata. Keep reading activity on the client."""
import datetime as dt, json, re, html, urllib.request, urllib.parse, time, pathlib, concurrent.futures
OUT=pathlib.Path(__file__).with_name('feed.json')
today=dt.date.today()
fields=['Social research methods','Mixed methods','Computational social science','AI & social research','Survey methodology','Text as data','Qualitative methods','Digital demography','Population studies','Sociology of science','Statistics & causal inference','Philosophy of social science','Political science & IR methods']
journals={
0:'1364-5579 0049-1241 0081-1750',1:'1558-6898',2:'0894-4393 2053-9517',4:'0033-362X 2325-0984',6:'1468-7941 1049-7323',8:'0070-3370 0032-4728 0098-7921 1435-9871',9:'0306-3127 0138-9130',10:'0162-1459',11:'0048-3931',12:'1047-1987 2052-2630 2049-8470 0022-3433 0020-8183 0022-0027 0020-8833 0003-0554'}
queries={1:'mixed methods integration joint display',3:'large language models survey responses',5:'text as data political science',7:'digital trace data migration demography',12:'methodology international relations conflict event data'}
terms=['measurement error|research design|methodolog','mixed.method|joint display|meta.inference','computational social|social media|digital trace','language model|generative ai|chatgpt|synthetic respondent|llms?\\b|artificial intelligence','survey|nonresponse|questionnaire|polling','text as data|text analysis|topic model|textual analysis|natural language processing|word embedding','qualitative|thematic synthesis|ethnograph|reflexiv','digital demograph|digital trace|facebook data|mobile phone data|google trends','fertility|demograph|childlessness|migration|mortality|population aging','scientometric|bibliometric|scholarly|academic writing|scientific publishing','causal inference|causal effect|difference.in.difference|regression discontinuity|bayesian','epistemolog|philosophy of social',r'politic|\belection|international relations|armed conflict|civil war|peacekeeping|diplomac|sanction|foreign policy']
method=r'method|measur|estimat|data ?set|data collection|event data|validat|inference|bias|experiment|causal|survey|replicat|coding|text as data|machine learning|research design|identification|how to|process tracing|case selection|modeling|modelling|language model|forecast|qualitative|quantitative|analysis of text'
def clean(s):return ' '.join(html.unescape(re.sub('<[^>]*>',' ',s)).split())
def parse(x,f,issn):
    title=clean((x.get('title') or [''])[0])
    doi=x.get('DOI','').lower()
    journal=clean((x.get('container-title') or [''])[0])
    if not title or not journal or not doi.startswith('10.') or re.search('corrigendum|erratum|front matter|back matter|^correction|^editorial|^reviewers|^book review|^retraction',title,re.I):return
    dates=[v['date-parts'][0] for k in ('published-online','published','published-print') if (v:=x.get(k)) and len(v['date-parts'][0])==3]
    if not dates:return
    date=dt.date(*min(dates))
    if not 0<=(today-date).days<=120:return
    t=title.lower()
    hits={i for i,p in enumerate(terms) if re.search(p,t)}
    if 12 in hits and not re.search(method,t):hits.remove(12)
    if f==12 and issn not in ['1047-1987','2052-2630','2049-8470'] and not re.search(method,t):return
    if not issn and (f not in hits or (f==7 and 8 not in hits) or (f==3 and not re.search('survey|social science|interview|annotation|qualitative|coding|respondent|public opinion',t))):return
    authors=[a.get('family',a.get('name','')) for a in x.get('author',[])]
    return dict(s=issn,id=doi,title=title,j=journal,a=', '.join(authors[:4])+(' et al.' if len(authors)>4 else ''),d=str(date),f=sorted(hits|{f}))
def fetch(job):
    f,issn,q=job
    url='https://api.crossref.org/'+('journals/'+issn+'/' if issn else '')+'works?'
    params={'filter':f'from-pub-date:{today-dt.timedelta(days=120)},until-pub-date:{today},type:journal-article','rows':35 if issn else 60,'select':'title,DOI,container-title,author,published,published-online,published-print'}
    if issn in ['2049-8470','0020-8183']:params.pop('filter');params.update(sort='published-online',order='desc')
    elif q:params['query.title']=q
    else:params.update(sort='published',order='desc')
    for n in range(3):
        time.sleep(1.1)
        try:
            req=urllib.request.Request(url+urllib.parse.urlencode(params),headers={'User-Agent':'ResearchWatch/1.0 (https://yaserkoyuncu.github.io/world-watch/research/)'})
            with urllib.request.urlopen(req,timeout=16) as r:items=json.load(r)['message']['items']
            papers=[p for x in items if (p:=parse(x,f,issn))]
            label=clean(items[0]['container-title'][0]) if issn and items else q or issn
            print(f,label,len(papers),flush=True)
            return [label,issn,len(papers)],papers
        except Exception as e:
            print(issn or q,e,flush=True)
            time.sleep(2**n)
    return [issn or q,issn,None],[]
def main():
    jobs=[(f,s,'') for f,ss in journals.items() for s in ss.split()]+[(f,'',q) for f,q in queries.items()]
    old=json.loads(OUT.read_text())['papers'] if OUT.exists() else []
    records={p['id']:p for p in old if p['d']>=str(today-dt.timedelta(days=120))}
    sources=[]
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        for source,papers in pool.map(fetch,jobs):
            sources.append(source)
            for p in papers:
                prev=records.get(p['id'],{})
                p['f']=sorted(set(p['f']+prev.get('f',[])))
                p['seen']=prev.get('seen',str(today))
                records[p['id']]=p
    if sum(s[2]!=None for s in sources)<len(jobs)*.65 or not records:raise RuntimeError('Insufficient coverage, retaining previous feed')
    data=dict(updated=dt.datetime.now(dt.timezone.utc).isoformat(),fields=fields,sources=sources,papers=sorted(records.values(),key=lambda p:p['d'],reverse=True))
    OUT.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
