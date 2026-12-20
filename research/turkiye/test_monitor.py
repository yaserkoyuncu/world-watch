"""Local, offline collection and isolation checks."""
import tempfile
from monitor import OUT, FIELDS, QUERIES, json, Path, record, NOW
from isolate import separate

data=json.loads(OUT.read_text())
assert len(QUERIES)==36 and len(FIELDS)==13
assert len(set(r['id'] for r in data['papers']))==len(data['papers'])
assert all(r['fields'] and r['id'].isdigit() and r['jid'].isdigit() for r in data['papers'])
example={'docType':'PAPER','publicationType':'RESEARCH','databases':['SOCIAL'],'publicationYear':NOW.year,'id':99999999,'journal':{'id':100,'name':'Example'},'abstracts':[{'title':'Nitel araştırmalarda veri doygunluğu','language':'TUR'}]}
assert 6 in record(example)['fields']
assert record(dict(example,databases=['SCIENCE'])) is None
assert record(dict(example,retreat=True)) is None
for title in ['A mixed methods study of tourism preferences','Attitudes towards elections','Öğrenci tutumlarının anket yöntemiyle araştırılması','Causal effects of a training program']:
    assert record(dict(example,abstracts=[{'title':title,'language':'ENG'}])) is None
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'feed.json'
    r=next(p for p in data['papers'] if p.get('doi') and len(p['title'])>45)
    path.write_text(json.dumps({'papers':[{'id':r['doi'].upper(),'title':'Alternate version'},{'id':'test','title':r['title']},{'id':'keep','title':'Different article'}]}))
    separate(path,OUT)
    assert [a['id'] for a in json.loads(path.read_text())['papers']]==['keep']
