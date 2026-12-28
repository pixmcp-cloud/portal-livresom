#!/usr/bin/env python3
"""28/12 17:23 Maikon: Praiao da Cacamba rodada domingo 27/12."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
    w,h=im.size;lw=int(w*0.30);lh=int(logo.height*lw/logo.width)
    lg=logo.resize((lw,lh));pill=Image.new("RGBA",(lw+28,lh+20),(0,0,0,150))
    d=ImageDraw.Draw(pill);d.rounded_rectangle([0,0,lw+27,lh+19],14,fill=(0,0,0,150))
    im.paste(pill,(16,16),pill);im.paste(lg,(30,26),lg);return im
def inteiro_blur(src,W,Hh):
    esc=max(W/src.width,Hh/src.height)
    bg=src.resize((int(src.width*esc)+2,int(src.height*esc)+2)).filter(ImageFilter.GaussianBlur(40))
    bg=bg.crop(((bg.width-W)//2,(bg.height-Hh)//2,(bg.width-W)//2+W,(bg.height-Hh)//2+Hh))
    if src.width/src.height>=W/Hh: fg=src.resize((W,int(W*src.height/src.width)))
    else: fg=src.resize((int(Hh*src.width/src.height),Hh))
    bg.paste(fg,((W-fg.width)//2,(Hh-fg.height)//2));return bg
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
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
    print("tts",nome,x.stdout[:300]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)

slug="arroio-do-silva-praiao-cacamba-rodada-domingo-resultados-proxima-10-janeiro"
capa="praiao-cacamba-jogo-areia-rodada-domingo-20261228-limpo.webp"
og="praiao-cacamba-jogo-areia-rodada-domingo-20261228-og-limpo.jpg"
im=Image.open(ML/"5b/5b57241a3cd2eaf40ff246c845c003f8de7ac25a9d388a1534c490689bea52e3.jpg").convert("RGB")
timbra(inteiro_blur(im,1200,675)).save(BASE/"images"/capa,quality=84)
Image.open(BASE/"images"/capa).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)
print(capa,(BASE/"images"/capa).stat().st_size,og)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "O Praião da Caçamba, em Balneário Arroio do Silva, teve rodada movimentada neste domingo (27), pelo campeonato praiano da Praia da Caçamba — Taça Manoel Mota e Copa Casa do Pintor. Foram quatro jogos: dois pela categoria livre e dois pela categoria veteranos, com 22 gols marcados na tarde.",
 "Na primeira partida, pelos veteranos, o atual campeão Boralá venceu o Cipó City por 4 a 1. Maykon Curió marcou duas vezes, e Biguá e Adriano Réus completaram para o Boralá; o gol do Cipó City foi de Antônio Carlos Coelho. O destaque da partida foi Maykon Curió, do Boralá.",
 "Na segunda partida, pela categoria livre, o Cipó City venceu o Erechim por 3 a 2, com gols de Alexandro Soares da Rosa, Murilo Gomes e Be. Os gols do Erechim foram de Ruan Rosa Laurindo e Maykon Domingos. O destaque foi Alexandro, do Cipó City.",
 "Na terceira partida, também pela categoria livre, o Pinheirinho FC venceu de virada o Colona Preta por 7 a 1, na maior goleada da rodada. Popoca e Wuelinton Hilário de Souza marcaram duas vezes cada, e Alexander Costa, Igor Aires da Silva e Ewerton Araújo completaram; o gol do Colona Preta foi de Ruan Matheus. O destaque da partida foi Popoca, do Pinheirinho.",
 "Fechando a rodada, pelos veteranos, em jogo equilibrado, o Unidos da Santa Luzia, de Criciúma, venceu o Amigos da Barranca por 3 a 2. Oseia Camargo marcou duas vezes e Flávio Silva Júnior uma vez para o Unidos; os gols do Barranca foram de Xande Marcelino e Rodrigo Simão Limas.",
 "A próxima rodada está marcada para o dia 10 de janeiro, com mais quatro jogos — dois pela categoria livre e dois pela veteranos: às 13h45, veteranos, Amigos Santa Luzia x Boralá; às 15h, livre, Hey Pai x Amigos Cleitinho; às 16h, livre, Amigos Will x Garrincha; e às 17h, veteranos, Amigos Bereta x Amigos da Barranca. Os jogos são no Praião da Caçamba, em Balneário Arroio do Silva.",
 "O campeonato tem realização e organização da Maciel Esportes, patrocínio oficial do Feirão dos Calçados e da Casa do Pintor, e apoio de Vereador Samuca, Auto Mecânica Mezzari, Isaac Refrigeração, Sangão Redes, Arabrindes, Q Mexe Sorvetes, Caverá Park, Exa Internet, Boteco do Kaio Hot Dog, Quintal Açaí, Gravatec, Irmãos Francisco, Máster Jet Objetiva e Vanio Pinturas.",
 "Redação Portal LivreSom, com informações da organização do campeonato praiano da Praia da Caçamba. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-28","hora":"17:23",
 "imagem":capa,"img_w":1200,"img_h":675,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Esporte · Balneário Arroio do Silva · 28/12, 17:23","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Praião da Caçamba: Boralá, Cipó City, Pinheirinho e Unidos da Santa Luzia vencem na rodada de domingo",
 "subtitulo":"Campeonato praiano da Praia da Caçamba, Taça Manoel Mota e Copa Casa do Pintor, teve quatro jogos e 22 gols neste domingo (27); próxima rodada é dia 10 de janeiro",
 "resumo":"Rodada de domingo (27) do Praião da Caçamba: Boralá 4x1 Cipó City e Unidos da Santa Luzia 3x2 Amigos da Barranca nos veteranos; Cipó City 3x2 Erechim e Pinheirinho 7x1 Colona Preta no livre. Próxima rodada dia 10/01",
 "cidade":"Balneário Arroio do Silva","cidade_key":"arroio-do-silva","cidades_keys":["arroio-do-silva"],
 "categoria":"Esporte","categoria_key":"esporte",
 "imagem_credito":"Disputa de bola em jogo do campeonato praiano da Praia da Caçamba, em Balneário Arroio do Silva. Foto: divulgação da organização",
 "img_alt":"Dois jogadores disputando a bola na areia do Praião da Caçamba, um de uniforme verde e preto e outro de azul, com rede e torcida ao fundo",
 "fonte_nome":"Organização do campeonato praiano da Praia da Caçamba (Maciel Esportes), 28/12/2026",
 "fontes":[{"titulo":"Maciel Esportes — rodada de domingo (27/12) do campeonato praiano da Praia da Caçamba e próxima rodada em 10/01/2027","slug_curto":"CACAMBA2026-01"}],
 "corpo":corpo}
audio(art["audio"],
 "Praião da Caçamba: Boralá, Cipó City, Pinheirinho e Unidos da Santa Luzia vencem na rodada de domingo. "
 "O campeonato praiano da Praia da Caçamba, Taça Manoel Mota e Copa Casa do Pintor, teve quatro jogos neste domingo, dia vinte e sete, em Balneário Arroio do Silva, com vinte e dois gols. "
 "Nos veteranos, o atual campeão Boralá venceu o Cipó City por quatro a um, com dois gols de Maykon Curió, destaque da partida, e gols de Biguá e Adriano Réus; Antônio Carlos Coelho descontou. "
 "No livre, o Cipó City venceu o Erechim por três a dois, com gols de Alexandro Soares da Rosa, destaque do jogo, Murilo Gomes e Be; Ruan Rosa Laurindo e Maykon Domingos marcaram para o Erechim. "
 "Também no livre, o Pinheirinho venceu de virada o Colona Preta por sete a um: dois gols de Popoca, destaque da partida, dois de Wuelinton Hilário de Souza, e gols de Alexander Costa, Igor Aires da Silva e Ewerton Araújo; Ruan Matheus fez o gol do Colona Preta. "
 "Fechando a rodada, nos veteranos, o Unidos da Santa Luzia, de Criciúma, venceu o Amigos da Barranca por três a dois, com dois gols de Oseia Camargo e um de Flávio Silva Júnior; Xande Marcelino e Rodrigo Simão Limas marcaram para o Barranca. "
 "A próxima rodada é dia dez de janeiro, a partir das treze e quarenta e cinco, no Praião da Caçamba. "
 "Redação Portal LivreSom, com informações da organização do campeonato. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_13210_pt_br")
dados.insert(1,art)
bloco=cards("⚽ Resultados de domingo (27) — Praião da Caçamba",[
 ("Boralá 4 x 1 Cipó City",["Veteranos","Gols: Maykon Curió (2), Biguá e Adriano Réus; Antônio Carlos Coelho","⭐ Destaque: Maykon Curió (Boralá)"]),
 ("Cipó City 3 x 2 Erechim",["Categoria livre","Gols: Alexandro Soares da Rosa, Murilo Gomes e Be; Ruan Rosa Laurindo e Maykon Domingos","⭐ Destaque: Alexandro (Cipó City)"]),
 ("Pinheirinho FC 7 x 1 Colona Preta",["Categoria livre — vitória de virada","Gols: Popoca (2), Wuelinton Hilário de Souza (2), Alexander Costa, Igor Aires da Silva e Ewerton Araújo; Ruan Matheus","⭐ Destaque: Popoca (Pinheirinho)"]),
 ("Unidos da Santa Luzia 3 x 2 Amigos da Barranca",["Veteranos — Unidos é de Criciúma","Gols: Oseia Camargo (2) e Flávio Silva Júnior; Xande Marcelino e Rodrigo Simão Limas"]),
])+cards("📅 Próxima rodada — domingo, 10 de janeiro, Praião da Caçamba",[
 ("13h45 — Veteranos",["Amigos Santa Luzia x Boralá"]),
 ("15h — Livre",["Hey Pai x Amigos Cleitinho"]),
 ("16h — Livre",["Amigos Will x Garrincha"]),
 ("17h — Veteranos",["Amigos Bereta x Amigos da Barranca"]),
])
pagina=gp.render_artigo(art,dados)
ancora="<p>O Praião da Caçamba"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "CACAMBA2026-01" in pagina and "Pinheirinho" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug],"catalogo",len(dados))

# sitemaps
agora=datetime(2026,12,28,17,23,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8")
sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-28T17:23:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>");assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
limite=agora-timedelta(hours=48)
blocos=re.findall(r"  <url>.*?\n  </url>\n",sn,re.S)
vistos,manter,removidos=set(),[],[]
for b in blocos:
    loc=re.search(r"<loc>([^<]+)</loc>",b).group(1)
    dt=datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>",b).group(1))
    if loc in vistos or dt<limite or dt>agora+timedelta(minutes=10):
        removidos.append(loc);continue
    vistos.add(loc);manter.append(b)
cab=sn[:sn.find("  <url>")]
(BASE/"sitemap-news.xml").write_text(cab+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
print("sitemap-news manter",len(manter),"removidos",len(removidos))
