"""Private fixture only; verifies readback, dry-run and no duplicate publication."""
import json,tempfile,subprocess,io,contextlib
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from unittest.mock import patch
spec=spec_from_file_location("reconcile",Path(__file__).with_name("reconciliar-recibos-colunas.py"))
m=module_from_spec(spec);spec.loader.exec_module(m)
with tempfile.TemporaryDirectory() as tmp:
    b=Path(tmp); q=b/"professional-v1";q.mkdir(mode=0o700);(b/"column-direct-production.enabled").touch(); web=b/"site";web.mkdir();(web/"franco").mkdir();(web/"images").mkdir()
    a,bid,c="a"*32,"b"*32,"c"*32
    slug="coluna-"+a; url=m.worker.CANON+"franco/"+slug+".html"
    (web/"franco"/(slug+".html")).write_text('<link rel="canonical" href="'+url+'"><div class="artigo-corpo"><p>Texto &amp; teste</p></div>')
    cover="images/test.png";(web/cover).write_bytes(b"\x89PNG\r\n\x1a\n"+b"fixture-image")
    (web/"franco.html").write_text("<html>QA</html>")
    cat={"artigos":[{"autor":"franco","titulo":"Teste","slug":slug,"url":url,"foto":cover}],"colunistas":{"franco":{"pagina":"franco.html"}}}
    (web/"colunas.json").write_text(json.dumps(cat))
    for ident,body in [(a,"Texto & teste"),(bid,"Texto & teste"),(c,"Texto distinto")]:
        (q/("publication-"+ident+".json")).write_text(json.dumps({"id":ident,"status":"pending","revision":1,"author":"franco","payload":{"titulo":"Teste","texto":body}}))
    def git(*args): return subprocess.check_output(["git","-C",str(web),*args],stderr=subprocess.DEVNULL).decode().strip()
    git("init","-b","main");git("config","user.email","qa@example.invalid");git("config","user.name","QA");git("add",".");git("commit","-m","Fixture")
    with patch.object(m.worker,"OFFICIAL_PRIVATE",b),patch.object(m,"PUBLIC",web),patch.object(m,"public_bytes",side_effect=lambda rel:(web/rel).read_bytes()),patch.object(m.worker,"published",return_value=True):
        m.main(False)
        assert not list(q.glob("receipt-*.json"))
        m.main(True)
        assert json.loads((q/("receipt-"+a+".json")).read_text())["status"]=="published"
        r=json.loads((q/("receipt-"+bid+".json")).read_text());assert r["status"]=="duplicate_of" and r["duplicate_of"]==a
        assert not (q/("receipt-"+c+".json")).exists()
        before={p:p.read_bytes() for p in q.glob("receipt-*.json")}
        m.main(True)
        assert before=={p:p.read_bytes() for p in q.glob("receipt-*.json")}
        assert len(list(q.glob("publication-*.json")))==3
print("PASS reconciliation: dry run, exact body, distinct body, atomic receipt, idempotency, no deletion")
