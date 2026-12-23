#!/usr/bin/env python3
"""Atualiza matéria existente das Crocheteiras (17/12, atualizada 21/12) na
MESMA URL com material do Jorge Pimentel recebido 23/12/2026 10:11 via Maikon.
Fatos: entrega/instalação segunda 21/12, portas da Prefeitura de Balneário
Gaivota, Diretor de Cultura Marcos Oliveira, agradecimento do prefeito em
exercício Jonatã Coelho; produção 17/12 na Espetaria Rei da Fumaça (Av. Beira
Mar), Secretaria de Cultura, projeto com 24 mulheres, Cultura fornece linhas
(Prefeitura de Balneário Gaivota, citação em texto sem link)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
SLUG = "crocheteiras-balneario-gaivota-guirlandas-decoracao-prefeitura-natal"
ML = Path.home() / "workspace/user/media_library"
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais editorias/Cultura)
HORA = "10:20"

def audio(slug_mp3, voz, texto):
    mp3 = BASE / "audios" / slug_mp3
    if mp3.exists():
        print("audio existe", slug_mp3); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", slug_mp3, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#7f1d1d);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(127,29,29,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2",
                  "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, marca
    assert "/portal-leitor-compacto.css?v=4" in pagina
    assert "/portal-leitor-compacto.js?v=4" in pagina
    assert pagina.count('name="portal:audio"') == 1

def salvar_webp(im, destino, teto=120000):
    if destino.exists(): return
    for q in (80, 74, 68, 62, 56, 50, 44, 38):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

# capa: grupo grande (83) recorte 16:9 sem esticar, arquivo novo
src = ImageOps.exif_transpose(Image.open(ML / "image/83/83157d1bb41a9c409dea83b79ff44be644ffbcb29359680357924f2a61d10a96.jpg")).convert("RGB")
w, h = src.size; alvo = int(w * 9 / 16); topo = max(0, (h - alvo) // 2)
capa_im = src.crop((0, topo, w, topo + alvo)).resize((1200, 675))
salvar_webp(capa_im, BASE / "images" / f"{SLUG}-20261223.webp")
og = BASE / "images" / f"{SLUG}-20261223-og.jpg"
if not og.exists():
    capa_im.resize((1200, 630)).save(og, "JPEG", quality=85, optimize=True)
print("og", og.stat().st_size)

GALERIA = [
 ("image/8b/8b9547ab3929ceb732db520985c44c2eb2c7cdb0b2720051ebc300207633a775.jpg",
  "Guirlanda de crochê com Papai Noel pendurada em porta da Prefeitura de Balneário Gaivota", None),
 ("image/ad/ad67077dc82dfb311b4ad840f21d92126ad1f49d96929fb19973ae1628788e3c.jpg",
  "Crocheteiras instalando uma das guirlandas nas portas da Prefeitura", None),
 ("image/34/3493a73ee0be3bce5fe47756e828962364377b852f43f8b1004552467e46dbf4.jpg",
  "Grupo das Crocheteiras Artes das Linhas reunido sob uma das guirlandas entregues", 0.20),
]
figs = []
for i, (rel, legenda, corte_esq) in enumerate(GALERIA, start=2):
    im = ImageOps.exif_transpose(Image.open(ML / rel)).convert("RGB")
    if corte_esq:  # tira a tela de computador legível da esquerda
        im = im.crop((int(im.width * corte_esq), 0, im.width, im.height))
    im.thumbnail((1000, 1000))
    nome = f"{SLUG}-20261223-{i}.webp"
    salvar_webp(im, BASE / "images" / nome)
    figs.append(f'<figure class="artigo-foto"><img src="../images/{nome}" alt="{H.escape(legenda)}" loading="lazy">'
                f'<figcaption>{H.escape(legenda)}. Foto: Thiago Córdova</figcaption></figure>')
galeria_html = '<h2 class="pl-servico-titulo">📸 As guirlandas nas portas da Prefeitura</h2>' + "".join(figs)

# vídeo: montagem de fotos 21s sem fala; reencode fiel à cor, poster frame do grupo
video_rel = f"videos/campo/crocheteiras-20261223/{SLUG}-20261223.mp4"
video_path = BASE / video_rel
video_path.parent.mkdir(parents=True, exist_ok=True)
poster = BASE / "images" / f"{SLUG}-20261223-poster.jpg"
if not poster.exists():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "8", "-i",
                    str(ML / "video/7a/7a4c14ba6d211f14686706194e968f8cee817f837f649d04ce3d3443d12cc5ca.mp4"),
                    "-frames:v", "1", "-q:v", "3", str(poster)], check=True)
if not video_path.exists():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i",
                    str(ML / "video/7a/7a4c14ba6d211f14686706194e968f8cee817f837f649d04ce3d3443d12cc5ca.mp4"),
                    "-vf", "eq=saturation=1.05", "-c:v", "libx264", "-profile:v", "high",
                    "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                    str(video_path)], check=True)
print("video", video_path.stat().st_size, "poster", poster.stat().st_size)
video_html = ('<h2 class="pl-servico-titulo">🎬 A entrega em vídeo</h2>'
 f'<figure class="artigo-foto"><video controls playsinline preload="metadata" '
 f'poster="../images/{SLUG}-20261223-poster.jpg" style="width:100%;max-width:420px;aspect-ratio:9/16;'
 f'border-radius:16px;display:block;margin:0 auto;background:#000">'
 f'<source src="../{video_rel}" type="video/mp4"></video>'
 '<figcaption>Montagem com registros da entrega das guirlandas na Prefeitura. Vídeo: Thiago Córdova</figcaption></figure>')

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
idx = next(i for i, d in enumerate(dados) if d["slug"] == SLUG)
art = dados.pop(idx)
ordem_max = max(d.get("ordem", 0) for d in dados)

corpo = [
 "Entrega feita com o coração: na segunda-feira (21), a Prefeitura de Balneário Gaivota recebeu um presente especial de Natal. Guirlandas de crochê produzidas pelo grupo Crocheteiras Artes das Linhas foram colocadas nas portas dos espaços da Prefeitura, levando cor, afeto e um pedacinho do trabalho artesanal das artesãs gaivotenses para quem passar pelo prédio neste fim de ano.",
 "Cada ponto foi feito à mão, com dedicação e união. Acompanhado do diretor de Cultura, Marcos Oliveira, o grupo agradeceu a recepção calorosa, e a Administração Municipal, por meio do prefeito em exercício Jonatã Coelho, agradeceu às crocheteiras pela dedicação e pela criatividade em transformar cada porta em um símbolo do Natal, desejando Feliz Natal a todos os gaivotenses.",
 "As peças foram produzidas na semana anterior: na quinta-feira (17), o grupo se reuniu na Espetaria Rei da Fumaça, na Avenida Beira Mar, para colocar a mão na agulha, em ação da Secretaria Municipal de Cultura em parceria com as artesãs locais, segundo a Prefeitura de Balneário Gaivota.",
 "O Projeto Crocheteiras Arte das Linhas já reúne 24 mulheres do município, com a Secretaria de Cultura fornecendo as linhas para o trabalho. O grupo ficou conhecido na cidade pelas intervenções coloridas de crochê nas passarelas de Balneário Gaivota em datas comemorativas e na temporada de verão, valorizando a tradição do crochê e o artesanato local.",
 "Por Jorge Pimentel — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."]
art.update({
 "titulo": "Balneário Gaivota: guirlandas de crochê das Artes das Linhas decoram as portas da Prefeitura neste Natal",
 "subtitulo": "Entrega feita na segunda-feira (21) levou o trabalho manual das artesãs gaivotenses para os espaços da Prefeitura, com agradecimento do prefeito em exercício Jonatã Coelho",
 "resumo": "Crocheteiras Artes das Linhas entregaram guirlandas de crochê feitas à mão que já decoram as portas da Prefeitura de Balneário Gaivota neste Natal",
 "data": "2026-12-23", "hora": HORA,
 "imagem": SLUG + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Crocheteiras Artes das Linhas e equipe da Prefeitura junto a uma das guirlandas entregues. Foto: Thiago Córdova",
 "imagem_tipo": "foto",
 "img_alt": "Grupo de crocheteiras e servidores posando em frente a porta da Prefeitura de Balneário Gaivota decorada com guirlanda de crochê de Natal",
 "fonte_nome": "Jorge Pimentel; Prefeitura de Balneário Gaivota (Secretaria Municipal de Cultura)",
 "fonte_url": "", "ordem": ordem_max + 1,
 "label": f"Cultura · Balneário Gaivota · 23/12, {HORA}",
 "autor": "Jorge Pimentel", "autor_url": "/pimentel.html",
 "autor_foto": "/jorge-pimentel-colunista-20261215-480.webp",
 "audio": SLUG + "-v3.mp3", "corpo": corpo,
})
audio(art["audio"], VOZ, art["titulo"] + ". " + " ".join(corpo))
dados.insert(1, art)
pagina = gp.render_artigo(art, dados)
t_cards = cards("🎄 Guirlandas na Prefeitura — o essencial", [
 ("📅 Quando", "Entrega e instalação na segunda-feira, 21 de dezembro"),
 ("📍 Onde", "Portas dos espaços da Prefeitura de Balneário Gaivota"),
 ("🧶 Quem fez", "Grupo Crocheteiras Artes das Linhas, ponto a ponto, à mão"),
 ("👥 O projeto", "24 mulheres, com apoio da Secretaria Municipal de Cultura"),
])
pagina = pagina.replace("<p>Entrega feita com o coração", t_cards + "<p>Entrega feita com o coração", 1)
pagina = pagina.replace("<p>Por Jorge Pimentel", video_html + galeria_html + "<p>Por Jorge Pimentel", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{SLUG}-20261223.webp",
                        f"https://portal.livresom.com/images/{SLUG}-20261223-og.jpg")
travas(pagina)
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))

u = f"https://portal.livresom.com/noticias/{SLUG}.html"
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
if u in sm:
    import re
    sm = re.sub(r"(<loc>" + re.escape(u) + r"</loc>\s*<lastmod>)[^<]+", r"\g<1>2026-12-23", sm)
    (BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n"
 f"      <news:publication_date>2026-12-23T{HORA}:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 "      <news:keywords>Balneário Gaivota, Cultura</news:keywords>\n    </news:news>\n  </url>\n")
if u not in sn:
    idx = sn.find("  <url>"); assert idx > 0
    (BASE / "sitemap-news.xml").write_text(sn[:idx] + entrada + sn[idx:], encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])
