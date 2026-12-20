"""Refresh an independent set of research materials and official funding page checks."""
import urllib.parse as url,urllib.request as u,datetime as dt,json,re,html,hashlib,time,concurrent.futures
from pathlib import Path
today=dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date()
out=Path(__file__).with_name('watch.json')
groups={
 'Survey research':['survey methodology','nonresponse','survey experiment','survey weighting','questionnaire design','survey harmonization'],
 'Mixed and qualitative methods':['mixed methods','qualitative coding','qualitative research','intercoder reliability','thematic synthesis'],
 'Text and computation':['text as data','automated content analysis','computational social science','LLM annotation','social media analysis'],
 'Political science and IR':['political','elections','political violence','international relations','civil war','conflict data'],
 'Population':['demographic','fertility','household survey','demography','population estimates','migration policy'],
 'Statistics':['causal inference','synthetic control','difference in differences','missing data','instrumental variables']}
programs={
 'TÜBİTAK 2219 · Postdoctoral research abroad':'https://tubitak.gov.tr/tr/burslar/doktora-sonrasi/arastirma-burs-programlari/2219-yurt-disi-doktora-sonrasi-arastirma-burs-programi',
 'MSCA Postdoctoral Fellowships':'https://marie-sklodowska-curie-actions.ec.europa.eu/actions/postdoctoral-fellowships',
 'EUI Max Weber Fellowships':'https://www.eui.eu/apply?id=max-weber-fellowships',
 'Humboldt Research Fellowship':'https://www.humboldt-foundation.de/en/apply/sponsorship-programmes/humboldt-research-fellowship',
 'British Academy International Fellowships':'https://www.thebritishacademy.ac.uk/funding/international-fellowships/',
 'Princeton Fung Global Fellows':'https://funggfp.princeton.edu/apply',
 'COST Open Call':'https://www.cost.eu/funding/open-call-a-simple-one-step-application-process/'}
def read(uri):
 with u.urlopen(u.Request(uri,headers={'User-Agent':'ResearchWatch/8 (https://yaserkoyuncu.github.io/world-watch/research/)'}),timeout=18) as r:return r.read().decode('utf-8','replace')
def dataset(group):
 q=' OR '.join('"'+t+'"' for t in groups[group])
 if group in ['Political science and IR','Population']:q='("replication" OR "data for" OR "reproduction") AND ('+q+')'
 params={'query':'titles.title:('+q+')','resource-type-id':'dataset','page[size]':50,'sort':'-created'}
 rows=json.loads(read('https://api.datacite.org/dois?'+url.urlencode(params)))['data']
 records=[]
 for row in rows:
  a=row['attributes'];title=a['titles'][0]['title'].strip();doi=row['id'].lower()
  if int(a.get('publicationYear') or 0)<today.year-1 or any(r['relationType']=='IsPartOf' for r in a.get('relatedIdentifiers',[]) if r.get('relatedIdentifierType')=='DOI'):continue
  if re.search(r'\.(pdf|tab|do|docx?|csv|dta|sav|zip|xlsx?|r|rds)$|^additional file|^supplementary (file|table)|^appendix |^figure |^table \d|^readme',title,re.I):continue
  if re.search(r"\b(plant|species|tumor|genome|animal|phylogenetic|coral|fish|cancer|enzyme|clinical|bacterial|stellar|forest|seedling|mice|genetic|cattle|livestock|patient|disease|ecological|biology|ecology|insect|bird|butterfly|alpine|perennial)\b",title,re.I):continue
  if not doi.startswith('10.'):continue
  records.append(dict(title=title,doi=doi,group=group,repo=a.get('publisher',''),date=a['created'][:10],year=a['publicationYear'],replication=bool(re.search(r'replicat|reproduc|replikation',title,re.I))))
 return records
def check(k):
 try:
  if k in groups:return dataset(k)
  page=read(programs[k])
  page=re.sub(r'<(script|style|nav|footer)\b[^>]*>.*?</\1>',' ',page,flags=re.I|re.S)
  txt=' '.join(html.unescape(re.sub('<[^>]*>',' ',page)).split())
  snippets=re.findall(r'.{0,34}(?:deadline|application period|applications? (?:open|close)|call for applications|başvuru tarih|yılı çağrı|20[2-9]\d).{0,70}',txt,re.I)
  if not snippets or len(txt)<800:raise ValueError('No funding information retrieved')
  return hashlib.sha256(' '.join(snippets[:25]).encode()).hexdigest()
 except Exception as e:print(k,e,flush=True)
def main():
 old=json.loads(out.read_text()) if out.exists() else {}
 records={r['doi']:r for r in old.get('data',[]) if r['year']>=today.year-1}
 funding=old.get('funding',{});success=[]
 keys=list(groups)+list(programs)
 with concurrent.futures.ThreadPoolExecutor(2) as pool:
  for k,res in zip(keys,pool.map(check,keys)):
   if k in groups:
    if res is not None:
     success.append(k)
     for r in res:records[r['doi']]=r
   else:
    prev=funding.get(k,{})
    if res:
     changed=prev.get('changed')
     if prev.get('signature') and prev['signature']!=res:changed=str(today)
     funding[k]=dict(url=programs[k],checked=str(today),changed=changed,signature=res,ok=True)
    else:funding[k]=dict(prev,url=programs[k],ok=False)
 seen=set();items=[]
 for r in sorted(records.values(),key=lambda r:r['date'],reverse=True):
  key=re.sub(r'\W','',r['title'].lower())
  if key not in seen:items.append(r);seen.add(key)
 print(len(items),'records',len(success),'dataset checks',sum(r['ok'] for r in funding.values()),'programs')
 tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(dict(data=items[:600],funding=funding,checks=success,attempted=str(today)),ensure_ascii=False));tmp.replace(out)
if __name__=='__main__':main()
