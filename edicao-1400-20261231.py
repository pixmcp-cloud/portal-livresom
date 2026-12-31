#!/usr/bin/env python3
"""Edição 14h 31/12/2026 — executa o coletor 13:21, sem revarrer.
1063 Sombrio água: publicar serviço (post oficial @sombriosaneamento 12h38
conferido na fonte primária). 1064 correção crédito Garota Verão: já feita
às 13h29 na mesma URL, sem republicar. Sem urgência AMESC."""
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
assert len(dados)==662,len(dados)
ordem_max=max(d.get("ordem",0) for d in dados)
slug="sombrio-manutencao-emergencial-agua-seis-bairros-normalizacao-15h-31-dezembro"
assert slug not in {d["slug"] for d in dados}

orig=Path.home()/"workspace/imagine_media/media-generation-foto-jornal-stica-foto-realist-0-afe0b4e1-69fd-4e48-9a5d-2f136ede7620.webp"
im=Image.open(orig).convert("RGB").resize((1200,675))
capa=slug+"-20261231.webp"; og=slug+"-20261231-og.jpg"
im.save(BASE/"images"/capa,quality=42,method=6)
im.crop((0,22,1200,652)).save(BASE/"images"/og,quality=85)
print(capa,(BASE/"images"/capa).stat().st_size,og,(BASE/"images"/og).stat().st_size)

corpo=[
 "⏳ Validade deste alerta: manutenção emergencial no abastecimento de água de Sombrio nesta quinta-feira, 31/12/2026, com previsão de normalização até as 15h (Sombrio Saneamento). Depois disso, considere encerrado e confira a atualização mais recente.",
 "A Sombrio Saneamento realiza nesta quinta-feira (31) uma manutenção emergencial no sistema de abastecimento de água de Sombrio. O comunicado foi divulgado pela concessionária no início da tarde e atinge seis bairros do município, justamente no dia da virada do ano, quando muita gente recebe família em casa.",
 "Os bairros afetados são Guarita, São Pedro, São Francisco, Centro, Parque das Avenidas e São Luís. A previsão da concessionária é de normalização do abastecimento até as 15h desta quinta-feira. Até lá, a orientação é fazer uso consciente da água, evitando desperdício e guardando o essencial para o consumo da família.",
 "Quem ficar sem água depois do horário previsto ou precisar de atendimento pode procurar a Sombrio Saneamento pelo telefone 0800-048-0820, atendimento 24 horas. O Portal LivreSom atualizará esta matéria assim que a concessionária confirmar a normalização do abastecimento nos seis bairros.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Sombrio Saneamento. Narração: repórter do Portal LivreSom."]
art={"slug":slug,"data":"2026-12-31","hora":"14:00","imagem":capa,"img_w":1200,"img_h":675,
 "imagem_tipo":"ilustrativa","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Serviço · Sombrio · 31/12, 14:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug+".mp3",
 "titulo":"Sombrio: manutenção emergencial afeta água em seis bairros nesta quinta (31); normalização até as 15h",
 "subtitulo":"Guarita, São Pedro, São Francisco, Centro, Parque das Avenidas e São Luís estão na área afetada, segundo a Sombrio Saneamento; concessionária pede uso consciente da água até a normalização",
 "resumo":"Manutenção emergencial no abastecimento de água de Sombrio afeta Guarita, São Pedro, São Francisco, Centro, Parque das Avenidas e São Luís nesta quinta-feira (31), com normalização prevista até as 15h, segundo a Sombrio Saneamento",
 "cidade":"Sombrio","cidade_key":"sombrio","cidades_keys":[],"categoria":"Serviço","categoria_key":"servico",
 "imagem_credito":"Imagem ilustrativa",
 "img_alt":"Trabalhadores de uniforme azul e capacete amarelo em manutenção de tubo de água em vala aberta numa rua residencial, em imagem ilustrativa",
 "fonte_nome":"Sombrio Saneamento, 31/12/2026",
 "fontes":[{"titulo":"Sombrio Saneamento — comunicado de manutenção emergencial no abastecimento de água, 31/12/2026","slug_curto":"SOMBRIO2026-09"}],
 "corpo":corpo}
audio(art["audio"],
 "Sombrio. Manutenção emergencial afeta água em seis bairros nesta quinta-feira, trinta e um de dezembro, com normalização prevista até as quinze horas. "
 "A Sombrio Saneamento realiza uma manutenção emergencial no sistema de abastecimento de água do município. "
 "Os bairros afetados são Guarita, São Pedro, São Francisco, Centro, Parque das Avenidas e São Luís. "
 "A previsão da concessionária é de normalização até as quinze horas desta quinta-feira. Até lá, a orientação é fazer uso consciente da água, evitando desperdício. "
 "Quem precisar de atendimento pode procurar a Sombrio Saneamento pelo telefone zero oito zero zero, zero quatro oito, zero oito dois zero, atendimento vinte e quatro horas. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Sombrio Saneamento. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
bloco=cards("💧 Água em Sombrio nesta quinta-feira (31) — o que o morador precisa saber",[
 ("📍 Seis bairros afetados",["Guarita, São Pedro e São Francisco","Centro, Parque das Avenidas e São Luís"]),
 ("🕒 Normalização até as 15h",["Previsão da Sombrio Saneamento","para esta quinta-feira, 31/12"]),
 ("🚰 Uso consciente",["Evite desperdício até a normalização","Guarde o essencial para a família"]),
 ("☎️ Atendimento 24 horas",["Sombrio Saneamento","0800-048-0820"])],cor="#0369a1")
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
fonte("SOMBRIO2026-09","Sombrio Saneamento — comunicado de manutenção emergencial no abastecimento de água, 31/12/2026",
 "https://www.instagram.com/p/DhnkQozKnda/",slug)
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
 "      </news:publication>\n      <news:publication_date>2026-12-31T14:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>");assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
