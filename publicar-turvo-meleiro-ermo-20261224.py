#!/usr/bin/env python3
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py"); gp=importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_GERAL="avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong
VOZ_SAUDE="avocado_v2:qvd_03311"  # Peculiar Root
agora=datetime.now(ZoneInfo("America/Sao_Paulo")); HORA=agora.strftime("%H:%M")
print("hora",HORA)
def audio(nome,texto,voz):
 mp3=BASE/"audios"/nome
 if mp3.exists(): print("audio existe",nome); return
 bruto=mp3.with_name(".bruto-"+mp3.name)
 x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],input=texto.replace("Maikon","Máikon"),capture_output=True,text=True,timeout=900)
 print("tts",x.stdout[:200]); assert x.returncode==0 and bruto.exists(),x.stderr[:400]; assert voz in x.stdout, x.stdout[:300]
 y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
 assert y.returncode==0,y.stderr[:400]; bruto.unlink(); print("audio",nome,mp3.stat().st_size)
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(t,itens):
 c=CSS+f'<h2 class="pl-servico-titulo">{t}</h2><div class="pl-servico-cards">'
 for b,s in itens: c+=f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
 return c+'</div>'
def travas(p,slug):
 for m in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","/leitor-noticias.","/portal-player-editorial."):
  assert m not in p,(slug,m)
 assert "/portal-leitor-compacto.css?v=4" in p and "/portal-leitor-compacto.js?v=4" in p
 assert p.count('name="portal:audio"')==1; print("travas zeradas",slug)
def salvar(im,dest,teto=120000):
 if dest.exists(): print("existe",dest.name); return
 for q in (82,76,70,64,58,52,46,40):
  im.save(dest,"WEBP",quality=q,method=6)
  if dest.stat().st_size<=teto: break
 print(dest.name,dest.stat().st_size,im.size)
def capa(src,slug):
 im=ImageOps.exif_transpose(Image.open(src)).convert("RGB")
 salvar(ImageOps.fit(im,(1200,675)),BASE/"images"/f"{slug}-20261224.webp")
 og=BASE/"images"/f"{slug}-20261224-og.jpg"
 if not og.exists(): ImageOps.fit(im,(1200,630)).save(og,"JPEG",quality=82,optimize=True)
 print("og",og.stat().st_size)
def reg(codigo,titulo,url,slug):
 subprocess.run(["python3","tools/fonte_curta.py","registrar",codigo,titulo,url,slug],cwd=BASE,check=True)
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
om=max(d.get("ordem",0) for d in dados); slugs={d["slug"] for d in dados}; novos=[]
ATT=Path.home()/"workspace/muse-mail/attachments"
AUTOR={"autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp"}

