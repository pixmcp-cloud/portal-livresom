#!/usr/bin/env python3
"""Matéria Jorge Pimentel (feed, Polícia, Balneário Gaivota): furto/vandalismo máquinas Caminhos do Mar, domingo 20/12/2026."""
import html as H, importlib.util, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageFilter
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
sys.path.insert(0, str(BASE / "tools"))
from portal_player_noticia import compact_news_player
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong, Polícia
SLUG = "balneario-gaivota-furto-baterias-vandalismo-maquinas-caminhos-do-mar"
HORA = "15:20"
FOTOS = [
 ("/tmp/fotos-cm/rolo.jpg", "Rolo compactador da Fabrann Construções na pavimentação asfáltica em Balneário Gaivota"),
 ("/tmp/fotos-cm/caminhos.jpg", "Motoniveladora trabalhando na Rodovia Caminhos do Mar, em Balneário Gaivota"),
]
def salvar_webp(img, dst, teto=120_000):
    for q in (84,78,72,66,60,54,48):
        img.save(dst,"WEBP",quality=q,method=6)
        if dst.stat().st_size<=teto: break
    print(dst.name, img.size, dst.stat().st_size)
def enquadrar(src,w,h):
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

CORPO=[
 "As máquinas da obra de pavimentação da Rodovia Caminhos do Mar, no lado Sul de Balneário Gaivota, foram alvo de furto e vandalismo na tarde do último domingo (20), no trecho entre os bairros Guarajuba e Onda Azul.",
 "A empresa responsável pelos trabalhos, a Fabrann Construções, registrou boletim de ocorrência relatando o furto de baterias de máquinas e tratores e atos de vandalismo contra o maquinário usado na obra.",
 "Segundo o diretor-proprietário da empresa, o local conta com vigilância durante o período noturno, mas a ação criminosa aconteceu justamente durante o dia, à luz do dia.",
 "“É lamentável esse vandalismo praticado à luz do dia, no último domingo. O trabalho vem sendo feito com muita dedicação porque essa obra é o sonho de toda a nossa população”, lamentou o proprietário da Fabrann Construções, ao falar dos prejuízos causados a uma obra tão aguardada pela comunidade.",
 "O caso foi formalizado junto às autoridades competentes por meio do boletim de ocorrência, para investigação e responsabilização dos envolvidos. Até a publicação desta matéria, não havia informação sobre suspeitos identificados ou sobre a recuperação das baterias furtadas.",
 "A Rodovia Caminhos do Mar é uma obra do Governo do Estado de Santa Catarina em parceria com os municípios, ligando Passo de Torres a Laguna. Em Balneário Gaivota, os trabalhos seguem nos dois sentidos: no lado Sul, na fase de imprimação para asfaltar o trecho entre a 5ª e a 7ª Avenida, e no sentido Norte, com a retomada dos 9 quilômetros até a Lagoinha, segundo a Prefeitura.",
 "Quem tiver informações sobre o furto pode denunciar de forma anônima pelo Disque-Denúncia 181, da Polícia Civil de Santa Catarina. Em caso de emergência ou crime em andamento, o telefone da Polícia Militar é o 190.",
 "Por Jorge Pimentel — Portal LivreSom, com informações da Fabrann Construções e da Prefeitura de Balneário Gaivota. Fotos: Prefeitura de Balneário Gaivota/arquivo. Narração: repórter do Portal LivreSom.",
]
CARDS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#7a0c0c,#4a0606);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(74,6,6,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>'
 '<h2 class="pl-servico-titulo">🚨 O que se sabe do caso</h2><div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🔋 O que foi furtado</b><span>Baterias de máquinas e tratores, além de vandalismo contra o maquinário da obra</span></div>'
 '<div class="pl-servico-card"><b>📍 Onde</b><span>Rodovia Caminhos do Mar, lado Sul de Balneário Gaivota, entre Guarajuba e Onda Azul</span></div>'
 '<div class="pl-servico-card"><b>🕐 Quando</b><span>Tarde de domingo (20), à luz do dia — o local tem vigilância só à noite</span></div>'
 '<div class="pl-servico-card"><b>📄 Boletim de ocorrência</b><span>Registrado pela Fabrann Construções, nº 2026064400218</span></div>'
 '<div class="pl-servico-card"><b>📞 Denuncie</b><span>Disque-Denúncia 181 (anônimo) · Emergência: Polícia Militar 190</span></div>'
 '</div>')
