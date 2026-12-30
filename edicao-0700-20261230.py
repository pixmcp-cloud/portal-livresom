#!/usr/bin/env python3
"""Edição 07h 30/12/2026 — executa o coletor (item 1008), sem revarrer."""
import html as H, importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
    w,h=im.size;lw=int(w*0.30);lh=int(logo.height*lw/logo.width)
    lg=logo.resize((lw,lh));pill=Image.new("RGBA",(lw+28,lh+20),(0,0,0,150))
    d=ImageDraw.Draw(pill);d.rounded_rectangle([0,0,lw+27,lh+19],14,fill=(0,0,0,150))
    im.paste(pill,(16,16),pill);im.paste(lg,(30,26),lg);return im
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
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
    print("tts",nome,x.stdout[:300]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
def dur(mp3):
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],
                       capture_output=True,text=True)
    return round(float(out.stdout.strip()),3)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
slug="jacinto-machado-homologa-destinacao-final-lixo-veolia-icara-458-mil"
assert slug not in {d["slug"] for d in dados}
ordem_max=max(d.get("ordem",0) for d in dados)

# capa: foto real (Prefeitura de Navegantes/divulgação), conferida visualmente, inédita
im=Image.open("/tmp/ed07-20261230/capa-real.jpg").convert("RGB")
# crop 16:9 mantendo caminhão e coletores
im=im.crop((0,180,2560,1620)).resize((1200,675))
capa="jacinto-machado-destinacao-final-lixo-20261230-limpo.webp"
og="jacinto-machado-destinacao-final-lixo-20261230-limpo-og-limpo.jpg"
timbra(im).save(BASE/"images"/capa,quality=80)
Image.open(BASE/"images"/capa).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)
print(capa,(BASE/"images"/capa).stat().st_size,og,(BASE/"images"/og).stat().st_size)

corpo=[
 "A Prefeitura de Jacinto Machado homologou a empresa responsável pela destinação final do lixo recolhido na coleta municipal. O aviso de homologação e adjudicação do Pregão 31/2026, do Processo Administrativo nº 366/2026, foi publicado no Diário Oficial dos Municípios de Santa Catarina em 22 de dezembro, às 12h03, assinado pelo prefeito Sander Just.",
 "O objeto do pregão é a prestação de serviços de destinação final ambientalmente adequada dos resíduos sólidos urbanos provenientes da coleta municipal. A vencedora foi a Veolia Içara Serviços Ambientais Ltda., com valor total estimado de R$ 458.250,00.",
 "É a etapa final do caminho do lixo da cidade: depois que o caminhão recolhe os resíduos nas ruas e bairros, o material precisa de um destino ambientalmente adequado, e é esse serviço que a Prefeitura contratou. O aviso publicado não detalha o prazo de vigência do contrato nem mudança nos dias e horários da coleta para o morador.",
 "O Portal LivreSom acompanha a publicação do contrato e atualiza esta matéria quando houver a vigência e qualquer alteração no serviço para a população.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]
art={"slug":slug,"data":"2026-12-30","hora":"07:00","imagem":capa,"img_w":1200,"img_h":675,
 "imagem_tipo":"foto","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Cidade · Jacinto Machado · 30/12, 07:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug+".mp3",
 "titulo":"Jacinto Machado homologa destino final do lixo da cidade por R$ 458,25 mil; veja a empresa vencedora",
 "subtitulo":"Pregão 31/2026 foi homologado em favor da Veolia Içara Serviços Ambientais Ltda., segundo aviso publicado no Diário Oficial dos Municípios em 22 de dezembro",
 "resumo":"Prefeitura de Jacinto Machado homologa a Veolia Içara para a destinação final dos resíduos da coleta municipal, por valor total estimado de R$ 458.250,00",
 "cidade":"Jacinto Machado","cidade_key":"jacinto-machado","cidades_keys":["jacinto-machado"],
 "categoria":"Cidade","categoria_key":"cidade",
 "imagem_credito":"Foto: Prefeitura de Navegantes/divulgação — imagem ilustrativa",
 "img_alt":"Caminhão compactador verde de coleta de lixo com coletores carregando sacos de resíduos em rua residencial",
 "fonte_nome":"Diário Oficial dos Municípios de Santa Catarina, 22/12/2026",
 "fontes":[{"titulo":"Diário Oficial dos Municípios de Santa Catarina — aviso de homologação e adjudicação do Pregão 31/2026, Prefeitura de Jacinto Machado, 22/12/2026","slug_curto":"JACINTO2026-01"}],
 "corpo":corpo}
audio(art["audio"],
 "Jacinto Machado homologa destino final do lixo da cidade por quatrocentos e cinquenta e oito mil, duzentos e cinquenta reais. Veja a empresa vencedora. "
 "A Prefeitura homologou a empresa responsável pela destinação final do lixo recolhido na coleta municipal. O aviso do Pregão trinta e um, de dois mil e vinte e seis, foi publicado no Diário Oficial dos Municípios de Santa Catarina em vinte e dois de dezembro, assinado pelo prefeito Sander Just. "
 "O serviço é a destinação final ambientalmente adequada dos resíduos sólidos urbanos provenientes da coleta municipal. A vencedora foi a Veolia Içara Serviços Ambientais, com valor total estimado de quatrocentos e cinquenta e oito mil, duzentos e cinquenta reais. "
 "O aviso não detalha o prazo de vigência do contrato nem mudança nos dias e horários da coleta para o morador. O Portal LivreSom acompanha a publicação do contrato e atualiza esta matéria. "
 "Por Máikon Cristian, Portal LivreSom, com informações do Diário Oficial dos Municípios. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
bloco=cards("🗑️ Destino final do lixo de Jacinto Machado — Pregão 31/2026",[
 ("🏆 Empresa vencedora",["Veolia Içara Serviços Ambientais Ltda.","Homologação publicada em 22/12/2026"]),
 ("💰 Valor estimado",["R$ 458.250,00 (valor total estimado)","Processo Administrativo nº 366/2026"]),
 ("🚛 O serviço",["Destinação final ambientalmente adequada","Dos resíduos da coleta municipal"])],cor="#046a38")

dados.insert(1,art)
pagina=gp.render_artigo(art,dados)
ancora="<p>"+art["corpo"][0][:40];assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=re.sub(r'(<meta property="og:image:height" content=")\d+(">)',r'\g<1>630\g<2>',pagina)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),"alpha1",dados[0]["slug"],"nova2",dados[1]["slug"])

r=subprocess.run(["python3","tools/fonte_curta.py","registrar","JACINTO2026-01",
 "Diário Oficial dos Municípios de Santa Catarina — aviso de homologação e adjudicação do Pregão 31/2026, Prefeitura de Jacinto Machado, 22/12/2026",
 "https://edicao.dom.sc.gov.br/?r=pesquisa/entidade&id=136&data=2026-12-22",slug],
 cwd=BASE,capture_output=True,text=True)
print("fonte",r.stdout.strip(),r.stderr.strip());assert r.returncode==0

ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
ha[slug]={"seconds":dur(BASE/"audios"/art["audio"]),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug])

sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T07:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>");assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
