#!/usr/bin/env python3
"""Edição 09h 31/12/2026 — executa o coletor 08:21, sem revarrer.
1058 Balneário Gaivota: boletins semanais dengue/chikungunya 31/12 (Prefeitura).
Pendentes apurar mantidos. Sem urgência indispensável nova."""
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
assert len(dados)==660,len(dados)
ordem_max=max(d.get("ordem",0) for d in dados)
slug="balneario-gaivota-dengue-boletim-31-dezembro-2026-59-notificacoes"
assert slug not in {d["slug"] for d in dados}

# capa foto-realista inédita (conferida visualmente), legenda Imagem ilustrativa
orig=Path.home()/"workspace/imagine_media/media-generation-foto-jornal-stica-foto-realist-0-8ab7de4a-402b-41cd-a621-e1eddeaaab51.webp"
im=Image.open(orig).convert("RGB").resize((1200,675))
capa=slug+"-20261231.webp"; og=slug+"-20261231-og.jpg"
im.save(BASE/"images"/capa,quality=70)
im.crop((0,22,1200,652)).save(BASE/"images"/og,quality=85)
print(capa,(BASE/"images"/capa).stat().st_size,og,(BASE/"images"/og).stat().st_size)

corpo=[
 "Balneário Gaivota fecha 2026 com 59 notificações de dengue, um caso confirmado contraído no próprio município e nenhum óbito pela doença, segundo o boletim epidemiológico semanal divulgado pela Prefeitura nesta quinta-feira, 31 de dezembro. O levantamento é o retrato oficial do ano na cidade e serve de alerta para o verão, quando o calor e a chuva favorecem a proliferação do mosquito Aedes aegypti.",
 "Dos casos notificados, um foi confirmado como autóctone — ou seja, contraído em Balneário Gaivota —, nenhum foi classificado como alóctone, vindo de outro município, e um segue indeterminado, em investigação. Outros 57 casos foram descartados após a análise, e nenhum aguarda resultado, conforme o boletim da Prefeitura.",
 "Na chikungunya, doença transmitida pelo mesmo mosquito, o boletim semanal divulgado também nesta quinta-feira (31) registra uma notificação em 2026, nenhum caso confirmado e um caso descartado, sem óbitos, segundo a Prefeitura de Balneário Gaivota.",
 "Para o morador, a orientação oficial continua a mesma e vale para todos os dias do verão: usar repelente, reservar 10 minutos do dia para cuidar do pátio e eliminar possíveis criadouros do mosquito, como baldes, pneus, garrafas e qualquer recipiente que acumule água parada. Quem apresentar febre, dor no corpo, dor atrás dos olhos ou manchas na pele deve procurar a unidade de saúde mais próxima e não se automedicar.",
 "O Portal LivreSom acompanhará os próximos boletins semanais da Prefeitura e atualizará a cobertura assim que novos números forem divulgados.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."]
art={"slug":slug,"data":"2026-12-31","hora":"09:00","imagem":capa,"img_w":1200,"img_h":675,
 "imagem_tipo":"ilustrativa","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Saúde · Balneário Gaivota · 31/12, 09:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug+".mp3",
 "titulo":"Dengue em Balneário Gaivota: boletim de 31 de dezembro fecha 2026 com 59 notificações e 1 caso confirmado no município",
 "subtitulo":"Prefeitura divulgou nesta quinta-feira (31) os boletins semanais de dengue e chikungunya: nenhum óbito, 57 casos de dengue descartados e orientação de reservar 10 minutos por dia para eliminar criadouros",
 "resumo":"Balneário Gaivota fecha 2026 com 59 notificações de dengue, 1 caso autóctone, nenhum óbito e 1 notificação de chikungunya descartada, segundo boletim da Prefeitura de 31/12",
 "cidade":"Balneário Gaivota","cidade_key":"gaivota","cidades_keys":["gaivota"],"categoria":"Saúde","categoria_key":"saude",
 "imagem_credito":"Imagem ilustrativa",
 "img_alt":"Agente de combate a endemias virando um balde com água parada em pátio residencial para eliminar criadouro do mosquito da dengue",
 "fonte_nome":"Prefeitura de Balneário Gaivota",
 "fontes":[{"titulo":"Prefeitura de Balneário Gaivota — boletim epidemiológico semanal de dengue 2026, 31/12/2026","slug_curto":"DENGUE2026-01"},
  {"titulo":"Prefeitura de Balneário Gaivota — boletim epidemiológico semanal de chikungunya, 31/12/2026","slug_curto":"DENGUE2026-02"}],
 "corpo":corpo}
audio(art["audio"],
 "Dengue em Balneário Gaivota. A cidade fecha dois mil e vinte e seis com cinquenta e nove notificações de dengue, um caso confirmado contraído no próprio município e nenhum óbito pela doença, segundo o boletim epidemiológico semanal divulgado pela Prefeitura nesta quinta-feira, trinta e um de dezembro. "
 "Dos casos notificados, nenhum foi classificado como vindo de outro município, um segue em investigação e cinquenta e sete foram descartados. Nenhum aguarda resultado. "
 "Na chikungunya, doença transmitida pelo mesmo mosquito, o boletim registra uma notificação no ano, nenhum caso confirmado e um caso descartado, sem óbitos. "
 "A orientação oficial para o verão é usar repelente, reservar dez minutos do dia para cuidar do pátio e eliminar possíveis criadouros do mosquito, como baldes, pneus e garrafas com água parada. Quem apresentar febre, dor no corpo ou manchas na pele deve procurar a unidade de saúde mais próxima e não se automedicar. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
 "avocado_v2:qvd_03311")
bloco=cards("🦟 Dengue e chikungunya em Balneário Gaivota — boletim de 31/12/2026",[
 ("📊 59 notificações",["Dengue em 2026, segundo a Prefeitura","1 caso autóctone confirmado"]),
 ("✅ Sem óbitos",["57 casos descartados","1 em investigação, nenhum aguardando resultado"]),
 ("🦟 Chikungunya",["1 notificação em 2026","Nenhum caso confirmado, 1 descartado"]),
 ("🏡 10 minutos por dia",["Use repelente e cuide do pátio","Elimine água parada: baldes, pneus e garrafas"])])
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
fonte("DENGUE2026-01","Prefeitura de Balneário Gaivota — boletim epidemiológico semanal de dengue 2026, 31/12/2026",
 "https://www.instagram.com/p/DhnBB3Xtk0t/",slug)
fonte("DENGUE2026-02","Prefeitura de Balneário Gaivota — boletim epidemiológico semanal de chikungunya, 31/12/2026",
 "https://www.instagram.com/p/DhnBBvPh-uQ/",slug)
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
ha[slug]={"seconds":dur(BASE/"audios"/art["audio"]),"src":f"/audios/{art['audio']}"}
print("home-audio",slug,ha[slug])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# sitemaps
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-31</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-31T09:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>");assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
