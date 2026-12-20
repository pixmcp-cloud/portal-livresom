#!/usr/bin/env python3
"""Publica Brasil e Mundo 21:35 de 19/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 21:35 19/12: 7 matérias novas (Rio calor nível 3 e alerta severo de chuva, Raízen contrata Moelis e Citi pra vender distribuição Shell, Índia suspende operadora após 50 mortos em mina, Trump prorroga grupo sobre interferência da China, três resgatados de barco atacado pelos EUA, Chile suspende Los Bronces, Gakpo decide Liverpool x Tottenham)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-2135-20261219.py', 'artigos-2135-20261219-dados.py', 'push-brasil-e-mundo-2135-20261219.py', 'brasil-e-mundo/rio-calor-nivel-3-alerta-severo-chuva-forte-domingo-38-graus.html', 'images/brasil-mundo-rio-temporal-calor-20261219-2135.webp', 'audios/rio-calor-nivel-3-alerta-severo-chuva-forte-domingo-38-graus.mp3', 'brasil-e-mundo/raizen-contrata-moelis-citigroup-vender-distribuicao-combustiveis-shell.html', 'images/brasil-mundo-posto-combustiveis-entardecer-20261219-2135.webp', 'audios/raizen-contrata-moelis-citigroup-vender-distribuicao-combustiveis-shell.mp3', 'brasil-e-mundo/india-mina-carvao-50-mortos-suspende-contrato-operadora-auditorias.html', 'images/brasil-mundo-mina-carvao-socorristas-20261219-2135.webp', 'audios/india-mina-carvao-50-mortos-suspende-contrato-operadora-auditorias.mp3', 'brasil-e-mundo/trump-prorroga-grupo-interferencia-china-eleicao-2020-janeiro-2027.html', 'images/brasil-mundo-casa-branca-noite-20261219-2135.webp', 'audios/trump-prorroga-grupo-interferencia-china-eleicao-2020-janeiro-2027.mp3', 'brasil-e-mundo/eua-tres-resgatados-ataque-barco-suspeito-drogas-america-sul.html', 'images/brasil-mundo-navio-guarda-costeira-mar-20261219-2135.webp', 'audios/eua-tres-resgatados-ataque-barco-suspeito-drogas-america-sul.mp3', 'brasil-e-mundo/chile-suspende-mina-cobre-los-bronces-anglo-american-dano-ambiental.html', 'images/brasil-mundo-mina-cobre-andes-20261219-2135.webp', 'audios/chile-suspende-mina-cobre-los-bronces-anglo-american-dano-ambiental.mp3', 'brasil-e-mundo/gakpo-dois-gols-liverpool-vence-tottenham-2-a-1-terceiro-premier-league.html', 'images/brasil-mundo-atacante-vermelho-cabeceio-estadio-20261219-2135.webp', 'audios/gakpo-dois-gols-liverpool-vence-tottenham-2-a-1-terceiro-premier-league.mp3']
BASE_SHA = Path("/tmp/bm2135-sha.txt").read_text().strip()


def api(method, path, body=None):
    r = urllib.request.Request("https://api.github.com" + path, method=method)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    data = json.dumps(body).encode() if body is not None else None
    if data:
        r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, data=data, timeout=180) as resp:
            return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try:
            return e.code, read_json_response(e)
        except Exception:
            return e.code, {}

def gitsha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

status, ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}")
assert status == 200, ref
atual = ref["object"]["sha"]
print("main atual:", atual[:12])
if atual != BASE_SHA:
    print("MAIN ANDOU desde a sincronização — parar e reconciliar"); sys.exit(2)
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}")
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}

entries = []
for rel in ARQUIVOS:
    p = BASE / rel
    assert p.exists(), f"faltando {rel}"
    data = p.read_bytes()
    if gitsha(data) == remote.get(rel):
        print("sem mudança:", rel); continue
    status, blob = api("POST", f"/repos/{OWNER}/{REPO}/git/blobs",
                       {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert status == 201, (rel, status, blob)
    entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob ok:", rel, len(data))
assert entries, "nada para publicar"
status, nova_tree = api("POST", f"/repos/{OWNER}/{REPO}/git/trees",
                        {"base_tree": tree_atual, "tree": entries})
assert status == 201, nova_tree
status, novo = api("POST", f"/repos/{OWNER}/{REPO}/git/commits",
                   {"message": MSG, "tree": nova_tree["sha"], "parents": [atual]})
assert status == 201, novo
status, _ = api("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/{BRANCH}",
                {"sha": novo["sha"]})
assert status == 200, status
print("main atualizada para", novo["sha"])
