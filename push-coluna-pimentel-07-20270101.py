import base64, hashlib, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
COL = "pimentel/coluna-15cbc8242f13b02faa172ef3508786e1.html"
def req(m, u, data=None):
    r = urllib.request.Request(u, method=m, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json"); r.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=300) as x: return x.status, read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}
def fetch(f, ref):
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}")
    if st != 200: return None
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); assert st == 200, (f, st)
    return base64.b64decode(b["content"])
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
remote_col = fetch(COL, head).decode("utf-8")
assert 'name="portal:audio"' not in remote_col, "coluna ja completada no remoto"
assert "Opinião e visão pessoal do colunista." in remote_col
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2027-01-01 12:00 (Brasília) — Coluna 07 do Pimentel completada: áudio Astonished Cello e player compacto (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Coluna 07 de Jorge Pimentel, “Kekinha nos braços do povo!” (31/12/2026), mesma URL pimentel/coluna-15cbc8242f13b02faa172ef3508786e1.html, completada no padrão: timbre “Opinião e visão pessoal do colunista.” já presente e mantido (assinado Jorge Pimentel), bloco de patrocínio da coluna mantido, capa real de Lucas Martins mantida. Revisão óbvia sem reescrever o estilo: retirada linguagem de processo (“relato enviado para a coluna”, “texto base da coluna”), título “Olhar para o cenário regional” no trecho da AMESC.
- Áudio novo audios/coluna-pimentel-07-kekinha-bracos-povo-20261231.mp3 na voz Astonished Cello (avocado_v2:vd2_suave_cello conferida no retorno do TTS), sino cristalino 3s + narração 1.15x, fechamento “Narração: repórter do Portal LivreSom.”, AMESC lida como letras, 107,6s, mean -22,2/max -2,5 dB. Player compacto único via meta portal:audio exatamente 1 + imports portal-leitor-compacto css/js v4 (imports legados leitor-noticias removidos), GA4 oficial inserido no head. Travas player antigo e código cru zeradas.
- Base sincronizada com a main oficial antes de editar, sem restaurar arquivo velho e sem force push; colunas.json já trazia a Coluna 07 em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.994 páginas), editorial_municipal PASS (671 registros, 0 regressões, verify_portal PASS). Sem mudança de identidade/layout/feed, coluna fora do feed/RSS regional, nada na Telemensagem Alpha, sem gastos. Instagram só @portallivresom maior marcando @jorg.pimentel; comentário fixado exato pelo app (conector não cria/fixa comentário). Conferência ao vivo registrada a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {COL: (BASE / COL).read_bytes(),
         "audios/coluna-pimentel-07-kekinha-bracos-povo-20261231.mp3": (BASE / "audios/coluna-pimentel-07-kekinha-bracos-povo-20261231.mp3").read_bytes(),
         "coluna-pimentel-07-completar-20270101.py": (BASE / "coluna-pimentel-07-completar-20270101.py").read_bytes(),
         "LOG-MESTRE-PORTAL.md": merged_log,
         "push-coluna-pimentel-07-20270101.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Coluna 07 Pimentel completada: audio Astonished Cello, player compacto, timbre",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
print("OK push")
