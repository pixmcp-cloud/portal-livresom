import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="jacinto-machado-homologa-destinacao-final-lixo-veolia-icara-458-mil"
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
assert len(remote)==642 and len(local)==643 and novos==[SLUG] and alterados==[],(novos,alterados)
assert local[0]==remote[0]
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="## 2026-12-30 07:00 (Brasília) — Edição das 07h: Jacinto Machado homologa destinação final do lixo (item 1008 do coletor) (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 06:21 de 30/12, item 1008 (Jacinto Machado, apurar/publicar na próxima edição). Base sincronizada com a main oficial antes de editar (catálogo remoto = local, 642 registros, Alpha fixada primeiro; sem restaurar local velho, sem force push; Log Mestre mesclado do remoto). Sem urgência indispensável nova e sem outro item marcado nesta hora; segurados 983/986/987/992/997 seguem sem confirmação nova, conforme o coletor.
- Item 1008 PUBLICADO: noticias/{SLUG}.html — Prefeitura de Jacinto Machado homologou e adjudicou o Pregão 31/2026 (Processo Administrativo nº 366/2026), de destinação final ambientalmente adequada dos resíduos sólidos urbanos da coleta municipal, em favor da Veolia Içara Serviços Ambientais Ltda., valor total estimado de R$ 458.250,00. Conferido na fonte primária nesta edição: aviso no Diário Oficial dos Municípios de Santa Catarina de 22/12/2026 às 12h03, assinado pelo prefeito Sander Just — data do fato explícita na matéria, sem apresentar fato de 22/12 como de hoje. Vigência do contrato e eventual mudança nos dias/horários da coleta não constam do aviso e não foram inventadas; retorno registrado para atualizar a mesma URL quando o contrato for publicado.
- Capa foto real inédita de caminhão compactador de coleta com coletores (Prefeitura de Navegantes/divulgação, legenda imagem ilustrativa), conferida visualmente contra site/Instagram, WebP 1200×675 de 93.676 bytes + OG 1200×630; cards premium separados (empresa, valor, serviço); áudio sino 3s + narração 1.15x na voz padrão (63,7s, mean −22,7 dB/max −2,5 dB), player compacto via meta portal:audio exatamente 1; travas de player antigo e código cru escapado zeradas no HTML novo; bloco Fontes JACINTO2026-01 só no final.
- Pipeline: noticias.json 643 com Alpha fixada em 1º e a matéria nova logo depois, feed.xml regenerado (50 matérias, primeira entrada = matéria nova), sitemaps atualizados, lista municipal de Jacinto Machado pelo finalizador oficial, home-audio atualizado. Validações saída zero antes do push: portal_identity --check PASS (1.942 páginas), editorial_municipal --check PASS, verify_portal PASS (643 registros), fonte_curta validar (584 links, 0 erros), auditoria-portal capas repetidas 0 (últimas 20: Sombrio+Gaivota 45%, Criciúma 0%, demais 55%). Sem mudança de layout/identidade/feed homologado, nada na Telemensagem Alpha, sem Reel nesta rotina, conta única @portallivresom (menor só emergência), sem gastos. Conferência ao vivo, IndexNow e Instagram registrados a seguir.
"""
merged_log=(remote_log.rstrip("\n")+"\n\n"+entry).encode("utf-8")
files={}
for f in ["noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap.xml","sitemap-news.xml",
 "cidades/jacinto-machado.html","edicao-0700-20261230.py",
 "images/jacinto-machado-destinacao-final-lixo-20261230-limpo.webp",
 "images/jacinto-machado-destinacao-final-lixo-20261230-limpo-og-limpo.jpg",
 f"noticias/{SLUG}.html",f"audios/{SLUG}.mp3"]:
    files[f]=(BASE/f).read_bytes()
files["LOG-MESTRE-PORTAL.md"]=merged_log
files["push-edicao-0700-20261230.py"]=Path(__file__).read_bytes()
st,ci=req("GET",f"{API}/git/commits/{head}"); tree_sha=ci["tree"]["sha"]
tree=[]
for path,data in files.items():
    st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    assert st in (200,201),(path,st)
    tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]}); print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree}); assert st in (200,201),st
st,commit=req("POST",API+"/git/commits",{"message":"Edicao 07h 30/12/2026: Jacinto Machado homologa destinacao final do lixo por R$ 458,25 mil (item 1008 do coletor)","tree":nt["sha"],"parents":[head]})
assert st in (200,201),st; print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd); print("main atualizada",upd["object"]["sha"])
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
