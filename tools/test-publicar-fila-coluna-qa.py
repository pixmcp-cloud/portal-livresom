#!/usr/bin/env python3
"""Verify private queue -> local Git -> public HTTP receipt. No production network."""
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import base64
import hashlib
import io
import json
import os
import shutil
import subprocess
import tarfile
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=spec_from_file_location("local_publisher",ROOT/"tools/publicar-fila-coluna-qa.py")
worker=module_from_spec(spec)
spec.loader.exec_module(worker)


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


def verify():
    with TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        q=tmp/"private"
        q.mkdir(mode=0o700)
        fixture=tmp/"base"
        fixture.mkdir()
        for n in ("colunas.json","colunistas.html","franco.html"):
            shutil.copyfile(ROOT/n,fixture/n)
        (fixture/"feed.xml").write_text("<rss>unchanged</rss>")
        g=worker.git
        g(fixture,"init","-b","main")
        g(fixture,"config","user.name","QA")
        g(fixture,"config","user.email","qa@example.invalid")
        g(fixture,"add",".")
        g(fixture,"commit","-m","Synthetic base")
        remote=tmp/"remote"
        g(tmp,"clone","--bare",str(fixture),str(remote))
        site=tmp/"site"
        site.mkdir()
        web=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=site))
        thread=Thread(target=web.serve_forever,daemon=True)
        thread.start()
        try:
            origin=f"http://127.0.0.1:{web.server_port}"
            ident="1"*32
            slug="coluna-"+ident
            image=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+yKD0AAAAASUVORK5CYII=")
            photo="images/franco-"+slug+".png"
            article="franco/"+slug+".html"
            body={"schema":1,"status":"pending","id":ident,"author":"franco","revision":1,
                  "payload":{"autor":"franco","slug":slug,"foto":photo,"titulo":"Coluna de QA",
                             "subtitulo":"Subtítulo","texto":"Texto de teste","legenda":"Teste","credito":"QA"},
                  "image":{"mime":"image/png","data":base64.b64encode(image).decode()},
                  "image_sha256":hashlib.sha256(image).hexdigest()}
            queue=q/f"publication-{ident}.json"
            queue.write_text(json.dumps(body))
            moment=datetime(2026,12,16,18,0,tzinfo=timezone.utc)
            branch=lambda:g(remote,"rev-parse","refs/heads/main")
            before=branch()
            assert worker.run(queue,remote,origin,moment)=="awaiting_site"
            pushed=branch()
            assert before!=pushed
            receipt=q/f"receipt-{ident}.json"
            assert not receipt.exists()
            assert set(g(remote,"diff","--name-only",before,pushed).splitlines())=={article,photo,"franco.html","colunas.json","colunistas.html"}
            # Serve the article, but not yet the catalog; an HTTP 200 alone is not success.
            (site/"franco").mkdir()
            (site/article).write_bytes(subprocess.check_output(["git","-C",str(remote),"show",f"{pushed}:{article}"]))
            assert worker.run(queue,remote,origin,moment)=="awaiting_site"
            assert branch()==pushed and not receipt.exists()
            archive=subprocess.check_output(["git","-C",str(remote),"archive",pushed])
            with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
                tar.extractall(path=site,filter="data")
            assert worker.run(queue,remote,origin,moment)=="published_qa"
            assert json.loads(receipt.read_text())["revision"]==1
            assert worker.run(queue,remote,origin,moment)=="published_qa" and branch()==pushed
            assert json.loads(queue.read_text())==body
            print("PASS: exact five paths; delayed/partial deploy; idempotent retry; receipts only after public links and photo.")

            # Exercise the official adapter mechanics using only local substitutes.
            ident="2"*32
            slug="coluna-"+ident
            body["id"]=ident
            body["payload"].update(slug=slug,foto="images/franco-"+slug+".png")
            private=tmp/"producer"
            private.mkdir(mode=0o700)
            staging=private/"professional-v1"
            staging.mkdir(mode=0o700)
            pending=staging/f"publication-{ident}.json"
            pending.write_text(json.dumps(body))
            env={"GIT_AUTHOR_NAME":"QA Ghost","GIT_AUTHOR_EMAIL":"qa@example.invalid",
                 "GIT_COMMITTER_NAME":"QA Ghost","GIT_COMMITTER_EMAIL":"qa@example.invalid"}
            before=branch()
            with patch.object(worker,"OFFICIAL_PRIVATE",private), patch.object(worker,"OFFICIAL_REMOTE",remote.as_uri()), patch.dict(os.environ,env):
                try:
                    worker.consume(pending,remote.as_uri(),worker.CANON,moment,production=True)
                except ValueError:
                    pass
                else:
                    raise AssertionError("Official adapter ran without private activation marker")
                assert branch()==before
                (private/"column-direct-production.enabled").touch()
                real_check=worker.published
                with patch.object(worker,"published",side_effect=lambda _origin,*args:real_check(origin+"/",*args)):
                    assert worker.consume(pending,remote.as_uri(),worker.CANON,moment,production=True)=="awaiting_site"
                    after=branch()
                    assert after!=before and not (staging/f"receipt-{ident}.json").exists()
                    archive=subprocess.check_output(["git","-C",str(remote),"archive",after])
                    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
                        tar.extractall(path=site,filter="data")
                    assert worker.consume(pending,remote.as_uri(),worker.CANON,moment,production=True)=="published"
                    assert json.loads((staging/f"receipt-{ident}.json").read_text())["url"]==worker.CANON+"franco/"+slug+".html"
                    assert branch()==after
            print("PASS: adapter guarded by private marker; sparse Git and official receipt exercised with local substitutes.")
        finally:
            web.shutdown()
            thread.join()
            web.server_close()


if __name__=="__main__":
    verify()
