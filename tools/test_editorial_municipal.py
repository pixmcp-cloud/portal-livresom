"""A03.3/A05.3: exercise new editorial gate, not earlier browser suites."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json, shutil, subprocess, sys, hashlib, re
ROOT=Path(__file__).resolve().parents[1]
def run(root,*args,ok=True):
    p=subprocess.run([sys.executable,*args],cwd=root,text=True,capture_output=True)
    if (p.returncode==0)!=ok:
        raise AssertionError((args,p.returncode,p.stdout,p.stderr))
    return p
def digest(root,paths):
    return {str(p):hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths}
def ck(msg,condition):
    assert condition,msg
    print('PASS',msg,flush=True)
# Actual checkout: integration invokes original guard AND municipal freshness.
p=run(ROOT,'tools/editorial_municipal.py','--check')
ck('real checkout combined gate', 'PASS' in p.stdout and '183 news records' in p.stdout)
# The legacy commands are blocked before accessing a template, even if one exists.
with TemporaryDirectory() as td:
    t=Path(td)
    for name in ['gerar-portal.py','noticias.json','index.html','sitemap.xml']:
        shutil.copy2(ROOT/name,t/name)
    (t/'templates').mkdir()
    (t/'templates/artigo.html').write_text('not a production template')
    paths=['noticias.json','index.html','sitemap.xml','templates/artigo.html']
    before=digest(t,paths)
    p=run(t,'gerar-portal.py','build',ok=False)
    ck('legacy build fails before write','BLOQUEADO' in p.stderr and digest(t,paths)==before)
    p=run(t,'gerar-portal.py','add','--titulo','Fixture','--resumo','Fixture','--fonte','Fixture','--fonte-url','https://example.org','--cidade','Ermo','--categoria','Cidade','--imagem','none.webp','--corpo','Fixture',ok=False)
    ck('legacy add fails before write','BLOQUEADO' in p.stderr and digest(t,paths)==before)
# Temporary checkout using hardlinks for unchanged large binary assets. Only copies of
# files deliberately changed below are modified; no writes to original hardlinks.
with TemporaryDirectory() as td:
    import os
    t=Path(td)/'portal'
    shutil.copytree(ROOT,t,ignore=shutil.ignore_patterns('.git','__pycache__'),copy_function=os.link)
    def replace(path,content):
        p=t/path;p.unlink();p.write_text(content,encoding='utf-8')
    def detach(path):
        p=t/path;b=p.read_bytes();p.unlink();p.write_bytes(b)
    for k in ['sitemap.xml',*[str(p.relative_to(t)) for p in (t/'cidades').glob('*.html')]]:
        detach(k)
    paths=['noticias.json','index.html','tools/portal-baseline.json','noticias/telemensagem-alpha-homenagem-ao-vivo-criancas-amesc.html','feed.xml','sitemap-news.xml']
    editorial=digest(t,paths)
    # New gate catches stale output via the existing official verifier.
    stale='cidades/gaivota.html'; pristine=(t/stale).read_text()
    replace(stale,pristine+'\n<!-- stale -->\n')
    p=run(t,'tools/verify_portal.py',ok=False)
    ck('original guard blocks stale city output','Municipal SEO gate' in p.stdout)
    p=run(t,'tools/editorial_municipal.py','--check',ok=False)
    ck('read-only check does not fix stale output','<!-- stale -->' in (t/stale).read_text())
    p=run(t,'tools/editorial_municipal.py')
    ck('finalization repairs only derived file',(t/stale).read_text()==pristine and digest(t,paths)==editorial and 'DERIVADO cidades/gaivota.html' in p.stdout)
    p=run(t,'gerar-portal.py','finalizar-edicao')
    ck('legacy safe alias is idempotent','arquivos derivados alterados: 0' in p.stdout)
    # Invalid editorial inputs are blocked before writing anything.
    rows=json.loads((t/'noticias.json').read_text())
    raw=(t/'noticias.json').read_text()
    rows[1]['cidades_keys']=['not-a-city']
    replace('noticias.json',json.dumps(rows,ensure_ascii=False))
    before=digest(t,['sitemap.xml',stale])
    p=run(t,'tools/editorial_municipal.py',ok=False)
    ck('invalid explicit city blocked before write','cidades_keys inválido' in p.stderr and digest(t,['sitemap.xml',stale])==before)
    replace('noticias.json',raw)
    # A valid input but failed original guard must roll back generated outputs.
    replace(stale,pristine+'\n<!-- stale rollback -->\n')
    original_guard=(t/'tools/portal-baseline.json').read_text()
    manifest=json.loads(original_guard);manifest['assets']['favicon.png']='0'*64
    replace('tools/portal-baseline.json',json.dumps(manifest))
    before=digest(t,['sitemap.xml',stale])
    p=run(t,'tools/editorial_municipal.py',ok=False)
    ck('failed original guard rolls back derived files',digest(t,['sitemap.xml',stale])==before and 'Protected asset changed' in p.stdout)
    replace('tools/portal-baseline.json',original_guard)
    replace(stale,pristine)
    ck('editorial files unchanged after test',digest(t,paths)==editorial)
print('PASS editorial integration: 10 new checks',flush=True)
