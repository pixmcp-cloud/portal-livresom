#!/usr/bin/env python3
"""Publica Arroio 31 anos IRA! + Lira Celeste Araranguá (23/12/2026)."""
import html as H, importlib.util, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "tools"))
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
ML = Path.home() / "workspace/user/media_library"
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais)

def audio(mp3nome, texto):
    mp3 = BASE / "audios" / mp3nome
    if mp3.exists(): print("audio existe", mp3nome); return
    bruto = mp3.with_name(".bruto-" + mp3nome)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:160]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert VOZ in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#064e3b,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(6,78,59,.25)}'
 '.pl-servico-card b{display:block;font-size:1.2rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2", "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, marca
    assert "/portal-leitor-compacto.css?v=4" in pagina
    assert "/portal-leitor-compacto.js?v=4" in pagina
    assert pagina.count('name="portal:audio"') == 1

def salvar_webp(im, destino, teto=140000):
    if destino.exists(): return
    for q in (80, 74, 68, 62, 56, 50, 44, 38):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

def preparar(rel, nome):
    src = ImageOps.exif_transpose(Image.open(ML / rel)).convert("RGB")
    w, h = src.size; alvo = int(w * 9 / 16)
    topo = max(0, min(h - alvo, int((h - alvo) * 0.4))) if h > alvo else 0
    im = src.crop((0, topo, w, topo + alvo)).resize((1200, 675))
    salvar_webp(im, BASE / "images" / nome)
    return im

def fonte_curta(prefixo, titulo, url, slug):
    reg0 = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8")) if (BASE / "fontes-links.json").exists() else {}
    itens = reg0.get("links",{}).items() if isinstance(reg0, dict) else [(i.get("slug_curto"), i) for i in reg0]
    for k, v in itens:
        if isinstance(v, dict) and v.get("materia") == slug:
            print("fonte curta existente", k); return k
    sc = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "proximo", prefixo],
                        capture_output=True, text=True).stdout.strip()
    reg = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "registrar", sc, titulo, url, slug],
                         capture_output=True, text=True)
    print(reg.stdout, reg.stderr); assert reg.returncode == 0
    return sc

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
print("catalogo antes", len(dados))

ARTS = []

# ---------- 1) Arroio 31 anos / IRA! ----------
S1 = "balneario-arroio-silva-31-anos-29-dezembro-show-ira-praca-central"
assert not any(d["slug"] == S1 for d in dados), "duplicidade arroio"
im1 = preparar("image/3a/3ad5b9c1f1cfb59fd942328e12bb483ed93d56bc0ecf4eef99aa850f9379411a.jpg", f"{S1}-20261223.webp")
preparar("image/a0/a0c29a0b29c88f3e519257cabd477fb691f357913ace3e1b92962e30bbdcbd91.jpg", f"{S1}-aerea-20261223.webp")
og1 = BASE / "images" / f"{S1}-20261223-og.jpg"
if not og1.exists(): im1.resize((1200, 630)).save(og1, "JPEG", quality=85, optimize=True)
sc1 = fonte_curta("ARROIO31ANOS2026", "Prefeitura de Balneário Arroio do Silva — site oficial",
                  "https://www.arroiodosilva.sc.gov.br", S1)
corpo1 = [
 "Balneário Arroio do Silva comemora 31 anos de emancipação na terça-feira, 29 de dezembro, com programação especial na Praça Central, dentro da Temporada de Verão 2027. A atração principal da noite é o show nacional da banda IRA!, às 21h30.",
 "A programação começa às 19h30, com apresentação do cantor Ruan Machado. Às 20h30 acontece a solenidade comemorativa pelos 31 anos do município, e às 21h30 a banda IRA! sobe ao palco com os sucessos do rock brasileiro que marcaram gerações.",
 "O prefeito Jorge Luiz Freitas destacou os 31 anos de história do município e o trabalho para que Balneário Arroio do Silva continue se desenvolvendo e oferecendo um futuro cada vez melhor para a população.",
 "Redação Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom."]
