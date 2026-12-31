import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "c46e06b39b0e98064d32611c94c4e6aafc749da3"
SLUG = "ararangua-camara-horario-especial-janeiro-2027-portaria-074-posse-mesa-diretora"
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
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}"); assert st == 200, (f, st)
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); assert st == 200, (f, st)
    return base64.b64decode(b["content"])
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
assert head == BASE_HEAD, f"main moveu {BASE_HEAD} -> {head}; regerar"
remote = json.loads(fetch("noticias.json", head))
staged = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert len(remote) == len(staged) == 661 and staged[0] == remote[0] and staged[1]["slug"] == SLUG
assert {d["slug"] for d in remote} == {d["slug"] for d in staged}
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
assert remote_log.rstrip().splitlines()[-1] in local_log
marker = "## 2026-12-31 09:26 (Brasília) — Câmara de Araranguá: posse da Mesa Diretora 2027/2028 atualizada na mesma URL (Muse)"
assert marker not in local_log and marker not in remote_log
entry = f"""{marker}
- Material enviado pelo Maikon às 09:26 com foto oficial da Mesa. Duplicidade conferida: já existia matéria de 23/12 sobre horário especial/Portaria 074/2026 e posse; atualização na MESMA URL, sem duplicar e sem alterar endereço compartilhado: noticias/{SLUG}.html. Base sincronizada com a main oficial {head[:12]} antes de editar (hashes locais idênticos aos remotos; catálogo 661, Alpha fixada primeiro), sem restaurar local velho e sem force push.
- Bloco de atualização 31/12 hr09:26 no topo, cards premium separados: sessão solene segunda-feira 04/01/2027 às 19h, biênio 2027-2028; presidente Pedro Paulo de Souza, Paulinho Souza (MDB); 1º vice José Carlos dos Santos, Carlos da Funerária (Republicanos); 2º vice José Carlos da Rosa, Neno Fontoura (PSD); alternância dos vices em 2028; 1º secretário Douglas Michels (PP); 2º secretário Samuel Duarte Nunes, Samuca (União Brasil); recesso e retorno administrativo 11/01, até 31/01 seg-sex 7h-13h pela Portaria nº 074/2026; sessões ordinárias 01/02 às 19h no Plenário Altícimo Tournier. Histórico preservado abaixo.
- Capa nova arquivo -limpo com foto oficial inteira com blur e timbre Portal (1280x960 original, capa 1200x800, OG 1200x630), crédito Câmara de Araranguá/divulgação, conferida visualmente. Áudio novo -v2 só do fato novo: sino 3s + narração 1.15x voz Política Irked Stewpot avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k conferida no retorno do TTS, 68,5s, mean -22,4/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas. Fonte curta CAMARAARARANGUA2026-01 só no bloco Fontes final.
- Catálogo 661 com Alpha fixada em 1º e Câmara atualizada em 2º; feed.xml regenerado (50), sitemap lastmod 2026-12-31, sitemap-news podado fora da janela de 48h sem duplicadas/futuras, home-audio e cidades/ararangua.html atualizados. Validações saída zero: portal_identity --check PASS (1.974 páginas), editorial_municipal --check PASS (661 registros, 0 regressões), verify_portal PASS, fonte_curta validar (658 links, 0 erros). Sem mudança layout/identidade/feed visual, nada na Telemensagem Alpha nem na conta menor do Instagram. Instagram @portallivresom maior: carrossel 3 cards marcando @camaraararangua; story e comentário fixado exato registrados a seguir conforme retorno do conector. Conferência ao vivo registrada a seguir.
"""
merged_log = (local_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "cidades/ararangua.html", "ararangua-camara-mesa-diretora-posse-20261231.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}-v2.mp3",
          "images/ararangua-camara-mesa-diretora-2027-20261231-limpo.webp",
          "images/ararangua-camara-mesa-diretora-2027-20261231-og-limpo.jpg",
          "instagram/ararangua-camara-mesa-diretora-20261231/gerar-cards.py",
          "instagram/ararangua-camara-mesa-diretora-20261231/legenda.txt",
          "instagram/ararangua-camara-mesa-diretora-20261231/card-01-capa-limpo.jpg",
          "instagram/ararangua-camara-mesa-diretora-20261231/card-02-limpo.jpg",
          "instagram/ararangua-camara-mesa-diretora-20261231/card-03-limpo.jpg",
          "instagram/ararangua-camara-mesa-diretora-20261231/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-ararangua-camara-mesa-diretora-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Atualiza Camara Ararangua: posse Mesa Diretora 2027/2028 seg 04/01 19h, foto oficial",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
