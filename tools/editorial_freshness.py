"""Atualização incremental de datas e validação editorial, sem tocar no acervo."""
from datetime import date, datetime, timedelta, timezone
from html import escape
import json, re, xml.etree.ElementTree as ET
NS='{http://www.sitemaps.org/schemas/sitemap/0.9}'
NEWS='{http://www.google.com/schemas/sitemap-news/0.9}'
SITE='https://portal.livresom.com'
BRT=timezone(timedelta(hours=-3))
FOOT=re.compile(r'Conteúdo atualizado em \d{2}/\d{2}/\d{4}')
HOME_BLOCK = re.compile(r'<!-- GERADOR:INICIO:MANCHETE -->\s*<article class="headline"[^>]*>[\s\S]*?</article>\s*<!-- GERADOR:FIM:MANCHETE -->')
CLOCK = re.compile(r'(?:[01]\d|2[0-3]):[0-5]\d')
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
IMAGE = re.compile(r'[a-zA-Z0-9_.-]+\.(?:jpe?g|png|webp)', re.I)

TICKER = re.compile(r'(<span class="breaking-text" id="breaking-text">)[\s\S]*?(</span>)')

def home_pick(records, now):
    # Reserve the pinned item for its current slot; don't advance the edition on future cards.
    local = now.astimezone(BRT)
    candidates = []
    for row in records:
        if row.get('fixado') or not SLUG.fullmatch(str(row.get('slug', ''))):
            continue
        day = date.fromisoformat(row['data'])
        hour = row.get('hora') or ''
        # Keep valid but untimed legacy archive entries below timestamped entries of the same day.
        clock = hour if CLOCK.fullmatch(hour) else ''
        if day > local.date() or (day == local.date() and clock > local.strftime('%H:%M')):
            continue
        candidates.append((day, clock, row.get('ordem') or 0, row))
    if not candidates:
        raise ValueError('Sem manchete regional publicada')
    return max(candidates, key=lambda item: item[:3])

def home_headline(day, clock, row):
    esc = lambda text: escape(str(text or ''), quote=True)
    title = esc(row['titulo'])
    url = ('/' if row.get('pagina_raiz') else '/noticias/') + row['slug'] + '.html'
    city = esc(row.get('cidade_key') or 'regiao')
    category = esc(row.get('categoria_key'))
    label = ' · '.join(esc(x) for x in (row.get('categoria'), row.get('cidade'),day.strftime('%d/%m')+(', '+clock if clock else '')) if x)
    image = row.get('imagem') or ''
    alt = esc(row.get('img_alt') or row['titulo'])
    caption = esc(row.get('imagem_credito'))
    figure = ''
    if IMAGE.fullmatch(image) and '..' not in image:
        figcaption = '<figcaption>'+caption+'</figcaption>' if caption else ''
        figure = '      <figure class="headline-img"><img src="/images/'+esc(image)+'" alt="'+alt+'" loading="lazy">'+figcaption+'</figure>\n'
    sub = esc(row.get('subtitulo') or row.get('resumo'))
    summary = '        <p class="headline-sub">'+sub+'</p>\n' if sub else ''
    by = esc(row.get('autor'))
    byline = '        <p class="byline">Por '+by+'</p>\n' if by else ''
    return ('<!-- GERADOR:INICIO:MANCHETE -->\n'
            '<article class="headline" data-city="'+city+'" data-cat="'+category+'" data-slug="'+row['slug']+'">\n'
            + figure + '      <div class="headline-body">\n'
            '        <span class="section-label">'+label+'</span>\n'
            + byline + '        <h1><a href="'+url+'">'+title+'</a></h1>\n'
            + summary + '      </div>\n'
            '    </article>\n<!-- GERADOR:FIM:MANCHETE -->')

def refresh_home(source, records, now):
    day, clock, _, row = home_pick(records, now)
    fixed, count = HOME_BLOCK.subn(lambda _: home_headline(day, clock, row),source)
    if count != 1:
        raise ValueError('Marcador de manchete ausente/duplicado')
    fixed, count = TICKER.subn(lambda m: m[1]+escape(row['titulo'])+m[2],fixed)
    if count != 1:
        raise ValueError('Marcador do letreiro ausente/duplicado')
    return fixed

def stamp(row):
    if not row.get('hora'):
        return None
    return datetime.fromisoformat(row['data']+'T'+row['hora']+':00-03:00')
def eligible(records,now):
    dated=[(stamp(r),r) for r in records]
    return sorted([(t,r) for t,r in dated if t is not None and now-timedelta(hours=48)<=t<=now],key=lambda p:p[0],reverse=True)[:1000]
