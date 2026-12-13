#!/usr/bin/env python3
import base64, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
arquivos = ["noticias.json","home-audio.json","sitemap.xml","sitemap-news.xml","feed.xml",
 "LOG-MESTRE-PORTAL.md","publicar-19h-2026-12-13.py","push-19h-2026-12-13.py",
 "noticias/enfermeiras-balneario-gaivota-curso-manejo-clinico-aps-florianopolis.html",
 "noticias/epagri-ciram-tendencia-natal-temporais-20-22-24-25-dezembro-sc.html",
 "audios/enfermeiras-balneario-gaivota-curso-manejo-clinico-aps-florianopolis.mp3",
 "audios/epagri-ciram-tendencia-natal-temporais-20-22-24-25-dezembro-sc.mp3",
 "images/enfermeiras-gaivota-curso-aps-florianopolis.webp",
 "images/tendencia-natal-temporais-litoral-sul-sc.webp"] + \
 [f"cidades/{p.name}" for p in sorted((BASE/"cidades").glob("*.html"))]
def call(m,p,payload=None):
    req=urllib.request.Request(API+p,method=m,data=json.dumps(payload).encode() if payload is not None else None)
    req.add_header("Accept","application/vnd.github+json"); req.add_header("X-GitHub-Api-Version","2022-11-28")
    if payload is not None: req.add_header("Content-Type","application/json")
    add_surrogate_to_request(req,"custom.github",allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(req,timeout=120) as r: return read_json_response(r)
head=call("GET","/git/ref/heads/main")["object"]["sha"]; print("main",head[:12])
assert head.startswith("b73672a94cad"), "main divergiu, reconciliar"
base_tree=call("GET",f"/git/commits/{head}")["tree"]["sha"]
tree=[]
for rel in arquivos:
    data=(BASE/rel).read_bytes()
    blob=call("POST","/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    tree.append({"path":rel,"mode":"100644","type":"blob","sha":blob["sha"]}); print("blob",rel,len(data),flush=True)
nova=call("POST","/git/trees",{"base_tree":base_tree,"tree":tree})
commit=call("POST","/git/commits",{"message":"Edição 19h 13/12: enfermeiras de Balneário Gaivota em curso APS + tendência Epagri/Ciram para o Natal, áudios, RSS, Alpha fixada","tree":nova["sha"],"parents":[head]})
print("commit",commit["sha"])
upd=call("PATCH","/git/refs/heads/main",{"sha":commit["sha"],"force":False})
print("main ->",upd["object"]["sha"][:12],"PUBLICADO")
