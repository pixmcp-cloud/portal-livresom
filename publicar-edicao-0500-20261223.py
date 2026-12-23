#!/usr/bin/env python3
"""Edição 05h 23/12/2026 — item 683 do coletor (Sombrio, cultura).
Fonte primária: prefeita Gislaine Cunha, Instagram @agislainecunha,
22/12/2026 às 23h10 (crédito em texto, sem link de saída)."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong — demais/Cultura
SLUG = "sombrio-grupo-acor-sul-catarinense-serenata-prefeita-gislaine-cunha"
CAPA_SRC = BASE / "instagram/capas-0500-20261223/media-generation-foto-jornal-stica-realista-16-0-1cf300c6-5af5-49d7-b5b8-2691c76385fc.webp"
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
HORA = "05:00"
print("hora publicação", HORA, "agora", agora.strftime("%H:%M"))

def audio(nome, texto):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert VOZ in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#7c2d12,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(pagina, nome):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2",
                  "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, (nome, marca)
    assert "/portal-leitor-compacto.css?v=4" in pagina, nome
    assert "/portal-leitor-compacto.js?v=4" in pagina, nome
    assert pagina.count('name="portal:audio"') == 1, nome
    print("travas zeradas:", nome)

def salvar_webp(im, destino, teto=120000):
    if destino.exists(): return
    for q in (74, 68, 62, 56, 50, 44, 38):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

src = ImageOps.exif_transpose(Image.open(CAPA_SRC)).convert("RGB")
capa_im = src.resize((1200, 675))
salvar_webp(capa_im, BASE / "images" / f"{SLUG}-20261223.webp")
og = BASE / "images" / f"{SLUG}-20261223-og.jpg"
if not og.exists():
    capa_im.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
print("og", og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert SLUG not in {d["slug"] for d in dados}, "duplicidade"
ordem_max = max(d.get("ordem", 0) for d in dados)

corpo = [
 "A prefeita de Sombrio, Gislaine Cunha, recebeu na noite desta terça-feira (22) uma serenata do Grupo Açor Sul Catarinense. O registro foi divulgado pela própria prefeita às 23h10, em agradecimento ao grupo pela homenagem.",
 "Na publicação, Gislaine Cunha agradece a Dona Clair, em nome de todo o Grupo Açor Sul Catarinense, pela parceria ao longo do ano, e também a Zan, gerente de Cultura do município, pelo trabalho. A prefeita destacou a valorização da cultura e das tradições de Sombrio, cidade de forte herança açoriana no sul catarinense.",
 "O Grupo Açor Sul Catarinense mantém viva essa tradição com música, trajes típicos e apresentações que resgatam os costumes dos descendentes de açorianos da região. A serenata de fim de ano é um gesto de agradecimento e de celebração dessa identidade cultural sombriense.",
 "Serviço — onde: Sombrio. Quando: serenata divulgada na noite de terça-feira, 22 de dezembro de 2026, às 23h10. Quanto: homenagem cultural, sem custo para o público. Como o morador acompanha: o registro foi publicado pela prefeita Gislaine Cunha em suas redes sociais; o Portal LivreSom atualiza esta matéria se houver nova apresentação do grupo aberta ao público.",
 "Por Maikon Cristian — Portal LivreSom, com informações da prefeita de Sombrio, Gislaine Cunha. Narração: repórter do Portal LivreSom."]
art = {
 "slug": SLUG,
 "titulo": "Sombrio: Grupo Açor Sul Catarinense faz serenata para a prefeita Gislaine Cunha",
 "subtitulo": "Homenagem foi divulgada pela prefeita na noite desta terça-feira (22); ela agradeceu a Dona Clair, em nome do grupo, e a Zan, gerente de Cultura, pela valorização das tradições do município",
 "resumo": "Prefeita de Sombrio, Gislaine Cunha, recebeu serenata do Grupo Açor Sul Catarinense na noite de terça (22) e agradeceu a parceria do grupo ao longo do ano",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
 "categoria": "Cultura", "categoria_key": "cultura",
 "data": "2026-12-23", "hora": HORA,
 "imagem": SLUG + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Grupo de cultura açoriana em serenata noturna, com trajes tradicionais, violas e acordeão. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Grupo de cultura açoriana em trajes tradicionais floridos fazendo serenata à noite na calçada de uma casa com luzes de Natal, com violões, acordeão e cantoras com partituras",
 "fonte_nome": "Prefeita de Sombrio, Gislaine Cunha, divulgação de 22/12/2026",
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": f"Cultura · Sombrio · 23/12, {HORA}", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SLUG + ".mp3", "corpo": corpo,
}
audio(art["audio"], art["titulo"] + ". " + " ".join(corpo))

# logo depois da Alpha fixada e do urgente do alerta laranja (02:31)
dados.insert(2, art)
pagina = gp.render_artigo(art, dados)
t_cards = cards("🎶 A serenata em Sombrio — o essencial", [
 ("📍 Onde", "Sombrio, em homenagem à prefeita Gislaine Cunha"),
 ("🕚 Quando", "Noite de terça-feira, 22/12, divulgado às 23h10"),
 ("🎻 Quem fez", "Grupo Açor Sul Catarinense, tradição açoriana da região"),
 ("🙏 Agradecimento", "A Dona Clair, em nome do grupo, e a Zan, gerente de Cultura"),
])
pagina = pagina.replace("<p>A prefeita de Sombrio, Gislaine Cunha, recebeu",
                        t_cards + "<p>A prefeita de Sombrio, Gislaine Cunha, recebeu", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{SLUG}-20261223.webp",
                        f"https://portal.livresom.com/images/{SLUG}-20261223-og.jpg")
travas(pagina, SLUG)
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    (BASE / "sitemap.xml").write_text(sm, encoding="utf-8")

sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 f"      </news:publication>\n      <news:publication_date>2026-12-23T{HORA}:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 "      <news:keywords>Sombrio, Cultura</news:keywords>\n    </news:news>\n  </url>\n")
idxn = sn.find("  <url>"); assert idxn > 0
if u not in sn:
    sn = sn[:idxn] + entrada + sn[idxn:]
limite = agora - timedelta(hours=48)
blocos = re.findall(r"  <url>.*?\n  </url>\n", sn, re.S)
vistos, manter, removidos = set(), [], []
for b in blocos:
    loc = re.search(r"<loc>([^<]+)</loc>", b).group(1)
    dt = datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>", b).group(1))
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=5):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", removidos)

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])
