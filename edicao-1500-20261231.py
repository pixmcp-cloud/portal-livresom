#!/usr/bin/env python3
"""Edição 15h 31/12/2026 — executa o coletor 14:21, sem revarrer.
1066 Arroio do Silva vias interditadas 17h: publicar serviço (fonte primária
Prefeitura/DEMUT conferida). 1065 CBMSC, 1067 SAER e 1068 perfil falso:
apurar, sem fonte primária nesta hora. Água Sombrio: sem confirmação nova."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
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
assert len(dados) in (663,664),len(dados)
ordem_max=max(d.get("ordem",0) for d in dados)
slug="balneario-arroio-silva-vias-centro-interditadas-17h-reveillon-31-dezembro"
dados=[d for d in dados if d["slug"]!=slug]

orig=Path.home()/"workspace/imagine_media/media-generation-foto-jornal-stica-foto-realist-0-b7942ab1-6535-4b78-84c5-9115c7b1ad58.webp"
im=Image.open(orig).convert("RGB").resize((1200,675))
capa=slug+"-20261231.webp"; og=slug+"-20261231-og.jpg"
im.save(BASE/"images"/capa,quality=42,method=6)
im.crop((0,22,1200,652)).save(BASE/"images"/og,quality=85)
print(capa,(BASE/"images"/capa).stat().st_size,og,(BASE/"images"/og).stat().st_size)

corpo=[
 "⏳ Validade deste alerta: interdição temporária de vias da região central de Balneário Arroio do Silva a partir das 17h desta quinta-feira, 31/12/2026, para as comemorações da Virada de Ano (Prefeitura/DEMUT). A Prefeitura não informou horário de liberação; depois das festividades, considere encerrado e confira a atualização mais recente.",
 "Quem vai passar a virada em Balneário Arroio do Silva precisa se programar: algumas vias da região central do município estarão temporariamente interditadas a partir das 17h desta quinta-feira (31), por causa das comemorações da Virada de Ano. O aviso foi divulgado pela Prefeitura, pelo DEMUT, órgão municipal de trânsito.",
 "Segundo a Prefeitura, os bloqueios são necessários para garantir a segurança do grande público que vai participar das festividades do Réveillon na área central. O comunicado não nomeou quais vias serão fechadas nem informou o horário de liberação do trânsito.",
 "A orientação do DEMUT para os motoristas é sair com antecedência, utilizar rotas alternativas e respeitar as orientações das equipes no local. Quem mora ou vai se hospedar na região central deve considerar o fechamento já no fim da tarde, antes do movimento maior da noite da virada.",
 "O Portal LivreSom atualizará esta matéria se a Prefeitura divulgar a lista das vias interditadas e o horário de liberação. A programação completa do Réveillon de Balneário Arroio do Silva já foi publicada pelo Portal.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva e do DEMUT. Narração: repórter do Portal LivreSom."]
art={"slug":slug,"data":"2026-12-31","hora":"15:00","imagem":capa,"img_w":1200,"img_h":675,
 "imagem_tipo":"ilustrativa","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Trânsito · Balneário Arroio do Silva · 31/12, 15:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug+".mp3",
 "titulo":"Balneário Arroio do Silva: vias do Centro serão interditadas a partir das 17h desta quinta (31) para o Réveillon",
 "subtitulo":"Bloqueios temporários na região central são para a segurança do público das festividades da Virada de Ano, segundo a Prefeitura e o DEMUT; motoristas devem sair com antecedência e usar rotas alternativas",
 "resumo":"Vias da região central de Balneário Arroio do Silva serão temporariamente interditadas a partir das 17h desta quinta-feira (31) para as comemorações da Virada de Ano, segundo a Prefeitura e o DEMUT, que pedem antecedência e rotas alternativas aos motoristas",
 "cidade":"Balneário Arroio do Silva","cidade_key":"arroio-do-silva","cidades_keys":[],"categoria":"Trânsito","categoria_key":"transito",
 "imagem_credito":"Imagem ilustrativa",
 "img_alt":"Rua litorânea interditada com cones laranja e cavaletes no fim da tarde, com pedestres e palco de festa ao fundo, em imagem ilustrativa",
 "fonte_nome":"Prefeitura de Balneário Arroio do Silva/DEMUT, 31/12/2026",
 "fontes":[{"titulo":"Prefeitura de Balneário Arroio do Silva/DEMUT — interdição temporária de vias da região central a partir das 17h de 31/12/2026","slug_curto":"ARROIOREVEILLON2026-02"}],
 "corpo":corpo}
audio(art["audio"],
 "Balneário Arroio do Silva. Vias do Centro serão interditadas a partir das dezessete horas desta quinta-feira, trinta e um de dezembro, para o Réveillon. "
 "Algumas vias da região central do município estarão temporariamente interditadas por causa das comemorações da Virada de Ano. O aviso foi divulgado pela Prefeitura, pelo DEMUT, órgão municipal de trânsito. "
 "Segundo a Prefeitura, os bloqueios são necessários para garantir a segurança do grande público das festividades. O comunicado não nomeou quais vias serão fechadas nem informou o horário de liberação. "
 "A orientação para os motoristas é sair com antecedência, utilizar rotas alternativas e respeitar as orientações das equipes no local. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva e do DEMUT. Narração: repórter do Portal LivreSom.",
 "avocado_v2:melody")
bloco=cards("🚧 Trânsito no Arroio do Silva nesta quinta-feira (31) — o que o motorista precisa saber",[
 ("🕔 A partir das 17h",["Interdição temporária de vias","da região central, nesta quinta (31)"]),
 ("🎆 Motivo: Virada de Ano",["Segurança do grande público","das festividades do Réveillon"]),
 ("🛣️ Rotas alternativas",["Saia com antecedência","e respeite as orientações no local"]),
 ("ℹ️ Sem lista de vias",["A Prefeitura não nomeou as ruas","nem o horário de liberação"])],cor="#b45309")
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
fonte("ARROIOREVEILLON2026-02","Prefeitura de Balneário Arroio do Silva/DEMUT — interdição temporária de vias da região central a partir das 17h de 31/12/2026",
 "https://www.instagram.com/p/DhnseodNmhG/",slug)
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
 "      </news:publication>\n      <news:publication_date>2026-12-31T15:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>");assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
# poda sitemap-news: só últimas 48h, sem duplicatas/futuras
agora=datetime(2026,12,31,15,0,tzinfo=timezone(timedelta(hours=-3)))
limite=agora-timedelta(hours=48)
blocos=re.findall(r"  <url>.*?</url>\n",sn,re.S)
vistos=set();manter=[];removidas=0
for b in blocos:
    loc=re.search(r"<loc>(.*?)</loc>",b).group(1)
    dtm=re.search(r"<news:publication_date>(.*?)</news:publication_date>",b)
    dt=datetime.fromisoformat(dtm.group(1)) if dtm else None
    if loc in vistos or (dt and (dt<=limite or dt>agora+timedelta(minutes=10))):
        removidas+=1;continue
    vistos.add(loc);manter.append(b)
cab=sn[:sn.find("  <url>")]
sn=cab+"".join(manter)+"</urlset>\n"
print("sitemap-news mantidas",len(manter),"removidas",removidas)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
