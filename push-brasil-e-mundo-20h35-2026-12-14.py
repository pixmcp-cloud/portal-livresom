#!/usr/bin/env python3
"""Push Brasil e Mundo 20:35 sobre a main vigente, com merge dos arquivos compartilhados."""
import base64, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
slugs = ["morre-cacique-raoni-94-anos-luto-oficial-tres-dias",
 "brasil-reconhece-responsabilidade-chacina-candelaria-33-anos",
 "onu-civis-mortos-ucrania-alta-76-por-cento-seis-meses",
 "ataques-ia-nasa-80-orgaos-eua-falha-microsoft",
 "papa-leao-xiv-primeiros-sete-cardeais-fevereiro",
 "cade-processo-meta-ias-rivais-whatsapp",
 "empresas-550-bilhoes-dividas-vencem-2027-2028-fitch"]
imgs = ["brasil-mundo-raoni-amazonia-20261214-2035.webp",
 "brasil-mundo-candelaria-memoria-20261214-2035.webp",
 "brasil-mundo-onu-ucrania-20261214-2035.webp",
 "brasil-mundo-nasa-ataque-ia-20261214-2035.webp",
 "brasil-mundo-papa-cardeais-20261214-2035.webp",
 "brasil-mundo-cade-meta-whatsapp-20261214-2035.webp",
 "brasil-mundo-empresas-dividas-20261214-2035.webp"]

def call(method, path, payload=None):
    req = urllib.request.Request(API + path, method=method,
        data=json.dumps(payload).encode() if payload is not None else None)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if payload is not None: req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github", allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(req, timeout=180) as r:
        return read_json_response(r)

def remote_text(rel):
    return base64.b64decode(call("GET", f"/contents/{rel}?ref=main")["content"]).decode("utf-8")

head = call("GET", "/git/ref/heads/main")["object"]["sha"]
print("main atual:", head[:12], flush=True)
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]

# --- merge brasil-e-mundo.html: cards novos no topo da lista da versão da main
area_local = (BASE / "brasil-e-mundo.html").read_text(encoding="utf-8")
area_remote = remote_text("brasil-e-mundo.html")
marca = '<section class="bm-lista" aria-label="Notícias de Brasil e Mundo">'
assert marca in area_local and marca in area_remote
# extrai os 7 cards novos do local (do topo da lista até o primeiro card antigo)
depois = area_local.split(marca, 1)[1]
fim = depois.index('data-slug="russia-anuncia-tres-treguas')
inicio_card = depois.rindex('<article class="bm-card"', 0, fim)
cards = depois[:inicio_card]
assert all(s in cards for s in slugs), "cards novos incompletos"
if all(s in area_remote for s in slugs):
    area_final = area_remote; print("area: ja publicada na main")
else:
    area_final = area_remote.replace(marca, marca + cards, 1)
    print("area: cards inseridos sobre a main")

# --- merge brasil-mundo.json
dados_local = json.loads((BASE / "brasil-mundo.json").read_text(encoding="utf-8"))
dados_remote = json.loads(remote_text("brasil-mundo.json"))
rem_slugs = {d["slug"] for d in dados_remote}
novas = [d for d in dados_local if d["slug"] in slugs and d["slug"] not in rem_slugs]
dados_final = novas + dados_remote
print("json:", len(dados_remote), "->", len(dados_final))

# --- merge sitemap.xml
sm_remote = remote_text("sitemap.xml"); add = ""
for s in slugs:
    u = f"https://portal.livresom.com/brasil-e-mundo/{s}.html"
    if u not in sm_remote:
        add += (f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-14</lastmod>\n"
                f"    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n")
sm_final = sm_remote.replace("</urlset>", add + "</urlset>", 1) if add else sm_remote
print("sitemap: +", add.count("<url>"), "urls")

# --- merge LOG-MESTRE-PORTAL.md: anexa só a entrada desta rodada à versão da main
log_local = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
log_remote = remote_text("LOG-MESTRE-PORTAL.md")
entrada = log_local[log_local.rindex("\n## 2026-12-14 20:35"):]
assert "Brasil e Mundo" in entrada
log_final = log_remote if "20:35" in log_remote and slugs[0] in log_remote else log_remote.rstrip("\n") + "\n" + entrada
print("log: entrada anexada" if log_final != log_remote else "log: ja na main")

conteudos = {
 "brasil-e-mundo.html": area_final.encode(),
 "brasil-mundo.json": (json.dumps(dados_final, ensure_ascii=False, indent=2) + "\n").encode(),
 "sitemap.xml": sm_final.encode(),
 "LOG-MESTRE-PORTAL.md": log_final.encode(),
}
arquivos = ([f"images/{i}" for i in imgs] + [f"audios/{s}.mp3" for s in slugs] +
 [f"brasil-e-mundo/{s}.html" for s in slugs] +
 ["publicar-brasil-e-mundo-20h35-2026-12-14.py", "push-brasil-e-mundo-20h35-2026-12-14.py"])
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
for rel, data in conteudos.items():
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob(merge)", rel, len(data), flush=True)
nova_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Brasil e Mundo 20:35: 7 materias novas (Raoni, Candelaria, ONU/Ucrania, ataques IA Nasa, cardeais Leao XIV, Cade x Meta, dividas R$ 550 bi) com capas ineditas e audio na voz exclusiva Astonished Cello; fora do feed AMESC",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
