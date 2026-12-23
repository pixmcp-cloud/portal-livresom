#!/usr/bin/env python3
"""Publica ceia Natal CDL Criciúma (23/12/2026)."""
import html as H, importlib.util, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "tools"))
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
ML = Path.home() / "workspace/user/media_library"
S = "criciuma-ceia-natal-supermercados-aves-temperadas-gasto-medio"
HORA = "16:20"

def audio(mp3nome, voz, texto):
    mp3 = BASE / "audios" / mp3nome
    if mp3.exists(): print("audio existe", mp3nome); return
    bruto = mp3.with_name(".bruto-" + mp3nome)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:160]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, "voz diferente da oficial"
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

im = preparar("image/b9/b9b7f32bea4151ae164f5476c25c8d496eba958e55245a08c38d6abb5b6ac6bc.jpg",
              f"{S}-20261223.webp")
og = BASE / "images" / f"{S}-20261223-og.jpg"
if not og.exists(): im.resize((1200, 630)).save(og, "JPEG", quality=85, optimize=True)
print("og", og.stat().st_size)

# fonte curta
slug_curto = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "proximo", "CEIA2026"],
                            capture_output=True, text=True).stdout.strip()
reg = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "registrar", slug_curto,
                      "CDL Criciúma — site oficial", "https://www.cdlcri.com.br", S],
                     capture_output=True, text=True)
print(reg.stdout, reg.stderr); assert reg.returncode == 0
print("fonte curta", slug_curto)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert not any(d["slug"] == S for d in dados), "duplicidade"
ordem_max = max(d.get("ordem", 0) for d in dados)

corpo = [
 "As aves natalinas temperadas estão entre os itens mais procurados nos supermercados de Criciúma para a ceia de Natal, segundo a CDL Criciúma. Silvana Marcon, vice-presidente do Núcleo de Lojistas da São Luiz e proprietária do Mercado Marcon, está entre os comerciantes ouvidos pela entidade sobre a procura.",
 "Pesquisa da CNDL/SPC aponta gasto médio de R$ 351 com a ceia de Natal em 2026, contra R$ 338 no ano passado. O levantamento foi feito nas 27 capitais.",
 "O comércio de Criciúma atende na véspera de Natal, quinta-feira (24), das 9h às 17h. No dia 25 de dezembro, feriado de Natal, as lojas ficam fechadas.",
 "Redação Portal LivreSom, com informações da CDL Criciúma. Narração: repórter do Portal LivreSom."]
art = {
 "slug": S, "data": "2026-12-23", "hora": HORA,
 "titulo": "Criciúma: aves temperadas lideram procura para a ceia e gasto médio chega a R$ 351",
 "subtitulo": "Pesquisa CNDL/SPC mostra alta sobre os R$ 338 do ano passado; comércio atende dia 24 das 9h às 17h e fecha no Natal",
 "resumo": "Aves natalinas temperadas são as mais procuradas nos supermercados de Criciúma; gasto médio da ceia é de R$ 351 em 2026",
 "cidade": "Criciúma", "cidade_key": "criciuma",
 "cidades_keys": ["criciuma"],
 "categoria": "Economia", "categoria_key": "economia",
 "imagem": S + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa. Foto: CDL Criciúma",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Mesa de ceia de Natal com ave assada e acompanhamentos",
 "fonte_nome": "CDL Criciúma",
 "fontes": [{"titulo": "CDL Criciúma — site oficial", "slug_curto": slug_curto}],
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": f"Economia · Criciúma · 23/12, {HORA}",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S + ".mp3", "corpo": corpo, "ordem": ordem_max + 1,
}
audio(art["audio"], "avocado_v2:vdc_5723_pt_br_2324b424",
      art["titulo"] + ". " + " ".join(corpo))
dados[1:1] = [art]
t_cards = cards("🎄 Ceia de Natal em Criciúma — gasto e horário", [
 ("🍗 Aves temperadas", "Entre os itens mais procurados nos supermercados da cidade"),
 ("💰 R$ 351", "Gasto médio com a ceia em 2026, segundo pesquisa CNDL/SPC nas 27 capitais"),
 ("📈 R$ 338", "Era o gasto médio no ano passado"),
 ("🕘 24/12, 9h às 17h", "Horário do comércio de Criciúma na véspera de Natal"),
 ("🚪 25/12 fechado", "Lojas fechadas no feriado de Natal"),
])
pagina = gp.render_artigo(art, dados)
ancora = "<p>As aves natalinas"
assert ancora in pagina
pagina = pagina.replace(ancora, t_cards + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{S}-20261223.webp",
                        f"https://portal.livresom.com/images/{S}-20261223-og.jpg")
travas(pagina)
(BASE / "noticias" / f"{S}.html").write_text(pagina, encoding="utf-8")
print("pagina", S, len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{S}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n  </url>\n</urlset>", 1)
if u not in sn:
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n"
     f"      <news:publication_date>2026-12-23T{HORA}:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     "      <news:keywords>Criciúma, Economia</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])
