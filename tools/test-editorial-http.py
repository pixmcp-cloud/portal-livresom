"""Exercise the authenticated editor HTTP entry point. Loopback and synthetic sessions only."""
import argparse
import base64
import html
from http.cookiejar import CookieJar
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import tempfile
import time
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from urllib.request import build_opener, HTTPCookieProcessor, Request

FIXTURE_PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+yKD0AAAAASUVORK5CYII=")
BOOTSTRAP = """<?php
$cfg=[];
$store=new class {
 function run($f){return $f(['authors'=>['franco'=>['name'=>'Franco QA'],'pimentel'=>['name'=>'Pimentel QA']]]);}
};
function h(string $s):string{return htmlspecialchars($s,ENT_QUOTES,'UTF-8');}
function date_br($n):string{return 'fixture';}
function headers_private(){header('Cache-Control: no-store');}
function ls_session($cfg){session_start();$_SESSION['csrf']??=bin2hex(random_bytes(16));}
function ls_current($cfg){
 $one=['role'=>'columnist','author'=>'franco','sub'=>'123'];
 $two=['role'=>'columnist','author'=>'pimentel','sub'=>'456'];
 return ['1'=>$one,'2'=>$two,'3'=>['role'=>'reader','sub'=>'789']][$_COOKIE['fixture_actor']??'']??null;
}
"""


def get(client, url, actor="1", data=None, content_type=None):
    headers = {"Cookie": "fixture_actor="+actor}
    if content_type:
        headers["Content-Type"] = content_type
    # Explicit Cookie headers otherwise suppress HTTPCookieProcessor's session cookie.
    for cookie in client[1]:
        if cookie.name == "PHPSESSID":
            headers["Cookie"] += "; PHPSESSID="+cookie.value
    try:
        r = client[0].open(Request(url, data=data, headers=headers), timeout=4)
    except HTTPError as error:
        r = error
    with r:
        return r.getcode(), r.geturl(), r.read().decode("utf-8", "replace")


def form(body):
    return {k: html.unescape(v) for k,v in re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)"', body)}


def post(client, url, fields, actor="1", photo=None):
    sep = "local-boundary-test"
    chunks = [f'--{sep}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k,v in fields.items()]
    if photo:
        chunks.extend([f'--{sep}\r\nContent-Disposition: form-data; name="photo"; filename="test.png"\r\nContent-Type: image/png\r\n\r\n'.encode(), photo, b"\r\n"])
    return get(client,url,actor,b"".join([*chunks,f"--{sep}--\r\n".encode()]),"multipart/form-data; boundary="+sep)


def client():
    cookies = CookieJar()
    return build_opener(HTTPCookieProcessor(cookies)), cookies


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--php", default="php")
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    opts = p.parse_args()
    with tempfile.TemporaryDirectory(prefix="portal-column-http-") as d:
        base=Path(d)
        web=base/"web"
        private=base/"private"
        (web/"control-center").mkdir(parents=True)
        private.mkdir()
        (base/"sessions").mkdir()
        (private/"bootstrap.php").write_text(BOOTSTRAP)
        (private/"conta.php").write_text("<?php")
        for name in ["portal-publicacao-privada.php","portal-profissional-lib.php"]:
            shutil.copy(opts.root/name,web/name)
        original=(opts.root/"control-center/editorial.php").read_text()
        assert original.count("$base='/home/")==1
        (web/"control-center/editorial.php").write_text(re.sub(r"\$base='/home/[^']+';",lambda _: "$base='"+str(private)+"';",original,count=1))
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        url=f"http://127.0.0.1:{port}/control-center/editorial.php"
        opts_php=[opts.php,"-n","-d",f"session.save_path={base/'sessions'}","-S",f"127.0.0.1:{port}","-t",str(web)]
        with (base/"server.log").open("w+") as log, subprocess.Popen(opts_php,env={**os.environ,"LS_COLUMN_DIRECT_QA":"1"},stdout=log,stderr=log) as server:
            try:
                for _ in range(20):
                    try:
                        with socket.create_connection(("127.0.0.1",port),.2): break
                    except OSError: time.sleep(.1)
                a=client()
                status,_,body=get(a,url)
                assert status==200 and "ENVIAR PARA REVISÃO" in body and "PUBLICAR COLUNA</button>" not in body
                assert "Publicação direta ainda indisponível" in post(a,url,{**form(body),"action":"publish"})[2]
                (private/"column-direct-qa.enabled").touch()
                assert get(client(),url,"3")[0]==403
                body=get(a,url)[2]
                assert "PUBLICAR COLUNA</button>" in body and "ENVIAR PARA REVISÃO" not in body
                row={**form(body),"title":"Coluna de teste","subtitle":"Subtítulo","body":"Texto de teste","tema":"humor","caption":"Legenda","credit":"Crédito","action":"publish"}
                generated=private/"professional-v1"
                assert "Sessão inválida" in post(a,url,{**row,"csrf":"invalid"},photo=FIXTURE_PNG)[2]
                assert not list(generated.glob("publication-*.json"))
                assert "Envie uma foto" in post(a,url,row)[2]
                assert not list(generated.glob("publication-*.json"))
                status,location,response=post(a,url,row,photo=FIXTURE_PNG)
                assert status==200 and "AGENDADA PARA" in response and "Publicado no ar" not in response,(status, response[:400])
                jobs=list(generated.glob("publication-*.json"))
                assert len(jobs)==1
                job=json.loads(jobs[0].read_text())
                draft_id=parse_qs(urlsplit(location).query)["id"][0]
                assert job["id"]==draft_id and job["author"]=="franco" and job["status"]=="pending"
                assert job["revision"]==1 and job["payload"]["titulo"]=="Coluna de teste"
                assert base64.b64decode(job["image"]["data"])==FIXTURE_PNG
                assert post(a,url,row,photo=FIXTURE_PNG)[1]==location
                assert len(list(generated.glob("publication-*.json")))==1
                other=client()
                assert get(other,location,"2")[0]==404
                code,_,status_body=get(a,location+"&action=status")
                state=json.loads(status_body)
                assert code==200 and state["state"] in ("scheduled","pending","delayed") and "12h" in state["due_label"]
                assert get(other,location+"&action=status","2")[0]==404
                assert "3 minutos" not in response and "Publicando…" not in response
                snapshot=(generated/"drafts.json").read_bytes()
                get(a,location); get(a,location+"&action=status")
                assert (generated/"drafts.json").read_bytes()==snapshot

                status,_,body=get(a,url)
                draft_form={**row,**form(body),"action":"save","title":"Novo rascunho","body":"Outro texto"}
                status,preview,_=post(a,url,draft_form,photo=FIXTURE_PNG)
                assert status==200 and len(list(generated.glob("publication-*.json")))==1
                p2=form(get(a,preview)[2])
                old={**draft_form,**p2,"action":"publish"}
                post(a,url,{**draft_form,**p2,"action":"save","title":"Nova revisão"})
                assert "Reabra antes de salvar" in post(a,url,old,photo=FIXTURE_PNG)[2]
                assert len(list(generated.glob("publication-*.json")))==1
                assert "já aguarda publicação" in post(a,url,{**row,"id":draft_id,"revision":"1","action":"save"})[2]
                print("PASS: QA gated; authenticated click, CSRF, upload, idempotence, author isolation, private preview, revision check and pending lock.")
            finally:
                server.terminate()
                server.wait(timeout=4)


if __name__=="__main__":
    main()
