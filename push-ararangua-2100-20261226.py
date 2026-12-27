#!/usr/bin/env python3
"""Publica a atualização Araranguá 21h em UM commit, reconciliando os
catálogos compartilhados sobre a main vigente no momento do push
(sem sobrescrever trabalho simultâneo, sem force push)."""
import base64, hashlib, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_SHA = "42780f0ef42858495a77cc397918483c89fb8078"
slug = "ararangua-vendaval-sabado-26-dezembro-6-destelhamentos-3-arvores-caidas-defesa-civil"
art_local = next(d for d in json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
                 if d["slug"] == slug)
assert "leitor doa telhas" in art_local["titulo"] and "21:00" in art_local["label"]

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
if head != BASE_SHA:
    st, cmp_ = req("GET", f"{API}/compare/{BASE_SHA}...{head}")
    assert st == 200, (st, cmp_)
    tocados = [f["filename"] for f in cmp_.get("files", [])]
    print("main avancou desde a base; arquivos:", tocados)
    conflito = [f for f in tocados if f.startswith("cidades/")]
    assert not conflito, f"trabalho simultaneo em {conflito}; reconciliar de novo"
    assert f"noticias/{slug}.html" not in tocados, "materia ja atualizada remotamente"

for tentativa in range(10):
    if tentativa:
        st, cmp_ = req("GET", f"{API}/compare/{BASE_SHA}...{head}")
        assert st == 200, (st, cmp_)
        tocados = [f["filename"] for f in cmp_.get("files", [])]
        print("tentativa", tentativa + 1, "main", head[:12], "arquivos desde a base:", tocados)
        conflito = [f for f in tocados if f.startswith("cidades/")]
        assert not conflito, f"trabalho simultaneo em {conflito}; reconciliar de novo"
        assert f"noticias/{slug}.html" not in tocados, "materia ja atualizada remotamente"
    merged = {}
    # noticias.json: substituir só o nosso registro sobre o remoto vigente
    dados = json.loads(fetch("noticias.json", head).decode("utf-8"))
    assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
    idx = next(i for i, d in enumerate(dados) if d["slug"] == slug)
    assert "21:00" not in dados[idx].get("label",""), "JA PUBLICADO"
    art = dict(art_local); art["ordem"] = dados[idx].get("ordem", art.get("ordem"))
    dados[idx] = art
    merged["noticias.json"] = (json.dumps(dados, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    print("noticias", len(dados), "indice", idx)

    spec = importlib.util.spec_from_file_location("gf", BASE / "tools/gerar-feed.py")
    gf = importlib.util.module_from_spec(spec); spec.loader.exec_module(gf)
    merged["feed.xml"] = gf.gerar(dados, limite=50).encode("utf-8")

    fl = json.loads(fetch("fontes-links.json", head).decode("utf-8"))
    links = fl.setdefault("links", {})
    links.setdefault("VENTO2026-16", {
        "titulo": "Portal Agora: leitor doa telhas e materiais à família atingida por ventania no Morro dos Conventos, em Araranguá, 26/12/2026",
        "url": "https://www.instagram.com/reel/Dhbc9bLtWAA/",
        "materia": slug, "criado": "2026-12-26"})
    merged["fontes-links.json"] = (json.dumps(fl, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

    u = f"https://portal.livresom.com/noticias/{slug}.html"
    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
    sn = fetch("sitemap-news.xml", head).decode("utf-8")
    sn = re.sub(r"(<loc>" + re.escape(u) + r"</loc>.*?<news:title>).*?(</news:title>)",
                lambda m: m.group(1) + H.escape(art["titulo"]) + m.group(2),
                sn, count=1, flags=re.S)
    sn = re.sub(r"(<loc>" + re.escape(u) + r"</loc>.*?<news:keywords>).*?(</news:keywords>)",
                lambda m: m.group(1) + f"{art['cidade']}, {art['categoria']}" + m.group(2),
                sn, count=1, flags=re.S)
    limite = agora - timedelta(hours=48)
    blocos = re.findall(r"  <url>.*?\n  </url>\n", sn, re.S)
    vistos, manter = set(), []
    for b in blocos:
        loc = re.search(r"<loc>([^<]+)</loc>", b).group(1)
        dt = datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>", b).group(1))
        if loc in vistos or dt < limite or dt > agora + timedelta(minutes=10):
            continue
        vistos.add(loc); manter.append(b)
    cab = sn[:sn.find("  <url>")]
    merged["sitemap-news.xml"] = (cab + "".join(manter[:1000]) + "</urlset>\n").encode("utf-8")
    print("sitemap-news", len(manter))

    ha = json.loads(fetch("home-audio.json", head).decode("utf-8"))
    mp3 = BASE / "audios" / art["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
    merged["home-audio.json"] = (json.dumps(ha, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    print("home-audio", ha[slug])

    remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
    local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
    marker = "## 2026-12-26 21:00 (Brasília) — Edição regional das 21h: leitor doa telhas e R$ 200 a família destelhada no Morro dos Conventos, Araranguá (Muse)"
    assert marker in local_log, "entrada do Log Mestre nao preparada"
    if marker not in remote_log:
        resto = local_log[local_log.index("\n" + marker):]
        prox = resto.find("\n## ", 1)
        entry = resto if prox < 0 else resto[:prox] + "\n"
        merged["LOG-MESTRE-PORTAL.md"] = (remote_log.rstrip("\n") + "\n" + entry).encode("utf-8")
    else:
        merged["LOG-MESTRE-PORTAL.md"] = remote_log.encode("utf-8")

    # instagram/rotina-log.md: anexar só a nossa linha sobre o remoto
    try:
        remote_rot = fetch("instagram/rotina-log.md", head).decode("utf-8")
    except AssertionError:
        remote_rot = None
    if remote_rot is not None:
        local_rot = (BASE / "instagram/rotina-log.md").read_text(encoding="utf-8")
        linha_rot = "- 2026-12-26 21h — Edição regional das 21h (Araranguá/Morro dos Conventos"
        assert linha_rot in local_rot
        if linha_rot not in remote_rot:
            entry_rot = local_rot[local_rot.index("\n" + linha_rot):]
            merged["instagram/rotina-log.md"] = (remote_rot.rstrip("\n") + "\n" + entry_rot.lstrip("\n")).encode("utf-8")
        else:
            merged["instagram/rotina-log.md"] = remote_rot.encode("utf-8")

    arquivos = [f"noticias/{slug}.html",
                f"audios/{art['audio']}",
                "atualizacao-ararangua-2100-20261226.py",
                "push-ararangua-2100-20261226.py",
                "sync-check-2100-20261226.py"]
    # cidades/ fora deste push: listas municipais locais contêm trabalho
    # simultâneo de outra rotina; regeneram na próxima edição sobre a main.
    arquivos += sorted(merged.keys())

    st, commit = req("GET", f"{API}/git/commits/{head}"); assert st == 200
    tree_sha = commit["tree"]["sha"]
    st, tree = req("GET", f"{API}/git/trees/{tree_sha}?recursive=1"); assert st == 200
    remote_sha = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}

    BLOB_CACHE = {}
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
            print("sem mudanca:", rel); continue
        sha_local = gitsha(data)
        if sha_local not in BLOB_CACHE:
            st, blob = req("POST", API + "/git/blobs",
                           {"content": base64.b64encode(data).decode(), "encoding": "base64"})
            assert st == 201, (rel, st, blob)
            BLOB_CACHE[sha_local] = blob["sha"]
        entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": BLOB_CACHE[sha_local]})
        print("blob ok:", rel, len(data))
    assert entries, "nada para publicar"

    st, ref2 = req("GET", API + "/git/ref/heads/main"); assert st == 200
    if ref2["object"]["sha"] != head:
            print("main avancou para", ref2["object"]["sha"][:12], "- reconciliando de novo")
            head = ref2["object"]["sha"]
            continue

    st, nova_tree = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": entries})
    assert st == 201, nova_tree
    msg = ("Regional 26/12/2026 21h: leitor doa telhas, cumeeiras, parafusos e R$ 200 a familia "
           "destelhada no Morro dos Conventos, Ararangua (Portal Agora), mesma URL do vendaval")
    st, novo = req("POST", API + "/git/commits", {"message": msg, "tree": nova_tree["sha"], "parents": [head]})
    assert st == 201, novo
    st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": novo["sha"], "force": False})
    assert st == 200, (st, upd)
    print("main atualizada para", novo["sha"])
    break
else:
    raise SystemExit('main avancou em todas as tentativas; nada publicado')
