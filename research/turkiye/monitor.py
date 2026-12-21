"""Collect TR Dizin social-science papers. Public output contains bibliographic data only."""
import datetime as dt,html,json,re,time,unicodedata,urllib.parse,urllib.request
from pathlib import Path
ROOT=Path(__file__).parent
OUT=ROOT/'methods.json'
NOW=dt.datetime.now(dt.timezone(dt.timedelta(hours=3)))
QUERIES=[
'araştırma yöntemleri|araştırma metodolojisi|sosyal bilimlerde yöntem|yöntem tartışmaları|social research methods|research methodology',
'karma yöntem|karma desen|mixed methods|mixed method|karma araştırma',
'ölçme değişmezliği|ölçüm değişmezliği|measurement invariance|measurement equivalence|ölçme hataları',
'örnekleme yöntemleri|örnekleme hatası|anket yöntemi|yanıtlamama|cevapsızlık|nonresponse|survey methodology|survey design|survey methods',
'anket tasarımı|çevrimiçi anket|online surveys|questionnaire design|soru formu|sosyal beğenirlik|response bias|örneklem büyüklüğü',
'nitel araştırmalarda|nitel araştırmada|nitel araştırma yöntemleri|qualitative research methods|qualitative methodology|qualitative data analysis',
'tematik analiz|reflexive thematic analysis|gömülü teori|grounded theory|nitel veri analizi|nitel araştırmanın|fenomenolojik araştırma',
'meta sentez yöntemi|meta sentez yönteminin|kanıt sentezi|evidence synthesis|qualitative synthesis|sistematik derleme yöntemi|sistematik derleme nasıl|meta analiz yöntemi',
'yapay zeka ile nitel|yapay zekâ ve nitel|yapay zeka destekli nitel|chatgpt|large language models|büyük dil modelleri',
'büyük veri|big data|hesaplamalı sosyal bilim|computational social science|dijital yöntemler|dijital etnografi|digital ethnography',
'metin madenciliği|text mining|konu modelleme|topic modeling|sentiment analysis|duygu analizi|içerik analizi yöntemi',
'doğal dil işleme|natural language processing|metin analizi|text as data|sosyal ağ analizi|social network analysis',
'dijital demografi|digital demography|teori inşası|kuram oluşturma|kuram geliştirme|teori geliştirme|teori oluşturma|kuram inşası|sosyal teori|sosyal kuram|theory building|theory construction|theorizing in social science',
'nedensel çıkarım|causal inference|farkların farkı|difference in differences|sentetik kontrol|synthetic control|eğilim skoru|regresyon süreksizlik|regression discontinuity',
'duyarlılık analizi|sensitivity analysis|kayıp veri|eksik veri|missing data|çoklu atama|yapısal eşitlik modellemesi|structural equation modeling',
'süreç izleme|süreç takibi|process tracing|political methodology|uluslararası ilişkilerde yöntem|siyaset biliminde yöntem|uluslararası ilişkilerde metodoloji',
'seçim anketleri|kamuoyu araştırmaları|seçim tahmin|siyasi metin|political text|conflict data|çatışma verileri|election forecasts|seçmen davranışının ölçülmesi',
'karşılaştırmalı yöntem|nitel karşılaştırmalı analiz|qualitative comparative analysis|vaka seçimi|case selection|comparative method|örnek olay yöntemi',
'bilimsel araştırmalarda|akademik yazımda|bilimsel yayıncılıkta|bibliyometrik analiz yöntemi|scientometrics|araştırma etiği|research integrity',
'sosyal bilimlerde nedensellik|sosyal bilimlerde açıklama|sosyal bilimlerin metodolojisi|sosyal bilimlerde yöntem|sosyal bilimlerde nesnellik|sosyal bilimler felsefesi|philosophy of social science',
'veri toplama yöntemi|veri toplama aracı|görüşme tekniği|odak grup görüşmesi|derinlemesine görüşme|bilişsel görüşme|interview techniques',
'ölçek geliştirme süreci|ölçek geliştirmede|ölçek uyarlama süreci|geçerlik ve güvenirlik kavramları|madde tepki kuramı|item response theory|differential item functioning',
'bayesci yöntemler|panel veri yöntemleri|bootstrap yöntemi|monte carlo simülasyonu|estimator performance|tahmincilerin karşılaştırılması|model selection',
'uluslararası ilişkilerde|siyaset biliminde|siyasal iletişim araştırmalarında|political science research|international relations research',
'araştırmalarında yapay zeka|yapay zekanın araştırma|yapay zekâ araçlarının|nitel analizde|yapay zeka ile içerik|yapay zekâ ve araştırma|generative ai in research',
'kümelenme analizi|kümeleme yöntemleri|kümeleme algoritmalarının|cluster validation|latent class analysis|örtük sınıf analizi|kümeleme analizi yöntemleri',
]
QUERIES += [
'karma yöntem araştırmaları|karma yöntem araştırmalarında|karma yöntemin|karma yöntem araştırmasının|karma yöntem araştırması nedir|karma yöntemlere|mixed methods research in|mixed methods research designs',
'doğurganlık tahminleri|nüfus projeksiyonları|nüfus tahminleri|nüfus sayımları|nüfus projeksiyonu|nüfus tahmini|yaşam tabloları|hayat tabloları|nüfus projeksiyonlarının',
'sosyal bilimlerde büyük veri|hesaplamalı sosyal bilimler|sosyal bilimlerde yapay zekâ|dijital sosyal araştırma|dijital etnografi|sosyal bilimlerde makine öğrenmesi|dijital araştırma yöntemleri',
'metin madenciliği yöntemleri|duygu analizi yöntemlerinin|duygu analizinde|konu modelleme yöntemlerinin|sentiment analysis methods|topic modeling methods|topic modelling methods',
'anketlerde|anketlerin|anket yöntemiyle veri toplama|web anketleri|anket araştırmalarında|anket uygulamalarında|anket sorularının|anket metodolojisinde|kamuoyu araştırmalarında',
'uluslararası ilişkiler disiplininde|uluslararası ilişkiler teorilerinde|uluslararası ilişkiler çalışmalarında|siyaset bilimi araştırmalarında|siyaset biliminde|siyaset biliminin',
'bilimsel araştırmalarda yapay zeka|akademik araştırmalarda yapay zeka|akademik yazımda yapay zeka|akademik yazımda yapay zekâ|nitel veri analizinde|nitel araştırmalarda yapay zekâ',
'büyük veri çağında|büyük verinin sosyal|sosyal bilim araştırmalarında|sosyal bilimlerde araştırma|dijital demografi|digital traces|dijital izler',
'yöntemsel bir değerlendirme|metodolojik bir değerlendirme|yöntem tartışması|metodolojik sorunlar|metodolojik tartışmalar|yöntemsel sorunlar',
'ölçüm hatası|örneklem seçimi|örnekleme teknikleri|anket tasarımında|anket uygulamalarının|odak grup görüşmeleri|nitel veri toplama',
]
def search(q):
    query='(title : ( '+' OR '.join('"'+t+'"' for t in q.split('|'))+' ))'
    params={'q':query,'order':'publicationYear-DESC','page':1,'limit':50,'facet-database':'SOCIAL'}
    url='https://search.trdizin.gov.tr/api/defaultSearch/publication/?'+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={'User-Agent':'ResearchWatch/8 (https://yaserkoyuncu.github.io/world-watch/research/turkiye/)'})
    with urllib.request.urlopen(req,timeout=24) as r:
        data=json.load(r)['hits']['hits']
    return [x['_source'] for x in data]
