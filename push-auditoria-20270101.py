import base64,hashlib,json,sys,urllib.request,urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE=Path.home()/"workspace/portal-livresom"; API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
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
    st,c=req("GET",f"{API}/contents/{f}?ref={ref}")
    if st!=200: return None
    if c.get("content"): return base64.b64decode(c["content"])
    st,b=req("GET",f"{API}/git/blobs/{c['sha']}"); assert st==200
    return base64.b64decode(b["content"])
st,ref=req("GET",API+"/git/ref/heads/main"); head=ref["object"]["sha"]; print("main",head)
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="## 2027-01-01 06:45 (Brasília) — Auditoria diária completa do Portal (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Base sincronizada com a main oficial `7beb4b2f1d6b` antes de auditar; agenda.html, shows.html, noticias.json, index.html, feed.xml, sitemaps, horoscopo.html, utilidade.html, praias-mares-transito.html, LOG-REGRAS e Log Mestre locais idênticos aos remotos por blob SHA (670 registros, Alpha fixada em 1º, Bom Dia AMESC de 01/01 em 2º); sem restaurar local velho, sem force push, sem sobrescrever trabalho simultâneo. Escopo editorial respeitado, nenhuma mudança de capa/feed/identidade/layout/player.
- Validações saída zero: portal_identity --check PASS (1.990 páginas), editorial_municipal PASS (670 registros, derivados alterados 0, 59 desvios históricos, 0 regressões), verify_portal PASS (670 registros, 674 páginas), auditoria-portal exit 0 (capas repetidas 0; filtro municipal segue nos 22 cidade_key singulares legados já registrados, cidades_keys oficiais corretas pelo gerador; distribuição total Sombrio+Gaivota 30,7%/Criciúma 12,4%/demais 56,9%, últimas 20: 50%/0%/50% — meta 50/10/40 é referência, sem inventar notícia).
- Conferência ao vivo (cache furado, user-agent mobile): home 200 com selo Fixado da Alpha, rodapé "Conteúdo atualizado em 01/01/2027" e GA4 único; noticias.json, feed.xml, sitemap.xml, sitemap-news.xml, robots.txt, utilidade, praias, agenda, shows, horóscopo, brasil-e-mundo, anuncie, publicidade.json, colunistas e vídeos 200; feed.xml com Bom Dia de 01/01 na 1ª entrada e Brasil e Mundo fora do feed regional; sitemap-news.xml com 28 URLs, 0 duplicatas, datas de 30/12 07:00 a 01/01 06:00 (dentro das 48h, sem futuras); sitemap.xml com 1.982 URLs; as 17 páginas municipais 200; links internos .html da home (16) sem 404; Anuncie sem preços públicos (0 valores em R$) e com botão Ver preço para o WhatsApp; publicidade.json com 12 anúncios ativos, Patrola Lanches vigente até 16/01/2027.
- Matérias desde 30/12 (33): todas 200, exatamente 1 player compacto (meta portal:audio) por página, travas de player antigo e de código cru escapado zeradas; capas e áudios das 20 mais recentes 200 nos caminhos reais /images/ e /audios/. Horóscopo ao vivo 200 com Madame Astra, 01/01/2027 (hoje) e 02/01/2027 (amanhã), 12 signos em texto/card com Amor/Trabalho e dinheiro/Saúde e sorte, sem áudios conforme suspensão vigente desde 28/12 — ausência de MP3/vídeo de Status/botão Ouvir não é erro nem pendência enquanto durar a decisão do Maikon.
- CORREÇÕES editoriais nesta auditoria: (1) agenda.html — validade conferida atualizada para 01/01/2027 e card vencido do Réveillon de 31/12 na Gaivota removido, abrindo nos shows de janeiro; (2) shows.html — grade conferida em 01/01/2027, aviso de tempo corrigido para sexta-feira (1º) com manhã firme e temporais a partir do início da tarde (Defesa Civil SC, boletim nº 365/2026, e aviso amarelo do INMET, já publicados no Bom Dia), seção Destaques com o Dazaranha de 31/12 e seção Réveillon e virada do ano (Torres, Passo de Torres, Gaivota, Arroio do Silva e Araranguá, todas de 31/12) removidas por vencidas, hero trocado para imagem real já publicada da programação de verão com legenda de imagem ilustrativa; cancelados/adiados com tarja mantidos. Validadores re-rodados saída zero após as correções.
- Pendências reais já registradas, sem novidade: blocos de marés (Imbituba), balneabilidade de Torres/FEPAM e BR-101 na página de praias seguem vencidos e ocultos pelo sistema de validade, exibindo o estado neutro "Sem informação atual" (balneabilidade IMA-SC relatório nº 5, de 29/12, segue válida até o próximo relatório semanal); farmácia de plantão sem escala oficial localizada, sem indicar lugar errado; Instagram em fila por 429 na @portallivresom, sem regerar. Sem gastos. Conferência ao vivo das correções registrada a seguir.
"""
merged=(remote_log.rstrip("\n")+"\n\n"+entry).encode("utf-8")
files={"agenda.html":(BASE/"agenda.html").read_bytes(),"shows.html":(BASE/"shows.html").read_bytes(),
"auditoria-20270101-0645.py":(BASE/"auditoria-20270101-0645.py").read_bytes(),
"push-auditoria-20270101.py":Path(__file__).read_bytes(),"LOG-MESTRE-PORTAL.md":merged}
# local log sync after push
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged)
st,ci=req("GET",f"{API}/git/commits/{head}"); tree_sha=ci["tree"]["sha"]; tree=[]
for path,data in files.items():
    st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    assert st in (200,201),(path,st); tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]}); print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree}); assert st in (200,201)
st,commit=req("POST",API+"/git/commits",{"message":"Auditoria 06:45 01/01/2027: agenda e shows sem eventos vencidos de 31/12","tree":nt["sha"],"parents":[head]})
assert st in (200,201); print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd); print("main atualizada",upd["object"]["sha"]); print("OK")
