from pathlib import Path
from urllib.parse import urlsplit, urljoin, unquote
from html.parser import HTMLParser
import hashlib,json,re,sys
from portal_identity import valid_editorial_alias
ROOT=Path(__file__).resolve().parents[1]
BASE='https://portal.livresom.com/'
def text(p):return p.read_text(encoding='utf-8')
def digest(p):return hashlib.sha256(text(p).encode("utf-8") if p.suffix==".css" or p.name in ("tempo.html","tempo.js","tempo-api.php","radar.js","radar-api.php","central.js","central-api.php","weather-clips.js","tempo-layout.js","leitor-noticias.js","comercial.php","cidades.html","cidades.js","cidades.json","app.js","home-audio.js","portal-nav.js","horoscopo-audio.js","radar-expand.js","portal-identidade.js","portal-radio.js","portal_identity.py") else p.read_bytes()).hexdigest()
def block(h,pattern):
 m=re.search(pattern,h,re.S); return re.sub(r'\s+',' ',m.group(0)).strip() if m else ''
CITY=r'<section\b[^>]*class="city-filter"[\s\S]*?</section>'
LOGO=r'<a\b[^>]*class="logo"[^>]*>[\s\S]*?</a>'
FOOT=r'<p\b[^>]*class="footer-logo"[^>]*>[\s\S]*?</p>'
NAV=r'<nav\b[^>]*class="main-nav"[\s\S]*?</nav>'
ASSETS=['logo-portal.webp','logo-quadrado.webp','favicon.png','favicon.ico','portal-compartilhar.jpg','style.css','salvetti-inauguracao.webp','salvetti-cerimonia.webp','salvetti-compartilhar.jpg','salvetti-video.mp4']
class AudioMetadata(HTMLParser):
 def __init__(self):
  super().__init__();self.paths=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='meta' and a.get('name')=='portal:audio':self.paths.append(a.get('content') or '')
def validate_audio(p,h):
 parser=AudioMetadata();parser.feed(h)
 if not parser.paths:return True
 if len(parser.paths)!=1:return False
 path=parser.paths[0]
 if not re.fullmatch(r'/audios/'+re.escape(p.stem)+r'(?:-v(?:[2-9]|[1-9][0-9]+))?\.mp3',path):return False
 f=ROOT/path.lstrip('/')
 if not f.is_file() or not 0<f.stat().st_size<=20*1024*1024:return False
 with f.open('rb') as a:head=a.read(3)
 return head.startswith(b'ID3') or (len(head)>=2 and head[0]==255 and head[1]&224==224)
HOROSCOPE_SIGNS=set('aries touro gemeos cancer leao virgem libra escorpiao sagitario capricornio aquario peixes'.split())
class HoroscopeCards(HTMLParser):
 def __init__(self):
  super().__init__();self.divs=[];self.cards={'hoje':[],'amanha':[]};self.panels=[];self.total=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='div':
   day=a.get('data-horo-panel')
   self.divs.append(day if day in self.cards else None)
   if day in self.cards:self.panels.append(day)
  elif tag=='article':
   self.total+=1
   day=next((d for d in reversed(self.divs) if d is not None),None)
   if day and 'horo-card' in (a.get('class') or '').split():self.cards[day].append(a.get('id') or '')
 def handle_endtag(self,tag):
  if tag=='div' and self.divs:self.divs.pop()
def validate_horoscope_cards(h):
 parser=HoroscopeCards();parser.feed(h);parser.close()
 return (parser.total==24 and sorted(parser.panels)==['amanha','hoje']
         and all(len(ids)==12 and set(ids)=={f'signo-{day}-{sign}' for sign in HOROSCOPE_SIGNS}
                 for day,ids in parser.cards.items()))
