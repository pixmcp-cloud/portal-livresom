#!/usr/bin/env python3
"""Correções auditoria prefeituras 20/12/2026: 6 matérias novas em cards + desfecho Maracajá + Luau Shows/Agenda."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/".gerar-portal-remoto-tmp.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
HORA="16:10"; DATA="2026-12-20"
VOZ_PADRAO="avocado_v2:vdc_5723_pt_br_2324b424"; VOZ_SAUDE="avocado_v2:qvd_03311"
RAW=BASE/"capas-raw-auditoria-20261220"
def capa(rawdir,slug):
    src=sorted((RAW/rawdir).glob("*.webp"))[0]
    dst=BASE/"images"/(slug+"-20261220.webp")
    im=Image.open(src).convert("RGB"); im=im.resize((1200,800),Image.LANCZOS)
    for q in (84,78,72,66,60,54,48):
        im.save(dst,"WEBP",quality=q,method=6)
        if dst.stat().st_size<=120000: break
    print("capa",dst.name,dst.stat().st_size); return dst.name
def audio(slug,titulo,corpo,voz):
    mp3=BASE/"audios"/(slug+".mp3")
    if mp3.exists(): print("audio existe",slug); return mp3.name
    bruto=mp3.with_name(".bruto-"+mp3.name)
    texto=(titulo+". "+" ".join(corpo)).replace("⏳ ","")
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],input=texto,capture_output=True,text=True,timeout=900)
    assert x.returncode==0 and bruto.exists(),(slug,x.stderr[:300])
    assert voz in x.stdout,(slug,"voz diferente",x.stdout[:200])
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:300]
    bruto.unlink(); print("audio",mp3.name,mp3.stat().st_size); return mp3.name

ARTS=[
 dict(slug="ermo-conselho-tutelar-escolha-suplementar-2-vagas-inscricoes-31-dezembro",raw="ermo",
  titulo="Ermo abre escolha suplementar do Conselho Tutelar: 2 vagas, R$ 3.348,45 e inscrições até 31 de dezembro",
  subtitulo="Inscrições gratuitas e on-line pelo Edital nº 01/2026 do CMDCA; prova de conhecimentos em 23 de janeiro de 2027",
  cidade="Ermo",ck="ermo",cat="Serviço",catk="servico",voz=VOZ_PADRAO,fonte="Prefeitura de Ermo e CMDCA",
  alt="Conselheira tutelar atendendo uma família em sala da prefeitura",
  corpo=["⏳ Validade deste aviso: inscrições abertas até 31 de dezembro de 2026; prova prevista para 23 de janeiro de 2027.",
   "Ermo abriu a escolha suplementar de membros do Conselho Tutelar. São duas vagas para titulares, além de cadastro de suplentes, com remuneração mensal de R$ 3.348,45 e jornada de 40 horas semanais.",
   "As inscrições são gratuitas, de 14 a 31 de dezembro de 2026, exclusivamente pela internet, no endereço sistemasermo.com.br/pssct012026, conforme o Edital nº 01/2026 do Conselho Municipal dos Direitos da Criança e do Adolescente (CMDCA).",
   "Entre os requisitos estão ter mais de 21 anos, morar em Ermo e possuir ensino superior completo, além dos demais critérios do edital. A prova de conhecimentos está prevista para 23 de janeiro de 2027.",
   "Serviço — onde: inscrição on-line em sistemasermo.com.br/pssct012026. Quando: até 31 de dezembro de 2026. Quanto: inscrição gratuita; remuneração de R$ 3.348,45 mensais, 40 horas semanais. Como participar: conferir os requisitos do Edital nº 01/2026 do CMDCA e se inscrever pela internet dentro do prazo.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Ermo e do CMDCA. Narração: repórter do Portal LivreSom."],
  cards=[("2 vagas","Titulares + cadastro de suplentes"),("R$ 3.348,45","Remuneração mensal · 40h semanais"),("Até 31/12","Inscrições gratuitas e on-line"),("23/01/2027","Prova de conhecimentos")]),
 dict(slug="meleiro-prefeitura-expediente-7h-13h-ate-9-fevereiro-2027",raw="meleiro-expediente",
  titulo="Prefeitura de Meleiro atende das 7h às 13h até 9 de fevereiro de 2027",
  subtitulo="Horário especial de segunda a sexta-feira vale desde 14 de dezembro, conforme o Decreto nº 104/2026",
  cidade="Meleiro",ck="meleiro",cat="Serviço",catk="servico",voz=VOZ_PADRAO,fonte="Prefeitura de Meleiro",
  alt="Fachada de prefeitura de cidade pequena pela manhã",
  corpo=["⏳ Validade deste aviso: horário especial vigente de 14 de dezembro de 2026 a 9 de fevereiro de 2027.",
   "Quem precisa resolver algo na Prefeitura de Meleiro deve se programar para o período da manhã. Desde 14 de dezembro, o atendimento é das 7h às 13h, de segunda a sexta-feira, conforme o Decreto nº 104/2026.",
   "O horário especial segue até 9 de fevereiro de 2027. Depois dessa data, o expediente volta ao horário normal.",
   "Serviço — onde: Prefeitura de Meleiro. Quando: de segunda a sexta-feira, das 7h às 13h, até 9 de fevereiro de 2027. Como acessar: atendimento presencial no período da manhã, dentro do horário especial do Decreto nº 104/2026.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Meleiro. Narração: repórter do Portal LivreSom."],
  cards=[("7h às 13h","Atendimento de segunda a sexta"),("14/12 a 09/02","Período do horário especial"),("Decreto 104/2026","Base oficial da mudança")]),
 dict(slug="meleiro-novo-trator-promaq-emenda-jorge-seif-agricultura",raw="meleiro-trator",
  titulo="Meleiro recebe novo trator pelo PROMAQ para reforçar o atendimento aos agricultores",
  subtitulo="Equipamento veio com recursos de emenda parlamentar individual do senador Jorge Seif",
  cidade="Meleiro",ck="meleiro",cat="Cidade",catk="cidade",voz=VOZ_PADRAO,fonte="Prefeitura de Meleiro",
  alt="Trator agrícola novo em pátio, com agricultor ao lado",
  corpo=["A Prefeitura de Meleiro recebeu um novo trator para reforçar os serviços no município. O equipamento foi adquirido por meio do PROMAQ, com recursos de emenda parlamentar individual do senador Jorge Seif.",
   "Segundo a Prefeitura, o trator chega para fortalecer especialmente o atendimento aos agricultores e o desenvolvimento do setor rural de Meleiro.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Meleiro. Narração: repórter do Portal LivreSom."],
  cards=[("Novo trator","Reforço para os serviços do município"),("PROMAQ","Programa de aquisição do equipamento"),("Emenda parlamentar","Recursos do senador Jorge Seif"),("Foco rural","Atendimento aos agricultores")]),
 dict(slug="jacinto-machado-coleta-lixo-suspensa-natal-ano-novo-antecipacao",raw="jacinto-lixo",
  titulo="Jacinto Machado: sem coleta de lixo no Natal e no Ano-Novo em quatro comunidades; veja a antecipação",
  subtitulo="Centro, Jardim Nicolau, Figueira e Caixa D'Água terão as coletas antecipadas para quarta e quinta-feira das respectivas semanas",
  cidade="Jacinto Machado",ck="jacinto-machado",cat="Serviço",catk="servico",voz=VOZ_PADRAO,fonte="Prefeitura de Jacinto Machado",
  alt="Caminhão de coleta de lixo em rua residencial ao amanhecer",
  corpo=["⏳ Validade deste aviso: alterações valem para 25 de dezembro de 2026 e 1º de janeiro de 2027, com coletas antecipadas nas semanas do Natal e do Ano-Novo.",
   "Moradores de quatro comunidades de Jacinto Machado precisam ficar atentos ao lixo neste fim de ano. Em razão dos feriados de Natal e Ano-Novo, não haverá recolhimento nos dias 25 de dezembro e 1º de janeiro no Centro, no Jardim Nicolau, na Figueira e na Caixa D'Água.",
   "Nessas localidades, as coletas serão antecipadas para a quarta e a quinta-feira das respectivas semanas. A orientação é colocar os resíduos para fora nos dias antecipados, para não acumular lixo em casa durante os feriados.",
   "Serviço — onde: Centro, Jardim Nicolau, Figueira e Caixa D'Água, em Jacinto Machado. Quando: sem coleta em 25/12 e 01/01; coletas antecipadas para quarta e quinta-feira das respectivas semanas. Como fazer: deixar o lixo no local de costume nos dias antecipados.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Jacinto Machado. Narração: repórter do Portal LivreSom."],
  cards=[("25/12 e 01/01","Sem coleta de lixo nos feriados"),("4 comunidades","Centro · Jardim Nicolau · Figueira · Caixa D'Água"),("Antecipação","Coletas na quarta e na quinta das respectivas semanas")]),
 dict(slug="praia-grande-ubs-horarios-fim-de-ano-medicamentos-uso-continuo",raw="praia-ubs",
  titulo="Praia Grande: UBS têm horário especial no fim de ano; quem usa medicamento contínuo deve se organizar",
  subtitulo="Central e Cachoeira com atendimento especial entre Natal e Ano-Novo; Mãe dos Homens organiza vagas com agentes de saúde e médico de férias de 4 a 14 de janeiro",
  cidade="Praia Grande",ck="praia-grande",cat="Saúde",catk="saude",voz=VOZ_SAUDE,fonte="Secretaria Municipal de Saúde de Praia Grande",
  alt="Paciente retirando medicamentos no balcão de uma unidade básica de saúde",
  corpo=["⏳ Validade deste aviso: horários especiais das unidades básicas de saúde de Praia Grande no período de Natal e Ano-Novo; médico da Mãe dos Homens de férias de 4 a 14 de janeiro de 2027.",
   "As unidades básicas de saúde de Praia Grande funcionam em horário especial neste fim de ano. As unidades Central e Cachoeira terão atendimento em horários especiais no período de Natal e Ano-Novo, e a comunidade deve conferir as datas para se programar e buscar atendimento quando necessário.",
   "Na Unidade de Saúde Mãe dos Homens, os atendimentos serão organizados por meio dos Agentes Comunitários de Saúde e da equipe, com vagas destinadas à população atendida pela unidade. O médico estará de férias de 4 a 14 de janeiro.",
   "Quem utiliza medicamentos de uso contínuo precisa se organizar para evitar imprevistos nas últimas semanas do ano: conferir a quantidade disponível em casa, verificar se está na hora de solicitar uma nova receita e procurar a unidade básica de saúde com antecedência para organizar a retirada. Não espere o medicamento acabar para buscar atendimento.",
   "Serviço — onde: UBS Central, UBS Cachoeira e Unidade de Saúde Mãe dos Homens, em Praia Grande. Quando: horários especiais no Natal e no Ano-Novo; médico da Mãe dos Homens de férias de 4 a 14 de janeiro. Como fazer: conferir a data na sua unidade e, para medicamento contínuo, organizar receita e retirada com antecedência.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Secretaria Municipal de Saúde de Praia Grande. Narração: repórter do Portal LivreSom."],
  cards=[("UBS Central","Horário especial no Natal e no Ano-Novo"),("UBS Cachoeira","Horário especial no Natal e no Ano-Novo"),("Mãe dos Homens","Vagas organizadas com agentes de saúde e equipe"),("4 a 14/01","Médico da Mãe dos Homens de férias"),("Uso contínuo","Conferir receita e retirar o medicamento antes de acabar")]),
 dict(slug="arroio-do-silva-793-castracoes-2026-ultimo-mutirao-dezembro",raw="arroio-castracao",
  titulo="Balneário Arroio do Silva registra cerca de 793 castrações de animais em 2026",
  subtitulo="Último mutirão do ano, em dezembro, castrou 73 animais; mutirões retomam no próximo ano",
  cidade="Balneário Arroio do Silva",ck="arroio-do-silva",cat="Cidade",catk="cidade",voz=VOZ_PADRAO,fonte="Prefeitura de Balneário Arroio do Silva",
  alt="Veterinária examinando um gato em mutirão de castração",
  corpo=["Balneário Arroio do Silva fechou 2026 com cerca de 793 castrações de animais realizadas. O Departamento de Bem-Estar Animal fez em dezembro o último mutirão do ano, com 73 animais castrados: 35 cães fêmeas, 18 cães machos, 19 gatas e um gato macho.",
   "Ao longo do ano, foram aproximadamente 493 castrações realizadas pelo município e outras 300 por meio do programa Pet Levado a Sério, totalizando cerca de 793 procedimentos. A ação tem como objetivo o bem-estar animal, o controle populacional e a promoção da saúde de cães e gatos.",
   "Os mutirões retomam no próximo ano. Mais informações pelo telefone (48) 93505-0209, do Departamento de Bem-Estar Animal.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom."],
  cards=[("Cerca de 793","Castrações realizadas em 2026"),("493 + 300","Município + programa Pet Levado a Sério"),("73 animais","Último mutirão do ano, em dezembro"),("(48) 93505-0209","Informações do Bem-Estar Animal")]),
]

CSS="""<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:18px 0}.pl-servico-card{background:linear-gradient(145deg,#0b3d91,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}.pl-servico-card span{font-size:.98rem;line-height:1.35}@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>"""
def cards_html(cards):
    return CSS+'<div class="pl-servico-cards">'+"".join(f'<div class="pl-servico-card"><b>{H.escape(b)}</b><span>{H.escape(s)}</span></div>' for b,s in cards)+"</div>"

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
slugs={d["slug"] for d in dados}
novos=[]
for i,a in enumerate(ARTS):
    assert a["slug"] not in slugs,a["slug"]
    img=capa(a["raw"],a["slug"]); mp3=audio(a["slug"],a["titulo"],a["corpo"],a["voz"])
    art={"slug":a["slug"],"titulo":a["titulo"],"subtitulo":a["subtitulo"],"resumo":a["subtitulo"],
     "cidade":a["cidade"],"cidade_key":a["ck"],"cidades_keys":[a["ck"]],
     "categoria":a["cat"],"categoria_key":a["catk"],"data":DATA,"hora":HORA,
     "imagem":img,"img_w":1200,"img_h":800,"imagem_credito":"Imagem ilustrativa","imagem_tipo":"ilustrativa",
     "img_alt":a["alt"],"fonte_nome":a["fonte"],"fonte_url":"","destaque":False,"secao":"grid","ordem":321+i,
     "label":f"{a['cat']} · {a['cidade']} · 20/12, {HORA}","data_cat":"","data_city":"",
     "autor":"Maikon Cristian","audio":mp3,"corpo":a["corpo"]}
    novos.append((art,a["cards"]))
# Maracajá desfecho mesma URL
mar=[d for d in dados if d["slug"]=="maracaja-leilao-prefeitura"][0]
bloco=["Atualização em 20 de dezembro de 2026: o leilão on-line de Maracajá, realizado na sexta-feira, 11 de dezembro, arrecadou R$ 103.500,00 com a venda de quatro dos cinco itens ofertados. Foram arrematados o automóvel Toyota Corolla, as duas colhedoras de forragem e a escavadeira hidráulica Doosan. Apenas a espalhadeira não recebeu lance vencedor e permanece no patrimônio municipal, para ser ofertada em um próximo leilão, previsto para o primeiro semestre de 2027.",
 "Foi a segunda iniciativa de leilão da Administração Municipal em 2026: em 29 de outubro, outro leilão, presencial e on-line, com 37 lotes, arrecadou R$ 437.170,00. Somados, os dois leilões renderam R$ 540.670,00 ao município. O prefeito Anibal Brambila destacou que o leilão dá destinação adequada aos bens que não são mais necessários às atividades da Prefeitura e transforma esse patrimônio em recursos para investimentos e desenvolvimento de Maracajá. Informações da Prefeitura de Maracajá."]
if "103.500" not in " ".join(mar["corpo"]):
    mar["corpo"]=bloco+mar["corpo"]
    mar["titulo"]="Leilão on-line de Maracajá arrecada R$ 103,5 mil com a venda de quatro itens"
    mar["subtitulo"]="Corolla, duas colhedoras de forragem e escavadeira Doosan foram arrematados; espalhadeira sem lance volta a leilão no primeiro semestre de 2027"
    mar["resumo"]=mar["subtitulo"]; mar["label"]="Cidade · Maracajá · 11/12, 03:25 · atualizado 20/12, 16h10"
    mar["fonte_nome"]="Prefeitura de Maracajá"; mar["fonte_url"]=""
    mar["audio"]=audio("maracaja-leilao-prefeitura-v2",mar["titulo"],bloco+["Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Maracajá. Narração: repórter do Portal LivreSom."],VOZ_PADRAO)
dados=[dados[0]]+[a for a,_ in novos]+dados[1:]
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("noticias.json",len(dados))
for art,cards in novos:
    pagina=gp.render_artigo(art,dados)
    assert pagina.count('name="portal:audio"')==1,art["slug"]
    # injeta cards após o primeiro parágrafo do corpo
    marcador="</p>"; idx=pagina.find(marcador,pagina.find(art["corpo"][0][:40]))
    assert idx>0,art["slug"]
    pagina=pagina[:idx+4]+cards_html(cards)+pagina[idx+4:]
    (BASE/"noticias"/(art["slug"]+".html")).write_text(pagina,encoding="utf-8")
    print("pagina",art["slug"],len(pagina))
pagina=gp.render_artigo(mar,dados)
assert pagina.count('name="portal:audio"')==1
(BASE/"noticias"/"maracaja-leilao-prefeitura.html").write_text(pagina,encoding="utf-8")
print("pagina maracaja atualizada",len(pagina))
# sitemaps
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for art,_ in novos:
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    assert u not in sm
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{DATA}</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n"+f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n      </news:publication>\n      <news:publication_date>{DATA}T{HORA}:00-03:00</news:publication_date>\n      <news:title>{H.escape(art['titulo'])}</news:title>\n      <news:keywords>{H.escape(art['cidade'])}, {H.escape(art['categoria'])}</news:keywords>\n    </news:news>\n  </url>\n")
    idx=sn.find("  <url>"); sn=sn[:idx]+entrada+sn[idx:]
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8"); (BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
