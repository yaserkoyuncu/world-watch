from collect import moscow_byline,classify,entries,inspect_article,SOURCES,ROOT,host
import unittest,json
from datetime import date
class Tests(unittest.TestCase):
    paragraph='<p>'+('A passage of ordinary article text. '*15)+'</p>'
    full='<article>'+paragraph*9+'</article>'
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
        rows=list(entries(source,feed))
        self.assertEqual([r['url'] for r in rows],[url])
        self.assertIn('China',rows[0]['tags'])
        self.assertIn('Iran',rows[0]['tags'])
if __name__=='__main__':unittest.main()
