#!/usr/bin/env python3
"""Publica a edição 23:35 Brasil e Mundo em UM commit via Git Data API.
Antes: confere se a main mudou desde a sincronização; se mudou, baixa
brasil-e-mundo.html/brasil-mundo.json/sitemap.xml/LOG da main e reaplica
só os acréscimos desta edição (merge), sem sobrescrever trabalho simultâneo.
"""
import base64, hashlib, json, re, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path

OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
API = "https://api.github.com"
BASE = Path(__file__).resolve().parent
MSG = "Brasil e Mundo 23:35: 7 matérias novas (fora do feed AMESC)"

sys.path.insert(0, str(BASE))
from importlib import import_module
dados = import_module("artigos-2335-20261217-dados")
ARTIGOS = dados.ARTIGOS
SLUGS = [a["slug"] for a in ARTIGOS]

def api(method, path, body=None):
    r = urllib.request.Request(API + path, method=method)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    data = json.dumps(body).encode() if body is not None else None
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, data=data, timeout=120) as resp:
            return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}

def gitsha_bytes(data): return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

status, ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}")
assert status == 200, ref
commit_atual = ref["object"]["sha"]
print("main atual:", commit_atual[:12])
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{commit_atual}")
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}

def baixar(path):
    status, blob = api("GET", f"/repos/{OWNER}/{REPO}/git/blobs/{remote[path]}")
    assert status == 200, (path, status)
    return base64.b64decode(blob["content"])

# Merge se a main andou: reaplica acréscimos sobre a versão da main
for nome in ["brasil-mundo.json", "brasil-e-mundo.html", "sitemap.xml", "LOG-MESTRE-PORTAL.md"]:
    local = (BASE / nome).read_bytes()
    if gitsha_bytes(local) == remote.get(nome):
        print(nome, "já igual à main (edição ainda não aplicada ou sem mudança)")
        continue
    remoto = baixar(nome)
    # Se o local já contém os slugs e o remoto não, e o remoto divergiu do
    # esperado, fazemos merge textual simples por tipo de arquivo.
    if nome == "brasil-mundo.json":
        dados_local = json.loads(local); dados_remoto = json.loads(remoto)
        slugs_remoto = {d["slug"] for d in dados_remoto}
        novas = [d for d in dados_local if d["slug"] in SLUGS and d["slug"] not in slugs_remoto]
        outros_remoto = [d for d in dados_remoto if d["slug"] not in SLUGS]
        # Se a main ganhou matérias novas fora desta edição, preserva a ordem dela depois das nossas
        for d in outros_remoto:
            if d["slug"] == "deltan-diplomado-senador-maioria-tse-contra-registro":
                d["audio"] = "/audios/deltan-diplomado-senador-maioria-tse-contra-registro-v2.mp3"
        resultado = novas + outros_remoto
        if resultado != dados_local:
            (BASE / nome).write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(nome, "merge: main tinha", len(dados_remoto), "->", len(resultado))
    elif nome == "brasil-e-mundo.html":
        html_local = local.decode(); html_remoto = remoto.decode()
        if SLUGS[0] not in html_remoto:
            cards = re.findall(r'      <article class="bm-card"[^>]*data-slug="(?:' + "|".join(SLUGS) + r')"[^>]*>.*?</article>', html_local, re.S)
            marca = '<section class="bm-lista" aria-label="Notícias de Brasil e Mundo">'
            if cards and marca in html_remoto and len(cards) == 7:
                # Só reaplica se o restante do local (sem cards) difere do remoto
                sem_cards = html_local
                for c in cards: sem_cards = sem_cards.replace("\n" + c, "", 1)
                if sem_cards != html_remoto:
                    (BASE / nome).write_text(html_remoto.replace(marca, marca + "\n" + "\n".join(cards), 1), encoding="utf-8")
                    print(nome, "merge: cards reaplicados sobre a main")
    elif nome == "sitemap.xml":
        sm_local = local.decode(); sm_remoto = remoto.decode()
        if SLUGS[0] not in sm_remoto:
            entradas = re.findall(r'  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/(?:' + "|".join(SLUGS) + r')\.html</loc>.*?</url>\n', sm_local, re.S)
            sem = sm_local
            for e in entradas: sem = sem.replace(e, "", 1)
            if entradas and sem != sm_remoto:
                (BASE / nome).write_text(sm_remoto.replace("</urlset>", "".join(entradas) + "</urlset>", 1), encoding="utf-8")
                print(nome, "merge: URLs reaplicadas sobre a main")
    elif nome == "LOG-MESTRE-PORTAL.md":
        log_local = local.decode(); log_remoto = remoto.decode()
        if "2026-12-17 23:35 (Brasília) — Brasil e Mundo" not in log_remoto and "2026-12-17 23:35 (Brasília) — Brasil e Mundo" in log_local:
            inicio = "\n## 2026-12-17 23:35 (Brasília) — Brasil e Mundo"
            entrada = log_local[log_local.index(inicio):]
            conf = ["## 2026-12-17 23:05 — Colunas no Instagram (ordem Maikon)\n- Ordem: postar as colunas publicadas no @portal.livresom pros colunistas compartilharem. Catálogo colunas.json conferido: Pimentel Colunas 01/02/03, Maikon Coluna 01 (Village Dunas), Franco nenhuma.\n- 4 artes de feed 1080x1350 premium geradas e conferidas visualmente (selo COLUNA, nome, título, chamada link na bio, -limpo sem metadados) em instagram/colunas/, legendas com link da coluna e marcação @jorg.pimentel nos posts do Pimentel; Maikon sem @ pessoal.\n- Publicação barrada por limite diário do Instagram (429, vigente desde 20:00): os 4 posts em fila registrada para 2026-12-18 08:00 em sequência (Pimentel 03, Maikon 01, Pimentel 02, Pimentel 01), sem regerar, registrados no instagram/rotina-log.md."]
            if conf and conf[0] not in log_remoto:
                entrada = "\n" + conf[0] + "\n" + entrada
            if not log_remoto.endswith(entrada):
                (BASE / nome).write_text(log_remoto.rstrip() + "\n" + entrada, encoding="utf-8")
                print(nome, "merge: entrada reaplicada sobre a main")

