#!/usr/bin/env python3
"""Publica Brasil e Mundo 06:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Auditoria prefeituras: 6 matérias de serviço em cards (Ermo, Meleiro x2, Jacinto, Praia Grande, Arroio), desfecho leilão Maracajá mesma URL, Luau em Shows/Agenda, lista monitorados +4 prefeituras'
ARQUIVOS = ['noticias.json', 'feed.xml', 'sitemap.xml', 'sitemap-news.xml', 'home-audio.json', 'LOG-MESTRE-PORTAL.md', 'shows.html', 'agenda.html', 'instagram/perfis-regionais-monitorados.md', 'materias-auditoria-prefeituras-20261220.py', 'push-auditoria-prefeituras-20261220.py', 'noticias/maracaja-leilao-prefeitura.html', 'audios/maracaja-leilao-prefeitura-v2.mp3', 'noticias/ermo-conselho-tutelar-escolha-suplementar-2-vagas-inscricoes-31-dezembro.html', 'images/ermo-conselho-tutelar-escolha-suplementar-2-vagas-inscricoes-31-dezembro-20261220.webp', 'audios/ermo-conselho-tutelar-escolha-suplementar-2-vagas-inscricoes-31-dezembro.mp3', 'noticias/meleiro-prefeitura-expediente-7h-13h-ate-9-fevereiro-2027.html', 'images/meleiro-prefeitura-expediente-7h-13h-ate-9-fevereiro-2027-20261220.webp', 'audios/meleiro-prefeitura-expediente-7h-13h-ate-9-fevereiro-2027.mp3', 'noticias/meleiro-novo-trator-promaq-emenda-jorge-seif-agricultura.html', 'images/meleiro-novo-trator-promaq-emenda-jorge-seif-agricultura-20261220.webp', 'audios/meleiro-novo-trator-promaq-emenda-jorge-seif-agricultura.mp3', 'noticias/jacinto-machado-coleta-lixo-suspensa-natal-ano-novo-antecipacao.html', 'images/jacinto-machado-coleta-lixo-suspensa-natal-ano-novo-antecipacao-20261220.webp', 'audios/jacinto-machado-coleta-lixo-suspensa-natal-ano-novo-antecipacao.mp3', 'noticias/praia-grande-ubs-horarios-fim-de-ano-medicamentos-uso-continuo.html', 'images/praia-grande-ubs-horarios-fim-de-ano-medicamentos-uso-continuo-20261220.webp', 'audios/praia-grande-ubs-horarios-fim-de-ano-medicamentos-uso-continuo.mp3', 'noticias/arroio-do-silva-793-castracoes-2026-ultimo-mutirao-dezembro.html', 'images/arroio-do-silva-793-castracoes-2026-ultimo-mutirao-dezembro-20261220.webp', 'audios/arroio-do-silva-793-castracoes-2026-ultimo-mutirao-dezembro.mp3']
BASE_SHA = open('/tmp/auditoria-base-sha.txt').read().strip()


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
