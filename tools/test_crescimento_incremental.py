"""Exercise incremental generation in a temporary directory, never rewrite checkout."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json, shutil, subprocess, xml.etree.ElementTree as ET, runpy
root=Path(__file__).resolve().parents[1]
def run(*a,cwd=root):
    subprocess.run(a,cwd=cwd,check=True)
for p in ['app.js','portal-cards.js','portal-municipios.js','tools/gerar-seo-municipal.cjs','tools/atualizar-relacionadas.cjs']:
    run('node','--check',p)
compile((root/'gerar-portal.py').read_text(encoding='utf-8'),'gerar-portal.py','exec')
g=runpy.run_path(str(root/'gerar-portal.py'),run_name='qa_import')
assert g['municipio_key']('Balneário Gaivota')=='gaivota'
assert g['municipio_key']('Maracajá')=='maracaja'
assert g['municipios']({'cidade':'Região','cidades_keys':['Sombrio','Balneário Gaivota']})=={'sombrio','gaivota'}
print('PASS Python compile and municipal functions; full build not called',flush=True)
if not (root/'templates/artigo.html').exists(): print('BLOCKER legacy generator: templates/artigo.html absent; do not run build/add',flush=True)
data=json.loads((root/'noticias.json').read_text(encoding='utf-8'))
pilots=['natal-sombrio-gaivota-cdl-horario-comercio-programacao-domingo','balneario-gaivota-cacs-fundeb-mandato-2027-2030-decreto-098']
run('node','tools/atualizar-relacionadas.cjs','--check',*pilots)
def locs(p):
    return [e.text for e in ET.parse(p).getroot().findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
with TemporaryDirectory() as t:
    d=Path(t);(d/'tools').mkdir()
    for p in ['portal-municipios.js','noticias.json','cidades.json','cidades.html','sitemap.xml','tools/gerar-seo-municipal.cjs','tools/atualizar-relacionadas.cjs']:
        shutil.copy2(root/p,d/p)
    shutil.copytree(root/'cidades',d/'cidades')
    (d/'noticias').mkdir()
    for s in pilots: shutil.copy2(root/'noticias'/f'{s}.html',d/'noticias'/f'{s}.html')
    original=(d/'sitemap.xml').read_bytes()
    run('node','tools/gerar-seo-municipal.cjs','--check',cwd=d)
    fixture=dict(data[0],slug='fixture-qa-inexistente',titulo='Fixture QA Ermo e Gaivota',cidade='Ermo',cidade_key='ermo',cidades_keys=['ermo','gaivota'],fixado=False)
    (d/'noticias.json').write_text(json.dumps(data+[fixture],ensure_ascii=False),encoding='utf-8')
    run('node','tools/gerar-seo-municipal.cjs',cwd=d)
    run('node','tools/gerar-seo-municipal.cjs','--check',cwd=d)
    links=locs(d/'sitemap.xml')
    assert len(links)==len(set(links))==215
    assert 'https://portal.livresom.com/cidades/ermo.html' in links
    for key in ['ermo','gaivota']: assert '/noticias/fixture-qa-inexistente.html' in (d/'cidades'/f'{key}.html').read_text()
    assert 'noindex,follow' not in (d/'cidades/ermo.html').read_text()
    (d/'noticias.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    run('node','tools/gerar-seo-municipal.cjs',cwd=d)
    assert (d/'sitemap.xml').read_bytes()==original
    assert 'noindex,follow' in (d/'cidades/ermo.html').read_text()
    assert all('fixture-qa-inexistente' not in p.read_text() for p in (d/'cidades').glob('*.html'))
    run('node','tools/gerar-seo-municipal.cjs','--check',cwd=d)
    print('PASS incremental add/remove, Ermo indexability transition, multimunicipal, idempotence and no duplicate sitemap',flush=True)
