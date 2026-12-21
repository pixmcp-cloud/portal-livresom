#!/usr/bin/env python3
"""Matéria Jorge Pimentel (feed, Política, Balneário Gaivota): Jussara Mattos eleita presidente da Câmara, biênio 2027/2028, 21/12/2026."""
import html as H, importlib.util, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageFilter
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
sys.path.insert(0, str(BASE / "tools"))
from portal_player_noticia import compact_news_player
VOZ = "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"  # Irked Stewpot, Política
SLUG = "balneario-gaivota-jussara-mattos-presidente-camara-bienio-2027-2028"
HORA = "20:05"
HOME = Path.home()
FOTOS = [
 (str(HOME/"workspace/user/media_library/image/b4/b49f405db4e42150d107d6dcb09a937a5a776bc45514ebb2fad5b397a9735a54.jpg"),
  "Jussara da Silva Mattos falando na mesa da Câmara de Vereadores de Balneário Gaivota, com as bandeiras ao fundo"),
 (str(HOME/"workspace/user/media_library/image/3d/3d8bf46d4f2e29c433d35b8d0b6ce3092d485e770e3919f393603100ea5c3269.jpg"),
  "Jussara da Silva Mattos durante a sessão da Câmara de Balneário Gaivota"),
]
VIDEO_SRC = HOME/"workspace/user/media_library/video/0a/0a05b055d822eb75a5fc07f97dcaf26c415839b63e3f92e27e06128520af7c35.mp4"
VIDEO_NOME = f"{SLUG}-20261221.mp4"
POSTER_NOME = f"{SLUG}-poster-20261221.jpg"

def salvar_webp(img, dst, teto=120_000):
    for q in (84,78,72,66,60,54,48):
        img.save(dst,"WEBP",quality=q,method=6)
        if dst.stat().st_size<=teto: break
    print(dst.name, img.size, dst.stat().st_size)
def enquadrar(src,w,h):
    # fundo desfocado + foto inteira na proporção original (nunca esticar, nunca cortar cabeça)
    bg=src.resize((w,h)).filter(ImageFilter.GaussianBlur(30))
    arte=src.copy(); arte.thumbnail((w,h),Image.LANCZOS)
    bg.paste(arte,((w-arte.width)//2,(h-arte.height)//2)); return bg

nomes=[]
for i,(path,alt) in enumerate(FOTOS):
    src=Image.open(path).convert("RGB")
    nome=f"{SLUG}-20261221-{i+1}.webp"
    salvar_webp(enquadrar(src,1200,800), BASE/"images"/nome); nomes.append(nome)
og=f"{SLUG}-og-20261221.jpg"
arte=enquadrar(Image.open(FOTOS[0][0]).convert("RGB"),1200,630)
for q in (86,80,74,68,62):
    arte.save(BASE/"images"/og,"JPEG",quality=q)
    if (BASE/"images"/og).stat().st_size<=200_000: break
print("og",og,(BASE/"images"/og).stat().st_size)

# vídeo da sessão: metadados limpos, poster de frame
vdst = BASE/"video"/VIDEO_NOME
if not vdst.exists():
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(VIDEO_SRC),"-map_metadata","-1",
                    "-c:v","libx264","-crf","23","-preset","medium","-c:a","aac","-b:a","96k",
                    "-movflags","+faststart",str(vdst)],check=True)
print("video",VIDEO_NOME,vdst.stat().st_size)
subprocess.run(["ffmpeg","-y","-v","error","-ss","7","-i",str(vdst),"-frames:v","1",
                "-q:v","3",str(BASE/"images"/POSTER_NOME)],check=True)
print("poster",POSTER_NOME,(BASE/"images"/POSTER_NOME).stat().st_size)

CORPO=[
 "A vereadora Jussara da Silva Mattos (MDB) foi eleita presidente da Câmara de Vereadores de Balneário Gaivota para o biênio 2027/2028. A eleição aconteceu nesta segunda-feira (21), na última sessão ordinária de 2026, e foi decidida por 6 votos a 5 contra o vereador Josimar Borges (PSDB).",
 "A nova Mesa Diretora da Câmara ficou assim: vice-presidente, o vereador Jailson Rabello Trajano (PL), o ITA; 1º secretário, o vereador Márcio Silva Batista (PP); e 2º secretário, o vereador Moacir Coelho Guimarães (PSD). A mesa eleita comanda o Legislativo municipal no biênio 2027/2028, dentro da legislatura 2025/2028.",
 "Jussara é a terceira mulher a presidir a Câmara de Balneário Gaivota. Antes dela, foram presidentes Jucilei de Almeida Rios Burin, no biênio 1997/1998, e Maria Aparecida Colombo, in memoriam, no biênio 2009/2010.",
 "A última sessão ordinária de 2026 também aprovou o projeto do Executivo que trata do Orçamento do município para 2027, fixado em R$ 147 milhões. O prefeito Kekinha e o vice-prefeito Jonatã Coelho participaram da sessão.",
 "Por Jorge Pimentel — Portal LivreSom. Imagens da sessão da Câmara de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
]
CARDS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>'
 '<h2 class="pl-servico-titulo">🗳️ Resultado da eleição da Mesa</h2><div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🏛️ Presidente</b><span>Jussara da Silva Mattos (MDB) — eleita por 6 votos a 5</span></div>'
 '<div class="pl-servico-card"><b>🗳️ Disputa</b><span>Josimar Borges (PSDB) recebeu 5 votos na eleição da presidência</span></div>'
 '<div class="pl-servico-card"><b>👤 Vice-presidente</b><span>Jailson Rabello Trajano (PL), o ITA</span></div>'
 '<div class="pl-servico-card"><b>✍️ 1º secretário</b><span>Márcio Silva Batista (PP)</span></div>'
 '<div class="pl-servico-card"><b>✍️ 2º secretário</b><span>Moacir Coelho Guimarães (PSD)</span></div>'
 '<div class="pl-servico-card"><b>📅 Biênio</b><span>Mesa Diretora para 2027/2028, na legislatura 2025/2028</span></div>'
 '</div>'
 '<h2 class="pl-servico-titulo">💰 Orçamento e história</h2><div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>R$ 147 milhões</b><span>Orçamento de Balneário Gaivota para 2027, aprovado na mesma sessão</span></div>'
 '<div class="pl-servico-card"><b>👩 3ª mulher presidente</b><span>Antes de Jussara: Jucilei de Almeida Rios Burin (1997/1998) e Maria Aparecida Colombo, in memoriam (2009/2010)</span></div>'
 '</div>')