def audio(titulo,corpo):
    mp3=BASE/"audios"/(SLUG+".mp3")
    if mp3.exists(): print("audio existe"); return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    texto=titulo+". "+" ".join(corpo)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",VOZ],input=texto,capture_output=True,text=True,timeout=900)
    print("tts",x.stdout[:300]); assert x.returncode==0 and bruto.exists(),(x.returncode,x.stderr[:400])
    assert VOZ in x.stdout,"voz diferente da oficial de Polícia"
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400]; bruto.unlink(); print("audio",mp3.name,mp3.stat().st_size)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert SLUG not in {d["slug"] for d in dados}
assert not any("caminhos-do-mar" in d["slug"] and "furto" in d["slug"] for d in dados),"duplicidade"
art={"slug":SLUG,
 "titulo":"Máquinas da pavimentação da Rodovia Caminhos do Mar são alvo de furto e vandalismo em Balneário Gaivota",
 "subtitulo":"Baterias de máquinas e tratores foram furtadas na tarde de domingo (20), entre Guarajuba e Onda Azul; empresa registrou boletim de ocorrência",
 "resumo":"Furto de baterias e vandalismo atingiram as máquinas da pavimentação da Rodovia Caminhos do Mar, no lado Sul de Balneário Gaivota, na tarde de domingo (20)",
 "cidade":"Balneário Gaivota","cidade_key":"gaivota","cidades_keys":["gaivota"],
 "categoria":"Polícia","categoria_key":"policia","data":"2026-12-21","hora":HORA,
 "imagem":nomes[0],"img_w":1200,"img_h":800,
 "imagem_credito":"Máquinas da Fabrann Construções na pavimentação em Balneário Gaivota. Foto: Prefeitura de Balneário Gaivota/arquivo",
 "imagem_tipo":"foto","img_alt":FOTOS[0][1],
 "fonte_nome":"Fabrann Construções","fonte_url":"","destaque":False,"secao":"grid",
 "ordem":max(d.get("ordem",0) for d in dados)+1,
 "label":f"Polícia · Balneário Gaivota · 21/12, {HORA}","data_cat":"","data_city":"",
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
marcador="Segundo o diretor-proprietário"
assert marcador in pagina
pagina=pagina.replace(f"<p>{marcador}",CARDS+f"<p>{marcador}",1)
fig=(f'<figure class="artigo-foto"><img src="../images/{nomes[1]}" alt="{H.escape(FOTOS[1][1])}" loading="lazy">'
     f'<figcaption>{H.escape(FOTOS[1][1])}. Foto: Prefeitura de Balneário Gaivota/arquivo</figcaption></figure>')
assinatura="<p>Por Jorge Pimentel"; assert assinatura in pagina
pagina=pagina.replace(assinatura,fig+assinatura,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{nomes[0]}",f"https://portal.livresom.com/images/{og}")
(BASE/"noticias"/f"{SLUG}.html").write_text(pagina,encoding="utf-8")
print("pagina",len(pagina),"cards",pagina.count("pl-servico-card"))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{SLUG}.html"; assert u not in sm and u not in sn
sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-21</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n"f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n      </news:publication>\n      <news:publication_date>2026-12-21T"+HORA+":00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n      <news:keywords>Balneário Gaivota, Polícia</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>"); assert idx>0; sn=sn[:idx]+entrada+sn[idx:]
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8"); (BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