FIELDS=['Social research methods','Mixed methods','Computational social science','AI & social research','Survey methodology','Text as data','Qualitative methods','Digital demography','Social theory & theory building','Sociology of science','Statistics & causal inference','Philosophy of social science','Political science & IR methods']
def plain(s):
    return ' '.join(html.unescape(re.sub('<[^>]*>',' ',str(s or ''))).split())
def norm(s):
    return re.sub('[^a-z0-9]+',' ',''.join(c for c in unicodedata.normalize('NFD',plain(s).lower().replace('ı','i')) if not unicodedata.combining(c))).strip()
# Subject labels alone never admit a paper. Require evidence of a methods contribution.
patterns=[
 r'arastirma yontem|arastirma desen|research method|research design|metodoloji|methodolog|sosyal bilimlerde yontem|veri toplama|data collection|olcme degismez|olcum degismez|measurement invariance|item response|madde tepki|olcek gelistirme|scale development|olcek uyarlama|scale adaptation|differential item|degisen madde',
 r'karma yontem|karma arastirma|karma desen|mixed method|multi method|joint display',
 r'hesaplamali sosyal|computational social|digital trace|dijital iz|sosyal ag analiz|social network analysis|dijital yontem|digital methods',
 r'yapay zeka|\bai\b|chatgpt|artificial intelligence|language model|dil model|\bllm',
 r'anket|survey|orneklem|sampling|nonresponse|cevapsiz|yanitlamama|questionnaire|response bias|yanit yanliligi|soru formu',
 r'text mining|metin madenciligi|text analysis|metin analizi|text as data|topic model|konu model|duygu analiz|sentiment analysis|natural language processing|dogal dil isleme|content analysis|icerik analiz',
 r'nitel arastirma|qualitative research|qualitative data|nitel veri|tematik analiz|thematic analysis|grounded theory|gomulu teori|etnograf|ethnograph|fenomenoloj|phenomenolog|gorusme|interview|meta sentez|yazi(n|m) tarama|sistematik derleme|systematic review|evidence synthesis|meta synthesis|qualitative synthesis',
 r'digital demograph|dijital demograf|mobile phone data|cep telefonu verileri',
 r'(?:sosyal|sosyolojik|toplumsal|sosyal bilimlerde) (?:teori|kuram)|(?:teori|kuram) (?:insa|olustur|gelistir|kurma|uret)|(?:social|sociological|social science) theor|theory[ -](?:building|making|construction|development)|theori[sz]ing in social science',
 r'bibliyometri|bibliometric|scientometric|bilimsel yayincilik|bilimsel arastirma|scholarly|academic writing|akademik yazim|research ethics|arastirma etigi',
 r'istatistiksel|tahminci|estimator|nedensel cikarim|causal inference|regression|regresyon|synthetic control|sentetik kontrol|farklarin farki|difference in differences|egilim skoru|propensity score|missing data|kayip veri|eksik veri|bootstrap|monte carlo|latent class|ortuk sinif|yapisal esitlik|structural equation|bayes|panel veri|kumeleme|cluster analysis|model selection',
 r'epistemoloj|epistemolog|sosyal bilimler felsefesi|philosophy of social science|sosyal bilimlerde|sosyal bilimlerin',
 r'siyaset bilim|political science|political method|uluslararasi iliskiler|international relations|surec izleme|surec takibi|process tracing|kamuoyu arastirma|secim anket|electoral|vaka secimi|case selection|nitel karsilastirmali analiz|qualitative comparative analysis|political text|siyasi metin|conflict data']
