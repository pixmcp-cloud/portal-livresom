#!/usr/bin/env python3
"""Publica a edição regional das 17h de 26/12/2026 (Gaivota, mandado civil) em UM commit, reconciliando os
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
slug = "criciuma-frentista-assaltado-posto-prospera-madrugada-domingo-27-dezembro"
art_local = json.loads((BASE / ".tmp-edicao-0900-20261227/registro.json").read_text(encoding="utf-8"))
COM_AUDIO = (BASE / "audios" / art_local["audio"]).exists() and \
    f'name="portal:audio"' in (BASE / "noticias" / f"{slug}.html").read_text(encoding="utf-8")
print("com_audio", COM_AUDIO)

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
# noticias.json: inserir após a Alpha fixada, ordem = max+1
dados = json.loads(fetch("noticias.json", head).decode("utf-8"))
assert slug not in {d["slug"] for d in dados}, "JA PUBLICADO"
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
art = dict(art_local)
art["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
if not COM_AUDIO:
    art.pop("audio", None)
for d in dados:
    if d["slug"]=="bom-dia-amesc-2026-12-27":
        d["audio"]="bom-dia-amesc-2026-12-27-v2.mp3"
dados.insert(1, art)
merged["noticias.json"] = (json.dumps(dados, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
print("noticias", len(dados), "ordem", art["ordem"])

# feed.xml a partir do catálogo reconciliado
spec = importlib.util.spec_from_file_location("gf", BASE / "tools/gerar-feed.py")
gf = importlib.util.module_from_spec(spec); spec.loader.exec_module(gf)
merged["feed.xml"] = gf.gerar(dados, limite=50).encode("utf-8")

# fontes-links.json
fl = json.loads(fetch("fontes-links.json", head).decode("utf-8"))
links = fl.setdefault("links", {})
for k,v in {
 "POLICIA2026-01": {"titulo": "Vitrine do Sul — frentista é assaltado em posto de combustíveis em Criciúma (Engeplus/Polícia Militar), 27/12/2026",
    "url": "https://www.vitrinedosul.com.br/noticia/7326/frentista-e-assaltado-em-posto-de-combustiveis-em-criciuma-cn-81318",
    "materia": slug, "criado": "2026-12-27"},
 "TRANSITO2026-01": {"titulo": "Vale Digital Play — Freeway e BR-101 fluem na manhã de domingo; monitoramento Motiva Gaúcha/Brigada Militar das 07h49–07h51, 27/12/2026",
    "url": "https://valedigitalplay.com.br/noticia/freeway-flui-na-manha-de-domingo-e-retorno-do-natal-deve-lotar-as-rodovias-do-litoral",
    "materia": "bom-dia-amesc-2026-12-27", "criado": "2026-12-27"},
 "TEMPO2026-28": {"titulo": "INMET via Mundo Latino — alerta laranja de tempestade em 553 cidades neste domingo (27), das 11h às 23h59",
    "url": "https://mundolatino.com.br/alerta-laranja-tempestade-553-cidades-domingo/",
    "materia": "bom-dia-amesc-2026-12-27", "criado": "2026-12-27"},
}.items():
    links.setdefault(k, v)
merged["fontes-links.json"] = (json.dumps(fl, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

u = f"https://portal.livresom.com/noticias/{slug}.html"
sm = fetch("sitemap.xml", head).decode("utf-8")
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-27</lastmod>\n"
                    "    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
merged["sitemap.xml"] = sm.encode("utf-8")

agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
sn = fetch("sitemap-news.xml", head).decode("utf-8")
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
           "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
           "      </news:publication>\n      <news:publication_date>2026-12-27T09:00:00-03:00</news:publication_date>\n"
           f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
           f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
if u not in sn:
    idx = sn.find("  <url>"); assert idx > 0
    sn = sn[:idx] + entrada + sn[idx:]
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

if COM_AUDIO:
    ha = json.loads(fetch("home-audio.json", head).decode("utf-8"))
    mp3 = BASE / "audios" / art_local["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art_local['audio']}"}
    mp3b = BASE / "audios" / "bom-dia-amesc-2026-12-27-v2.mp3"
    outb = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3b)], capture_output=True, text=True)
    ha["bom-dia-amesc-2026-12-27"] = {"seconds": round(float(outb.stdout.strip()), 3), "src": "/audios/bom-dia-amesc-2026-12-27-v2.mp3"}
    merged["home-audio.json"] = (json.dumps(ha, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    print("home-audio", ha[slug])

# Log Mestre: anexar só a nossa entrada sobre o remoto vigente
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
marker = "## 2026-12-27 09:00 (Brasília) — Edição regional das 09h: frentista assaltado em Criciúma + atualização do Bom Dia AMESC (Muse)"
assert marker in local_log, "entrada do Log Mestre não preparada"
if marker not in remote_log:
    entry = local_log[local_log.index("\n" + marker):]
    merged["LOG-MESTRE-PORTAL.md"] = (remote_log.rstrip("\n") + "\n" + entry).encode("utf-8")
else:
    merged["LOG-MESTRE-PORTAL.md"] = remote_log.encode("utf-8")

# cidades afetadas + index: derivados locais só entram se diferirem do remoto
# apenas pela nossa matéria (conferido no diff antes do push)
arquivos = [f"noticias/{slug}.html", "noticias/bom-dia-amesc-2026-12-27.html",
            "audios/bom-dia-amesc-2026-12-27-v2.mp3",
            "images/criciuma-frentista-assaltado-posto-prospera-20261227.webp",
            "images/criciuma-frentista-assaltado-posto-prospera-20261227-og.jpg",
            "edicao-0900-20261227.py", "inserir-edicao-0900-20261227.py",
            "push-edicao-0900-20261227.py"]
if COM_AUDIO:
    arquivos.append(f"audios/{art_local['audio']}")
for cidade in ["criciuma"]:
    arquivos.append(f"cidades/{cidade}.html")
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

# main não pode ter avançado durante a reconciliação
st, ref2 = req("GET", API + "/git/ref/heads/main"); assert st == 200
assert ref2["object"]["sha"] == head, f"main avançou para {ref2['object']['sha'][:12]}, reconciliar de novo"

st, nova_tree = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": entries})
assert st == 201, nova_tree
msg = ("Edicao regional 27/12/2026 09h: frentista assaltado por quatro homens em posto na Prospera, "
       "Criciuma, na madrugada de domingo (27); Bom Dia AMESC atualizado com Estrada do Mar fluindo e INMET laranja fora da AMESC")
st, novo = req("POST", API + "/git/commits", {"message": msg, "tree": nova_tree["sha"], "parents": [head]})
assert st == 201, novo
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": novo["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada para", novo["sha"])
