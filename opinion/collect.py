"""Refresh open commentary. Store metadata only, never the publishers' articles."""
import concurrent.futures as cf
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import re
import time
from urllib.parse import urlsplit, urlunsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError
from lxml import html, etree

ROOT = Path(__file__).parent
# Outlet, publishing context (not an author's nationality), form, public feed, permitted article paths
SOURCES = [
    ('Riddle Russia','Russia studies','Analysis','https://ridl.io/feed/',r'/(?!ru/)[a-z]'),
    ('The Moscow Times','Russia · independent press','Column','https://www.themoscowtimes.com/rss/opinion',r'/20'),
    ('RIAC','Russia · foreign policy','Analysis','https://russiancouncil.ru/en/rss/analytics-and-comments/',r'/en/analytics-and-comments/(analytics|interview)/'),
    ("The American Conservative","US","Column","https://www.theamericanconservative.com/feed/",r"/[a-z]"),
    ("JNS","Israel","Column","https://www.jns.org/feed/",r"/opinion/"),
    ('The Guardian','UK','Column','https://www.theguardian.com/commentisfree/rss',r'/commentisfree/20'),
    ('Social Europe','Europe','Column','https://www.socialeurope.eu/feed',r'/[a-z]'),
    ('Al Jazeera','Qatar · opinion desk','Column','https://www.aljazeera.com/xml/rss/all.xml',r'/opinions/'),
    ('Yetkin Report','Türkiye','Column','https://yetkinreport.com/en/feed/',r'/en/20'),
    ('China Leadership Monitor','China studies','Analysis','https://www.prcleader.org/blog-feed.xml',r'/post/'),
    ('Global Taiwan Institute','US · Taiwan studies','Analysis','https://globaltaiwan.org/feed/',r'/20\d\d/\d\d/'),
    ('BESA Center','Israel','Analysis','https://besacenter.org/feed/',r'/[a-z]'),
    ('INSS','Israel','Analysis','https://www.inss.org.il/feed/',r'/publication/'),
    ('War on the Rocks','US','Analysis','https://warontherocks.com/feed/',r'/20'),
    ('Responsible Statecraft','US','Column','https://responsiblestatecraft.org/feeds/feed.rss',r'/[a-z]'),
    ('The Diplomatic Courier','Global','Column','https://www.diplomaticourier.com/rss.xml',r'/posts/'),
    ('Iran Primer','US · Iran studies','Analysis','https://iranprimer.usip.org/rss.xml',r'/blog/'),
    ('The Conversation','UK','Analysis','https://theconversation.com/uk/politics/articles.atom',r'/[a-z]'),
    ('Lowy Institute','Australia','Analysis','https://www.lowyinstitute.org/the-interpreter/rss.xml',r'/the-interpreter/'),
    ('Pekingnology','China · commentary','Column','https://www.pekingnology.com/feed',r'/p/'),
    ('Sinification','China studies','Analysis','https://www.sinification.com/feed',r'/p/'),
    ('Middle East Monitor','UK · Middle East','Column','https://www.middleeastmonitor.com/category/articles/feed/',r'/20'),
    ('LSE European Politics','UK · Europe','Analysis','https://blogs.lse.ac.uk/europpblog/feed/',r'/europpblog/20'),
    ('Chartbook','Political economy','Column','https://adamtooze.substack.com/feed',r'/p/'),
    ('Trita Parsi','US · Iran policy','Column','https://tritaparsi.substack.com/feed',r'/p/'),
]
TOPICS = {
    'Iran':r'iran\w*|tehran|khamenei|hormuz',
    'Hormuz':r'hormuz', 'Gaza':r'gaza|palestin\w*|hamas|west bank',
    'Ukraine':r'ukrain\w*|kyiv|zelensk\w*','Sudan':r'sudan\w*|darfur',
    'Taiwan':r'taiwan\w*|taipei|cross.strait',
    'China':r'china|chinese|beijing|xi jinping|ccp|hong kong|taiwan\w*',
    'Russia':r'russia\w*|kremlin|putin\w*|moscow|rosneft|gazprom|state duma|navalny|medvedev|st\.? petersburg', 'Lebanon':r'leban\w*|hezbollah',
    'Syria':r'syria\w*|damascus', 'Democracy':r'democra\w*|election\w*|autocra\w*|vot\w*|parties',
    'Technology':r'ai|tech\w*|digital|chips|artificial intelligence',
    'Political economy':r'econom\w*|tariff\w*|inequality|inflation|fiscal|debt|workers|trade|finance',
    'World order':r'politic\w*|geopolitic\w*|world|trump|international|europe\w*|security|war|military|diploma\w*|foreign policy|nato|israel\w*|sanctions|global|defence|defense|conflict|climate|power|migration'
}
WALL = re.compile(r'(?:subscrib\w*|register|sign in|log in|join|create (?:a |an )?(?:free )?account|become a member|unlock) (?:now |for free )?to (?:continue|keep|read|access|unlock|view)|(?:paid |premium )?(?:subscribers?|members?) only|only (?:available )?to (?:paid )?(?:members|subscribers)|(?:rest|remainder) of (?:this|the) (?:article|post) is|you.ve reached (?:the|your) (?:free|article)|this (?:post|article) is (?:only )?for (?:paid |paying )?(?:members|subscribers)|premium content|free preview|end of preview|subscription required|enable javascript and cookies to continue',re.I)
def plain(s):
    return ' '.join((s or '').replace('\xa0',' ').split())

