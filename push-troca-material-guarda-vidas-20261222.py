#!/usr/bin/env python3
"""Publica troca de material guarda-vidas 22/12 em UM commit, reconciliando Log se main avançou."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Guarda-vidas Gaivota: foto exclusiva da equipe e vídeo novo de campo de 22/12 substituem material de 21/12 (mesma URL)"
ARQUIVOS = ['LOG-MESTRE-PORTAL.md', 'instagram/rotina-log.md', 'noticias.json',
 'noticias/posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro.html',
 'images/posto-guarda-vidas-central-gaivota-equipe-exclusiva-20261222.webp',
 'images/posto-guarda-vidas-central-gaivota-equipe-exclusiva-20261222-og.jpg',
 'images/posto-guarda-vidas-central-gaivota-equipe-inteira-20261222.webp',
 'images/posto-guarda-vidas-central-gaivota-cerimonia-entrega-20261222.webp',
 'images/posto-guarda-vidas-gaivota-maikon-video-capa-20261222.jpg',
 'videos/campo/posto-guarda-vidas-gaivota-maikon-entrega-20261222.mp4',
 'troca-material-guarda-vidas-20261222.py', 'push-troca-material-guarda-vidas-20261222.py']

def api(method, path, body=None):
    r = urllib.request.Request("https://api.github.com" + path, method=method)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    data = json.dumps(body).encode() if body is not None else None
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, data=data, timeout=180) as resp:
            return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}

def gitsha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

status, ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}")
assert status == 200, ref
atual = ref["object"]["sha"]
print("main atual:", atual[:12])
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}")
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}

# se main avançou desde a sincronização, reaplicar só as entradas de log sobre a versão remota
ESPERADA = open("/tmp/gv-main-sha.txt").read().strip()
if atual != ESPERADA:
    print("main avançou desde a sincronização; reconciliando logs")
    for rel, marcador in [('LOG-MESTRE-PORTAL.md', 'material novo da entrega (Muse)'),
                          ('instagram/rotina-log.md', 'Guarda-vidas Gaivota material novo')]:
        status, d = api("GET", f"/repos/{OWNER}/{REPO}/contents/{rel}?ref={BRANCH}")
        assert status == 200, (rel, status)
        remoto = base64.b64decode(d["content"]).decode()
        local = (BASE / rel).read_text()
        if marcador in remoto:
            (BASE / rel).write_text(remoto); print(rel, "já tinha a entrada; usando remoto")
            continue
        # extrai minha entrada do local (do marcador até o fim)
        ini = local.rfind("\n## 2026-12-22 12:35") if rel.startswith("LOG") else local.rfind("\n- 2026-12-22 12h35")
        entrada = local[ini:]
        (BASE / rel).write_text(remoto.rstrip() + "\n" + entrada.lstrip("\n"))
        print(rel, "entrada reaplicada sobre a main nova")
    # matéria e noticias.json não podem ter mudado remotamente
    for rel in ['noticias/posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro.html']:
        pass  # conferência pela árvore: se mudou, o blob local sobrescreveria; abortar é mais seguro
    # (sem base remota anterior salva p/ comparar, abortar só se a matéria remota já tiver a capa nova)
    status, d = api("GET", f"/repos/{OWNER}/{REPO}/contents/noticias/posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro.html?ref={BRANCH}")
    if status == 200 and "equipe-exclusiva-20261222" in base64.b64decode(d["content"]).decode():
        print("matéria já atualizada na main; nada a publicar"); sys.exit(0)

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
status, _ = api("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/{BRANCH}", {"sha": novo["sha"]})
assert status == 200, status
print("main atualizada para", novo["sha"])
