#!/usr/bin/env python3
import base64, hashlib, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE=Path(__file__).resolve().parent
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
arquivos=['images/banner-web-radio-oficial-maikon-20261214.webp','images/banner-web-radio-oficial-maikon-20261214-1200.webp','images/banner-web-radio-oficial-maikon-20261214-800.webp','index.html','brasil-e-mundo.html','LOG-MESTRE-PORTAL.md','push-banner-radio-oficial-mobile-sessao-2026-12-14.py']
def call(method,path,payload=None):
    req=urllib.request.Request(API+path,method=method,data=json.dumps(payload).encode() if payload is not None else None)
    req.add_header("Accept","application/vnd.github+json"); req.add_header("X-GitHub-Api-Version","2022-11-28")
    if payload is not None: req.add_header("Content-Type","application/json")
    add_surrogate_to_request(req,"custom.github",allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(req,timeout=120) as r: return read_json_response(r)
head=call("GET","/git/ref/heads/main")["object"]["sha"]; print("main atual:",head[:12])
# trava: arquivos editados precisam partir da main conhecida (9cef233374b3) ou ja conter nosso conteudo
if not head.startswith("9cef233374b3"):
    for rel in ['index.html','brasil-e-mundo.html','LOG-MESTRE-PORTAL.md']:
        remote=call(f"/contents/{rel}?ref=main")["sha"]; data=(BASE/rel).read_bytes()
        local=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
        if local!=remote:
            print("ABORTA: main avancou e",rel,"diverge — reconciliar antes"); sys.exit(1)
base_tree=call("GET",f"/git/commits/{head}")["tree"]["sha"]; tree=[]
for rel in arquivos:
    data=(BASE/rel).read_bytes()
    blob=call("POST","/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    tree.append({"path":rel,"mode":"100644","type":"blob","sha":blob["sha"]}); print("blob",rel,len(data),flush=True)
nova=call("POST","/git/trees",{"base_tree":base_tree,"tree":tree})
commit=call("POST","/git/commits",{"message":"Banner Web Radio arte oficial do Maikon instalada (srcset alta qualidade, play sobre o circulo) + mobile da sessao Brasil e Mundo refeito sem rolagem horizontal (ordens Maikon 19:57-19:58)","tree":nova["sha"],"parents":[head]})
print("commit:",commit["sha"])
upd=call("PATCH","/git/refs/heads/main",{"sha":commit["sha"],"force":False})
print("main ->",upd["object"]["sha"][:12]); print("PUBLICADO")
