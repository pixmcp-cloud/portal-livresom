#!/usr/bin/env python3
"""Edição 13h 31/12/2026 — executa o coletor 12:21, sem revarrer.
1061 Garota Verão: já publicado às 09:37 na mesma URL com nomes completos
(duplicidade, sem republicar). 1062 Laguna EXTRA SC: decreto de emergência
confirmado em duas fontes convergentes (SCTODODIA e Revista Única, com
número do decreto), números preliminares atribuídos. Sem urgência AMESC."""
import html as H, importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista,cor="#046a38"):
    return CSS.replace("#046a38",cor)+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
def audio(nome,texto,voz):
    mp3=BASE/"audios"/nome
    if mp3.exists(): print("audio existe",nome);return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],
                     input=texto,capture_output=True,text=True,timeout=900)
    print("tts",nome,x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert voz in x.stdout, "voz divergente no retorno do TTS"
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
def fonte(curta,titulo,url,slug):
    r=subprocess.run(["python3","tools/fonte_curta.py","registrar",curta,titulo,url,slug],
                     cwd=BASE,capture_output=True,text=True)
    print("fonte",curta,r.stdout.strip(),r.stderr.strip());assert r.returncode==0
def dur(mp3):
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],
                       capture_output=True,text=True)
    vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],
                       capture_output=True,text=True).stderr
    print(mp3.name,[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    return round(float(out.stdout.strip()),3)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados)==661,len(dados)
ordem_max=max(d.get("ordem",0) for d in dados)
slug="laguna-decreta-emergencia-vendaval-5-mil-familias-decreto-7946"
assert slug not in {d["slug"] for d in dados}

orig=Path.home()/"workspace/imagine_media/media-generation-foto-jornal-stica-foto-realist-0-bfe6245f-97a9-4478-b17a-e97c441a4043.webp"
im=Image.open(orig).convert("RGB").resize((1200,675))
capa=slug+"-20261231.webp"; og=slug+"-20261231-og.jpg"
im.save(BASE/"images"/capa,quality=70)
im.crop((0,22,1200,652)).save(BASE/"images"/og,quality=85)
print(capa,(BASE/"images"/capa).stat().st_size,og,(BASE/"images"/og).stat().st_size)

corpo=[
 "⏳ Validade deste alerta: decreto de situação de emergência de Laguna com validade de 180 dias a partir desta quinta-feira, 31/12/2026 (Prefeitura de Laguna, Decreto nº 7.946/2026). Depois disso, considere encerrado e confira a atualização mais recente.",
 "A Prefeitura de Laguna decretou situação de emergência nesta quinta-feira (31), depois do forte temporal da noite de quarta-feira (30) que destelhou casas, derrubou árvores e postes e deixou milhares de imóveis sem energia no município do Litoral Sul catarinense. O Decreto nº 7.946/2026, assinado pelo prefeito Peterson Crippa da Silva, vale por 180 dias e autoriza a mobilização dos órgãos municipais, campanhas de arrecadação, contratação emergencial de serviços e o pedido de auxílio aos governos estadual e federal, segundo o SCTODODIA e a Revista Única.",
 "O levantamento preliminar da administração municipal aponta cerca de 5 mil famílias afetadas direta ou indiretamente pelo vendaval, aproximadamente 50 postes danificados e entre 30 e 50 pessoas desalojadas. Há relatos de feridos e, até a divulgação desta quinta-feira, nenhuma morte registrada. Os números ainda não estão consolidados, por causa das dificuldades de comunicação provocadas pela falta de energia elétrica.",
 "Entre as comunidades mais atingidas estão Campos Verdes, Passagem da Barra, Ipuã, Cigana, Galheta, Vila Vitória e Ponta das Pedras, incluindo a região da Ilha, conforme o levantamento municipal divulgado pelo SCTODODIA. Às 23h40 de quarta-feira (30), a Celesc contabilizava 3.377 unidades consumidoras sem energia elétrica na região atingida, segundo a Revista Única. Equipes municipais atuam com apoio do Corpo de Bombeiros Militar e da Defesa Civil Regional, que disponibilizou lonas para o atendimento emergencial das famílias.",
 "Para quem foi atingido em Laguna, a Defesa Civil municipal disponibilizou um formulário para identificar as famílias, contabilizar os prejuízos e encaminhar as necessidades emergenciais. Em fio caído ou poste danificado, a orientação é manter distância e não tocar na rede. Em emergência, Defesa Civil pelo 199 e Corpo de Bombeiros pelo 193.",
 "A possibilidade de tornado na região do Cabo de Santa Marta ainda depende de avaliação técnica da Defesa Civil de Santa Catarina e não está confirmada. O Portal LivreSom atualizará esta matéria assim que a Prefeitura de Laguna e a Defesa Civil divulgarem o balanço consolidado dos estragos e o restabelecimento da energia.",
 "Por Maikon Cristian — Portal LivreSom, com informações do SCTODODIA e da Revista Única. Narração: repórter do Portal LivreSom."]
art={"slug":slug,"data":"2026-12-31","hora":"13:00","imagem":capa,"img_w":1200,"img_h":675,
 "imagem_tipo":"ilustrativa","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"🔴 EXTRA SC · Laguna · 31/12, 13:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug+".mp3",
 "titulo":"EXTRA SC — Laguna decreta emergência após vendaval afetar cerca de 5 mil famílias; decreto vale por 180 dias",
 "subtitulo":"Temporal da noite de quarta-feira (30) destelhou casas, derrubou cerca de 50 postes e deixou entre 30 e 50 pessoas desalojadas; comunidades da Ilha estão entre as mais atingidas e números ainda são preliminares",
 "resumo":"Prefeitura de Laguna decretou situação de emergência por 180 dias (Decreto nº 7.946/2026) após o vendaval de quarta-feira (30) afetar cerca de 5 mil famílias, segundo levantamento preliminar municipal",
 "cidade":"Laguna (SC)","cidade_key":"regiao","cidades_keys":[],"categoria":"Extra SC","categoria_key":"extra-sc",
 "imagem_credito":"Imagem ilustrativa",
 "img_alt":"Rua residencial depois de vendaval, com poste caído, fios no chão, árvore arrancada e telhados destelhados, em imagem ilustrativa",
 "fonte_nome":"SCTODODIA e Revista Única, com dados da Prefeitura de Laguna",
 "fontes":[{"titulo":"SCTODODIA — Laguna decreta emergência após vendaval afetar 5 mil famílias, 31/12/2026","slug_curto":"LAGUNA2026-01"},
  {"titulo":"Revista Única — possível tornado no Cabo de Santa Marta mobiliza análise da Defesa Civil após temporal em Laguna, 31/12/2026","slug_curto":"LAGUNA2026-02"}],
 "corpo":corpo}
audio(art["audio"],
 "Extra Santa Catarina. Laguna decreta emergência após vendaval afetar cerca de cinco mil famílias. "
 "A Prefeitura de Laguna decretou situação de emergência nesta quinta-feira, trinta e um de dezembro, depois do forte temporal da noite de quarta-feira, que destelhou casas, derrubou árvores e postes e deixou milhares de imóveis sem energia. O decreto, assinado pelo prefeito Peterson Crippa da Silva, vale por cento e oitenta dias. "
 "O levantamento preliminar da administração municipal aponta cerca de cinco mil famílias afetadas, aproximadamente cinquenta postes danificados e entre trinta e cinquenta pessoas desalojadas. Há relatos de feridos e nenhuma morte registrada até a divulgação. "
 "Entre as comunidades mais atingidas estão Campos Verdes, Passagem da Barra, Ipuã, Cigana, Galheta, Vila Vitória e Ponta das Pedras, incluindo a região da Ilha. "
 "Para quem foi atingido, a Defesa Civil de Laguna disponibilizou um formulário para identificar as famílias e encaminhar as necessidades emergenciais. Em fio caído, mantenha distância. Em emergência, Defesa Civil pelo um nove nove e Bombeiros pelo um nove três. "
 "Por Máikon Cristian, Portal LivreSom, com informações do S C T O D O D I A e da Revista Única. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723")
bloco=cards("🌪️ Laguna em emergência — o que se sabe nesta quinta-feira (31)",[
 ("📜 Decreto nº 7.946/2026",["Situação de emergência em Laguna","Validade de 180 dias a partir de 31/12"]),
 ("👨‍👩‍👧 Cerca de 5 mil famílias",["Afetadas direta ou indiretamente","Levantamento preliminar municipal"]),
 ("⚡ Cerca de 50 postes",["Danificados pelo vendaval","3.377 unidades sem energia às 23h40 de quarta"]),
 ("🏠 30 a 50 desalojadas",["Pessoas fora de casa, estimativa inicial","Relatos de feridos, sem mortes registradas"]),
 ("📍 Comunidades atingidas",["Campos Verdes, Passagem da Barra e Ipuã","Cigana, Galheta, Vila Vitória e Ponta das Pedras"]),
 ("🆘 Como pedir ajuda",["Formulário da Defesa Civil de Laguna","Emergência: Defesa Civil 199, Bombeiros 193"])],cor="#b91c1c")
dados.insert(1,art)
pagina=gp.render_artigo(art,dados)
ancora="<p>"+art["corpo"][0][:40];assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=re.sub(r'(<meta property="og:image:height" content=")\d+(">)',r'\g<1>630\g<2>',pagina)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz Pimentel"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),[d["slug"] for d in dados[:3]])
fonte("LAGUNA2026-01","SCTODODIA — Laguna decreta emergência após vendaval afetar 5 mil famílias, 31/12/2026",
 "https://sctd.com.br/seguranca/laguna-decreta-emergencia-apos-vendaval-afetar-5-mil-familias/",slug)
fonte("LAGUNA2026-02","Revista Única — possível tornado no Cabo de Santa Marta mobiliza análise da Defesa Civil após temporal em Laguna, 31/12/2026",
 "https://lerunica.com.br/videos/possivel-tornado-no-cabo-de-santa-marta-mobiliza-analise-da-defesa-civil-apos-temporal-em-laguna-18294",slug)
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
ha[slug]={"seconds":dur(BASE/"audios"/art["audio"]),"src":f"/audios/{art['audio']}"}
print("home-audio",slug,ha[slug])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-31</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-31T13:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>");assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