def host(url):
    u=urlsplit(url)
    if u.scheme!='https' or u.username or u.password or u.port not in (None,443):
        raise ValueError('Expected public HTTPS')
    return (u.hostname or '').removeprefix('www.')

class SameSite(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if host(newurl)!=host(req.full_url):
            raise ValueError('Off-site redirect')
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def fetch(url):
    r=Request(url,headers={'User-Agent':'WorldWatch/1.0 (public reading links; +https://yaserkoyuncu.github.io/world-watch/)'})
    with build_opener(SameSite).open(r,timeout=6) as response:
        if urlsplit(response.url).path=='/' or response.status!=200:
            return b''
        return response.read(3000000)

def inspect_article(raw):
    if not raw or re.search(rb'["\x27]isAccessibleForFree["\x27]\s*:\s*["\x27]?false',raw,re.I):
        return 0
    doc=html.document_fromstring(raw)
    if doc.xpath('//*[@itemprop="isAccessibleForFree" and (translate(@content,"FALSE","false")="false" or @content="0")]'):
        return 0
    for el in doc.xpath('//script|//style|//svg|//nav|//aside|//footer|//noscript|//*[@hidden or @aria-hidden="true"]'):
        el.drop_tree()
    if WALL.search(plain(doc.text_content())):
        return 0
    for el in doc.xpath('//*[@style]'):
        if re.search('display:none|visibility:hidden',el.get('style').replace(' ','').lower()):
            el.drop_tree()
    areas=doc.xpath('//article|//*[@itemprop="articleBody" or @id="article-body" or contains(@class,"entry-content") or contains(@class,"article-body") or contains(@class,"post-content")]') or doc.xpath('//main') or [doc]
    count=0
    for block in areas:
        ps=[plain(p.text_content()) for p in block.xpath('.//p[not(ancestor::blockquote)]') if len(plain(p.text_content()))>=65]
        words=sum(len(p.split()) for p in ps)
        if len(ps)>=5 and words>=350:
            count=max(count,words)
    return count

def field(node,name):
    return next((plain(''.join(c.itertext())) for c in node if isinstance(c.tag,str) and c.tag.split('}')[-1]==name),'')
def classify(label,title):
    tags=[name for name,pat in TOPICS.items() if re.search(r'\b(?:'+pat+r')\b',title,re.I)]
    # RIAC also covers other countries. Require a Russia cue for that feed.
    if label in ('Riddle Russia','The Moscow Times') and 'Russia' not in tags:
        tags.append('Russia')
    if 'Russia' in tags:
        if label=='RIAC' or re.search(r'\b(?:nato|diploma\w*|foreign policy|geopolitic\w*|treaty|alliances?|bilateral)\b',title,re.I):
            tags.append('Foreign policy')
        if re.search(r'\b(?:turkish|turkey|türkiye|ankara)\b',title,re.I):
            tags.append('Türkiye')
        if re.search(r'\b(?:ratings?|opinion|polls?|polling|survey\w*|public mood|public support|attitudes?)\b',title,re.I):
            tags.append('Public opinion')
        if re.search(r'\b(?:duma|elites?|election\w*|parties|governors?|opposition|censorship|repression|succession|domestic|reshuffle\w*|kremlin)\b',title,re.I):
            tags.append('Domestic politics')
        if 'Political economy' not in tags and re.search(r'\b(?:oil|gas|bank\w*|sanctions?|rou?ble|inflation|budget\w*|industr\w*|revenues?|gdp)\b',title,re.I):
            tags.append('Political economy')
    return tags

def moscow_byline(raw):
    doc=html.document_fromstring(raw)
    candidates=doc.xpath('//meta[@name="author" or @property="article:author"]/@content')
    candidates.extend(el.text_content() for el in doc.xpath('//a[@rel="author" or contains(@href,"/author/")]'))
    for value in candidates:
        name=plain(value).removeprefix('By ')
        if (3<len(name)<90 and ' ' in name and name.lower() not in ('the moscow times','moscow times')
                and not any(c in name for c in '@<>/:')):
            return name
    return ''


RESTRICTED=re.compile(r'\b(?:members?|subscribers?)[\s-]+only\b',re.I)
# Require an explicit first-person recommendation. A subject, quotation,
# national origin or publisher is never enough to establish a position.
POSITIONS=[
 ('stance',r'(?:a |an |the )?(?:immediate |permanent |lasting )?ceasefire','a ceasefire'),
 ('stance',r'(?:renewed |direct |peace )?(?:negotiations|talks|diplomacy)','diplomacy'),
 ('stance',r'(?:a |an |the )?(?:military intervention|military strikes|airstrikes)','military intervention'),
 ('stance',r'(?:military (?:assistance|aid|support)|arms deliveries) (?:for|to) Ukraine','military aid to Ukraine'),
 ('stance',r'(?:a |the )?two-state solution','a two-state solution'),
 ('orientation',r'(?:a |the )?wealth tax','a wealth tax'),
 ('orientation',r'(?:universal health care|universal healthcare)','universal health care'),
 ('orientation',r'(?:the )?Republican (?:Party|ticket|candidate)','the Republican ticket or party'),
 ('orientation',r'(?:the )?Democratic (?:Party|ticket|candidate)','the Democratic ticket or party'),
]
LENSES={
 'Electoral politics':('ballots','electorate','voters','elections','polling','turnout'),
 'Military strategy':('military','missiles','troops','deterrence','air defence','armed forces'),
 'Economic policy':('tariffs','inflation','taxes','exports','imports','fiscal','trade policy'),
 'Diplomacy':('diplomacy','negotiations','ceasefire','peace talks','mediators','treaty'),
 'Civil liberties':('civil liberties','free speech','censorship','civil rights','human rights','press freedom'),
}
def affiliation(doc,author):
    # Only use a publisher's structured biography for the matching byline.
    for node in doc.xpath('//script[@type="application/ld+json"]'):
        try:
            data=json.loads(node.text or '')
        except (ValueError,RecursionError):
            continue
        for entry in data if isinstance(data,list) else [data]:
            if not isinstance(entry,dict):
                continue
            graph=entry.get('@graph')
            for obj in graph if isinstance(graph,list) else [entry]:
                if not isinstance(obj,dict):
                    continue
                authors=obj.get('author')
                for person in authors if isinstance(authors,list) else [authors]:
                    if not isinstance(person,dict) or str(person.get('name','')).strip().casefold()!=author.casefold():
                        continue
                    org=person.get('affiliation') or person.get('worksFor')
                    if isinstance(org,dict):
                        org=org.get('name')
                    fields=[plain(s) for s in (person.get('jobTitle'),org) if isinstance(s,str) and 1<len(s)<130 and not re.search(r'[<>@]|https?://',s)]
                    if fields:
                        return ' · '.join(fields)
    return ''

def assess_article(raw,row):
    doc=html.document_fromstring(raw,parser=html.HTMLParser(encoding='utf-8'))
    a=dict(orientation='',stance='',lens='',confidence='Low',method='Automatic text check',
           affiliation=affiliation(doc,row['author']),basis='No clear first-person policy position was detected in the available text.')
    for block in doc.xpath('//header|//footer|//nav|//aside|//script|//noscript|//style|//blockquote|//figure|//form|//*[@hidden or @aria-hidden="true" or contains(@class,"comment-") or @id="comments" or contains(@class,"related")]'):
        block.drop_tree()
    areas=doc.xpath('//*[@itemprop="articleBody" or @id="article-body" or contains(@class,"entry-content") or contains(@class,"article-body") or contains(@class,"post-content")]') or doc.xpath('//article') or doc.xpath('//main')
    if not areas:
        return a
    body=max(areas,key=lambda el:len(el.text_content()))
    ps=[plain(p.text_content()) for p in body.xpath('.//p[not(.//q)]') if not any(re.search('display:none|visibility:hidden',el.get('style','').replace(' ','').lower()) for el in [p,*p.iterancestors()])]
    text=' '.join(ps).lower()
    signals=[]
    for lens,terms in LENSES.items():
        hits=[term for term in terms if len(re.findall(r'\b'+term+r'\b',text))>=2]
        if len(hits)>=2:
            signals.append((len(hits),lens,hits))
    if signals:
        _,a['lens'],hits=max(signals)
        a['basis']='Repeated terms include “'+'” and “'.join(hits[:2])+'”. They indicate the subject but do not establish a political position.'
    if row.get('kind') in ('Interview','Expert discussion') or re.search(r'\b(?:interview|transcript|roundtable)\b',row.get('title',''),re.I):
        a['basis']='Multiple voices may be present. The automatic check cannot reliably attribute a position to one speaker.'
        return a
    matches=set()
    for i,p in enumerate(ps):
        if re.search(r'["“”‘’«»?]|(?:^|\s)\x27|\b(?:unless|except|but|if|however|would|never)\b',p,re.I) or (i and ps[i-1].endswith(':')):
            continue
        for field,phrase,label in POSITIONS:
            m=re.match(r'^(?:I|We) (support|oppose|endorse|call for) '+phrase+r'(?=\.| because | in order to | to prevent | to end )',p,re.I)
            if m:
                matches.add((field,('Opposes ' if m[1].lower()=='oppose' else 'Supports ')+label,m[0]))
    if len(matches)==1:
        key,value,phrase=matches.pop()
        a.update({key:value,'confidence':'Medium','basis':'A paragraph opens with “'+phrase+'”. This supports a reading of the specific policy argument. It does not establish party membership.'})
    elif matches:
        a['basis']='Several recommendations were detected. A single label could obscure the differences between them.'
    return a

def entries(src,raw):
    label,lens,kind,url,pattern=src
    doc=etree.fromstring(raw,parser=etree.XMLParser(load_dtd=False,resolve_entities=False,no_network=True))
    for item in doc.xpath('//*[local-name()="item" or local-name()="entry"]'):
        try:
            link=field(item,'link') or next((c.get('href','') for c in item if str(c.tag).endswith('link') and c.get('rel','alternate')=='alternate'),'')
            u=urlsplit(link)
            if host(link)!=host(url) or not re.match(pattern,u.path) or u.query and not u.query.startswith('utm_'):
                continue
            title=field(item,'title')
            author=field(item,'creator') or field(item,'author')
            if ' | ' in title and label=='The Guardian':
                title,author=title.rsplit(' | ',1)
            if label=='The Moscow Times' and (not author or author.lower() in ['the moscow times','moscow times']):
                # Check the article byline before publishing a link from a byline-free feed.
                author='__lookup__'
            if RESTRICTED.search(title) or not 5<len(title)<240 or not 3<len(author)<95 or '@' in author or author.lower() in ['admin','editor','staff','guest','editorial team',label.lower()] or re.search(r'podcast|\bvideo\b|webinar|live blog|weekly roundup|^letters|^the guardian view|^cartoon|^quiz',title,re.I):
                continue
            stamp=field(item,'pubDate') or field(item,'published') or field(item,'updated') or field(item,'date')
            try: day=date.fromisoformat(stamp[:10])
            except ValueError: day=parsedate_to_datetime(stamp).date()
            if not date.today()-timedelta(days=120)<=day<=date.today():
                continue
            tags=classify(label,title)
            if label in ['China Leadership Monitor','Sinification','Pekingnology'] and 'China' not in tags:
                tags.append('China')
            if label=='Global Taiwan Institute' and 'Taiwan' not in tags:
                tags.extend(['Taiwan','China'])
            if not tags and label in ['The Guardian','Al Jazeera','The Conversation']:
                continue
            form='Interview' if '/interview/' in u.path or re.search(r'\b(interview|Q&A|in conversation)\b',title,re.I) else kind
            yield dict(title=title,author=author,source=label,lens=lens,kind=form,tags=tags or ['Commentary'],date=day.isoformat(),url=urlunsplit(('https',u.netloc,u.path,'','')),language='EN')
        except (ValueError,TypeError,OverflowError):
            continue

def gather(src):
    try:
        rows=list(entries(src,fetch(src[3])))
        if src[0]=='RIAC':
            rows=[r for r in rows if 'Russia' in r['tags']]
        if src[0] in ('RIAC','Riddle Russia','The Moscow Times'):
            print(src[0],len(rows),'Russia candidates')
        return rows[:4]
    except Exception as e:
        print(src[0],type(e).__name__)
        return []

def check_group(rows):
    results=[]
    for row in rows:
        try:
            raw=fetch(row['url'])
            n=inspect_article(raw)
            if n and (row['author']=='__lookup__' or re.fullmatch(r'editor\d+',row['author'],re.I)):
                row['author']=moscow_byline(raw)
                if not row['author']:
                    n=0
        except Exception as exc:
            n=0 if isinstance(exc,HTTPError) and exc.code in [401,402,404,410,451] else None
        if n:
            try:
                row['assessment']=assess_article(raw,row)
            except Exception as exc:
                print('Assessment unavailable:',host(row['url']),type(exc).__name__)
                row.pop('assessment',None)
        results.append((row,n))
        time.sleep(.25)
    return results

def main():
    path=ROOT/'feed.json'
    old=json.loads(path.read_text())
    picks=json.loads((ROOT/'picks.json').read_text())
    now=datetime.now(timezone.utc)
    today=now.date().isoformat()
    checked=old.get('checked',{})
    hidden=set(old.get('hidden',[]))
    reviews=json.loads((ROOT/'assessments.json').read_text())
    live={r['url']:r for r in old['items'] if not RESTRICTED.search(r['title'])}
    known={r['url'] for r in picks}
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        batches=list(pool.map(gather,SOURCES))
        candidates={r['url']:r for b in batches for r in b if r['url'] not in known}
        candidates.update(live)
        candidates.update({p['url']:p for p in picks})
        groups={}
        for link,r in candidates.items():
            if link in reviews:
                r['author']=reviews[link]['author']
            if checked.get(link)!=today or (link not in known and not r.get('assessment')):
                groups.setdefault(host(link),[]).append(r)
        for results in pool.map(check_group,groups.values()):
            for r,n in results:
                link=r['url']
                if n is None:
                    continue
                if n:
                    checked[link]=today
                    hidden.discard(link)
                    if link not in known:
                        live[link]=dict(r,minutes=max(1,round(n/230)))
                else:
                    live.pop(link,None)
                    checked.pop(link,None)
                    if link in known:
                        hidden.add(link)
    # Keep recent verified entries through temporary feed outages. Limit any one publisher.
    items=[]
    counts={}
    for r in sorted(live.values(),key=lambda r:r['date'],reverse=True):
        if checked.get(r['url'],'')<(now.date()-timedelta(days=3)).isoformat():
            continue
        key=r['source']
        if counts.get(key,0)<30:
            items.append(r)
            counts[key]=counts.get(key,0)+1
    keys=known.union(r['url'] for r in items)
    out=dict(items=items[:300],checked={k:v for k,v in checked.items() if k in keys},hidden=sorted(hidden),updated=now.isoformat(timespec='minutes'),feeds=sum(bool(b) for b in batches))
    import turkish
    out['turkish']=turkish.refresh(old.get('turkish',[]),fetch,inspect_article)
    print('Hidden picks:',[r['id'] for r in picks if r['url'] in hidden])
    print('Reviewed:',sum(u in reviews for u in keys-set(hidden)),'Automatic:',sum(r['url'] not in reviews and bool(r.get('assessment')) for r in out['items']))
    print(len(items),'auto articles;',len(hidden),'unavailable picks;',counts,flush=True)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    tmp.replace(path)
if __name__=='__main__':
    main()