core=r'metodoloji|methodolog|methodological issues|arastirma yontemler|arastirma deseni|research methods|research design|yontem tartis|yontemsel|yontembilim|yontem olarak|bir yontem|as a (?:research )?method|bir teknik olarak|arastirmalarda|arastirmalarinda|nitel arastirmada|in qualitative research|in mixed methods research|sosyal bilimlerde|olcek gelistirmede|olcek gelistirme sureci|olcek uyarlama sureci|process tracing|surec (?:izleme|takibi) yontemi|veri toplama yontem|veri toplama araci olarak|orneklem buyuklugu|ornekleme yontem|measurement invariance|olcme degismezligi|olcum degismezligi|madde tepki kurami|item response theory|nonresponse bias|questionnaire design|anket tasarimi|gorusme teknigi|research tool|arastirma araci olarak|missing data|kayip veri|causal inference|nedensel cikarim|nufus projeksiyon|population projections'
target=r'(?:method|technique|algorithm|model|yontem|teknik|algoritma|tahminci|estimator|olcme|survey|sampling|anket|orneklem|design|desen|kodlayici|coder|chatgpt|yapay zeka|language model|dil model|veri kalitesi|veri analiz|data analysis|data collection|research|arastirma|gorusme|thematic analysis|tematik analiz|simulasyon)'
review=r'guclukler|sorunlar|limitations|challenges|pitfalls|guideline|tutorial|primer|kilavuz|rehber|nasil yapilir|how to|methodological|metodolojik|uygulama adim|adim adim|step by step|sistematik hata|reproducib|ornekleme hatasi|validity of (?:a |the )?method|coder reliability|kodlayicilar arasi|guvenirlik sorunu|method comparison|best practices|practical guide|elestirel bir degerlendirme'
comparison=r'(?:methods?|modeller|models|algorithms|estimators|tekniklerin|yontemler|tahminciler|algoritmalar|anketlerin|ornekleme|dil model).{0,55}(?:compar|karsilastir|performance|performans|bias|yanlilik|reliability|dogruluk)|(?:compar|karsilastir|evaluat|performance|performans|accuracy of).{0,55}(?:methods|algorithms|estimators|techniques|yontemler|tahminci|algoritma|sampling|survey mode|language models)|monte carlo (?:simulation|simulasyon)|simulation study|simulasyon calismasi'
design=r'(?:we |this (?:study|paper) )(?:propose|introduce|develop|present)s? (?:a |an )?(?:novel |new |alternative )?(?:method|estimator|algorithm|framework for (?:analys|measur|estimati))|yeni bir (?:yontem|tahminci|algoritma)|(?:yontem|metot|tahminci) onerisi|(?:yontemlerin|yontemlerinin|tahmincilerin) (?:etkinlig|performans|karsilastirilmas)|(?:accuracy|performance|reliability) of (?:the )?(?:methods|estimators|algorithms|large language models)'
def classify(title,abstract):
    t=norm(title);a=norm(abstract)[:2300]
    if re.search('kitap (?:tanitim|inceleme)|book review|editorial|editor den|retraction|duzeltme|erratum|teknik bilim|dis hekim|kanser tespiti|medical imaging',t):return
    fs=[i for i,v in enumerate(patterns) if re.search(v,t)]
    if not fs:return
    if re.search(r'gecerlik ve guvenirlik|validity and reliability|turkish adaptation|olceginin turkce|olcek gelistirme calismasi|adaptation of the',t) and not re.search(comparison,t):return
    if 3 in fs and not re.search(r'kodlama|coding|arastirma|research|metin|text|nitel|qualitative|analiz|analysis|method|yontem|anket|survey|bilimsel|akademik|bibliometr|interview|gorusme|olcme|veri toplama',t):return
    if re.search(comparison,t):reason='Method comparison'
    elif re.search(core,t):reason='Method-focused title'
    elif re.search(target,t) and re.search(review,t):reason='Design or guidance'
    elif re.search(target,t) and re.search(design,a):reason='Method proposal or evaluation in abstract'
    else:return
    return fs,reason