arquivos = []
for a in ARTIGOS:
    arquivos += [f"brasil-e-mundo/{a['slug']}.html", f"images/{a['img']}", f"audios/{a['slug']}.mp3"]
arquivos += ["brasil-e-mundo/deltan-diplomado-senador-maioria-tse-contra-registro.html", "audios/deltan-diplomado-senador-maioria-tse-contra-registro-v2.mp3", "brasil-mundo.json", "brasil-e-mundo.html", "sitemap.xml", "LOG-MESTRE-PORTAL.md", "artigos-2335-20261217.py", "artigos-2335-20261217-dados.py", "push-brasil-mundo-2335-20261217.py"]

tree_entries = []
for rel in arquivos:
    p = BASE / rel
    assert p.exists(), f"faltando {rel}"
    data = p.read_bytes()
    if gitsha_bytes(data) == remote.get(rel):
        print("sem mudança:", rel); continue
    status, blob = api("POST", f"/repos/{OWNER}/{REPO}/git/blobs",
                       {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert status == 201, (rel, status, blob)
    tree_entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob ok:", rel, len(data))

assert tree_entries, "nada para publicar"
status, nova_tree = api("POST", f"/repos/{OWNER}/{REPO}/git/trees",
                        {"base_tree": tree_atual, "tree": tree_entries})
assert status == 201, nova_tree
status, novo = api("POST", f"/repos/{OWNER}/{REPO}/git/commits",
                   {"message": MSG, "tree": nova_tree["sha"], "parents": [commit_atual]})
assert status == 201, novo
status, _ = api("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/{BRANCH}", {"sha": novo["sha"]})
assert status == 200, status
print("main atualizada para", novo["sha"])
print(json.dumps({"commit": novo["sha"], "arquivos": len(tree_entries)}))