# 1 TURVO
slug="turvo-casa-catarina-20-moradias-contrato-1-98-milhao"; assert slug not in slugs
reg("TURVO2026-02","Contrato nº 172/2026 — construção de 20 moradias do Casa Catarina em Turvo (DOM/SC, edição 5326, p. 521)","https://static.dom.sc.gov.br/atos/9171823",slug)
reg("TURVO2026-03","Programa Casa Catarina — Governo de Santa Catarina (regras gerais)","https://www.casacatarina.sc.gov.br/",slug)
capa(ATT/"Turvo_Casa_Catarina_foto_referencia_Passos_Maia.jpg",slug)
corpo=[
"Turvo vai ganhar 20 moradias do programa Casa Catarina. A Prefeitura assinou nesta terça-feira (23) o contrato para a construção das casas, no valor de R$ 1.985.570. A empresa responsável pela obra é a West Engenharia Ltda., escolhida por concorrência eletrônica, na licitação nº 11/2026. O contrato é o de nº 172/2026, publicado no Diário Oficial dos Municípios de Santa Catarina desta quinta-feira (24).",
"O contrato tem vigência de 23 de dezembro de 2026 a 23 de junho de 2029. Esse prazo é o período de validade do contrato firmado entre a Prefeitura e a empresa; o cronograma de execução da obra e a entrega das moradias serão divulgados pela Prefeitura de Turvo.",
"O Casa Catarina é o programa de moradia popular do Governo do Estado, voltado a famílias de baixa renda. As regras gerais do programa estão no site oficial casacatarina.sc.gov.br, e a seleção das famílias em cada município é conduzida pela prefeitura local. Em Turvo, as próximas etapas — como o andamento da construção e a forma de seleção das famílias contempladas — serão anunciadas pela Prefeitura.",
"A foto desta matéria é de referência do programa: mostra as primeiras 12 casas do Casa Catarina entregues pelo Governo do Estado em Passos Maia, no dia 11 de dezembro. As moradias de Turvo serão construídas a partir do contrato assinado nesta semana.",
"Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina e do programa Casa Catarina. Narração: repórter do Portal LivreSom."]
art={"slug":slug,"titulo":"Turvo contrata construção de 20 moradias do Casa Catarina por R$ 1,98 milhão","subtitulo":"Contrato nº 172/2026 com a West Engenharia foi assinado na terça (23); seleção das famílias será conduzida pela Prefeitura","resumo":"Prefeitura de Turvo assinou contrato de R$ 1.985.570 com a West Engenharia para construir 20 moradias do Casa Catarina; vigência até junho de 2029","cidade":"Turvo","cidade_key":"turvo","cidades_keys":["turvo"],"categoria":"Cidade","categoria_key":"cidade","data":"2026-12-24","hora":HORA,"imagem":slug+"-20261224.webp","img_w":1200,"img_h":675,"imagem_credito":"Foto de referência do programa Casa Catarina: primeiras 12 casas entregues em Passos Maia, em 11/12. Foto: SAS/SC/divulgação","imagem_tipo":"foto","img_alt":"Famílias em frente a casa nova do programa Casa Catarina em Passos Maia, foto de referência do programa","fonte_nome":"Diário Oficial dos Municípios de Santa Catarina (DOM/SC), edição 5326 de 24/12/2026; programa Casa Catarina","fontes":[{"titulo":"Contrato nº 172/2026 — construção de 20 moradias do Casa Catarina em Turvo (DOM/SC, edição 5326, p. 521)","slug_curto":"TURVO2026-02"},{"titulo":"Programa Casa Catarina — Governo de Santa Catarina (regras gerais)","slug_curto":"TURVO2026-03"}],"fonte_url":"","destaque":False,"secao":"grid","ordem":om+3,"label":f"Cidade · Turvo · 24/12, {HORA}","data_cat":"","data_city":"","audio":slug+".mp3","corpo":corpo,**AUTOR}
audio(art["audio"],art["titulo"]+". "+" ".join(corpo),VOZ_GERAL)
novos.append((art,cards("🏠 Casa Catarina em Turvo — o que já está contratado",[("🏠 20 moradias","Casas do programa Casa Catarina que serão construídas em Turvo"),("💰 R$ 1.985.570","Valor do contrato nº 172/2026, assinado nesta terça-feira (23)"),("🔧 West Engenharia Ltda.","Empresa vencedora da concorrência eletrônica, licitação nº 11/2026"),("📅 Vigência até 23/06/2029","Prazo de validade do contrato; cronograma da obra será divulgado pela Prefeitura"),("👨‍👩‍👧 Seleção das famílias","Conduzida pela Prefeitura de Turvo, pelas regras do Casa Catarina")]),"<p>Turvo vai ganhar",f"https://portal.livresom.com/images/{slug}-20261224.webp",f"https://portal.livresom.com/images/{slug}-20261224-og.jpg"))

