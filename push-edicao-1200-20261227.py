#!/usr/bin/env python3
"""Publica a edição regional das 12h de 27/12/2026 (atualização do Bom Dia
AMESC com o aviso 229/2026 das 10h30) em UM commit, reconciliando os
catálogos compartilhados sobre a main vigente (sem force push)."""
import base64, hashlib, importlib.util, json, subprocess, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"

def req(method, url, data=None):
    r = urllib.request.Request(url, method=method,
                               data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data:
        r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=180) as resp:
            return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try:
            return e.code, read_json_response(e)
        except Exception:
            return e.code, {}

def fetch(f, ref):
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}")
    assert st == 200, (f, st)
    if c.get("content"):
        return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}")
    assert st == 200, (f, st)
    return base64.b64decode(b["content"])

st, ref = req("GET", API + "/git/ref/heads/main"); assert st == 200
head = ref["object"]["sha"]; print("main", head)
merged = {}

dados = json.loads(fetch("noticias.json", head).decode("utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
for d in dados:
    if d["slug"] == "bom-dia-amesc-2026-12-27":
        assert d.get("audio") != "bom-dia-amesc-2026-12-27-v3.mp3", "JA PUBLICADO"
        d["audio"] = "bom-dia-amesc-2026-12-27-v3.mp3"
        if "TEMPO2026-29" not in {f.get("slug_curto") for f in d.get("fontes", [])}:
            d.setdefault("fontes", []).append(
                {"titulo": "Defesa Civil de Santa Catarina — atualização do aviso de temporais nº 229/2026, 27/12/2026 às 10h30 (domingo 12h–23h; segunda 12h a terça 22h)",
                 "slug_curto": "TEMPO2026-29"})
merged["noticias.json"] = (json.dumps(dados, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
print("noticias", len(dados))

spec = importlib.util.spec_from_file_location("gf", BASE / "tools/gerar-feed.py")
gf = importlib.util.module_from_spec(spec); spec.loader.exec_module(gf)
merged["feed.xml"] = gf.gerar(dados, limite=50).encode("utf-8")

fl = json.loads(fetch("fontes-links.json", head).decode("utf-8"))
fl.setdefault("links", {}).setdefault("TEMPO2026-29", {
    "titulo": "Defesa Civil de Santa Catarina — atualização do aviso de temporais nº 229/2026, 27/12/2026 às 10h30",
    "url": "https://defesacivil.sc.gov.br/atualizacao-temporais-com-chuva-pontualmente-intensa-no-domingo-27-e-temporais-isolados-na-segunda-28-e-terca-feira-29/",
    "materia": "bom-dia-amesc-2026-12-27", "criado": "2026-12-27"})
merged["fontes-links.json"] = (json.dumps(fl, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

ha = json.loads(fetch("home-audio.json", head).decode("utf-8"))
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(BASE / "audios/bom-dia-amesc-2026-12-27-v3.mp3")],
                     capture_output=True, text=True)
ha["bom-dia-amesc-2026-12-27"] = {"seconds": round(float(out.stdout.strip()), 3),
                                  "src": "/audios/bom-dia-amesc-2026-12-27-v3.mp3"}
merged["home-audio.json"] = (json.dumps(ha, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
print("home-audio", ha["bom-dia-amesc-2026-12-27"])

remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
marker = "## 2026-12-27 12:00 (Brasília) — Edição regional das 12h: Defesa Civil atualiza aviso de temporais; extremo sul costeiro em verde no domingo (Muse)"
assert marker in local_log
if marker not in remote_log:
    entry = local_log[local_log.index("\n" + marker):]
    merged["LOG-MESTRE-PORTAL.md"] = (remote_log.rstrip("\n") + "\n" + entry).encode("utf-8")
else:
    merged["LOG-MESTRE-PORTAL.md"] = remote_log.encode("utf-8")

arquivos = ["noticias/bom-dia-amesc-2026-12-27.html",
            "audios/bom-dia-amesc-2026-12-27-v3.mp3",
            "edicao-1200-20261227.py", "push-edicao-1200-20261227.py"]
arquivos += sorted(merged.keys())

st, commit = req("GET", f"{API}/git/commits/{head}"); assert st == 200
tree_sha = commit["tree"]["sha"]
st, tree = req("GET", f"{API}/git/trees/{tree_sha}?recursive=1"); assert st == 200
remote_sha = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}

def gitsha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

entries = []
for rel in arquivos:
    data = merged.get(rel)
    if data is None:
        p = BASE / rel
        assert p.exists(), f"faltando {rel}"
        data = p.read_bytes()
    if gitsha(data) == remote_sha.get(rel):
        print("sem mudança:", rel); continue
    st, blob = req("POST", API + "/git/blobs",
                   {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st == 201, (rel, st, blob)
    entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob ok:", rel, len(data))
assert entries, "nada para publicar"

st, ref2 = req("GET", API + "/git/ref/heads/main"); assert st == 200
assert ref2["object"]["sha"] == head, "main avançou, reconciliar de novo"

st, nova_tree = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": entries})
assert st == 201, nova_tree
msg = ("Edicao regional 27/12/2026 12h: Defesa Civil SC atualiza aviso 229/2026 as 10h30; "
       "Sombrio, Gaivota e extremo sul costeiro em verde (risco baixo) no domingo 12h-23h, "
       "segunda e terca em amarelo; Bom Dia AMESC atualizado na mesma URL")
st, novo = req("POST", API + "/git/commits", {"message": msg, "tree": nova_tree["sha"], "parents": [head]})
assert st == 201, novo
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": novo["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada para", novo["sha"])
