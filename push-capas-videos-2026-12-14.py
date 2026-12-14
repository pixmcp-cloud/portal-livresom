#!/usr/bin/env python3
# Publica capas em todos os vídeos (ordem Maikon 14/12/2026 20:47) via Git API, sem force push.
# Merge seguro: LOG-MESTRE e tv-amesc.json são reconciliados sobre a main vigente.
import base64, hashlib, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
IG = {'Dg266XXTIcS':'/images/capa-video-giassi-sombrio.webp','DgxH1MluT9M':'/images/capa-video-giro-ciclone.webp',
      'DgwBcfPhBxv':'/images/capa-video-coleta-lixo-ararangua.webp','Dg3cy_Axzh8':'/images/capa-video-paramotor-altamira.webp'}
arquivos = ['videos.html','tv-amesc.css','tv-amesc.js','tv-amesc.json','tools/atualizar-tv-amesc.py',
            'tools/test_tv_amesc.py','tools/tv-amesc-editorial.json',
            'ORDEM-MESTRE-EDITORIAL.md','LOG-MESTRE-PORTAL.md','push-capas-videos-2026-12-14.py'] + \
           sorted(str(p.relative_to(BASE)) for p in (BASE/'images').glob('capa-video-*.webp')) + \
           sorted(str(p.relative_to(BASE)) for p in (BASE/'images').glob('capa-video-yt-*.jpg'))

def call(method, path, payload=None):
    req = urllib.request.Request(API + path, method=method,
        data=json.dumps(payload).encode() if payload is not None else None)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if payload is not None: req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github", allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(req, timeout=120) as r:
        return read_json_response(r)

head = call("GET", "/git/ref/heads/main")["object"]["sha"]
print("main atual:", head[:12], flush=True)
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
remote = {}
for item in call("GET", f"/git/trees/{base_tree}?recursive=1").get("tree", []):
    if item["type"] == "blob": remote[item["path"]] = item["sha"]

def blob_sha(data): return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
def remote_bytes(path):
    d = call("GET", f"/git/blobs/{remote[path]}")
    return base64.b64decode(d["content"])

staging = {}
# LOG: main vigente + entradas locais que ainda não estão nela (sem apagar nada)
local_log = (BASE/'LOG-MESTRE-PORTAL.md').read_bytes()
rem_log = remote_bytes('LOG-MESTRE-PORTAL.md')
if blob_sha(local_log) != remote['LOG-MESTRE-PORTAL.md'] and not local_log.startswith(rem_log):
    extra = b""
    for titulo in [b"Hor\xc3\xb3scopo: voz oficial restaurada", "Capas em todos os vídeos".encode()]:
        if titulo not in rem_log and titulo in local_log:
            ini = local_log.rfind(b"\n## ", 0, local_log.index(titulo))
            fim = local_log.find(b"\n## ", local_log.index(titulo))
            extra += local_log[ini:fim if fim != -1 else len(local_log)]
    nota = b"- Nota capas de v\xc3\xaddeo"
    if nota not in rem_log and nota in local_log:
        extra += b"\n" + local_log[local_log.rfind(b"\n", 0, local_log.index(nota))+1:]
    staging['LOG-MESTRE-PORTAL.md'] = rem_log + extra
    print("LOG reconciliado sobre a main (+%d bytes)" % len(extra))
# tv-amesc.json: main vigente + thumbnail em todos
rem_tv = json.loads(remote_bytes('tv-amesc.json'))
faltam = []
for x in rem_tv['items']:
    x['thumbnail'] = '/images/capa-video-yt-%s.jpg' % x['id'] if x['platform'] == 'youtube' else IG[x['id']]
    if not (BASE/x['thumbnail'].lstrip('/')).is_file(): faltam.append(x['thumbnail'])
if faltam:
    print("ABORTA: capas faltando localmente:", faltam); sys.exit(3)
staging['tv-amesc.json'] = (json.dumps(rem_tv, ensure_ascii=False, indent=2) + "\n").encode()

from concurrent.futures import ThreadPoolExecutor
def upload(rel):
    data = staging.get(rel) or (BASE/rel).read_bytes()
    if remote.get(rel) == blob_sha(data): return None
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    return {"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]}
with ThreadPoolExecutor(max_workers=10) as ex:
    results = list(ex.map(upload, arquivos))
tree = [r for r in results if r]
print(f"blobs novos: {len(tree)} | já iguais: {len(results)-len(tree)}", flush=True)
if not tree: print("NADA A PUBLICAR"); sys.exit(0)
head2 = call("GET", "/git/ref/heads/main")["object"]["sha"]
if head2 != head:
    print("ABORTA: main avançou", head[:12], "->", head2[:12]); sys.exit(2)
nova = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Capas em todos os videos (ordem Maikon 20:47): thumbnail real + play sobre a capa em Videos e TV AMESC, capas hospedadas no portal, trava no gerador/workflow (video sem capa nao entra)",
    "tree": nova["sha"], "parents": [head]})
print("commit:", commit["sha"], flush=True)
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
