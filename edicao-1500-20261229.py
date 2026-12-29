#!/usr/bin/env python3
"""29/12 15h edicao executa coletor: itens 975, 976 e 977."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
    w,h=im.size;lw=int(w*0.26);lh=int(logo.height*lw/logo.width)
    lg=logo.resize((lw,lh));pill=Image.new("RGBA",(lw+28,lh+20),(0,0,0,150))
    d=ImageDraw.Draw(pill);d.rounded_rectangle([0,0,lw+27,lh+19],14,fill=(0,0,0,150))
    im.paste(pill,(16,16),pill);im.paste(lg,(30,26),lg);return im
def inteiro_blur(src,W,Hh):
    esc=max(W/src.width,Hh/src.height)
    bg=src.resize((int(src.width*esc)+2,int(src.height*esc)+2)).filter(ImageFilter.GaussianBlur(40))
    bg=bg.crop(((bg.width-W)//2,(bg.height-Hh)//2,(bg.width-W)//2+W,(bg.height-Hh)//2+Hh))
    fg=src.resize((W,int(W*src.height/src.width))) if src.width/src.height>=W/Hh else src.resize((int(Hh*src.width/src.height),Hh))
    bg.paste(fg,((W-fg.width)//2,(Hh-fg.height)//2));return bg
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#7f1d1d,#b91c1c);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(127,29,29,.25)}'
'.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#fde68a;margin-bottom:6px}'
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
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
def capa_og(src_path,capa,og):
    im=Image.open(src_path).convert("RGB")
    for q in (82,74,66,58,50):
        timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=q)
        if (BASE/"images"/capa).stat().st_size<=120000: break
    print(capa,(BASE/"images"/capa).stat().st_size)
    timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=82)
    print(og,(BASE/"images"/og).stat().st_size)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max=max(d.get("ordem",0) for d in dados)
IMG=Path.home()/"workspace/imagine_media"
exec(open(BASE/"artigos-1500-20261229-dados.py").read())

arts=[]
for i,a in enumerate(ARTS):
    capa_og(IMG/a["raw"],a["capa"],a["og"])
    art={
     "slug":a["slug"],"data":"2026-12-29","hora":"15:00",
     "imagem":a["capa"],"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
     "destaque":False,"secao":"grid","ordem":ordem_max+3-i,
     "label":a["label"],"data_cat":"","data_city":"",
     "autor":"Maikon Cristian","autor_url":"/","autor_foto":"",
     "audio":a["slug"]+".mp3",
     "titulo":a["titulo"],"subtitulo":a["subtitulo"],"resumo":a["resumo"],
     "cidade":a["cidade"],"cidade_key":a["cidade_key"],"cidades_keys":[a["cidade_key"]],
     "categoria":a["categoria"],"categoria_key":a["categoria_key"],
     "imagem_credito":a["credito"],"img_alt":a["alt"],
     "fonte_nome":a["fonte_nome"],"fontes":a["fontes"],"corpo":a["corpo"]}
    assert art["slug"] not in {d["slug"] for d in dados}, art["slug"]
    audio(art["audio"],a["tts"],a["voz"])
    arts.append((art,a))

for i,(art,a) in enumerate(arts):
    dados.insert(1+i,art)
for art,a in arts:
    pagina=gp.render_artigo(art,dados)
    ancora="<p>"+art["corpo"][0][:40]
    assert ancora in pagina, ancora
    pagina=pagina.replace(ancora,cards(a["cards_titulo"],a["cards"])+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",f"https://portal.livresom.com/images/{a['og']}")
    pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
        assert marca not in pagina,marca
    assert pagina.count('name="portal:audio"')==1
    for f in art["fontes"]: assert f["slug_curto"] in pagina
    (BASE/"noticias"/f"{art['slug']}.html").write_text(pagina,encoding="utf-8")
    print("pagina",art["slug"],len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for art,a in arts:
    mp3=BASE/"audios"/art["audio"]
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
    ha[art["slug"]]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
    vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
    print("home-audio",art["slug"],ha[art["slug"]],[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),dados[0]["slug"])
for art,a in arts:
    for f in art["fontes"]:
        r=subprocess.run(["python3","tools/fonte_curta.py","registrar",f["slug_curto"],f["titulo"],a["fonte_url"],art["slug"]],cwd=BASE,capture_output=True,text=True)
        print("fonte",f["slug_curto"],r.stdout,r.stderr);assert r.returncode==0
agora=datetime(2026,12,29,15,0,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for art,a in reversed(arts):
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-29T15:00:00-03:00</news:publication_date>\n"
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