art1 = {
 "slug": S1, "data": "2026-12-23", "hora": "16:45",
 "titulo": "Balneário Arroio do Silva comemora 31 anos dia 29 com show nacional da banda IRA!",
 "subtitulo": "Programação na Praça Central tem Ruan Machado às 19h30, solenidade às 20h30 e IRA! às 21h30",
 "resumo": "Balneário Arroio do Silva celebra 31 anos de emancipação em 29 de dezembro com show nacional da banda IRA! na Praça Central",
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva",
 "cidades_keys": ["arroio-do-silva"],
 "categoria": "Cultura", "categoria_key": "cultura",
 "imagem": S1 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Orla de Balneário Arroio do Silva. Foto: Prefeitura/divulgação",
 "imagem_tipo": "foto",
 "img_alt": "Orla e praia de Balneário Arroio do Silva em dia de sol, com banhistas e calçadão",
 "fonte_nome": "Prefeitura de Balneário Arroio do Silva",
 "fontes": [{"titulo": "Prefeitura de Balneário Arroio do Silva — site oficial", "slug_curto": sc1}],
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": "Cultura · Balneário Arroio do Silva · 23/12, 16:45",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S1 + ".mp3", "corpo": corpo1, "ordem": ordem_max + 1,
}
cards1 = cards("🎂 31 anos de Balneário Arroio do Silva — terça, 29/12, Praça Central", [
 ("🕢 19h30", "Ruan Machado abre a noite de comemoração"),
 ("🎖️ 20h30", "Solenidade comemorativa pelos 31 anos de emancipação"),
 ("🎸 21h30", "Show nacional da banda IRA!"),
 ("📍 Praça Central", "Programação da Temporada de Verão 2027"),
])
gal1 = (f'<figure style="margin:18px 0"><img src="../images/{S1}-aerea-20261223.webp" '
 'alt="Vista aérea de Balneário Arroio do Silva, com a cidade e a faixa de areia" '
 'style="width:100%;border-radius:16px;display:block" loading="lazy">'
 '<figcaption>Vista aérea de Balneário Arroio do Silva. Foto: Prefeitura/divulgação</figcaption></figure>')
ARTS.append((art1, cards1, "<p>Balneário Arroio do Silva comemora", gal1))

# ---------- 2) Lira Celeste ----------
S2 = "ararangua-lira-celeste-encerra-natal-das-avenidas-praca-hercilio-luz"
assert not any(d["slug"] == S2 for d in dados), "duplicidade lira"
im2 = preparar("image/3b/3b6f2aa3bd5d5782428a7ae64049fe8075849841e379817a67171e4961ac5dbc.jpg", f"{S2}-20261223.webp")
og2 = BASE / "images" / f"{S2}-20261223-og.jpg"
if not og2.exists(): im2.resize((1200, 630)).save(og2, "JPEG", quality=85, optimize=True)
sc2 = fonte_curta("LIRACELESTE2026", "Prefeitura de Araranguá — site oficial",
                  "https://www.ararangua.sc.gov.br", S2)

