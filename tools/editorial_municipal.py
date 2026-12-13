"""Finalização editorial municipal: local, incremental, sem publicação.
Não cria matéria, não chama o build legado, não altera mídia nem acervo.
"""
from pathlib import Path
from datetime import date
import argparse, json, re, shutil, subprocess, sys, os, tempfile
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
SITE='https://portal.livresom.com'
NS='{http://www.sitemaps.org/schemas/sitemap/0.9}'
CITIES=set('ararangua arroio-do-silva gaivota criciuma ermo jacinto-machado maracaja meleiro morro-grande passo-de-torres praia-grande santa-rosa-do-sul sao-joao-do-sul sombrio timbe-do-sul torres turvo'.split())
ALPHA='telemensagem-alpha-homenagem-ao-vivo-criancas-amesc'

def read_json(root,name):
    return json.loads((root/name).read_text(encoding='utf-8'))

def xml_locs(root,name,allow_empty=False):
    xml=ET.parse(root/name).getroot()
    if xml.tag!=NS+'urlset':
        raise ValueError('Sitemap inválido: '+name)
    locs=[e.text for e in xml.findall(NS+'url/'+NS+'loc')]
    if (not locs and not allow_empty) or any(not x or not x.startswith(SITE+'/') for x in locs) or len(locs)!=len(set(locs)):
        raise ValueError('URLs vazias, externas ou duplicadas: '+name)
    return set(locs)

def preflight(root):
    cities=read_json(root,'cidades.json')['cidades']
    if len(cities)!=17 or {c['slug'] for c in cities}!=CITIES:
        raise ValueError('Contrato de 17 municípios inválido')
    records=read_json(root,'noticias.json')
    if not isinstance(records,list) or not records:
        raise ValueError('Catálogo inválido')
    seen=set()
    urls=xml_locs(root,'sitemap.xml')
    news=xml_locs(root,'sitemap-news.xml',allow_empty=True)
    if not news<=urls:
        raise ValueError('Sitemap de notícias contém URL ausente no sitemap principal')
    for row in records:
        slug=row.get('slug','')
        if not isinstance(slug,str) or not re.fullmatch('[a-z0-9-]+',slug) or slug in seen:
            raise ValueError('Slug inválido/duplicado: '+str(slug))
        seen.add(slug)
        if not isinstance(row.get('titulo'),str) or not row['titulo'].strip():
            raise ValueError('Título ausente: '+slug)
        if not isinstance(row.get('data'),str) or date.fromisoformat(row['data']).isoformat()!=row['data']:
            raise ValueError('Data inválida: '+slug)
        extras=row.get('cidades_keys',[])
        if not isinstance(extras,list) or any(not isinstance(k,str) or k not in CITIES for k in extras) or len(extras)!=len(set(extras)):
            raise ValueError('cidades_keys inválido (usar chaves oficiais únicas): '+slug)
        path=('/' if row.get('pagina_raiz') else '/noticias/')+slug+'.html'
        if not (root/path.lstrip('/')).is_file() or SITE+path not in urls:
            raise ValueError('Página canônica ausente do checkout ou sitemap: '+path)
    if [r['slug'] for r in records if r.get('fixado')]!=[ALPHA]:
        raise ValueError('Alpha deve permanecer a única matéria fixada')
    return records

def node(root,*args):
    exe=shutil.which('node')
    if not exe:
        raise RuntimeError('Node.js indisponível: bloquear publicação, sem contratar serviços')
    subprocess.run([exe,'tools/gerar-seo-municipal.cjs',*args],cwd=root,check=True)

def feed_projection(records):
    return [{k:v for k,v in r.items() if k!='corpo'} for r in records]

def write_feed(root,records):
    target=root/'noticias-feed.json'
    projected=feed_projection(records)
    try:
        if read_json(root,'noticias-feed.json')==projected:
            return
    except (OSError,ValueError):
        pass
    fd,tmp=tempfile.mkstemp(prefix='.noticias-feed-',dir=root)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as out:
            json.dump(projected,out,ensure_ascii=False,separators=(',',':'))
            out.write('\n')
        os.chmod(tmp,0o644)
        os.replace(tmp,target)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def check_municipal(root):
    records=preflight(root)
    node(root,'--check')
    if read_json(root,'noticias-feed.json')!=feed_projection(records):
        raise ValueError('Catálogo leve desatualizado: noticias-feed.json')

def derived_paths(root):
    return [root/'sitemap.xml',root/'noticias-feed.json']+[root/'cidades'/f'{k}.html' for k in sorted(CITIES)]

def finalize(root=ROOT,check_only=False):
    records=preflight(root)
    if check_only:
        subprocess.run([sys.executable,'tools/verify_portal.py'],cwd=root,check=True)
        print('PASS edição pronta para conferência de diff; nenhuma publicação',flush=True)
        return
    outputs=derived_paths(root)
    snapshot={p:p.read_bytes() if p.exists() else None for p in outputs}
    try:
        node(root)
        write_feed(root,records)
        # Existing guard now also requires municipal freshness; never bypass it.
        subprocess.run([sys.executable,'tools/verify_portal.py'],cwd=root,check=True)
    except BaseException:
        for p,old in snapshot.items():
            if old is None:
                p.unlink(missing_ok=True)
            elif not p.exists() or p.read_bytes()!=old:
                p.write_bytes(old)
        raise
    changed=[str(p.relative_to(root)) for p,old in snapshot.items() if p.read_bytes()!=old]
    print('PASS finalização editorial; arquivos derivados alterados:',len(changed),flush=True)
    for p in changed: print('DERIVADO',p,flush=True)
    print('Sem commit, rede, deploy ou publicação. Conferir diff e Log Mestre.',flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true',help='somente leitura, incluindo guard')
    a=p.parse_args()
    try:
        finalize(check_only=a.check)
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,ET.ParseError,subprocess.CalledProcessError) as exc:
        print('BLOQUEADO:',exc,file=sys.stderr)
        return 1
    return 0

if __name__=='__main__':
    sys.exit(main())
