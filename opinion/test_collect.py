from collect import assess_article,moscow_byline,classify,entries,inspect_article,SOURCES,ROOT,host
import unittest,json,turkish
from datetime import date
class Tests(unittest.TestCase):
    paragraph='<p>'+('A passage of ordinary article text. '*15)+'</p>'
    full='<article>'+paragraph*9+'</article>'
    def test_turkish_expertise(self):
        for url,r in turkish.SEEDS.items():
            card=turkish.display(r)
            self.assertEqual(card['language'],'TR')
            self.assertTrue(card['proof'].startswith('https://') and len(card['bio'])>65)
            self.assertTrue(any(turkish.valid(url,s) for s in turkish.SITES))
        today=date.today()
        url='https://yetkinreport.com/2026/05/12/example/'
        make=lambda name,title:turkish.candidate(name,title,today,url)
        self.assertIsNotNone(make('Prof. Dr. Tarık Oğuzlu','NATO ve Avrupa güvenliği'))
        self.assertFalse(make('İsimsiz Yazar','NATO ve Avrupa güvenliği'))
        self.assertFalse(make('Diren Doğan','NATO ve Avrupa güvenliği'))
        self.assertFalse(make('Tarık Oğuzlu','NATO ve Avrupa güvenliği çeviri'))
        self.assertFalse(turkish.valid(url.replace('.com/', '.com.invalid/'),'yetkinreport.com'))
        row=next(r for r in turkish.SEEDS.values() if r['expert']=='ogz')
        for elem in ('Tarık Oğuzlu Devamını okumak için abone olun','Başka bir yazar'):
            self.assertFalse(turkish.check((elem+self.full).encode(),row,'fikirturu.com',inspect_article))
    def test_signed_column(self):
        row=next(r for r in turkish.SEEDS.values() if r['expert']=='do')
        intro='<p>Diren Doğan, AA Analiz için kaleme aldı.</p>'
        end='<p>[Dr. Diren Doğan, öğretim görevlisi.]</p><p>Makalelerdeki fikirler yazara aittir.</p>'
        def check(body):
            return turkish.check(body.encode(),row,'www.aa.com.tr',inspect_article)
        self.assertTrue(check(intro+self.full+end))
        self.assertFalse(check(intro+self.full))
        self.assertFalse(check(intro+self.full+end.replace('Diren Doğan','Başka Yazar')))
        self.assertFalse(check(intro+self.paragraph+end+self.full))
        self.assertFalse(check(intro+self.full+end+'Devamını okumak için abone olun'))
    def test_moscow_byline(self):
        self.assertEqual(moscow_byline(b'<meta name="author" content="An Example">'),'An Example')
        self.assertEqual(moscow_byline(b'<a href="/author/test">By A Writer</a>'),'A Writer')
        self.assertEqual(moscow_byline(b'<p>No author</p>'),'')
    def test_russia(self):
        self.assertIn('Russia',classify('Riddle Russia','The year of great fatigue'))
        self.assertIn('Political economy',classify('The Moscow Times','Budget pressures mount'))
        self.assertNotIn('Russia',classify('RIAC','A new direction for India'))
        self.assertNotIn('Russia',classify('The Guardian','Ukraine’s schools reopen'))
        self.assertIn('Domestic politics',classify('The Guardian','Kremlin reshuffle'))
        self.assertIn('Türkiye',classify('RIAC','Russia and Turkey'))
        self.assertIn('China',classify('RIAC','Russia and China'))
    def test_access(self):
        self.assertGreater(inspect_article(self.full.encode()),350)
        for body in [self.paragraph, self.full+'<div>Subscribe to continue reading</div>',self.full+'<script>{"isAccessibleForFree":false}</script>',self.full+'<p>Log in to read more</p>','<div hidden>'+self.full+'</div>']:
            self.assertEqual(inspect_article(body.encode()),0)
    def test_assessments(self):
        reviews=json.loads((ROOT/'assessments.json').read_text())
        for r in json.loads((ROOT/'picks.json').read_text()):
            self.assertIn(r['url'],reviews)
        for url,a in reviews.items():
            self.assertIn(a['confidence'],('High','Medium','Low'))
            self.assertTrue(a['author'] and len(a['basis'])>35 and a['lens'])
            self.assertTrue(all(k in a for k in ('orientation','stance','affiliation')))
            for field in ('authorSource','bylineSource'):
                if a.get(field):
                    self.assertTrue(a[field].startswith('https://'))
    def test_automatic(self):
        def check(text,kind='Analysis'):
            line='<script type="application/ld+json">{"author":{"name":"A. Writer","worksFor":{"name":"Example Institute"}}}</script>'
            return assess_article((line+'<article><p>'+text+'</p></article>').encode(),dict(author='A. Writer',source='An outlet',kind=kind))
        direct='I support an immediate ceasefire.'
        a=check(direct)
        self.assertEqual(a['stance'],'Supports a ceasefire')
        self.assertEqual(a['affiliation'],'Example Institute')
        self.assertEqual(a['orientation'],'')
        self.assertEqual(check('We oppose military aid to Ukraine.')['stance'],'Opposes military aid to Ukraine')
        self.assertFalse(check(direct,'Interview')['stance'])
        for text in [f'“{direct}”',f'The minister said {direct}',f'<q>{direct}</q>',f'</p><blockquote><p>{direct}</p></blockquote><p>',f'</p><p hidden>{direct}','I support an immediate ceasefire if a deal is reached.','I do not support a ceasefire.', 'We report on the Republican Party.']:
            a=check(text)
            self.assertFalse(a['orientation'] or a['stance'],text)
        a=check('Missiles and troops. More missiles and troops.')
        self.assertEqual(a['lens'],'Military strategy')
        self.assertFalse(a['stance'])
    def test_links(self):
        rows=json.loads((ROOT/'picks.json').read_text())
        self.assertEqual(len(rows),len(set(a['url'] for a in rows)))
        for a in rows:
            self.assertTrue(host(a['url']))
    def test_feed(self):
        url='https://www.jns.org/opinion/example'
        item=f'<item><title>China and Iran</title><author>A. Writer</author><pubDate>{date.today()}</pubDate><link>{url}</link></item>'
        source=next(s for s in SOURCES if s[0]=='JNS')
        feed=('<rss>'+item+item.replace('www.jns.org','example.com')+item.replace('opinion','news')+'</rss>').encode()
        self.assertFalse(list(entries(source,feed.replace(b'China and Iran',b'Members-Only Episodes'))))
        rows=list(entries(source,feed))
        self.assertEqual([r['url'] for r in rows],[url])
        self.assertIn('China',rows[0]['tags'])
        self.assertIn('Iran',rows[0]['tags'])
if __name__=='__main__':unittest.main()