screen=json.loads((ROOT/'screen.json').read_text())
def record(x):
    if x.get('docType')!='PAPER' or 'SOCIAL' not in (x.get('databases') or []) or x.get('retreat'):return
    y=int(x['publicationYear']);rid=str(x['id'])
    if not rid.isdigit() or not NOW.year-9<=y<=NOW.year:return
    entries=x.get('abstracts') or []
    titles={v.get('language'):plain(v.get('title')) for v in entries if v.get('title')}
    if not titles:return
    t=titles.get('TUR') or titles.get('ENG') or next(iter(titles.values()))
    out=classify(' | '.join(titles.values()),' '.join(plain(v.get('abstract')) for v in entries))
    if rid in screen['skip']:return
    if rid in screen['keep']:
        f=screen['keep'][rid] or (out[0] if out else [])
        if not f:return
        reason='Initial title screen'
    else:
        if not out:return
        f,reason=out
        key=norm(' '.join(titles.values()))
        # Mere method use in an empirical case is insufficient.
        if re.search(r'arastirma yontemleri dersi|research methods course|a mixed methods (?:study|case)|bir karma yontem (?:calismasi|arastirmasi)|olceginin|olcegi uyarlama|olcegi gelistirme|scale adaptation|psychometric properties|validity and reliability|case study of|bir uygulama|a case study|bibliometric analysis of|bibliyometrik bir analiz',key):return
        if not (re.search(comparison,key) or re.search(review,key) or re.search(r'metodoloji|methodolog|yontemsel|yontem tartisma|anket tasarimi|ornekleme yontem|arastirma yontemleri|research design|research methods|nitel arastirmalarda|nitel arastirmada|karma yontem arastirmalarinda|process tracing|surec takibi yontemi|nonresponse bias|kayip veri|missing data|as a method|yontem olarak|as a research|replication|nitel veri analizinde|yontem onerisi',key) or re.search(design,norm(' '.join(plain(v.get('abstract')) for v in entries)))):return
        if 10 in f and re.search('monte carlo',key) and not re.search('tahminci|estimator|method|yontem|test|bias|yanlilik|model selection|model secim',key):return
    if f==[3] and not re.search('arastirma|research|analiz|analysis|anket|survey|method|yontem|coding|kodlama',norm(t)):return
    j=x.get('journal') or {}
    if not j.get('id'):return
    doi=plain(x.get('doi')).lower().removeprefix('https://doi.org/')
    date=((x.get('issue') or {}).get('publishDate') or '')[:10]
    if date>str(NOW.date()):return
    return dict(id=rid,title=t,en=titles.get('ENG','') if t!=titles.get('ENG') else '',authors=[plain(i.get('inPublicationName') or i.get('name')) for i in (x.get('authors') or [])],journal=plain(j.get('name')),jid=str(j['id']),year=y,date=date if date.startswith(str(y)) else str(y),lang=x.get('language'),reason=reason,fields=f,doi=doi if re.match(r'^10\.\d{4,9}/\S+$',doi) else '')
