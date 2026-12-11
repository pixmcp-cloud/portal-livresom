"""Generate the home audio catalog from actual article metadata and MP3 duration."""
from pathlib import Path
from html.parser import HTMLParser
import json, math, re, subprocess
ROOT=Path(__file__).resolve().parents[1]
class Meta(HTMLParser):
 def __init__(self):super().__init__();self.urls=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='meta' and a.get('name')=='portal:audio':self.urls.append(a.get('content',''))
def build():
 result={}
 records=json.loads((ROOT/'noticias.json').read_text(encoding='utf-8'))
 for rec in records:
  slug=rec['slug'];p=ROOT/'noticias'/f'{slug}.html';m=Meta();m.feed(p.read_text(encoding='utf-8'))
  if not m.urls:continue
  assert len(m.urls)==1
  url=m.urls[0];assert re.fullmatch(r'/audios/'+re.escape(slug)+r'(?:-v(?:[2-9]|[1-9][0-9]+))?\.mp3',url)
  f=ROOT/url.lstrip('/');assert f.is_file()
  seconds=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(f)],text=True).strip())
  assert math.isfinite(seconds) and seconds>0
  result[slug]={'src':url,'seconds':round(seconds,3)}
 (ROOT/'home-audio.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
 print('Verified audio durations:',len(result))
if __name__=='__main__':build()
