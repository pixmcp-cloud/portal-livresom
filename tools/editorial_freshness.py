"""Atualização incremental de datas e validação editorial, sem tocar no acervo."""
from datetime import datetime, timedelta, timezone
import json, re, xml.etree.ElementTree as ET
NS='{http://www.sitemaps.org/schemas/sitemap/0.9}'
NEWS='{http://www.google.com/schemas/sitemap-news/0.9}'
SITE='https://portal.livresom.com'
BRT=timezone(timedelta(hours=-3))
FOOT=re.compile(r'Conteúdo atualizado em \d{2}/\d{2}/\d{4}')
def stamp(row):
    if not row.get('hora'):
        return None
    return datetime.fromisoformat(row['data']+'T'+row['hora']+':00-03:00')
PUBLISHED=re.compile(r'"datePublished":\s*"([^"]+)"')
def published_stamp(root,row):
    # Publicação ORIGINAL da página: matéria antiga atualizada não rejuvenesce
    # no sitemap de notícias (auditoria 30/12/2026, Réveillon do Arroio).
    if root is None:
        return None
    page=root/(row['slug']+'.html' if row.get('pagina_raiz') else 'noticias/'+row['slug']+'.html')
    if not page.is_file():
        return None
    found=PUBLISHED.search(page.read_text(encoding='utf-8'))
    if not found:
        return None
    try:
        published=datetime.fromisoformat(found.group(1))
    except ValueError:
        return None
    return published if published.utcoffset() is not None else None
def eligible(records,now,root=None):
    dated=[]
    for r in records:
        t=stamp(r)
        if t is not None and now-timedelta(hours=48)<=t<=now:
            t=published_stamp(root,r) or t
        dated.append((t,r))
    return sorted([(t,r) for t,r in dated if t is not None and now-timedelta(hours=48)<=t<=now],key=lambda p:p[0],reverse=True)[:1000]
def latest_date(records,now):
    dates=[r['data'] for r in records if not r.get('fixado') and r['data']<=now.astimezone(BRT).date().isoformat()]
    if not dates: raise ValueError('Sem data editorial válida')
    return datetime.fromisoformat(max(dates)).strftime('%d/%m/%Y')
def sitemap(records,now,base=None):
    ET.register_namespace('',NS[1:-1]);ET.register_namespace('news',NEWS[1:-1])
    root=ET.Element(NS+'urlset')
    for t,r in eligible(records,now,base):
        u=ET.SubElement(root,NS+'url')
        ET.SubElement(u,NS+'loc').text=SITE+('/' if r.get('pagina_raiz') else '/noticias/')+r['slug']+'.html'
        n=ET.SubElement(u,NEWS+'news');p=ET.SubElement(n,NEWS+'publication')
        ET.SubElement(p,NEWS+'name').text='Portal LivreSom';ET.SubElement(p,NEWS+'language').text='pt'
        ET.SubElement(n,NEWS+'publication_date').text=t.isoformat();ET.SubElement(n,NEWS+'title').text=r['titulo']
        if r.get('cidade'):ET.SubElement(n,NEWS+'keywords').text=r['cidade']+', '+r.get('categoria','')
    ET.indent(root,space='  ')
    return '<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding='unicode')+'\n'