def collect(get=search,seed=False):
    old=json.loads(OUT.read_text()) if OUT.exists() else {}
    cycle=old.get('cycle',0)
    rows={p['id']:p for p in old.get('papers',[]) if p['year']>=NOW.year-9}
    checks=old.get('checks',{});ok=0
    for i,q in enumerate(QUERIES):
        if not seed and i%4!=cycle:continue
        try:
            hits=get(q)
            for x in hits:
                try:r=record(x)
                except (KeyError,ValueError,TypeError,AttributeError):continue
                if r:
                    r['seen']=rows.get(r['id'],{}).get('seen',NOW.date().isoformat())
                    rows[r['id']]=r
            checks[str(i)]={'date':str(NOW.date()),'hits':len(hits),'ok':True}
            ok+=1
        except Exception as e:
            print('Query failed',i,type(e).__name__,flush=True)
            checks[str(i)]={'date':str(NOW.date()),'ok':False}
        if not seed:time.sleep(1.3)
    if ok<4 or not rows:raise RuntimeError('Preserving last good methods feed')
    seen=set();papers=[]
    for r in sorted(rows.values(),key=lambda r:(r['date'],r['id']),reverse=True):
        k=r['doi'] or norm(r['title'])
        if k not in seen:papers.append(r);seen.add(k)
    data=dict(updated=NOW.isoformat(),fields=FIELDS,cycle=0 if seed else (cycle+1)%4,checks=checks,papers=papers)
    temp=OUT.with_suffix('.tmp');temp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')));temp.replace(OUT)
if __name__=='__main__':collect()