# vídeo: logo + título jornalístico, cor original
vid_src = ML / "video/40/409219ca15099edcf57548281f50c666f666aad4647eea4c4b9abc3ecee672bc.mp4"
Path("/tmp/t1.txt").write_text("LIRA CELESTE ENCERRA O NATAL DAS AVENIDAS")
Path("/tmp/t2.txt").write_text("Praça Hercílio Luz · Araranguá · terça-feira (22)")
vid_out = BASE / "videos" / "lira-celeste-natal-avenidas-ararangua-20261223.mp4"
poster = BASE / "images" / f"{S2}-poster-20261223.jpg"
if not vid_out.exists():
    filtro = ("[0:v]scale=1280:720:flags=lanczos[base];"
              "[1:v]scale=150:-1[logo];"
              "[base][logo]overlay=W-w-24:20:format=auto,"
              "drawbox=x=0:y=ih-92:w=iw:h=92:color=black@0.55:t=fill,"
              "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
              "textfile=/tmp/t1.txt:fontsize=34:fontcolor=white:"
              "x=28:y=h-74:shadowcolor=black:shadowx=2:shadowy=2,"
              "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:"
              "textfile=/tmp/t2.txt:fontsize=26:fontcolor=#ffd23f:"
              "x=28:y=h-34:shadowcolor=black:shadowx=2:shadowy=2[v]")
    x = subprocess.run(["ffmpeg", "-y", "-i", str(vid_src), "-i", str(BASE / "images/logo-portal-branco.png"),
                        "-filter_complex", filtro, "-map", "[v]", "-map", "0:a?",
                        "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(vid_out)],
                       capture_output=True, text=True, timeout=600)
    assert x.returncode == 0, x.stderr[-800:]
print("video", vid_out.stat().st_size)
if not poster.exists():
    x = subprocess.run(["ffmpeg", "-y", "-ss", "3", "-i", str(vid_out), "-frames:v", "1",
                        "-q:v", "3", str(poster)], capture_output=True, text=True, timeout=120)
    assert x.returncode == 0, x.stderr[-400:]
print("poster", poster.stat().st_size)

corpo2 = [
 "A Lira Celeste encerrou a programação artística do Natal das Avenidas na noite de terça-feira (22), na Praça Hercílio Luz, em Araranguá, com ótimo público.",
 "A apresentação fechou a agenda de atrações natalinas no centro da cidade, reunindo moradores e visitantes na praça para a última noite da programação artística.",
 "Redação Portal LivreSom, com informações da Prefeitura de Araranguá. Narração: repórter do Portal LivreSom."]
art2 = {
 "slug": S2, "data": "2026-12-23", "hora": "16:50",
 "titulo": "Araranguá: Lira Celeste encerra programação artística do Natal das Avenidas",
 "subtitulo": "Apresentação na noite de terça-feira (22), na Praça Hercílio Luz, reuniu ótimo público",
 "resumo": "Lira Celeste fez a apresentação de encerramento da programação artística do Natal das Avenidas, na Praça Hercílio Luz, em Araranguá",
 "cidade": "Araranguá", "cidade_key": "ararangua",
 "cidades_keys": ["ararangua"],
 "categoria": "Cultura", "categoria_key": "cultura",
 "imagem": S2 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Lira Celeste na Praça Hercílio Luz, em Araranguá. Foto: Divulgação",
 "imagem_tipo": "foto",
 "img_alt": "Apresentação da Lira Celeste à noite na Praça Hercílio Luz, em Araranguá, com público",
 "fonte_nome": "Prefeitura de Araranguá",
 "fontes": [{"titulo": "Prefeitura de Araranguá — site oficial", "slug_curto": sc2}],
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": "Cultura · Araranguá · 23/12, 16:50",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S2 + ".mp3", "corpo": corpo2, "ordem": ordem_max + 2,
}
cards2 = cards("🎄 Natal das Avenidas — encerramento", [
 ("🎺 Lira Celeste", "Apresentação que encerrou a programação artística"),
 ("🗓️ Terça-feira (22), à noite", "Última noite da agenda natalina no centro"),
 ("📍 Praça Hercílio Luz", "Araranguá, com ótimo público"),
])
vid_html = (f'<figure style="margin:18px 0"><video controls playsinline preload="metadata" '
 f'poster="../images/{S2}-poster-20261223.jpg" '
 'style="width:100%;max-width:760px;aspect-ratio:16/9;border-radius:16px;display:block;margin:0 auto;background:#000">'
 '<source src="../videos/lira-celeste-natal-avenidas-ararangua-20261223.mp4" type="video/mp4"></video>'
 '<figcaption>Lira Celeste no encerramento do Natal das Avenidas. Imagens: divulgação</figcaption></figure>')
ARTS.append((art2, cards2, "<p>A Lira Celeste encerrou", vid_html))

for art, t_cards, ancora, extra in ARTS:
    audio(art["audio"], art["titulo"] + ". " + " ".join(art["corpo"]))
dados[1:1] = [a for a, _, _, _ in reversed(ARTS)]  # Lira (16:50) antes de Arroio (16:45)
for art, t_cards, ancora, extra in ARTS:
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, ancora
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['slug']}-20261223.webp",
                            f"https://portal.livresom.com/images/{art['slug']}-20261223-og.jpg")
    # extra (galeria/vídeo) após o primeiro parágrafo do corpo
    fim = pagina.find("</p>", pagina.find(ancora)) + 4
    pagina = pagina[:fim] + extra + pagina[fim:]
    travas(pagina)
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art, _, _, _ in ARTS:
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n  </url>\n</urlset>", 1)
    if u not in sn:
        entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
         "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
         "      </news:publication>\n"
         f"      <news:publication_date>2026-12-23T{art['hora']}:00-03:00</news:publication_date>\n"
         f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
         f"      <news:keywords>{art['cidade']}, Cultura</news:keywords>\n    </news:news>\n  </url>\n")
        idx = sn.find("  <url>"); assert idx > 0
        sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])

# shows.html: detalhar Ira! 29/12 (já existia) + agenda.html: incluir 29/12
shows = (BASE / "shows.html").read_text(encoding="utf-8")
velho = "<p>Palco Central, às 21h30, nos 31 anos do município.</p>"
novo = ("<p>Praça Central: Ruan Machado às 19h30, solenidade dos 31 anos às 20h30 e Ira! às 21h30. "
        f"<a href=\"/noticias/{S1}.html\">Matéria completa no Portal LivreSom</a></p>")
assert velho in shows
(BASE / "shows.html").write_text(shows.replace(velho, novo, 1), encoding="utf-8")
print("shows atualizado")

agenda = (BASE / "agenda.html").read_text(encoding="utf-8")
if S1 not in agenda:
    card = ('<article class="pl-show" data-validade-ate="2026-12-29"><div class="pl-date"><b>29</b><span>dez · ter</span></div>'
     '<div><span class="pl-tag">Balneário Arroio do Silva</span>'
     '<h3>31 anos do município — show nacional da banda IRA!</h3>'
     '<p>Terça-feira, 29/12/2026, na Praça Central: Ruan Machado às 19h30, solenidade comemorativa às 20h30 e IRA! às 21h30.</p>'
     f'<p class="pl-fonte">Fonte: Prefeitura de Balneário Arroio do Silva · <a href="/noticias/{S1}.html">Matéria completa no Portal LivreSom</a></p></div></article>\n')
    # inserir antes do primeiro card de janeiro (ordem cronológica)
    alvo = '<article class="pl-show"><div class="pl-date"><b>22</b><span>jan'
    if alvo in agenda:
        agenda = agenda.replace(alvo, card + alvo, 1)
    else:
        agenda = agenda.replace("</main>", card + "</main>", 1)
    (BASE / "agenda.html").write_text(agenda, encoding="utf-8")
    print("agenda atualizada")
