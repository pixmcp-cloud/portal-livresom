import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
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
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="## 2026-12-30 06:45 (Brasília) — Auditoria diária completa do Portal (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Base sincronizada com a main oficial `c9c88b212a66` (edição das 06h + horóscopo) antes de auditar; noticias.json, index.html, feed.xml, agenda.html, shows.html, horoscopo.html e LOG-MESTRE-PORTAL.md locais idênticos aos remotos por hash de blob (642 registros, Alpha fixada em 1º, Bom Dia de 30/12 em 2º); sem restaurar local velho, sem force push, sem sobrescrever trabalho simultâneo. Regras, Log Mestre recente e ordens mestres lidos; escopo editorial respeitado, nenhuma mudança de capa/feed/identidade/layout/player.
- Validações saída zero: portal_identity --check PASS (1.941 páginas), editorial_municipal PASS (642 registros, 646 HTML, derivados alterados 0, 59 desvios históricos, 0 regressões), verify_portal PASS, auditoria-portal exit 0 (capas repetidas 0; filtro municipal quebrado segue nos 22 cidade_key singulares legados já registrados, cidades_keys oficiais corretas pelo gerador; distribuição total Sombrio+Gaivota 30,5%/Criciúma 12,9%/demais 56,5%, últimas 20: 45%/0%/55% — meta 50/10/40 é referência, sem inventar notícia).
- Conferência ao vivo (cache furado, user-agent mobile, HTML ao vivo como evidência): home 200 com selo Fixado da Alpha, rodapé "Conteúdo atualizado em 30/12/2026" e GA4 1x; noticias.json, feed.xml, sitemap.xml, sitemap-news.xml, utilidade, brasil-e-mundo e anuncie 200 com MD5 igual ao local; feed.xml com Bom Dia de 30/12 na 1ª entrada e Brasil e Mundo fora do feed regional; sitemap-news.xml com 54 URLs, 0 duplicatas, datas de 28/12 10h a 30/12 06h (dentro das 48h, sem futuras); robots.txt 200; as 17 páginas municipais 200; Anuncie sem preços públicos (0 valores em R$) e com botão Ver preço para o WhatsApp; publicidade.json 200.
- Matérias desde 28/12 (56): todas 200, capas 200 sem repetição, exatamente 1 player compacto (meta portal:audio) por página, travas de player antigo e de código cru escapado zeradas; áudios das 12 mais recentes 200. Horóscopo ao vivo 200 com Madame Astra, 30/12/2026 (hoje) e 31/12/2026 (amanhã) em texto/card, sem áudios conforme suspensão vigente desde 28/12 — ausência de MP3/vídeo de Status/botão Ouvir não é erro nem pendência enquanto durar a decisão do Maikon.
- CORREÇÕES editoriais nesta auditoria: (1) agenda.html — validade conferida atualizada para 30/12/2026, card da Gaivota virado para 30/12 (Garota Verão + Plano B e Réveillon, sem o cerimonial de 29/12 já realizado) e card vencido do Arroio 31 anos/IRA! de 29/12 removido dos próximos eventos; (2) shows.html — grade conferida em 30/12/2026, aviso de tempo corrigido para quarta-feira (30) com temporais isolados à tarde e frente fria à noite (previsão Defesa Civil SC nº 364/2026 já publicada no Bom Dia), cards vencidos de 29/12 (Banda GDO/DJ Cardoso e Ira!) removidos; (3) praias-mares-transito.html — balneabilidade atualizada do relatório nº 4 (22/12, já vencido e oculto pelo sistema de validade) para o relatório nº 5 do IMA de 29/12 (coletas de 28/12): Gaivota 6 de 7 próprios (impróprio Ponto 02 Rua Espírito Santo), Arroio 4 de 6 próprios (impróprios Pontos 01 e 05), Araranguá Morro dos Conventos impróprio, Passo de Torres própria e Braço Morto impróprio; validade do bloco até o próximo relatório semanal. Validadores re-rodados saída zero e travas zeradas após as correções.
- Pendências reais já registradas, sem novidade: blocos de marés (Imbituba), balneabilidade de Torres/FEPAM e BR-101 na página de praias seguem vencidos e ocultos pelo sistema de validade, exibindo o estado neutro "Sem informação atual" — aguardam dado oficial novo na rotina de serviço, sem inventar número; Instagram em fila por 429 na @portallivresom, sem regerar. Sem gastos. Conferência ao vivo das correções registrada a seguir.
"""
merged=(remote_log.rstrip("\n")+"\n\n"+entry).encode()
files={f:(BASE/f).read_bytes() for f in ["agenda.html","shows.html","praias-mares-transito.html"]}
files["LOG-MESTRE-PORTAL.md"]=merged
files["push-auditoria-0645-20261230.py"]=Path(__file__).read_bytes()
st,ci=req("GET",f"{API}/git/commits/{head}"); tree_sha=ci["tree"]["sha"]
tree=[]
for path,data in files.items():
    st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    assert st in (200,201),(path,st)
    tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]}); print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree}); assert st in (200,201),st
st,commit=req("POST",API+"/git/commits",{"message":"Auditoria diaria 06:45 30/12/2026: agenda/shows sem eventos vencidos de 29/12 e balneabilidade relatorio 5 do IMA em praias","tree":nt["sha"],"parents":[head]})
assert st in (200,201),st; print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd); print("main atualizada",upd["object"]["sha"])
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged)
