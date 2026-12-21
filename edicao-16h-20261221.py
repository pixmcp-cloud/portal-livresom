#!/usr/bin/env python3
"""Edição das 16h de segunda, 21/12/2026 — fogos sem estampido Arroio (582) nova; Corrida Rústica (574) atualiza calendário de verão."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"
ESPORTE = "avocado_v2:vdc_13210_pt_br"

def audio(slug_mp3, voz, texto):
    mp3 = BASE / "audios" / slug_mp3
    if mp3.exists():
        print("audio existe", slug_mp3); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = texto.replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", slug_mp3, x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert voz in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", slug_mp3, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

def capa(slug, src):
    im = Image.open(src).convert("RGB").resize((1200, 675))
    webp = BASE / "images" / f"{slug}-20261221.webp"
    og = BASE / "images" / f"{slug}-20261221-og.jpg"
    if not webp.exists():
        for q in (72, 66, 60, 54, 48, 42, 36):
            im.save(webp, "WEBP", quality=q, method=6)
            if webp.stat().st_size <= 120000: break
    if not og.exists():
        im.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
    print("capa", slug, webp.stat().st_size, og.stat().st_size)
    assert webp.stat().st_size <= 122880

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")

SLUG = "arroio-do-silva-fogos-com-estampido-proibidos-lei-1214-multa-5-mil"
capa(SLUG, Path.home() / "workspace/imagine_media/media-generation-photo-realistic-news-photograp-0-ce9110ae-895f-4544-adbc-aa397325c3b1.webp")
CORPO = [
 "Quem for comemorar o Natal e o Réveillon em Balneário Arroio do Silva precisa deixar os fogos barulhentos de fora. A Prefeitura reforçou nesta segunda-feira (21) que a Lei Municipal nº 1.214/2026, em vigor em todo o município, proíbe o uso, a queima, a soltura e a comercialização de fogos de artifício e artefatos pirotécnicos que produzam estampido.",
 "Só são permitidos os fogos exclusivamente visuais, sem ruído de impacto. Quem descumprir a regra está sujeito a multa de R$ 500 a R$ 5 mil, segundo a Prefeitura.",
 "A lei foi sancionada em 28 de abril de 2026 e vale para qualquer ocasião, não só nas festas de fim de ano. A medida busca proteger pessoas com Transtorno do Espectro Autista (TEA), idosos, bebês e animais, que sofrem mais com os estampidos.",
 "Serviço — onde: todo o território de Balneário Arroio do Silva. Quando: lei em vigor, com reforço divulgado nesta segunda-feira, 21 de dezembro de 2026, valendo para o Natal e o Réveillon. Quanto custa descumprir: multa de R$ 500 a R$ 5 mil. Como o morador cumpre: usar apenas fogos visuais, sem estampido, e não comprar nem vender artefatos barulhentos no município.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva e do SCTODODIA. Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": SLUG,
 "titulo": "Fogos com estampido são proibidos no Arroio do Silva; veja a lei, a multa de até R$ 5 mil e o que é permitido no Natal e no Réveillon",
 "subtitulo": "Lei Municipal nº 1.214/2026 permite só fogos visuais, sem ruído, em todo o município; Prefeitura reforçou a regra nesta segunda-feira (21), às vésperas das festas",
 "resumo": "No Arroio do Silva, fogos com estampido são proibidos pela Lei 1.214/2026, com multa de R$ 500 a R$ 5 mil; só fogos visuais são permitidos",
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva", "cidades_keys": ["arroio-do-silva"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-21", "hora": "16:00",
 "imagem": SLUG + "-20261221.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Fogos coloridos apenas visuais sobre a praia do Arroio do Silva à noite, com família e cachorro calmos na areia olhando o céu",
 "fonte_nome": "Prefeitura de Balneário Arroio do Silva (21/12/2026) e SCTODODIA",
 "fonte_url": "", "destaque": False, "secao": "grid",
 "ordem": ordem_max + 1,
 "label": "Serviço · Balneário Arroio do Silva · 21/12, 16:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SLUG + ".mp3", "corpo": CORPO,
}
assert SLUG not in {d["slug"] for d in dados}
audio(art["audio"], PADRAO, art["titulo"] + ". " + " ".join(CORPO))
dados.insert(1, art)
cards = (CARDS_CSS + '<h2 class="pl-servico-titulo">🎆 Fogos no Arroio do Silva: o que pode e o que não pode</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🚫 Com estampido: proibido</b><span>Uso, queima, soltura e venda em todo o município</span></div>'
 '<div class="pl-servico-card"><b>✨ Só visual: permitido</b><span>Fogos exclusivamente visuais, sem ruído de impacto</span></div>'
 '<div class="pl-servico-card"><b>💸 Multa de R$ 500 a R$ 5 mil</b><span>Para quem descumprir a Lei Municipal nº 1.214/2026</span></div>'
 '<div class="pl-servico-card"><b>🎄 Vale no Natal e no Réveillon</b><span>Proteção a pessoas com TEA, idosos, bebês e animais</span></div>'
 '</div>')
pagina = gp.render_artigo(art, dados)
assert pagina.count('name="portal:audio"') == 1
marcador = "Só são permitidos os fogos"
assert marcador in pagina
pagina = pagina.replace(f"<p>{marcador}", cards + f"<p>{marcador}", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{SLUG}-20261221.webp",
                        f"https://portal.livresom.com/images/{SLUG}-20261221-og.jpg")
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", SLUG, len(pagina))
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-21</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-21T16:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]

# ---------- CORRIDA RÚSTICA (atualização, item 574) ----------
ARR = "arroio-do-silva-calendario-verao-2026-2027-ira-31-anos"
upd = ("Atualização — 21/12/2026 hr16:00: a Prefeitura de Balneário Arroio do Silva abriu as inscrições da Corrida "
 "Rústica de Verão 2027, marcada para domingo, 24 de janeiro de 2027. Serão percursos de 5 quilômetros, 2,5 "
 "quilômetros e 2,5 quilômetros na categoria participação, com largada e chegada na Beira-Mar Central, em frente "
 "ao posto de salva-vidas central. A concentração dos atletas é às 6h e a largada, às 6h30. Serviço — onde: "
 "Beira-Mar Central, em frente ao posto de salva-vidas central, em Balneário Arroio do Silva. Quando: domingo, "
 "24 de janeiro de 2027, concentração às 6h e largada às 6h30. Como participar: inscrição pelo site do evento "
 "indicado pela Prefeitura; o Portal LivreSom atualizará esta matéria com valor e prazo final de inscrição assim "
 "que forem divulgados.")
cards2 = (CARDS_CSS + '<h2 class="pl-servico-titulo">🏃 Corrida Rústica de Verão 2027 do Arroio do Silva</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>📅 Domingo, 24/01/2027</b><span>Concentração às 6h, largada às 6h30</span></div>'
 '<div class="pl-servico-card"><b>📍 Beira-Mar Central</b><span>Largada e chegada em frente ao posto de salva-vidas central</span></div>'
 '<div class="pl-servico-card"><b>🏁 5 km e 2,5 km</b><span>Percursos de 5 km, 2,5 km e 2,5 km participação</span></div>'
 '<div class="pl-servico-card"><b>✍️ Inscrições abertas</b><span>Pelo site do evento indicado pela Prefeitura</span></div>'
 '</div>')
pag = (BASE / "noticias" / f"{ARR}.html").read_text(encoding="utf-8")
assert "Atualização — 21/12/2026 hr16:00" not in pag
ancora = "<p>Atualização — 21/12/2026 hr15:00"
assert ancora in pag
pag = pag.replace(ancora, cards2 + f"<p>{upd}</p>\n        " + ancora, 1)
pag = pag.replace("/audios/" + ARR + "-v3.mp3", "/audios/" + ARR + "-v4.mp3")
assert pag.count('name="portal:audio"') == 1
for r in dados:
    if r["slug"] == ARR:
        r["audio"] = ARR + "-v4.mp3"
        r["fonte_nome"] = "Prefeitura de Balneário Arroio do Silva (21/12/2026) e calendário oficial do verão"
        r["fonte_url"] = ""
        corpo = r.get("corpo") or []
        r["corpo"] = ([corpo[0], upd] + corpo[1:]) if corpo and corpo[0].startswith("⏳") else [upd] + corpo
(BASE / "noticias" / f"{ARR}.html").write_text(pag, encoding="utf-8")
audio(ARR + "-v4.mp3", ESPORTE, "Corrida Rústica de Verão 2027 de Balneário Arroio do Silva: inscrições abertas. " + upd + " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
print("atualizada", ARR)

(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])
