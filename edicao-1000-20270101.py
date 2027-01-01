#!/usr/bin/env python3
"""Edição 10h 01/01/2027 — executa o coletor 09:21, item 1094 (Garota Arroio).
Sem revarrer (decisão Maikon 28/12)."""
import html as H, importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#7c2d12);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista):
    return CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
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
VOZ="avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais categorias)
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados)==670,len(dados)
ordem_max=max(d.get("ordem",0) for d in dados)

slug="garota-arroio-2027-inscricoes-abertas-balneario-arroio-silva-15-janeiro"
assert slug not in {d["slug"] for d in dados}
capa=slug+"-20270101.webp"; og=slug+"-20270101-og.jpg"
raw=BASE/"images/media-generation-foto-jornal-stica-realista-hor-0-97e0335f-a18d-43e6-a032-0e5c4156b201.webp"
im=Image.open(raw).convert("RGB"); assert im.size==(1200,800),im.size
for q in (72,64,56,48):
    im.save(BASE/"images"/capa,quality=q)
    if (BASE/"images"/capa).stat().st_size<=120000: break
im.crop((0,85,1200,715)).save(BASE/"images"/og,quality=82)
print(capa,(BASE/"images"/capa).stat().st_size,og,(BASE/"images"/og).stat().st_size)

corpo=[
 "⏳ Validade deste serviço: inscrições de sexta-feira, 01/01/2027, até sexta-feira, 15/01/2027, no Centro de Apoio ao Turista (CAT) de Balneário Arroio do Silva; concurso no sábado, 23/01/2027, às 19h, no palco central (Prefeitura de Balneário Arroio do Silva). Depois dessas datas, considere encerrado e confira a atualização mais recente.",
 "Estão abertas as inscrições para o concurso Garota Arroio 2027, em Balneário Arroio do Silva. O anúncio foi feito pela Prefeitura nesta sexta-feira (1º), primeiro dia do ano, como parte da programação da temporada de verão do município.",
 "Quem pode participar: moradoras de Balneário Arroio do Silva com idade entre 18 e 30 anos. Onde se inscrever: no Centro de Apoio ao Turista, o CAT. Quando: de 1º a 15 de janeiro. O concurso será realizado no dia 23 de janeiro, às 19h, no palco central. Para mais informações, a Prefeitura divulga o WhatsApp (48) 99637-0097.",
 "O Garota Arroio integra o calendário de verão do município, que segue com atrações na orla e na praça central ao longo de janeiro, depois da Festa da Virada que movimentou a cidade na chegada de 2027. O Portal LivreSom atualizará esta matéria com o resultado do concurso no dia 23 de janeiro.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom."]
art={"slug":slug,"data":"2027-01-01","hora":"10:00","imagem":capa,"img_w":1200,"img_h":800,
 "imagem_tipo":"foto","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Eventos · Balneário Arroio do Silva · 01/01, 10:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug+".mp3",
 "titulo":"Garota Arroio 2027: inscrições abertas em Balneário Arroio do Silva até 15 de janeiro",
 "subtitulo":"Concurso voltado a moradoras de 18 a 30 anos recebe inscrições no CAT até o dia 15; escolha será no dia 23 de janeiro, às 19h, no palco central, segundo a Prefeitura",
 "resumo":"Garota Arroio 2027: inscrições abertas em Balneário Arroio do Silva de 1º a 15 de janeiro no CAT, para moradoras de 18 a 30 anos; concurso dia 23, às 19h, no palco central",
 "cidade":"Balneário Arroio do Silva","cidade_key":"arroio-do-silva","categoria":"Eventos","categoria_key":"eventos",
 "imagem_credito":"Imagem ilustrativa",
 "img_alt":"Palco central de verão com passarela vazia ao entardecer, coqueiros e mar ao fundo, em imagem ilustrativa do concurso Garota Arroio 2027",
 "fonte_nome":"Prefeitura de Balneário Arroio do Silva",
 "fontes":[{"titulo":"Prefeitura de Balneário Arroio do Silva — inscrições abertas para o concurso Garota Arroio, de 1º a 15 de janeiro no CAT, concurso dia 23 de janeiro às 19h no palco central, 01/01/2027","slug_curto":"GAROTAARROIO2027-01"}],
 "corpo":corpo}
audio(art["audio"],
 "Garota Arroio dois mil e vinte e sete: inscrições abertas em Balneário Arroio do Silva até quinze de janeiro. "
 "O anúncio foi feito pela Prefeitura nesta sexta-feira, primeiro de janeiro, como parte da programação da temporada de verão do município. "
 "Podem participar moradoras de Balneário Arroio do Silva com idade entre dezoito e trinta anos. As inscrições vão de primeiro a quinze de janeiro, no Centro de Apoio ao Turista, o CAT. "
 "O concurso será realizado no dia vinte e três de janeiro, às sete horas da noite, no palco central. Para mais informações, a Prefeitura divulga o WhatsApp: quatro oito, nove nove seis três sete, zero zero nove sete. "
 "O Portal LivreSom atualizará esta matéria com o resultado do concurso no dia vinte e três de janeiro. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",VOZ)
bloco=cards("👑 Garota Arroio 2027 — serviço completo",[
 ("📝 Inscrições",["De 1º a 15 de janeiro de 2027","No Centro de Apoio ao Turista (CAT)"]),
 ("👩 Quem pode",["Moradoras de Balneário Arroio do Silva","Idade entre 18 e 30 anos"]),
 ("🎤 O concurso",["Sábado, 23 de janeiro, às 19h","No palco central, na temporada de verão"]),
 ("📲 Informações",["WhatsApp (48) 99637-0097","Divulgado pela Prefeitura"])])

dados.insert(1,art)
pagina=gp.render_artigo(art,dados)
ancora="<p>"+art["corpo"][0][:40]; assert ancora in pagina,ancora
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",f"https://portal.livresom.com/images/{og}")
pagina=re.sub(r'(<meta property="og:image:height" content=")\d+(">)',r'\g<1>630\g<2>',pagina)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),"alpha1",dados[0]["slug"],"nova2",dados[1]["slug"])
fonte("GAROTAARROIO2027-01","Prefeitura de Balneário Arroio do Silva — inscrições abertas para o concurso Garota Arroio, de 1º a 15 de janeiro no CAT, concurso dia 23 de janeiro às 19h no palco central, 01/01/2027",
 "https://www.instagram.com/p/DhpwICsTS8x/",slug)
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
ha[slug]={"seconds":dur(BASE/"audios"/art["audio"]),"src":f"/audios/{art['audio']}"}
print("home-audio",slug,ha[slug])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2027-01-01</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2027-01-01T10:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>"); assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
print("OK edicao 10h 01/01/2027")
