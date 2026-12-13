"""Only new sitemap preflight edge cases."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json, sys, xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parent))
from editorial_municipal import preflight, xml_locs, ROOT, NS, SITE
data=json.loads((ROOT/'noticias.json').read_text(encoding='utf-8'))
def write(root,name,locs):
    tree=ET.Element(NS+'urlset')
    for url in locs:
        ET.SubElement(ET.SubElement(tree,NS+'url'),NS+'loc').text=url
    ET.ElementTree(tree).write(root/name,encoding='utf-8',xml_declaration=True)
def fails(f,needle):
    try: f()
    except ValueError as e: assert needle in str(e),e
    else: raise AssertionError('expected block: '+needle)
with TemporaryDirectory() as d:
    p=Path(d)
    for name in ['noticias.json','cidades.json']: (p/name).write_bytes((ROOT/name).read_bytes())
    locs=[]
    for r in data:
        path=('/' if r.get('pagina_raiz') else '/noticias/')+r['slug']+'.html'
        f=p/path.lstrip('/');f.parent.mkdir(parents=True,exist_ok=True);f.touch();locs.append(SITE+path)
    write(p,'sitemap.xml',locs);write(p,'sitemap-news.xml',[])
    assert len(preflight(p))==len(data)
    print('PASS empty valid news sitemap accepted after 48h without news')
    write(p,'sitemap-news.xml',[locs[0],locs[0]])
    fails(lambda:preflight(p),'duplicadas')
    print('PASS duplicate news sitemap blocked')
    write(p,'sitemap-news.xml',[SITE+'/noticias/fixture-missing.html'])
    fails(lambda:preflight(p),'ausente no sitemap principal')
    print('PASS news sitemap URL absent from main sitemap blocked')
    write(p,'sitemap-news.xml',[]);write(p,'sitemap.xml',locs[1:])
    fails(lambda:preflight(p),'Página canônica ausente')
    print('PASS missing canonical entry blocked')
print('PASS 4 new sitemap edge checks')
