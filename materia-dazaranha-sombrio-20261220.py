#!/usr/bin/env python3
"""Cobertura de campo (vídeo do Maikon): show do Dazaranha no Calçadão/Rua Coberta de Sombrio, encerramento do Natal Encantado, 20/12/2026."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageFilter

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong, voz das demais categorias (Cultura)
SLUG = "sombrio-dazaranha-calcadao-rua-coberta-encerramento-natal-encantado"
HORA = "23:45"
FRAMES = BASE / "instagram/dazaranha-20261220"
VIDEO_SRC = Path.home() / "workspace/user/media_library/video/df/df22084bf5916ce1df7ba1279386021fe4553f21a12412bd3a89a2a75d4d9082.mp4"
VIDEO_NOME = SLUG + "-20261220.mp4"

def salvar_webp(img, dst, teto=120_000):
    for q in (84, 78, 72, 66, 60, 54, 48):
        img.save(dst, "WEBP", quality=q, method=6)
        if dst.stat().st_size <= teto:
            break
    print(dst.name, img.size, dst.stat().st_size)

def enquadrar(src, w, h):
    bg = src.resize((w, h)).filter(ImageFilter.GaussianBlur(30))
    arte = src.copy(); arte.thumbnail((w, h), Image.LANCZOS)
    bg.paste(arte, ((w - arte.width) // 2, (h - arte.height) // 2))
    return bg

def imagens():
    capa = f"{SLUG}-20261220-1.webp"
    salvar_webp(enquadrar(Image.open(FRAMES / "frame-42.jpg").convert("RGB"), 1200, 800), BASE / "images" / capa)
    publico = f"{SLUG}-20261220-2.webp"
    salvar_webp(enquadrar(Image.open(FRAMES / "frame-50.jpg").convert("RGB"), 1200, 800), BASE / "images" / publico)
    og = f"{SLUG}-og-20261220.jpg"
    arte = enquadrar(Image.open(FRAMES / "frame-42.jpg").convert("RGB"), 1200, 630)
    for q in (86, 80, 74, 68, 62):
        arte.save(BASE / "images" / og, "JPEG", quality=q)
        if (BASE / "images" / og).stat().st_size <= 200_000:
            break
    print("og", og, (BASE / "images" / og).stat().st_size)
    poster = f"{SLUG}-poster-20261220.jpg"
    Image.open(FRAMES / "frame-42.jpg").convert("RGB").save(BASE / "images" / poster, "JPEG", quality=82)
    return capa, publico, og, poster

def video():
    dst = BASE / "video" / VIDEO_NOME
    if not dst.exists():
        x = subprocess.run(["ffmpeg", "-v", "error", "-i", str(VIDEO_SRC),
                            "-map_metadata", "-1", "-c:v", "libx264", "-crf", "23",
                            "-preset", "medium", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                            str(dst), "-y"], capture_output=True, text=True, timeout=600)
        assert x.returncode == 0, x.stderr[:400]
    print("video", dst.name, dst.stat().st_size)
    limpo = FRAMES / "dazaranha-sombrio-calcadao-20261220-limpo.mp4"
    if not limpo.exists():
        limpo.write_bytes(dst.read_bytes())
    capa_reel = FRAMES / "dazaranha-sombrio-calcadao-20261220-capa-limpo.jpg"
    Image.open(FRAMES / "frame-42.jpg").convert("RGB").save(capa_reel, "JPEG", quality=88)
    return dst

CORPO = [
 "O Calçadão lotou na noite deste domingo (20) para o show do Dazaranha na Rua Coberta, no Centro de Sombrio. A apresentação, que começou às 22h, fechou a programação do Natal Encantado 2026 do município, aberta em 27 de novembro.",
 "No vídeo registrado pelo Portal LivreSom, a banda aparece no palco com violino, guitarras e o vocalista interagindo com o público, enquanto o Calçadão segue cheio de ponta a ponta, sob as luzes coloridas da Rua Coberta. Clima de festa e de despedida da programação natalina.",
 "O domingo de encerramento começou cedo: Som Bateras às 11h e Helinho e Banda às 20h, antes do show principal das 22h, tudo gratuito na Rua Coberta.",
 "Com o show do Dazaranha, Sombrio encerra o Natal Encantado 2026. A banda volta à região na virada do ano, no Morro dos Conventos, em Araranguá, na noite de 31 de dezembro.",
 "Imagens e reportagem: Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.",
]

CARDS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '.pl-video-916{max-width:420px;margin:16px auto}.pl-video-916 video{width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:16px;background:#000;display:block}'
 '.pl-video-916 figcaption{font-size:.9rem;margin-top:8px;text-align:center}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>'
 '<h2 class="pl-servico-titulo">🎄 O encerramento do Natal Encantado</h2><div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🎸 Dazaranha</b><span>Show principal deste domingo (20), às 22h, gratuito</span></div>'
 '<div class="pl-servico-card"><b>📍 Rua Coberta</b><span>Calçadão, no Centro de Sombrio, lotado na noite de encerramento</span></div>'
 '<div class="pl-servico-card"><b>🥁 O dia todo</b><span>Som Bateras às 11h e Helinho e Banda às 20h abriram o domingo</span></div>'
 '<div class="pl-servico-card"><b>🎆 Próxima parada</b><span>Dazaranha volta à região em 31/12, no Morro dos Conventos, em Araranguá</span></div>'
 '</div>')

def bloco_video(poster):
    return ('<figure class="pl-video-916">'
            f'<video controls playsinline preload="metadata" poster="../images/{poster}">'
            f'<source src="../video/{VIDEO_NOME}" type="video/mp4"></video>'
            '<figcaption>Show do Dazaranha no Calçadão de Sombrio, na noite deste domingo (20). Vídeo: Maikon Cristian/Portal LivreSom</figcaption></figure>')

def audio(titulo, corpo):
    mp3 = BASE / "audios" / (SLUG + ".mp3")
    if mp3.exists():
        print("audio existe"); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = titulo + ". " + " ".join(corpo).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert VOZ in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
    print("audio", mp3.name, mp3.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert SLUG not in {d["slug"] for d in dados}, "já existe"
capa, publico, og, poster = imagens()
video()
art = {
 "slug": SLUG,
 "titulo": "Dazaranha lota o Calçadão de Sombrio e fecha o Natal Encantado na Rua Coberta",
 "subtitulo": "Show gratuito das 22h deste domingo (20) encerrou a programação natalina do município; veja o vídeo do Portal LivreSom",
 "resumo": "O Dazaranha lotou o Calçadão de Sombrio na noite deste domingo (20), no show que encerrou o Natal Encantado 2026 na Rua Coberta",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
 "categoria": "Cultura", "categoria_key": "cultura",
 "data": "2026-12-20", "hora": HORA,
 "imagem": capa, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Vocalista do Dazaranha no palco da Rua Coberta, em Sombrio. Foto: Maikon Cristian/Portal LivreSom",
 "imagem_tipo": "foto",
 "img_alt": "Vocalista do Dazaranha cantando e tocando guitarra no palco da Rua Coberta, em Sombrio, na noite deste domingo",
 "fonte_nome": "Portal LivreSom, no local; programação oficial do Natal Encantado de Sombrio",
 "fonte_url": "", "destaque": False, "secao": "grid",
 "ordem": max(d.get("ordem", 0) for d in dados) + 1,
 "label": f"Cultura · Sombrio · 20/12, {HORA}", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian",
 "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SLUG + ".mp3",
 "corpo": CORPO,
}
audio(art["titulo"], CORPO)
dados = [dados[0], art] + dados[1:]
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]], "ordem", art["ordem"])
pagina = gp.render_artigo(art, dados)
assert pagina.count('name="portal:audio"') == 1
# vídeo logo após o 1º parágrafo; cards antes do parágrafo do dia todo; foto do público antes da assinatura
marcador = "No vídeo registrado"
assert marcador in pagina
pagina = pagina.replace(f"<p>{marcador}", bloco_video(poster) + f"<p>{marcador}", 1)
marcador2 = "O domingo de encerramento"
assert marcador2 in pagina
pagina = pagina.replace(f"<p>{marcador2}", CARDS + f"<p>{marcador2}", 1)
fig = (f'<figure class="artigo-foto"><img src="../images/{publico}" '
       'alt="Público lotando o Calçadão da Rua Coberta de Sombrio durante o show do Dazaranha, sob luzes coloridas" loading="lazy">'
       '<figcaption>Calçadão lotado durante o show do Dazaranha, no encerramento do Natal Encantado de Sombrio. Foto: Maikon Cristian/Portal LivreSom</figcaption></figure>')
assinatura = "<p>Imagens e reportagem"
assert assinatura in pagina
pagina = pagina.replace(assinatura, fig + assinatura, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{capa}",
                        f"https://portal.livresom.com/images/{og}")
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina), "cards", pagina.count("pl-servico-card"), "video", pagina.count(VIDEO_NOME))
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
assert u not in sm and u not in sn
sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-20</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada_n = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
             "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
             "      </news:publication>\n      <news:publication_date>2026-12-20T" + HORA + ":00-03:00</news:publication_date>\n"
             f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
             "      <news:keywords>Sombrio, Cultura</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
sn = sn[:idx] + entrada_n + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")
# shows.html: marcar o show de hoje como realizado, sem mexer na estrutura
shows = (BASE / "shows.html").read_text(encoding="utf-8")
velho = "<p>Sombrio, Rua Coberta, 20/12 às 22h, grátis. Araranguá, Morro dos Conventos, 31/12 a partir das 23h.</p>"
novo = "<p>Sombrio, Rua Coberta, 20/12 às 22h — show realizado no encerramento do Natal Encantado, com o Calçadão lotado. Araranguá, Morro dos Conventos, 31/12 a partir das 23h.</p>"
assert velho in shows
shows = shows.replace(velho, novo, 1)
velho2 = "<p>Rua Coberta: Som Bateras às 11h, Helinho e Banda às 20h e Dazaranha às 22h, no encerramento do Natal Encantado.</p>"
novo2 = "<p>Rua Coberta: Som Bateras às 11h, Helinho e Banda às 20h e Dazaranha às 22h, no encerramento do Natal Encantado — realizado neste domingo (20), com o Calçadão lotado.</p>"
assert velho2 in shows
shows = shows.replace(velho2, novo2, 1)
(BASE / "shows.html").write_text(shows, encoding="utf-8")
print("shows.html ok")
