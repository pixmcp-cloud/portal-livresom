import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "arroio-do-silva-praiao-cacamba-rodada-domingo-resultados-proxima-10-janeiro"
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
remote = json.loads(fetch("noticias.json", head))
local = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = [d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("remote", len(remote), "local", len(local), "novos", novos, "alterados", alterados)
assert novos == [SLUG] and alterados == [], (novos, alterados)
assert local[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 17:23 (Brasília) — Material do Maikon: Praião da Caçamba, rodada de domingo e próxima rodada em 10/01 (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial antes de editar (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps e index.html idênticos aos remotos por hash de blob; catálogo 602, Alpha fixada em 1º; sem restaurar local velho, sem force push). Material enviado pelo Maikon às 17:23 com foto real do jogo na areia.
- Matéria NOVA de Esporte noticias/{SLUG}.html (Balneário Arroio do Silva): rodada de domingo (27/12) do campeonato praiano da Praia da Caçamba, Taça Manoel Mota e Copa Casa do Pintor, 4 jogos e 22 gols — veteranos: Boralá (atual campeão) 4x1 Cipó City (Maykon Curió 2, Biguá, Adriano Réus; Antônio Carlos Coelho; destaque Maykon Curió) e Unidos da Santa Luzia/Criciúma 3x2 Amigos da Barranca (Oseia Camargo 2, Flávio Silva Júnior; Xande Marcelino, Rodrigo Simão Limas); livre: Cipó City 3x2 Erechim (Alexandro Soares da Rosa, Murilo Gomes, Be; Ruan Rosa Laurindo, Maykon Domingos; destaque Alexandro) e Pinheirinho FC 7x1 Colona Preta de virada (Popoca 2, Wuelinton Hilário de Souza 2, Alexander Costa, Igor Aires da Silva, Ewerton Araújo; Ruan Matheus; destaque Popoca). Próxima rodada domingo 10/01/2027 no Praião da Caçamba: 13h45 Amigos Santa Luzia x Boralá (veteranos), 15h Hey Pai x Amigos Cleitinho (livre), 16h Amigos Will x Garrincha (livre), 17h Amigos Bereta x Amigos da Barranca (veteranos). Realização/organização Maciel Esportes, patrocínio oficial Feirão dos Calçados e Casa do Pintor e apoios integrais no corpo.
- Cards premium placar por jogo (goleadores e destaques) + cards da próxima rodada por horário, capa foto real do jogo timbrada com a logo do Portal (-limpo, inteira com blur, conferida visualmente) + OG 1200x630, crédito divulgação da organização. Áudio sino 3s + narração 1.15x voz Esporte avocado_v2:vdc_13210_pt_br conferida no retorno do TTS, 86,3s, player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas, Fonte CACAMBA2026-01 no bloco final, sem link de saída no corpo. Matéria da redação do Portal.
- feed.xml regenerado (50), sitemaps e lista municipal de Balneário Arroio do Silva pelo gerador oficial, home-audio atualizado, catálogo 603 com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.884 páginas), editorial_municipal PASS (603 registros, 0 regressões), verify_portal PASS, fonte_curta validar (475 links, 0 erros). Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap.xml", "sitemap-news.xml", "cidades/arroio-do-silva.html",
          "praiao-cacamba-20261228.py", "sync-check-praiao-cacamba-20261228.py",
          f"noticias/{SLUG}.html",
          "images/praiao-cacamba-jogo-areia-rodada-domingo-20261228-limpo.webp",
          "images/praiao-cacamba-jogo-areia-rodada-domingo-20261228-og-limpo.jpg",
          f"audios/{SLUG}.mp3",
          "instagram/praiao-cacamba-20261228/gerar-cards.py",
          "instagram/praiao-cacamba-20261228/legenda.txt",
          "instagram/praiao-cacamba-20261228/card-01-capa-limpo.jpg",
          "instagram/praiao-cacamba-20261228/card-02-limpo.jpg",
          "instagram/praiao-cacamba-20261228/card-03-limpo.jpg",
          "instagram/praiao-cacamba-20261228/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-praiao-cacamba-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "17:23 28/12/2026: Praiao da Cacamba rodada de domingo e proxima rodada 10/01",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
