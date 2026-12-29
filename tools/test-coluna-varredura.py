"""Regressions for daily noon sweep; no real Git, HTTP, or production data."""
import base64,hashlib,json,os,tempfile
from datetime import datetime
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from unittest.mock import patch
spec=spec_from_file_location("cron",Path(__file__).with_name("publicar-fila-coluna-cron.py"))
cron=module_from_spec(spec);spec.loader.exec_module(cron)
def stamp(day,h,m=0,s=0):
    return datetime(2026,12,day,h,m,s,tzinfo=cron.BRASILIA)
def epoch(*a): return int(stamp(*a).timestamp())
def test():
    checks=0
    def eq(a,b):
        nonlocal checks
        assert a==b,(a,b)
        checks+=1
    eq(cron.due_at(epoch(29,11,59)),stamp(29,12))
    eq(cron.due_at(epoch(29,12)),stamp(29,12))
    eq(cron.due_at(epoch(29,12,0,1)),stamp(30,12))
    eq(cron.due_at(epoch(31,23,59)).strftime("%Y-%m-%d %H:%M"),"2027-01-01 12:00")
    with tempfile.TemporaryDirectory() as d:
        q=Path(d)
        calls=[]; verified=True; fail=set()
        img=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+yKD0AAAAASUVORK5CYII=")
        def add(i,body="Texto original",title="Título QA",author="franco",requested=epoch(29,10)):
            ident=f"{i:032x}"
            c=cron.canonical(author)
            slug="coluna-"+ident
            data={"schema":1,"id":ident,"revision":1,"author":author,"status":"pending","requested_at":requested,
              "payload":{"autor":c,"slug":slug,"foto":f"images/{c}-{slug}.png","titulo":title,"subtitulo":"QA","texto":body,"legenda":"QA","credito":"QA"},
              "image":{"mime":"image/png","data":base64.b64encode(img).decode()},"image_sha256":hashlib.sha256(img).hexdigest()}
            job=q/f"publication-{ident}.json";job.write_text(json.dumps(data))
            os.utime(job,(requested+i/1000,requested+i/1000));return job
        def consume(path,*a,**kw):
            data=cron.read_json(path);calls.append(path.name)
            if path.name in fail: return "awaiting_site"
            cron.worker.write_once(cron.receipt_path(q,path),{"schema":1,"id":data["id"],"revision":data["revision"],"status":"published","author":data["author"],"commit_seen":"a"*40,"url":cron.worker.CANON+cron.canonical(data["author"])+"/coluna-"+data["id"]+".html"})
            return "published"
        with patch.object(cron.worker,"consume",side_effect=consume),patch.object(cron.worker,"published",side_effect=lambda *a:verified):
            a=add(1);b=add(2);c=add(3,body="Texto diferente");e=add(4,author="pimentel");future=add(5,body="Amanhã",requested=epoch(29,12,1))
            before={p:p.read_bytes() for p in q.glob("publication-*.json")}
            cron.process_queue(q,stamp(29,11,59));eq(calls,[])
            fail.add(a.name)
            cron.process_queue(q,stamp(29,12))
            eq(calls,[a.name,c.name,e.name]);eq(cron.receipt_path(q,b).exists(),False)
            fail.clear()
            cron.process_queue(q,stamp(29,12,1))
            eq(calls,[a.name,c.name,e.name,a.name])
            cron.process_queue(q,stamp(29,12,2))
            eq(cron.read_json(cron.receipt_path(q,b))["status"],"duplicate_of")
            eq(cron.read_json(cron.receipt_path(q,b))["duplicate_of"],cron.read_json(a)["id"])
            # A duplicate submitted later must not become a second real publication.
            later=add(6)
            cron.process_queue(q,stamp(29,12,2))
            eq(calls,[a.name,c.name,e.name,a.name])
            eq(cron.read_json(cron.receipt_path(q,later))["status"],"duplicate_of")
            # If the canonical source cannot be verified, do not confirm or publish a duplicate.
            noverify=add(7);verified=False
            cron.process_queue(q,stamp(29,12,3))
            eq(cron.receipt_path(q,noverify).exists(),False)
            eq(noverify.name in calls,False)
            verified=True
            cron.process_queue(q,stamp(30,11,59));eq(future.name in calls,False)
            cron.process_queue(q,stamp(30,12));eq(future.name in calls,True)
            eq(cron.read_json(cron.receipt_path(q,noverify))["status"],"duplicate_of")
            eq(all(p.read_bytes()==raw for p,raw in before.items()),True)
            eq(len(list(q.glob("publication-*.json"))),7)
        # Ten permanently failing older jobs must not starve the eleventh.
        with tempfile.TemporaryDirectory() as d2:
            q=Path(d2);calls.clear();fail.clear()
            old=[add(i,body=f"Falha {i}") for i in range(10,20)]
            healthy=add(20,body="Saudável")
            fail.update(x.name for x in old)
            with patch.object(cron.worker,"consume",side_effect=consume),patch.object(cron.worker,"published",return_value=True):
                cron.process_queue(q,stamp(29,12))
                eq(healthy.name in calls,False)
                cron.process_queue(q,stamp(29,12,1))
                eq(healthy.name in calls,True)
                eq(cron.receipt_path(q,healthy).exists(),True)
    print(f"PASS: {checks} verificações de varredura, idempotência, horário e integridade")
if __name__=="__main__": test()
