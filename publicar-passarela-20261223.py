#!/usr/bin/env python3
"""Publica matéria+vídeo da nova passarela da Praia Central (Pimentel),
prévia aprovada pelo Maikon em 23/12/2026, selo REPORTAGEM."""
import html as H, importlib.util, json, shutil, subprocess
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
S = "balneario-gaivota-nova-passarela-acesso-praia-central-liberada"
PASTA = BASE / "instagram/passarela-praia-central-20261223"

def audio(mp3nome, voz, texto):
    mp3 = BASE / "audios" / mp3nome
    if mp3.exists(): print("audio existe", mp3nome); return
    bruto = mp3.with_name(".bruto-" + mp3nome)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:160]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0b3d5c,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(8,80,110,.25)}'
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
                  "&lt;style", "&lt;div", "&lt;h2",
                  "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, marca
    assert "/portal-leitor-compacto.css?v=4" in pagina
    assert "/portal-leitor-compacto.js?v=4" in pagina
    assert pagina.count('name="portal:audio"') == 1

# capa: frame original do vídeo, recorte 16:9 sem esticar
src = ImageOps.exif_transpose(Image.open(PASTA / "capa-passarela-praia-central-20261223-limpo.jpg")).convert("RGB")
w, h = src.size; alvo = int(w * 9 / 16); topo = max(0, int((h - alvo) * 0.35))
capa_im = src.crop((0, topo, w, topo + alvo)).resize((1200, 675), Image.LANCZOS)
dest = BASE / "images" / f"{S}-20261223.webp"
if not dest.exists():
    for q in (80, 74, 68, 62, 56, 50):
        capa_im.save(dest, "WEBP", quality=q, method=6)
        if dest.stat().st_size <= 120000: break
og = BASE / "images" / f"{S}-20261223-og.jpg"
if not og.exists():
    capa_im.resize((1200, 630)).save(og, "JPEG", quality=85, optimize=True)
poster = BASE / "images" / f"{S}-20261223-poster.jpg"
if not poster.exists():
    shutil.copy(PASTA / "capa-passarela-praia-central-20261223-limpo.jpg", poster)
print("capa", dest.stat().st_size, "og", og.stat().st_size, "poster", poster.stat().st_size)

video_rel = f"videos/campo/passarela-praia-central-20261223/{S}-20261223.mp4"
video_path = BASE / video_rel
video_path.parent.mkdir(parents=True, exist_ok=True)
shutil.copy(PASTA / "passarela-praia-central-gaivota-20261223-qualidade-limpo.mp4", video_path)
print("video", video_path.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert not any(d["slug"] == S for d in dados)
ordem_max = max(d.get("ordem", 0) for d in dados)
corpo = [
 "A nova passarela de acesso à Praia Central de Balneário Gaivota está liberada e já em uso por moradores, veranistas e banhistas. A estrutura foi construída ao lado esquerdo da Passarela Central, onde já havia um acesso de outros tempos, e passa a ser o caminho oficial para chegar à faixa de areia na área central da cidade.",
 "A mudança foi necessária porque a Passarela Central, devido às marés altas e à erosão provocada pelo fenômeno El Niño, que trouxe muitos prejuízos para a orla, não tem mais o acesso direto à Praia Central. Com a nova passarela, o acesso fica valendo pela rua Ruy Ramos, para quem vem pela Avenida Santa Catarina, com a Passarela Central e seus quiosques ao lado.",
 "A nova estrutura vai interligar o acesso com as demais passarelas: com a Central e também com as do lado norte, para a Magia da Sereia e a do Solar das Gaivotas. O pessoal já está usufruindo da obra, que traz mais mobilidade para a temporada e acessibilidade para quem chega à Praia Central, facilitando a vida de veranistas, moradores e banhistas que vêm para Balneário Gaivota.",
 "No vídeo acima, o repórter Jorge Pimentel mostra como ficou a obra, da entrada da passarela até a chegada na areia. Informações para o Portal LivreSom, Balneário Gaivota, Jorge Pimentel. Narração: repórter do Portal LivreSom."]
art = {
 "slug": S, "data": "2026-12-23", "hora": "12:05",
 "titulo": "Balneário Gaivota: nova passarela de acesso à Praia Central está liberada",
 "subtitulo": "Passarela Central perdeu o acesso à areia com as marés altas e a erosão do El Niño; nova estrutura ao lado, pela rua Ruy Ramos, já está em uso e interliga Central, Magia da Sereia e Solar das Gaivotas",
 "resumo": "Nova passarela de acesso à Praia Central de Balneário Gaivota está liberada e em uso, ao lado esquerdo da Passarela Central, com acessibilidade para a temporada",
 "cidade": "Balneário Gaivota", "cidade_key": "balneario-gaivota", "cidades_keys": ["gaivota"],
 "categoria": "Cidade", "categoria_key": "cidade",
 "imagem": S + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Nova passarela de acesso à Praia Central de Balneário Gaivota, já liberada para moradores e veranistas. Foto: Jorge Pimentel/Portal LivreSom",
 "imagem_tipo": "foto",
 "img_alt": "Nova passarela de madeira de acesso à Praia Central de Balneário Gaivota, com banhistas chegando à faixa de areia",
 "fonte_nome": "Jorge Pimentel, no local (Portal LivreSom)",
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": "Cidade · Balneário Gaivota · 23/12, 12:05",
 "autor": "Jorge Pimentel", "autor_url": "/pimentel.html",
 "autor_foto": "/jorge-pimentel-colunista-20261215-480.webp",
 "audio": S + ".mp3", "corpo": corpo, "ordem": ordem_max + 1,
}
audio(art["audio"], "avocado_v2:vdc_5723_pt_br_2324b424", art["titulo"] + ". " + " ".join(corpo))
dados.insert(1, art)
pagina = gp.render_artigo(art, dados)
t_cards = cards("🌉 Nova passarela — o essencial", [
 ("✅ Liberada", "Nova passarela de acesso à Praia Central já está em uso"),
 ("📍 Onde fica", "Ao lado esquerdo da Passarela Central, pela rua Ruy Ramos"),
 ("🌊 Por que mudou", "Passarela Central perdeu o acesso à areia com marés e erosão do El Niño"),
 ("🔗 Interliga", "Central, Magia da Sereia e Solar das Gaivotas, com acessibilidade"),
])
video_html = ('<h2 class="pl-servico-titulo">🎬 Veja como ficou a nova passarela</h2>'
 f'<figure class="artigo-foto"><video controls playsinline preload="metadata" '
 f'poster="../images/{S}-20261223-poster.jpg" style="width:100%;max-width:420px;aspect-ratio:9/16;'
 f'border-radius:16px;display:block;margin:0 auto;background:#000">'
 f'<source src="../{video_rel}" type="video/mp4"></video>'
 '<figcaption>Reportagem de Jorge Pimentel na nova passarela de acesso à Praia Central. Vídeo: Portal LivreSom</figcaption></figure>')
ancora = "<p>A nova passarela de acesso"
assert ancora in pagina
pagina = pagina.replace(ancora, t_cards + video_html + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{S}-20261223.webp",
                        f"https://portal.livresom.com/images/{S}-20261223-og.jpg")
travas(pagina)
(BASE / "noticias" / f"{S}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))

u = f"https://portal.livresom.com/noticias/{S}.html"
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n  </url>\n</urlset>")
    (BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
if u not in sn:
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n"
     "      <news:publication_date>2026-12-23T12:05:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     "      <news:keywords>Balneário Gaivota, Cidade</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    (BASE / "sitemap-news.xml").write_text(sn[:idx] + entrada + sn[idx:], encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])