def latest_date(records,now):
    dates=[r['data'] for r in records if not r.get('fixado') and r['data']<=now.astimezone(BRT).date().isoformat()]
    if not dates: raise ValueError('Sem data editorial válida')
    return datetime.fromisoformat(max(dates)).strftime('%d/%m/%Y')
def sitemap(records,now):
    ET.register_namespace('',NS[1:-1]);ET.register_namespace('news',NEWS[1:-1])
    root=ET.Element(NS+'urlset')
    for t,r in eligible(records,now):
        u=ET.SubElement(root,NS+'url')
        ET.SubElement(u,NS+'loc').text=SITE+('/' if r.get('pagina_raiz') else '/noticias/')+r['slug']+'.html'
        n=ET.SubElement(u,NEWS+'news');p=ET.SubElement(n,NEWS+'publication')
        ET.SubElement(p,NEWS+'name').text='Portal LivreSom';ET.SubElement(p,NEWS+'language').text='pt'
        ET.SubElement(n,NEWS+'publication_date').text=t.isoformat();ET.SubElement(n,NEWS+'title').text=r['titulo']
        if r.get('cidade'):ET.SubElement(n,NEWS+'keywords').text=r['cidade']+', '+r.get('categoria','')
    ET.indent(root,space='  ')
    return '<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding='unicode')+'\n'
def clean_bm(source):
    seen=set()
    def one(m):
        key=m.group(1)
        if key in seen:return ''
        seen.add(key);return m.group(0)
    return re.sub(r'<article class="bm-card"[^>]*data-slug="([^"]+)"[^>]*>[\s\S]*?</article>\s*',one,source)
def repair(root,now=None):
    now=now or datetime.now(BRT)
    records=json.loads((root/'noticias.json').read_text(encoding='utf-8'))
    p=root/'index.html';html=p.read_text(encoding='utf-8')
    fixed,count=FOOT.subn('Conteúdo atualizado em '+latest_date(records,now),html)
    if count!=1:raise ValueError('Marcador de data editorial ausente/duplicado')
    updates={p:refresh_home(fixed,records,now),root/'sitemap-news.xml':sitemap(records,now)}
    bm=root/'brasil-e-mundo.html'
    if bm.is_file():updates[bm]=clean_bm(bm.read_text(encoding='utf-8'))
    for f,s in updates.items():
        if f.read_text(encoding='utf-8')!=s:f.write_bytes(s.encode('utf-8'))
def check(root,now=None):
    now=now or datetime.now(BRT)
    records=json.loads((root/'noticias.json').read_text(encoding='utf-8'))
    h=(root/'index.html').read_text(encoding='utf-8')
    if FOOT.findall(h)!=['Conteúdo atualizado em '+latest_date(records,now)]:raise ValueError('Rodapé editorial desatualizado')
    if refresh_home(h,records,now)!=h:raise ValueError('Manchete inicial não corresponde à edição publicada')
    rows=ET.parse(root/'sitemap-news.xml').getroot().findall(NS+'url')
    if len(rows)>1000:raise ValueError('Sitemap News acima de 1000 URLs')
    lookup={SITE+('/' if r.get('pagina_raiz') else '/noticias/')+r['slug']+'.html':r for r in records}
    seen=set()
    for u in rows:
        loc=u.findtext(NS+'loc');t=datetime.fromisoformat(u.findtext(NEWS+'news/'+NEWS+'publication_date') or '')
        if loc in seen or loc not in lookup or stamp(lookup[loc])!=t or not now-timedelta(hours=48)<=t<=now:
            raise ValueError('URL News vencida, futura, duplicada ou data divergente: '+str(loc))
        seen.add(loc)
    bm=root/'brasil-e-mundo.html'
    if bm.is_file():
        s=bm.read_text(encoding='utf-8')
        if clean_bm(s)!=s:raise ValueError('Cartões Brasil e Mundo duplicados')
        if 'bm-card-actions' not in s or 'bm-card-play' not in s:raise ValueError('Controles Brasil e Mundo ausentes')
    ads=json.loads((root/'publicidade.json').read_text(encoding='utf-8'))
    for a in ads['anuncios']:
        if re.fullmatch(r'(fulano|ciclano|beltrano)-exemplo',a['id']) and set(a['espacos'])-{'anuncie'}:raise ValueError('Exemplo comercial no feed')
    u=(root/'utilidade.html').read_text(encoding='utf-8')
    if 'data-pl-valid-until' not in u or 'Sem informação atual' not in u:raise ValueError('Proteção de validade dos serviços ausente')
    for n in ('franco','pimentel'):
        if not (root/n/'.htaccess').is_file():raise ValueError('Redirecionamento canônico ausente: '+n)
    print('PASS validade editorial, rodapé, deduplicação e publicidade')