def prune_news_sitemap(path, now=None):
    """Expire dated News entries in place without regenerating the catalog."""
    now = now or datetime.now(BRT)
    source = path.read_bytes()
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True, insert_pis=True))
    root = ET.fromstring(source, parser=parser)
    if root.tag != NS+'urlset':
        raise ValueError('Formato inválido no sitemap de notícias')
    removed = []
    for row in root.findall(NS+'url'):
        news = row.find(NEWS+'news')
        if news is None:
            continue
        try:
            published = datetime.fromisoformat(news.findtext(NEWS+'publication_date') or '')
            if published.utcoffset() is None:
                raise ValueError('data sem fuso')
        except ValueError as exc:
            raise ValueError('Data inválida no sitemap: '+str(row.findtext(NS+'loc'))) from exc
        if not now-timedelta(hours=48) <= published <= now:
            removed.append(row)
    if removed:
        for row in removed:
            root.remove(row)
        if len(root) and not (root[-1].tail or '').strip():
            root[-1].tail = '\n'
        ET.register_namespace('', NS[1:-1])
        ET.register_namespace('news', NEWS[1:-1])
        # Fail rather than overwrite a concurrently updated editorial sitemap.
        if path.read_bytes() != source:
            raise RuntimeError('Sitemap mudou durante a leitura; sincronize e tente novamente')
        path.write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root, encoding='utf-8')+b'\n')
    return len(removed)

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
    updates={p:fixed,root/'sitemap-news.xml':sitemap(records,now,root)}
    bm=root/'brasil-e-mundo.html'
    if bm.is_file():updates[bm]=clean_bm(bm.read_text(encoding='utf-8'))
    for f,s in updates.items():
        if f.read_text(encoding='utf-8')!=s:f.write_bytes(s.encode('utf-8'))
def check(root,now=None):
    now=now or datetime.now(BRT)
    records=json.loads((root/'noticias.json').read_text(encoding='utf-8'))
    h=(root/'index.html').read_text(encoding='utf-8')
    if FOOT.findall(h)!=['Conteúdo atualizado em '+latest_date(records,now)]:raise ValueError('Rodapé editorial desatualizado')
    rows=ET.parse(root/'sitemap-news.xml').getroot().findall(NS+'url')
    if len(rows)>1000:raise ValueError('Sitemap News acima de 1000 URLs')
    lookup={SITE+('/' if r.get('pagina_raiz') else '/noticias/')+r['slug']+'.html':r for r in records}
    seen=set()
    for u in rows:
        loc=u.findtext(NS+'loc');t=datetime.fromisoformat(u.findtext(NEWS+'news/'+NEWS+'publication_date') or '')
        if loc in seen or loc not in lookup or (published_stamp(root,lookup[loc]) or stamp(lookup[loc]))!=t or not now-timedelta(hours=48)<=t<=now:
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
    # Após a separação de Utilidade pública, o boletim fica na rota de praias.
    service=(root/'praias-mares-transito.html').read_text(encoding='utf-8')
    matches=re.findall(r'<section data-pl-service="([^"]+)">([\s\S]*?)</section>',service)
    expected={'balneabilidade-sc','balneabilidade-rs','mares-imbituba','br101'}
    if len(matches)!=4 or {key for key,_ in matches}!=expected:
        raise ValueError('Proteção de validade dos serviços ausente em Praias, marés e trânsito')
    for key,block in matches:
        periods=re.findall(r'<template data-pl-valid-from="([^"]+)" data-pl-valid-until="([^"]+)">',block)
        if ('data-pl-current hidden' not in block or 'data-pl-unavailable' not in block
                or 'Sem informação atual' not in block or not periods
                or any(datetime.fromisoformat(a)>=datetime.fromisoformat(b) for a,b in periods)):
            raise ValueError('Janela ou aviso de serviço inválido: '+key)
    if "querySelectorAll('[data-pl-service]')" not in service or "target.replaceChildren" not in service:
        raise ValueError('Filtro de validade de serviços ausente')
    for n in ('franco','pimentel'):
        if not (root/n/'.htaccess').is_file():raise ValueError('Redirecionamento canônico ausente: '+n)
    print('PASS validade editorial, rodapé, deduplicação e publicidade')


if __name__ == '__main__':
    import argparse
    from pathlib import Path

    cli = argparse.ArgumentParser(description='Remove entradas fora da janela de 48h apenas de sitemap-news.xml.')
    cli.add_argument('--prune-news-sitemap', required=True, action='store_true')
    cli.parse_args()
    path = Path(__file__).resolve().parents[1]/'sitemap-news.xml'
    try:
        print(f'PASS sitemap de notícias: {prune_news_sitemap(path)} entradas fora da janela removidas')
    except (OSError, RuntimeError, ValueError, ET.ParseError) as exc:
        cli.exit(1, f'BLOQUEADO: {exc}\n')