def check():
 manifest=json.loads(text(ROOT/'tools'/'portal-baseline.json'))
 errors=[]
 def expect(ok,msg):
  if not ok:errors.append(msg)
 for p,v in manifest['assets'].items():
  f=ROOT/p
  expect(f.is_file() and digest(f)==v,'Protected asset changed: '+p)
 expect((ROOT/'leitor-noticias.js').read_bytes()==(ROOT/'portal-leitor-compacto.js').read_bytes(),'Legacy reader must be exact compact mirror')
 from normalizar_player_artigos import check_artigos
 errors.extend(check_artigos(ROOT))
 h=text(ROOT/'index.html')
 for key,pat in [('city',CITY),('logo',LOGO),('footer',FOOT),('nav',NAV)]:
  expect(block(h,pat)==manifest[key],'Home protected block changed: '+key)
 expect('/portal-compartilhar.jpg' in h,'Missing home OG')
 home_cities=re.findall(r'<option value="([^"]+)">',block(h,CITY))
 expected_cities=set(home_cities)-{'todas'}
 expect(len(home_cities)==18 and len(expected_cities)==17 and 'maracaja' in expected_cities,'Municipal coverage incomplete')
 weather=text(ROOT/'tempo.html') if (ROOT/'tempo.html').is_file() else ''
 wx=re.search(r'<select[^>]*id="wx-city"[^>]*>[\s\S]*?</select>',weather)
 expect(bool(wx) and set(re.findall(r'<option value="([^"]+)"',wx.group(0)))==expected_cities,'Weather municipal coverage mismatch')
 ibge=json.loads(text(ROOT/'cidades.json')) if (ROOT/'cidades.json').is_file() else {'cidades':[]}
 expect(len(ibge['cidades'])==17 and {c['slug'] for c in ibge['cidades']}==expected_cities,'IBGE municipal coverage mismatch')
 expect(any(c['slug']=='maracaja' and c['ibge']=='4210407' for c in ibge['cidades']),'IBGE Maracaja missing')
 expect((ROOT/'radar.js').is_file() and set(re.findall(r'"([a-z-]+)":\[-?\d',text(ROOT/'radar.js')))==expected_cities,'Radar municipal coverage mismatch')
 expect((ROOT/'tempo-api.php').is_file() and set(re.findall(r"'([a-z-]+)'=>\[-?\d",text(ROOT/'tempo-api.php')))==expected_cities,'MET municipal coverage mismatch')
 j=json.loads(text(ROOT/'noticias.json')); slugs=[x['slug'] for x in j]
 expect(len(slugs)==len(set(slugs)),'Duplicate news slug')
 expect(set(manifest['slugs'])<=set(slugs),'Lost news record(s)')
 expect(len(re.findall(r'<article\b',h))>=manifest['min_home_articles'],'Home article count decreased')
 expect('id="horoscopo"' not in h and 'id="tempo" class="weather-section"' not in h,'Services leaked into home')
 expect('id="ed-date"' in h and 'id="ed-prev"' in h,'Daily edition controls missing')
 expect('/home-desk.css' in h and 'id="home-empty"' in h,'Home desk missing')  # slot home-after-headline removido por ordem do Maikon 2026-12-12 22:51 (sem anúncio acima da fixada)
 mp=ROOT/'videos.html'
 expect(mp.is_file() and 'id="videos"' in text(mp) and 'id="tv-amesc"' in text(mp) and 'id="videos"' not in h and 'id="tv-amesc"' not in h,'Media services missing or leaked into home')
 hp=ROOT/'horoscopo.html'
 expect('/portal-nav.js' in h and '/portal-nav.css' in h,'Shared navigation missing')
 expect(hp.is_file() and '/horoscopo-audio.js' in text(hp) and '/horoscopo-audio.css' in text(hp),'Horoscope audio missing')
 horoscope=text(hp) if hp.is_file() else ''
 expect('HOROSCOPO-INICIO' in horoscope and '/logo-portal.webp' in horoscope,'Horoscope page incomplete')
 expect(validate_horoscope_cards(horoscope),'Horoscope needs 12 unique cards in Hoje and 12 in Amanha')
 for slug in slugs:
  expect((ROOT/'noticias'/f'{slug}.html').is_file(),'Missing page '+slug)
 pages=[ROOT/'index.html',ROOT/'salvetti-gaivota.html']+sorted((ROOT/'noticias').glob('*.html'))
 for p in pages:
  if not p.is_file():errors.append('Missing '+str(p));continue
  h=text(p)
  if valid_editorial_alias(ROOT,p,h):continue
  expect(('/logo-portal.webp' in h or '/logo-rodape-portal-20261214.webp' in h) and '/favicon.png' in h,'Brand missing '+p.name)
  if p.name!='index.html':
   expect('/portal-identidade.js' in h and '/portal-identidade.css' in h and '/portal-nav.js' in h and '/portal-nav.css' in h,'Public identity missing '+p.name)
   expect('wa.me/' in h or 'api.whatsapp.com/' in h,'WhatsApp missing '+p.name)
   if '/portal-leitor-compacto.' in h:
    from portal_player_noticia import CSS as compact_css, JS as compact_js, OLD_REF
    expect(h.count(compact_css) == h.count(compact_js) == 1 and not OLD_REF.search(h),
           'Player compacto ausente, duplicado ou misturado '+p.name)
   else:
    expect('/leitor-noticias.js' in h and '/leitor-noticias.css' in h,'Audio accessibility missing '+p.name)
    expect('/portal-extras.js' in h,'Legacy article without updater must use direct compact player '+p.name)
   expect(validate_audio(p,h),'Invalid editorial audio '+p.name)
  if p.name=='salvetti-gaivota.html':
   expect('Jornalista Jorge Pimentel' in h and 'salvetti-video.mp4' in h and 'salvetti-cerimonia.webp' in h,'Salvetti media/credit lost '+str(p))
 try:
  from portal_identity import audit
  _, identity_errors=audit(ROOT)
  errors.extend(identity_errors)
 except Exception as exc:
  errors.append('Public identity gate: '+str(exc))
 try:
  from editorial_update_dates import check as check_update_dates
  dated, date_errors, historical = check_update_dates(ROOT)
  errors.extend('Editorial update date: '+issue for issue in date_errors)
  print(f'Datas editoriais: {dated} matérias verificadas, {historical} desvios históricos, {len(date_errors)} regressões.')
 except Exception as exc:
  errors.append('Editorial update date gate: '+str(exc))
 if not errors:
  try:
   from editorial_municipal import check_municipal
   check_municipal(ROOT)
   from editorial_freshness import check as check_freshness
   check_freshness(ROOT)
  except Exception as exc:
   errors.append('Municipal SEO gate: '+str(exc))
 if errors:
  print('\n'.join(errors));return 1
 print(f'PASS: {len(slugs)} news records, {len(pages)} HTML pages, 18 city options, protected assets and navigation.')
 return 0
if __name__=='__main__':sys.exit(check())
