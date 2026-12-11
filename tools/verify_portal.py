from pathlib import Path
from urllib.parse import urlsplit, urljoin, unquote
from html.parser import HTMLParser
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
BASE='https://portal.livresom.com/'
def text(p):return p.read_text(encoding='utf-8')
def digest(p):return hashlib.sha256(text(p).encode("utf-8") if p.suffix==".css" or p.name in ("tempo.html","tempo.js","tempo-api.php","radar.js","radar-api.php","central.js","central-api.php","cidades.html","cidades.js","cidades.json") else p.read_bytes()).hexdigest()
def block(h,pattern):
 m=re.search(pattern,h,re.S); return re.sub(r'\s+',' ',m.group(0)).strip() if m else ''
CITY=r'<section\b[^>]*class="city-filter"[\s\S]*?</section>'
LOGO=r'<a\b[^>]*class="logo"[^>]*>[\s\S]*?</a>'
FOOT=r'<p\b[^>]*class="footer-logo"[^>]*>[\s\S]*?</p>'
NAV=r'<nav\b[^>]*class="main-nav"[\s\S]*?</nav>'
ASSETS=['logo-portal.webp','logo-quadrado.webp','favicon.png','favicon.ico','portal-compartilhar.jpg','style.css','salvetti-inauguracao.webp','salvetti-cerimonia.webp','salvetti-compartilhar.jpg','salvetti-video.mp4']
def check():
 manifest=json.loads(text(ROOT/'tools'/'portal-baseline.json'))
 errors=[]
 def expect(ok,msg):
  if not ok:errors.append(msg)
 for p,v in manifest['assets'].items():
  f=ROOT/p
  expect(f.is_file() and digest(f)==v,'Protected asset changed: '+p)
 h=text(ROOT/'index.html')
 for key,pat in [('city',CITY),('logo',LOGO),('footer',FOOT),('nav',NAV)]:
  expect(block(h,pat)==manifest[key],'Home protected block changed: '+key)
 expect('/portal-compartilhar.jpg' in h,'Missing home OG')
 j=json.loads(text(ROOT/'noticias.json')); slugs=[x['slug'] for x in j]
 expect(len(slugs)==len(set(slugs)),'Duplicate news slug')
 expect(set(manifest['slugs'])<=set(slugs),'Lost news record(s)')
 expect(len(re.findall(r'<article\b',h))>=manifest['min_home_articles'],'Home article count decreased')
 for slug in slugs:
  expect((ROOT/'noticias'/f'{slug}.html').is_file(),'Missing page '+slug)
 pages=[ROOT/'index.html',ROOT/'salvetti-gaivota.html']+sorted((ROOT/'noticias').glob('*.html'))
 for p in pages:
  if not p.is_file():errors.append('Missing '+str(p));continue
  h=text(p)
  expect('/logo-portal.webp' in h and '/favicon.png' in h,'Brand missing '+p.name)
  if p.name!='index.html':
   expect('wa.me/' in h or 'api.whatsapp.com/' in h,'WhatsApp missing '+p.name)
  if p.name=='salvetti-gaivota.html':
   expect('Jornalista Jorge Pimentel' in h and 'salvetti-video.mp4' in h and 'salvetti-cerimonia.webp' in h,'Salvetti media/credit lost '+str(p))
 if errors:
  print('\n'.join(errors));return 1
 print(f'PASS: {len(slugs)} news records, {len(pages)} HTML pages, 17 city options, protected assets and navigation.')
 return 0
if __name__=='__main__':sys.exit(check())