def audio(titulo,corpo):
    mp3=BASE/"audios"/(SLUG+".mp3")
    if mp3.exists(): print("audio existe"); return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    texto=titulo+". "+" ".join(corpo)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",VOZ],input=texto,capture_output=True,text=True,timeout=900)
    print("tts",x.stdout[:300]); assert x.returncode==0 and bruto.exists(),(x.returncode,x.stderr[:400])
    assert VOZ in x.stdout,"voz diferente da oficial de Política"
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400]; bruto.unlink(); print("audio",mp3.name,mp3.stat().st_size)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert SLUG not in {d["slug"] for d in dados}
assert not any("jussara" in d["slug"] for d in dados),"duplicidade"
art={"slug":SLUG,
 "titulo":"Jussara Mattos é eleita presidente da Câmara de Balneário Gaivota por 6 votos a 5 para o biênio 2027/2028",
 "subtitulo":"Vereadora do MDB venceu Josimar Borges (PSDB) na última sessão ordinária de 2026, que também aprovou o Orçamento de 2027, de R$ 147 milhões",
 "resumo":"Jussara da Silva Mattos (MDB) foi eleita presidente da Câmara de Balneário Gaivota para o biênio 2027/2028, por 6 votos a 5",
 "cidade":"Balneário Gaivota","cidade_key":"gaivota","cidades_keys":["gaivota"],
 "categoria":"Política","categoria_key":"politica","data":"2026-12-21","hora":HORA,
 "imagem":nomes[0],"img_w":1200,"img_h":800,
 "imagem_credito":"Jussara da Silva Mattos na sessão da Câmara de Balneário Gaivota. Foto: Câmara de Vereadores de Balneário Gaivota/divulgação",
 "imagem_tipo":"foto","img_alt":FOTOS[0][1],
 "fonte_nome":"Câmara de Vereadores de Balneário Gaivota","fonte_url":"","destaque":False,"secao":"grid",
 "ordem":max(d.get("ordem",0) for d in dados)+1,
 "label":f"Política · Balneário Gaivota · 21/12, {HORA}","data_cat":"","data_city":"",
 "autor":"Jorge Pimentel","autor_url":"/pimentel.html",
 "autor_foto":"/jorge-pimentel-colunista-20261215-480.webp",
 "audio":SLUG+".mp3","corpo":CORPO}
audio(art["titulo"],CORPO)
dados=[dados[0],art]+dados[1:]
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("noticias.json",len(dados),[d["slug"] for d in dados[:3]],"ordem",art["ordem"])
pagina=gp.render_artigo(art,dados)
pagina=compact_news_player(pagina)
assert "portal-player-editorial" in pagina,"player compacto ausente"
assert pagina.count('name="portal:audio"')==1
assert "Jorge Pimentel" in pagina and "autor-miniatura" in pagina
assert "Luiz" not in pagina and "Luis" not in pagina
marcador="A nova Mesa Diretora"
assert marcador in pagina
pagina=pagina.replace(f"<p>{marcador}",CARDS+f"<p>{marcador}",1)
video_html=(f'<figure class="artigo-video" style="max-width:420px;margin:18px auto">'
 f'<video controls playsinline preload="metadata" poster="../images/{POSTER_NOME}" style="width:100%;border-radius:16px">'
 f'<source src="../video/{VIDEO_NOME}" type="video/mp4"></video>'
 f'<figcaption>Jussara da Silva Mattos durante a sessão desta segunda-feira (21) na Câmara de Balneário Gaivota. Vídeo: Câmara de Vereadores de Balneário Gaivota/divulgação</figcaption></figure>')
fig=(f'<figure class="artigo-foto"><img src="../images/{nomes[1]}" alt="{H.escape(FOTOS[1][1])}" loading="lazy">'
     f'<figcaption>{H.escape(FOTOS[1][1])}. Foto: Câmara de Vereadores de Balneário Gaivota/divulgação</figcaption></figure>')
assinatura="<p>Por Jorge Pimentel"; assert assinatura in pagina
pagina=pagina.replace(assinatura,video_html+fig+assinatura,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{nomes[0]}",f"https://portal.livresom.com/images/{og}")
(BASE/"noticias"/f"{SLUG}.html").write_text(pagina,encoding="utf-8")
print("pagina",len(pagina),"cards",pagina.count("pl-servico-card"))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{SLUG}.html"; assert u not in sm and u not in sn
sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-21</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n"f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n      </news:publication>\n      <news:publication_date>2026-12-21T"+HORA+":00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n      <news:keywords>Balneário Gaivota, Política</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>"); assert idx>0; sn=sn[:idx]+entrada+sn[idx:]
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8"); (BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
