"""Remove known TR Dizin matches at publication without loading Turkish data in international UI."""
from pathlib import Path
import json,sys,re,unicodedata
def key(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.casefold().replace('ı','i')))
def separate(destination,source):
    rows=json.loads(source.read_text())['papers']
    dois={x['doi'].lower() for x in rows if x['doi']}
    titles={key(t) for x in rows for t in (x['title'],x['en']) if len(key(t))>24}
    data=json.loads(destination.read_text())
    remain=[x for x in data['papers'] if x['id'].lower() not in dois and key(x['title']) not in titles]
    print('Excluded',len(data['papers'])-len(remain),'TR Dizin matches from international feed')
    if len(remain)!=len(data['papers']):
        data['papers']=remain
        destination.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':separate(Path(sys.argv[1]),Path(__file__).with_name('methods.json'))
