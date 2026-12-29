"""Turkish opinion desk. New entries require a listed author, relevant subject and open article."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit, urljoin
from lxml import html, etree

CATALOG=json.loads(Path(__file__).with_name('experts_tr.json').read_text(encoding='utf-8'))
AUTHORS=CATALOG['authors']
SEEDS={p['url']:p for p in CATALOG['items']}
SITES={
    'www.cumhuriyet.com.tr':('Cumhuriyet',None,r'/yazarlar/(?:ahmet-suha-umar|olaylar-ve-gorusler)/[^/]+'),
    'www.setav.org':('SETA',None,r'/[a-z0-9-]+'),
    'haber.sol.org.tr':('soL',None,r'/yazarlar/(?:engin-solakoglu|korkut-boratav)/[^/]+'),
    'mehmetaliguller.com':('Mehmet Ali Güller','https://mehmetaliguller.com/feed/',r'/20\d\d/\d\d/\d\d/[^/]+/'),
    'www.turkocaklari.org.tr':('Türk Ocakları',None,r'/[^/]+/\d+'),
    'fikirturu.com':('Fikir Turu','https://fikirturu.com/feed/',r'/jeo-politika/[^/]+/'),
    'yetkinreport.com':('Yetkin Report','https://yetkinreport.com/feed/',r'/20\d\d/\d\d/\d\d/[^/]+/'),
    'www.aa.com.tr':('AA Analiz','https://www.aa.com.tr/tr/analiz',r'/tr/analiz/[^/]+/\d+')
}
WALL=re.compile(r'(?:devamını|tamamını|yazıyı|içeriği) (?:okumak|görmek|görüntülemek) için (?:lütfen )?(?:abone|üye|giriş|oturum)|(?:abonelere|üyelere) özel|abonelik gereklidir|ücretli içerik',re.I)
SKIP=re.compile(r'çevir[iİ]|tercüme|özetleyerek aktarıyoruz|yayına hazırladı|söyleşi|röportaj|podcast|video|derleme|haftanın özeti|yazısından bölümler',re.I)
TERMS={
 'Iran':'iran|tahran','Iraq':'ırak|bağdat|erbil','Türkiye':'türkiye|ankara','Israel':'israil|tel aviv|netanyahu|eisenkot',
 'China':'çin|pekin|tayvan','Russia':'rusya|putin|kremlin|moskova','Ukraine':'ukrayna|zelenskiy','US':'abd|washington|trump',
 'EU':'ab|avrupa birliği|brüksel','Lebanon':'lübnan|hizbullah','Syria':'suriye|şam','NATO':'nato',
 'Taiwan':'tayvan','Hormuz':'hürmüz','UN':'bm|birleşmiş milletler','Energy':'enerji|petrol|doğal gaz',
 'Diplomacy':'müzakere|barış|diplomasi|ateşkes','North Korea':'kuzey kore|pyongyang','Gaza':'gazze|filistin',
 'World order':'jeopolitik|dış politika|uluslararası|küresel|ittifak|avrupa|güvenlik mimarisi|savaş'
}

def clean(s):
    return ' '.join((s or '').split())

def norm(s):
    return clean(s).replace('İ','i').replace('I','ı').lower()

def valid(url,site):
    u=urlsplit(url)
    return u.scheme=='https' and u.netloc==site and not u.query and not u.fragment and bool(re.fullmatch(SITES[site][2],u.path))

def matches(title,pattern):
    return re.search(r'\b(?:'+pattern+r')\b',title,re.I)

def candidate(author,title,dt,url):
    name=re.sub(r'^(?:(?:Prof|Doç|Dr|Büyükelçi)\.?\s+)+','',clean(author),flags=re.I)
    ident=next((k for k,v in AUTHORS.items() if norm(v['name'])==norm(name)),None)
    if not ident or SKIP.search(title) or not 9<len(title)<220 or not matches(title,AUTHORS[ident]['scope']):
        return
    if not date.today()-timedelta(days=120)<=dt<=date.today():
        return
    tags=[tag for tag,pattern in TERMS.items() if matches(title,pattern)]
    if tags:
        return dict(expert=ident,url=url,title=title,date=dt.isoformat(),tags=tags)

def parse(raw):
    return html.document_fromstring(raw,parser=html.HTMLParser(encoding='utf-8'))

def discover(site,fetch):
    feed=SITES[site][1]
    if not feed:
        return
    data=fetch(feed)
    if site=='www.aa.com.tr':
        links={}
        for path in parse(data).xpath('//a[@href]/@href'):
            url=urljoin(feed,path)
            if valid(url,site) and url not in SEEDS:
                links[url]=None
        for url in list(links)[:8]:
            if matches(url.split('/')[-2].replace('-',' '),r'iran|israil|rusya|ukrayna|cin|kore|nato|ab|lubnan|irak|hurmuz|putin|pekin|tahran|avrupa|trump|suriye'):
                yield dict(url=url)
        return
    root=etree.fromstring(data,parser=etree.XMLParser(resolve_entities=False,no_network=True))
    for item in root.xpath('//*[local-name()="item"]')[:30]:
        def get(name):
            return clean(item.xpath('string(./*[local-name()="'+name+'"][1])'))
        url=get('link')
        if not valid(url,site) or url in SEEDS:
            continue
        try:
            dt=parsedate_to_datetime(get('pubDate')).date()
        except (ValueError,TypeError,OverflowError):
            continue
        entry=candidate(get('creator'),get('title'),dt,url)
        if entry:
            yield entry

def aa_entry(doc,url,body):
    title=clean(doc.xpath('string(//h1[1])'))
    stamp=doc.xpath('//meta[@property="article:published_time" or @name="date"]/@content') or doc.xpath('//time/@datetime')
    if stamp:
        dt=date.fromisoformat(stamp[0][:10])
    else:
        m=re.search(r'\b(\d{1,2}) (\w+) (20\d\d)\b',body)
        if not m:
            return
        months='ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık'.split()
        dt=date(int(m[3]),months.index(norm(m[2]))+1,int(m[1]))
    authors=[a['name'] for a in AUTHORS.values() if re.search(r'\[(?:(?:Prof|Doç|Dr)\.?\s+)*'+re.escape(a['name'])+r'\s*,',body,re.I)]
    if len(authors)==1 and len(re.findall(r'\[[^\]]{10,180},[^\]]+\]',body))==1:
        return candidate(authors[0],title,dt,url)

def check(raw,row,site,inspect):
    if not raw:
        print('TR empty response',site)
        return
    doc=parse(raw)
    for el in doc.xpath('//*[@style]'):
        if re.search('display:none|visibility:hidden',el.get('style').replace(' ','').lower()):
            el.drop_tree()
    for el in doc.xpath('//script|//nav|//style|//aside|//footer|//noscript|//*[@hidden or @aria-hidden="true"]'):
        el.drop_tree()
    body=clean(' '.join(doc.itertext()))
    if WALL.search(body):
        print('TR restricted',site)
        return
    aa=site=='www.aa.com.tr'
    if aa:
        # AA publishes essays between a signed introduction and an editorial disclaimer.
        start=re.search(r'AA\s+Analiz\s+için\s+kaleme\s+aldı',body,re.I)
        end=re.search(r'Makalelerdeki\s+fikirler|Anadolu Ajansının editoryal politikasını',body,re.I)
        words=len(body[start.end():end.start()].split()) if start and end else 0
        if words<350 or not end or not re.search(r'\[[^\]]{6,300}\]',body[end.start()-500:end.start()]):
            return
    if 'expert' not in row:
        row=aa_entry(doc,row['url'],body)
        if not row:
            return
    if row['expert'] not in AUTHORS or norm(AUTHORS[row['expert']]['name']).replace('ı','i') not in norm(body).replace('ı','i'):
        return
    if aa and not re.search(r'\[(?:(?:Prof|Doç|Dr)\.?\s+)*'+re.escape(AUTHORS[row['expert']]['name'])+r'\s*,',body,re.I):
        return
    if row['url'] not in SEEDS:
        paragraphs=[clean(p.text_content()) for p in doc.xpath('//p') if len(clean(p.text_content()))>60]
        prose=' '.join(paragraphs)
        if SKIP.search(prose[:900]+' '+prose[-1300:]) or len(re.findall(r'\b(?:ve|bir|bu|için|ile|ancak|gibi|olan)\b',prose,re.I))<10:
            return
        if site!='www.aa.com.tr':
            names=doc.xpath('//meta[@name="author"]/@content')+[p.text_content() for p in doc.xpath('//a[@rel="author" or contains(@href,"/author/") or contains(@href,"/yazar/")]')]
            if not any(norm(n)==norm(AUTHORS[row['expert']]['name']) for n in names):
                return
    n=inspect(raw)
    if aa and n:
        n=words
    if n:
        return dict(row,minutes=max(1,round(n/200)))

def display(row):
    a=AUTHORS[row['expert']]
    site=urlsplit(row['url']).netloc
    return dict(row,source=SITES[site][0],author=a['name'],language='TR',kind='Analiz',lens=a['field'],
                role=a.get('role',''),outletInfo=CATALOG['outlets'].get(SITES[site][0]),
                archive=(date.today()-date.fromisoformat(row['date'])).days>365,
                bio=a['bio'],proof=a['proof'],assessment=dict(affiliation=a['bio'],authorSource=a['proof'],
                orientation=row.get('perspective',''),stance=row.get('stance',''),lens=a['field'],confidence='Medium' if row.get('stance') else 'Low',
                method='AI assessment' if row.get('note') else 'Automatic text check',
                basis=row.get('note') or 'Yazar ve konu doğrulandı. Yazının siyasi tutumu henüz değerlendirilmedi.'))

def refresh(previous,fetch,inspect):
    today=date.today()
    def group(site):
        if site not in ('www.aa.com.tr','www.turkocaklari.org.tr'):
            return collect(site,fetch)
        # This section is rendered in the browser. Read only visible, logged-out text.
        try:
            from playwright.sync_api import sync_playwright
            from html import escape
            with sync_playwright() as pw:
                browser=pw.chromium.launch(channel='chrome')
                page=browser.new_page(locale='tr-TR',accept_downloads=False,service_workers='block')
                def route(req):
                    u=urlsplit(req.request.url)
                    base=site.removeprefix('www.')
                    if u.scheme=='https' and (u.hostname==base or (u.hostname or '').endswith('.'+base)) and req.request.resource_type in ('document','script','stylesheet','xhr','fetch'):
                        req.continue_()
                    else:
                        req.abort()
                page.route('**/*',route)
                def visible(url):
                    if url==SITES[site][1]:
                        try:
                            response=page.goto(url,wait_until='domcontentloaded',timeout=8500)
                            page.wait_for_selector('a[href*="/tr/analiz/"]',timeout=3500)
                            return page.content().encode()
                        except Exception:
                            return fetch(url)
                    # Wait for the actual column rather than nonessential page resources.
                    res=page.goto(url,wait_until='commit',timeout=12000)
                    if not res or res.status!=200 or not valid(page.url,site):
                        return b''
                    if site=='www.turkocaklari.org.tr':
                        page.wait_for_selector('h1',timeout=7500)
                        if norm(AUTHORS[SEEDS[url]['expert']]['name']) not in norm(page.locator('body').inner_text()):
                            return b''
                        return page.content().encode()
                    page.wait_for_function("() => document.body && /makalelerdeki fikirler|devamını okumak için/i.test(document.body.innerText)",timeout=14000)
                    if page.locator('[itemprop="isAccessibleForFree"][content="false"]').count():
                        return b''
                    title=page.locator('h1').first.inner_text(timeout=1500)
                    body=page.locator('body').inner_text(timeout=1500)
                    lines=[clean(p) for p in body.splitlines() if clean(p)]
                    return ('<article><h1>'+escape(title)+'</h1>'+''.join('<p>'+escape(p)+'</p>' for p in lines)+'</article>').encode()
                return collect(site,visible)
        except Exception as exc:
            print('TR browser unavailable',type(exc).__name__)
            return collect(site,fetch)
    def collect(site,fetch):
        deadline=time.monotonic()+116
        queue={r['url']:r for r in previous if valid(r['url'],site) and r.get('expert') in AUTHORS}
        cached=dict(queue)
        try:
            for row in discover(site,fetch):
                queue.setdefault(row['url'],row)
        except Exception as exc:
            print('TR discovery',site,type(exc).__name__,getattr(exc,'code',None))
        queue.update({u:r for u,r in SEEDS.items() if valid(u,site)})
        result=[]
        for url,row in sorted(queue.items(),key=lambda item:item[0] not in SEEDS):
            old=cached.get(url,{})
            if old.get('verified')==today.isoformat() and old.get('expert')==row.get('expert'):
                result.append(display(dict(row,verified=old['verified'],minutes=old.get('minutes'))))
                continue
            try:
                if time.monotonic()>=deadline:
                    raise TimeoutError('Turkish feed time budget')
                time.sleep(.2)
                item=check(fetch(url),row,site,inspect)
                if item:
                    result.append(display(dict(item,verified=today.isoformat())))
                elif url in SEEDS:
                    print('TR unavailable',row['expert'],site)
            except Exception as exc:
                if url in SEEDS:
                    print('TR unavailable',row['expert'],site,type(exc).__name__)
                if isinstance(exc,HTTPError) and exc.code in (401,402,403,404,410,451):
                    continue
                if old.get('verified','')>=(today-timedelta(days=3)).isoformat():
                    result.append(display(dict(row,verified=old['verified'],minutes=old.get('minutes'))))
        return result
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows=[r for group_rows in pool.map(group,SITES) for r in group_rows]
    rows.sort(key=lambda r:r['date'],reverse=True)
    recent=[r for r in rows if r['url'] not in SEEDS][:60]
    rows=[r for r in rows if r['url'] in SEEDS or r in recent]
    print('TR verified',len(rows),'articles',len(set(r['expert'] for r in rows)),'experts',[(r['expert'],r['date']) for r in rows])
    return rows
