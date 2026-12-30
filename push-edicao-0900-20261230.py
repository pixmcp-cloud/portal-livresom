import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUGS = ["balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv",
         "reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"]
def req(m,u,data=None):
    r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
    r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
    if data: r.add_header("Content-Type","application/json")
    add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r,timeout=300) as x: return x.status,read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code,read_json_response(e)
        except Exception: return e.code,{}
def fetch(f,ref):
    st,c=req("GET",f"{API}/contents/{f}?ref={ref}"); assert st==200,(f,st)
    if c.get("content"): return base64.b64decode(c["content"])
    st,b=req("GET",f"{API}/git/blobs/{c['sha']}"); assert st==200,(f,st)
    return base64.b64decode(b["content"])
st,ref=req("GET",API+"/git/ref/heads/main"); head=ref["object"]["sha"]; print("main",head)
remote=json.loads(fetch("noticias.json",head)); local=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
rslugs={d["slug"]:d for d in remote}
novos=[d["slug"] for d in local if d["slug"] not in rslugs]
alterados=[d["slug"] for d in local if d["slug"] in rslugs and d!=rslugs[d["slug"]]]
print("remote",len(remote),"local",len(local),"novos",novos,"alterados",alterados)
assert len(remote)==643 and len(local)==643 and novos==[] and sorted(alterados)==sorted(SLUGS),(novos,alterados)
assert local[0]==remote[0]
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
local_log=(BASE/"LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
marker="## 2026-12-30 09:00 (Brasília) — Edição das 09h: Garota Verão hoje às 20h na Gaivota e protetores/abafadores do Réveillon de Torres (itens 1009 e 1010 do coletor) (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 08:21 de 30/12, itens 1009 (Balneário Gaivota, PRIORIDADE, atualizar) e 1010 (Torres, atualizar); item 1011 (Morro Grande/SC-447) segue apurar, sem atualizar, por divergência de idade/lesões sem confirmação primária. Base sincronizada com a main oficial c323e537c4f5 antes de editar (catálogo, feed, sitemaps, home-audio, fontes-links e as duas páginas idênticos aos remotos; 643 registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova; segurados 983/986/987/992/997 seguem sem confirmação nova, conforme o coletor.
- Item 1009 ATUALIZADO na mesma URL noticias/{SLUGS[0]}.html: escolha da Garota Verão 2026/2027 hoje, quarta-feira (30), a partir das 20h, em Balneário Gaivota, ao vivo nos canais da Gaiva TV e do Portal C1 no YouTube e na Rádio 93 FM, conferido na publicação original da Gaiva TV nesta manhã; show da Banda Plano B depois segue confirmado; local exato e gratuidade como retorno na mesma URL antes da noite e desfecho à noite. Cards premium de serviço separados, áudio novo só do fato novo (sino 3s + narração 1.15x, voz padrão, 33,8s, mean -20,6 dB/max -2,5 dB, arquivo -v3), player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas, bloco Fontes GAROTAVERAO2026-01 só no final.
- Item 1010 ATUALIZADO na mesma URL noticias/{SLUGS[1]}.html: Prefeitura de Torres, em parceria com o Ministério Público e a PATRAM, distribui gratuitamente até 10 mil protetores auriculares de uso individual e empresta gratuitamente até 100 abafadores sonoros (infantis e adultos) para pessoas neurodivergentes no Réveillon, com retirada na estrutura da Saúde, Rua Almirante Barroso esquina com a Avenida Beira-Mar, em frente ao quiosque da Baianinha, documento com foto e devolução ao final para o empréstimo — conferido na publicação original da Prefeitura nesta manhã. Cards premium de serviço separados, áudio novo só do fato novo (sino 3s + 1.15x, voz padrão, 42,6s, mean -21,9 dB/max -2,5 dB, arquivo -v5), player compacto, travas zeradas, Fonte REVEILLON2026-08 só no bloco final.
- Pipeline: noticias.json 643 com Alpha fixada em 1º e só os dois slugs alterados, feed.xml regenerado (50 matérias), sitemaps atualizados com poda de 48h do sitemap-news, home-audio atualizado. Validações saída zero antes do push: portal_identity --check PASS (1.942 páginas), editorial_municipal PASS (0 regressões), verify_portal PASS (643 registros), fonte_curta validar (586 links, 0 erros), auditoria-portal capas repetidas 0 (últimas 20: Sombrio+Gaivota 45%, Criciúma 0%, demais 55%). Sem matéria nova, sem Instagram novo nesta hora (fila de story 429 guardada sem regerar, conta única @portallivresom, menor só emergência), sem Reel nesta rotina, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo e IndexNow registrados a seguir.
"""
merged = remote_log.rstrip("\n") + "\n"
jogos_marker = "## 2026-12-30 07:52 (Brasília) — Jogos do Dia 30/12 (briefing da manhã, Muse)"
if jogos_marker not in remote_log and jogos_marker in local_log:
    merged += "\n" + local_log[local_log.index(jogos_marker):].strip("\n") + "\n"
merged_log = (merged.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files={}
for f in ["noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap.xml","sitemap-news.xml",
 "cidades/gaivota.html","cidades/torres.html","edicao-0900-20261230.py",
 f"noticias/{SLUGS[0]}.html", f"audios/{SLUGS[0]}-v3.mp3",
 f"noticias/{SLUGS[1]}.html", f"audios/{SLUGS[1]}-v5.mp3"]:
    files[f]=(BASE/f).read_bytes()
files["LOG-MESTRE-PORTAL.md"]=merged_log
files["push-edicao-0900-20261230.py"]=Path(__file__).read_bytes()
st,ci=req("GET",f"{API}/git/commits/{head}"); tree_sha=ci["tree"]["sha"]
tree=[]
for path,data in files.items():
    st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    assert st in (200,201),(path,st)
    tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]}); print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree}); assert st in (200,201),st
st,commit=req("POST",API+"/git/commits",{"message":"Edicao 09h 30/12/2026: Garota Verao hoje as 20h na Gaivota e protetores/abafadores do Reveillon de Torres (itens 1009 e 1010 do coletor)","tree":nt["sha"],"parents":[head]})
assert st in (200,201),st; print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd); print("main atualizada",upd["object"]["sha"])
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