# 2 MELEIRO
slug="meleiro-apae-servicos-mantidos-2027-aditivo"; assert slug not in slugs
reg("MELEIRO2026-01","Aditivo nº 001/2026 ao contrato nº 065/2026 — serviços da APAE de Meleiro (DOM/SC, edição 5326, p. 278)","https://static.dom.sc.gov.br/atos/9172695",slug)
capa(ATT/"Meleiro_APAE_ilustrativa.jpg",slug)
corpo=[
"Os serviços educacionais e assistenciais especializados da APAE de Meleiro estão garantidos por mais um ano. O município assinou o aditivo nº 001/2026 ao contrato nº 065/2026, que mantém o atendimento a pessoas com deficiência durante todo o ano de 2027, de 1º de janeiro a 31 de dezembro. O documento foi assinado no dia 22 de dezembro e publicado no Diário Oficial dos Municípios de Santa Catarina desta quinta-feira (24).",
"Pelo aditivo, a APAE de Meleiro segue prestando os serviços especializados com atuação integrada, contínua e multiprofissional — ou seja, com equipes de diferentes áreas trabalhando juntas no acompanhamento educacional e assistencial das pessoas atendidas.",
"A prorrogação por 12 meses assegura a continuidade do atendimento ao longo de 2027, sem interrupção na virada do ano para as famílias que dependem dos serviços da instituição em Meleiro.",
"Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]
narr=[p.replace("APAE","A P A E") for p in corpo]
art={"slug":slug,"titulo":"Meleiro mantém serviços da APAE por mais 12 meses, durante todo o ano de 2027","subtitulo":"Aditivo ao contrato nº 065/2026 garante atendimento educacional e assistencial especializado a pessoas com deficiência","resumo":"Aditivo 001/2026 mantém por 12 meses os serviços educacionais e assistenciais da APAE de Meleiro, de 1º de janeiro a 31 de dezembro de 2027","cidade":"Meleiro","cidade_key":"meleiro","cidades_keys":["meleiro"],"categoria":"Educação","categoria_key":"educacao","data":"2026-12-24","hora":HORA,"imagem":slug+"-20261224.webp","img_w":1200,"img_h":675,"imagem_credito":"Atendimento especializado a pessoa com deficiência. Imagem ilustrativa — não retrata usuários nem instalações reais da APAE de Meleiro","imagem_tipo":"ilustrativa","img_alt":"Profissional acompanhando pessoa com deficiência em atividade com peças coloridas sobre a mesa. Imagem ilustrativa","fonte_nome":"Diário Oficial dos Municípios de Santa Catarina (DOM/SC), edição 5326 de 24/12/2026","fontes":[{"titulo":"Aditivo nº 001/2026 ao contrato nº 065/2026 — serviços da APAE de Meleiro (DOM/SC, edição 5326, p. 278)","slug_curto":"MELEIRO2026-01"}],"fonte_url":"","destaque":False,"secao":"grid","ordem":om+2,"label":f"Educação · Meleiro · 24/12, {HORA}","data_cat":"","data_city":"","audio":slug+".mp3","corpo":corpo,**AUTOR}
audio(art["audio"],art["titulo"].replace("APAE","A P A E")+". "+" ".join(narr),VOZ_GERAL)
novos.append((art,cards("🤝 APAE de Meleiro — atendimento mantido em 2027",[("📅 01/01 a 31/12/2027","Mais 12 meses de serviços, pelo aditivo nº 001/2026"),("🎓 Educacional e assistencial","Serviços especializados para pessoas com deficiência"),("👥 Equipe multiprofissional","Atuação integrada e contínua no acompanhamento dos atendidos"),("🧾 Contrato nº 065/2026","Aditivo assinado em 22 de dezembro, publicado nesta quinta (24)")]),"<p>Os serviços educacionais",f"https://portal.livresom.com/images/{slug}-20261224.webp",f"https://portal.livresom.com/images/{slug}-20261224-og.jpg"))

# 3 ERMO
slug="ermo-lei-637-cisamrec-saude-digital-telemedicina"; assert slug not in slugs
reg("ERMO2026-01","Lei nº 637/2026 de Ermo — quarta alteração do contrato do CISAMREC, saúde digital (DOM/SC, edição 5326, p. 108)","https://static.dom.sc.gov.br/atos/9172225",slug)
capa(ATT/"Ermo_telessaude_ilustrativa.jpg",slug)
corpo=[
"Ermo deu um passo para levar a saúde digital aos moradores. A Lei nº 637/2026, sancionada no dia 22 de dezembro e em vigor desde a publicação nesta quinta-feira (24), ratifica a quarta alteração do contrato do CISAMREC, o consórcio intermunicipal de saúde da região. Com a mudança, o consórcio passa a ter entre suas finalidades disponibilizar, operacionalizar, gerenciar e intermediar soluções digitais de saúde para os municípios consorciados.",
"Entre os serviços previstos estão telemedicina, telessaúde, teleatendimento e teleorientação — atendimentos e orientações de saúde feitos a distância, por meios digitais, com apoio da estrutura do consórcio. A lei também muda uma regra interna do CISAMREC: a decisão sobre cessão de servidores passa a ser da assembleia geral do consórcio, e não mais do presidente.",
"Para o morador de Ermo, a lei abre o caminho para que o município use os serviços digitais de saúde oferecidos pelo consórcio. As próximas etapas, como a implantação dos atendimentos a distância e a forma de acesso da população, serão divulgadas pela Prefeitura e pela Secretaria Municipal de Saúde.",
"Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]
narr=[p.replace("CISAMREC","C I S A M R E C") for p in corpo]
art={"slug":slug,"titulo":"Ermo aprova lei que abre caminho para telemedicina e telessaúde pelo CISAMREC","subtitulo":"Lei nº 637/2026 ratifica alteração do consórcio de saúde e inclui teleatendimento e teleorientação entre as finalidades","resumo":"Lei 637/2026 de Ermo ratifica a quarta alteração do contrato do CISAMREC, ampliando o consórcio para soluções digitais de saúde e telemedicina","cidade":"Ermo","cidade_key":"ermo","cidades_keys":["ermo"],"categoria":"Saúde","categoria_key":"saude","data":"2026-12-24","hora":HORA,"imagem":slug+"-20261224.webp","img_w":1200,"img_h":675,"imagem_credito":"Atendimento de saúde a distância por computador. Imagem ilustrativa, sem pacientes reais","imagem_tipo":"ilustrativa","img_alt":"Profissional de saúde em teleatendimento por computador em consultório. Imagem ilustrativa","fonte_nome":"Diário Oficial dos Municípios de Santa Catarina (DOM/SC), edição 5326 de 24/12/2026","fontes":[{"titulo":"Lei nº 637/2026 de Ermo — quarta alteração do contrato do CISAMREC, saúde digital (DOM/SC, edição 5326, p. 108)","slug_curto":"ERMO2026-01"}],"fonte_url":"","destaque":False,"secao":"grid","ordem":om+1,"label":f"Saúde · Ermo · 24/12, {HORA}","data_cat":"","data_city":"","audio":slug+".mp3","corpo":corpo,**AUTOR}
audio(art["audio"],art["titulo"].replace("CISAMREC","C I S A M R E C")+". "+" ".join(narr),VOZ_SAUDE)
novos.append((art,cards("📱 Saúde digital em Ermo — o que a lei prevê",[("🧾 Lei nº 637/2026","Sancionada em 22/12 e em vigor desde a publicação, nesta quinta (24)"),("💻 Telemedicina e telessaúde","Consórcio poderá oferecer atendimento e orientação de saúde a distância"),("🤝 Pelo CISAMREC","Soluções digitais disponibilizadas e gerenciadas pelo consórcio de saúde"),("📣 Próximas etapas","Implantação e forma de acesso serão divulgadas pela Prefeitura de Ermo")]),"<p>Ermo deu um passo",f"https://portal.livresom.com/images/{slug}-20261224.webp",f"https://portal.livresom.com/images/{slug}-20261224-og.jpg"))

for a,*_ in reversed(novos): dados.insert(1,a)
print("topo",[d["slug"] for d in dados[:6]])
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for a,extra,ancora,img,og in novos:
 p=gp.render_artigo(a,dados); assert ancora in p,a["slug"]
 p=p.replace(ancora,extra+ancora,1).replace(img,og); travas(p,a["slug"])
 assert "inteligência artificial" not in p.lower() and "gerada por ia" not in p.lower()
 (BASE/"noticias"/f"{a['slug']}.html").write_text(p,encoding="utf-8"); print("pagina",a["slug"],len(p))
 u=f"https://portal.livresom.com/noticias/{a['slug']}.html"
 if u not in sm: sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-24</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
 e=("  <url>\n"+f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n      </news:publication>\n      <news:publication_date>2026-12-24T{HORA}:00-03:00</news:publication_date>\n      <news:title>{H.escape(a['titulo'])}</news:title>\n      <news:keywords>{a['cidade']}, {a['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
 idx=sn.find("  <url>"); assert idx>0
 if u not in sn: sn=sn[:idx]+e+sn[idx:]
limite=agora-timedelta(hours=48); blocos=re.findall(r"  <url>.*?\n  </url>\n",sn,re.S); vistos=set(); manter=[]
for b in blocos:
 loc=re.search(r"<loc>([^<]+)</loc>",b).group(1); dt=datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>",b).group(1))
 if loc in vistos or dt<limite or dt>agora+timedelta(minutes=5): continue
 vistos.add(loc); manter.append(b)
(BASE/"sitemap-news.xml").write_text(sn[:sn.find("  <url>")]+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for a,*_ in novos:
 mp3=BASE/"audios"/a["audio"]
 out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
 ha[a["slug"]]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{a['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("noticias",len(dados),"sitemap-news",len(manter),"hora",HORA)
