from pathlib import Path
from tempfile import TemporaryDirectory
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import shutil,os,threading
base=Path(__file__).resolve().parent.parent
tmp=TemporaryDirectory()
os.chdir(tmp.name)
shutil.copy(base/'world_watch_self_updating_github (1)'/'index.html','index.html')
shutil.copytree(base/'opinion','opinion')
Path('opinion/feed.json').write_text('{"items":[],"checked":{},"hidden":[]}')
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
  def section(i):p.locator('#op-menu button').nth(i).click()
  def check():
   assert p.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),(width,p.evaluate('document.documentElement.scrollWidth'))
  check()
  p.locator('[data-save]').first.click()
  p.locator('[data-read]').first.evaluate("(a)=>{a.addEventListener('click',e=>e.preventDefault());a.click()}")
  section(9);assert p.locator('.op-story').count()==1
  section(8);assert p.locator('.op-story').count()==1
  section(0);p.locator('[data-duo]').first.click()
  assert p.locator('.op-compare article').count()==2
  p.select_option('#op-pool','China')
  assert p.locator('.op-compare article').count()==2
  check()
  section(2);p.click('[data-tag=Gaza]');assert p.locator('.op-story').count()>=2
  section(3);check()
  section(4);assert p.locator('.op-story').count()>=5
  section(6);p.locator('.op-author').first.click();assert p.locator('.op-story').count()
  section(7);assert p.locator('.op-story').count()>=1
  section(1);p.select_option('#op-angle','Conservative');assert p.locator('.op-story').count()>=2
  p.locator('.op-story details summary').first.click();p.locator('.op-story details a').first.wait_for(state='visible')
  p.click('[data-reset]');p.fill('#op-search','Zarif');assert p.locator('.op-story').count()==1
  p.click('.op-access summary');p.click('[data-hide]');p.click('[data-restore]')
  for v in ['annual','mylist','sources','updates','overview']:
   p.click('[data-view='+v+']');assert p.is_visible('#'+v) and not p.is_visible('#opinion') and p.is_visible('#strategicMenu')
  p.goto(address+'?view=opinion');p.wait_for_selector('.op-story');section(8);assert p.locator('.op-story').count()==1
  assert not errors, errors
  print(width,'OK')
