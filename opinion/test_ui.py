from pathlib import Path
from tempfile import TemporaryDirectory
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import shutil,os,threading,json,turkish
base=Path(__file__).resolve().parent.parent
tmp=TemporaryDirectory()
os.chdir(tmp.name)
shutil.copy(base/'world_watch_self_updating_github (1)'/'index.html','index.html')
shutil.copytree(base/'opinion','opinion')
tr=[turkish.display(dict(r,verified='2026-12-29')) for r in turkish.SEEDS.values()]
Path('opinion/feed.json').write_text(json.dumps(dict(items=[],checked={},hidden=[],turkish=tr)))
server=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
address='http://127.0.0.1:'+str(server.server_port)+'/'
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 for width in [1300,390]:
  p=b.new_page(viewport={'width':width,'height':850});errors=[]
  p.set_default_timeout(7000)
  p.on("pageerror",lambda err:errors.append(str(err)))
  p.on("console",lambda m:print(m.text) if m.type=='warning' else None)
  p.route("**/*.json?ts=*",lambda r:r.fulfill(json={}))
  p.goto(address)
  assert p.is_visible('#overview') and p.is_visible('#strategicMenu')
  p.click('[data-view=opinion]');p.wait_for_selector('.op-story')
  assert not p.is_visible('.hero') and not p.is_visible('#strategicMenu')
  p.wait_for_timeout(300)
  def section(name):p.locator('#op-menu').get_by_role('button',name=name,exact=True).click()
  def check():
   assert p.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),(width,p.evaluate('document.documentElement.scrollWidth'))
  check()
  def badges():
   assert p.locator('.op-story h3 + .op-badges:visible').count()==p.locator('.op-story').count()>0
   assert p.locator('.op-badges').evaluate_all('(items)=>items.every(item=>item.scrollWidth<=item.clientWidth+1)')
   check()
  badges()
  assert not p.locator('.op-turkish').count()
  section('Türkçe Analiz')
  if p.locator('[data-more]').count(): p.click('[data-more]')
  assert 'watch=turkish' in p.url and p.locator('.op-turkish').count()==len(tr)
  assert p.locator('.op-bio a').count()==len(tr)
  assert not p.is_visible('#strategicMenu')
  badges()
  p.select_option('#op-outlook',label='Devlet bağlantılı · iktidara yakın')
  assert p.locator('.op-turkish').count()>0
  assert not p.locator('.op-turkish .op-badge-orientation').count()
  p.locator('.op-outlet-proof summary').first.click()
  assert p.locator('.op-outlet-proof a').first.is_visible()
  p.click('[data-reset]')
  p.select_option('#op-line',label='Atatürkçü')
  assert p.locator('.op-story').count()==1 and 'Hüner Tuncer' in p.locator('.op-story').inner_text()
  p.select_option('#op-period','archive')
  assert 'ARŞİV' in p.locator('.op-story').inner_text()
  p.click('[data-reset]')
  p.locator('[data-tr-duo]').first.click()
  assert p.locator('.op-compare .op-turkish').count()==2
  assert 'Nebi Miş' in p.locator('.op-compare').inner_text() and 'Ahmet Süha Umar' in p.locator('.op-compare').inner_text()
  check()
  section('Türkçe Analiz')
  p.click('[data-tag="China"]')
  assert p.locator('.op-turkish').count()>=2
  p.select_option('#op-expert','Diren Doğan')
  assert p.locator('.op-turkish').count()==1
  p.click('[data-reset]')
  p.fill('#op-search','Oguzlu')
  assert p.locator('.op-turkish').count()==2
  p.locator('.op-turkish [data-save]').first.click()
  section('Saved')
  assert p.locator('.op-turkish').count()==1
  p.locator('.op-turkish [data-save]').first.click()
  p.goto(address+'?view=opinion&watch=turkish')
  p.wait_for_selector('.op-turkish')
  p.locator('.op-turkish [data-pair]').first.click()
  assert p.locator('.op-compare .op-turkish').count()>=1
  check()
  section('Latest')
  assert not p.locator('.op-turkish').count() and 'watch=turkish' not in p.url
  p.fill('#op-search','Christopher Forst')
  assert p.locator('.op-badge-outlet').inner_text().endswith('Social democratic')
  assert p.locator('.op-badge-orientation').inner_text().endswith('Human rights advocacy')
  assert p.locator('.op-badge-stance').inner_text().endswith('Supports multilateral cooperation')
  assert not p.locator('.op-badge-author').count()
  badges()
  p.fill('#op-search','John Dotson')
  assert p.locator('.op-badge-unassigned').is_visible()
  assert not p.locator('.op-badge-orientation,.op-badge-stance').count()
  p.click('[data-reset]')
  p.locator('[data-save]').first.click()
  p.locator('[data-read]').first.evaluate("(a)=>{a.addEventListener('click',e=>e.preventDefault());a.click()}")
  section('History');assert p.locator('.op-story').count()==1
  section('Saved');assert p.locator('.op-story').count()==1
  section('Latest');p.locator('[data-duo]').first.click()
  assert p.locator('.op-compare article').count()==2
  assert p.locator('.op-compare .op-assessment[open]').count()==2
  badges()
  check()
  p.select_option('#op-pool','China')
  assert p.locator('.op-compare article').count()==2
  check()
  section('Conflicts');p.click('[data-tag=Gaza]');assert p.locator('.op-story').count()>=2
  section('Global Perspectives');check()
  section('China Watch');assert p.locator('.op-story').count()>=5
  section('Russia Watch');check()
  assert 'watch=russia' in p.url and p.locator('.op-story').count()>=10
  assert not p.is_visible('#strategicMenu')
  p.click('[data-tag="Türkiye"]');assert p.locator('.op-story').count()==2
  p.click('[data-reset]');p.click('#op-feature [data-duo]')
  assert p.locator('#op-pool').input_value()=='Russia'
  assert p.locator('.op-compare article').count()==2
  p.goto(address+'?view=opinion&watch=russia')
  p.get_by_role('heading',name='Russian politics, economy & foreign affairs',exact=False).wait_for()
  p.locator('.op-credits button').first.click()
  p.get_by_role('button',name='All authors',exact=True).click()
  assert p.locator('.op-author').count()>10
  section('Authors');p.locator('.op-author').first.click();assert p.locator('.op-story').count()
  section('Interviews');assert p.locator('.op-story').count()>=1
  section('Columns');p.select_option('#op-angle','Conservative');assert p.locator('.op-story').count()>=2
  p.locator('.op-story details summary').first.click();p.locator('.op-story details a').first.wait_for(state='visible')
  p.select_option('#op-position','Supports US–Iran diplomacy')
  assert p.locator('.op-story').count()==1
  p.select_option('#op-confidence','High')
  assert p.locator('.op-story').count()==1
  assert p.locator('.op-badge-outlet').inner_text().endswith('Conservative')
  assert p.locator('.op-badge-stance').inner_text().endswith('Supports US–Iran diplomacy')
  assert not p.locator('.op-badge-author,.op-badge-orientation').count()
  assert p.locator('.op-badge-context').inner_text().endswith('US')
  p.click('.op-assessment summary')
  panel=p.locator('.op-assessment')
  assert 'Insufficient evidence' in panel.inner_text() and 'Managing editor' in panel.inner_text()
  assert 'Russo urges direct contact' in panel.inner_text()
  check()
  p.click('[data-reset]');p.fill('#op-search','Zarif');assert p.locator('.op-story').count()==1
  assert p.locator('.op-badge-author').inner_text().endswith('Former Iranian foreign minister')
  badges()
  p.click('.op-assessment summary')
  assert 'University of Tehran' in p.locator('.op-assessment').inner_text()
  p.click('.op-access summary');p.click('[data-hide]');p.click('[data-restore]')
  for v in ['annual','mylist','sources','updates','overview']:
   p.click('[data-view='+v+']');assert p.is_visible('#'+v) and not p.is_visible('#opinion') and p.is_visible('#strategicMenu')
  p.goto(address+'?view=opinion');p.wait_for_selector('.op-story');section('Saved');assert p.locator('.op-story').count()==1
  assert not errors, errors
  print(width,'OK')
