"""Run with python research/test_rotation.py. Uses a temporary copy of the feed."""
from collect import *
import tempfile
import collect
assert not classify('3d reconstruction: a survey',4,'',True)
assert not classify('digital migration and organizational knowledge loss',7,'',True)
assert classify('process tracing in international relations',12,'',True)
assert not classify('foreign policy after the election',12,'0020-8183')
assert classify('measuring political trust with survey experiments',12,'0020-8183')
assert not classify('a new method in physics',3,'',True)
assert len({j['oaid'] for j in catalog.values()})==len(catalog)
assert len({a for j in catalog.values() for a in j['aliases']})==sum(len(j['aliases']) for j in catalog.values())
with tempfile.TemporaryDirectory() as tmp:
 t=pathlib.Path(tmp)/'data.json'
 t.write_bytes(OUT.read_bytes())
 collect.OUT=t
 collect.enrich=lambda ps:None
 seen=set()
 def mock(job):
  seen.add(job[1]);return extract(job,[])
 collect.fetch=mock
 initial=json.load(open(t))['cycle']
 for i in range(4):
  main()
  assert json.load(open(t))['cycle']==(initial+i+1)%4
 assert seen==set(catalog)|{''}
 print('4 rotations OK')
assert classify('theory building in social science',8,'')
assert not classify('item response theory in education',8,'')
assert not classify('migration and fertility',8,'')
