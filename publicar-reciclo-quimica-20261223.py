#!/usr/bin/env python3
"""Publica RECICLO Química balanço 2026 (23/12/2026)."""
import html as H, importlib.util, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "tools"))
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
ML = Path.home() / "workspace/user/media_library"
S = "morro-da-fumaca-reciclo-quimica-2-milhoes-litros-solventes-2026"
HORA = "14:35"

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

im = preparar("image/21/218d753fdff9826b351cc612d56650111a865dbb361f41528fbe6dace3e2f009.jpg",
              f"{S}-20261223.webp")
preparar("image/39/397a61392ef61f4cc04376eb52a2f8c8db70aa22eaf1aad461f88c36f73b9722.jpg",
         f"{S}-galpao-20261223.webp")
og = BASE / "images" / f"{S}-20261223-og.jpg"
if not og.exists(): im.resize((1200, 630)).save(og, "JPEG", quality=85, optimize=True)
print("og", og.stat().st_size)

# fonte curta
slug_curto = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "proximo", "RECICLO2026"],
                            capture_output=True, text=True).stdout.strip()
reg = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "registrar", slug_curto,
                      "RECICLO Química — site oficial", "https://www.reciclo.biz/news.php", S],
                     capture_output=True, text=True)
print(reg.stdout, reg.stderr); assert reg.returncode == 0
print("fonte curta", slug_curto)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert not any(d["slug"] == S for d in dados), "duplicidade"
ordem_max = max(d.get("ordem", 0) for d in dados)

corpo = [
 "A RECICLO Química, indústria de Morro da Fumaça, no sul de Santa Catarina, conclui 2026 com mais de dois milhões de litros de solventes recuperados e 530 toneladas de borra — resíduo gerado na recuperação dos solventes — encaminhadas à reciclagem.",
 "No ano, a empresa investiu R$ 6 milhões no parque fabril e ampliou em 40% a capacidade produtiva. Foram adquiridos dois destiladores novos e modernizados outros cinco, com aprimoramento do controle de qualidade e redução do consumo de água e energia no processo.",
 "A exportação cresceu 28,4% em 2026. Com a entrada na Argentina e no Equador, a indústria passou a atuar em 14 países.",
 "Segundo o CEO Alan Fabre, o ano exigiu mais planejamento diante das oscilações cambiais e da elevação dos custos de produção. Para 2027, a empresa projeta expandir a presença internacional, seguir modernizando a fábrica e investir no desenvolvimento profissional dos trabalhadores.",
 "Fundada em 1990 e na segunda geração de gestão, a RECICLO atua no ecossistema da flexografia, com recuperação de solventes e processadores, destinação de subprodutos e tratamento de efluentes químicos.",
 "Redação Portal LivreSom, com informações da RECICLO Química. Narração: repórter do Portal LivreSom."]
art = {
 "slug": S, "data": "2026-12-23", "hora": HORA,
 "titulo": "Indústria de Morro da Fumaça recupera mais de 2 milhões de litros de solventes em 2026",
 "subtitulo": "RECICLO Química investiu R$ 6 milhões no parque fabril, ampliou a capacidade em 40% e passou a atuar em 14 países",
 "resumo": "RECICLO Química, de Morro da Fumaça, fecha 2026 com mais de 2 milhões de litros de solventes recuperados e exportação em alta",
 "cidade": "Morro da Fumaça", "cidade_key": "regiao",
 "cidades_keys": ["sombrio", "gaivota", "ararangua", "arroio-do-silva", "criciuma", "ermo",
                  "jacinto-machado", "maracaja", "meleiro", "morro-grande", "passo-de-torres",
                  "praia-grande", "santa-rosa-do-sul", "sao-joao-do-sul", "timbe-do-sul",
                  "torres", "turvo"],
 "categoria": "Economia", "categoria_key": "economia",
 "imagem": S + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Parque fabril da RECICLO Química, em Morro da Fumaça. Foto: Divulgação",
 "imagem_tipo": "foto",
 "img_alt": "Vista aérea da fábrica da RECICLO Química em Morro da Fumaça, com a equipe reunida em frente ao prédio",
 "fonte_nome": "RECICLO Química",
 "fontes": [{"titulo": "RECICLO Química — site oficial", "slug_curto": slug_curto}],
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": f"Economia · Morro da Fumaça · 23/12, {HORA}",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S + ".mp3", "corpo": corpo, "ordem": ordem_max + 1,
}
audio(art["audio"], "avocado_v2:vdc_5723_pt_br_2324b424",
      art["titulo"] + ". " + " ".join(corpo))
dados[1:1] = [art]
t_cards = cards("♻️ RECICLO Química em 2026 — os números", [
 ("🧪 +2 milhões de litros", "Solventes recuperados ao longo de 2026"),
 ("🏭 530 toneladas", "De borra, resíduo da recuperação, encaminhadas à reciclagem"),
 ("💰 R$ 6 milhões", "Investidos no parque fabril; capacidade produtiva ampliada em 40%"),
 ("🌎 14 países", "Exportação cresceu 28,4%; Argentina e Equador entraram na operação"),
 ("🔧 7 destiladores", "Dois novos e cinco modernizados, com menos consumo de água e energia"),
 ("📅 2027", "Projeção de expandir a presença internacional e seguir modernizando a fábrica"),
])
galeria = (f'<figure style="margin:18px 0"><img src="/images/{S}-galpao-20261223.webp" '
 'alt="Galpão da RECICLO Química com destiladores e contêineres de solventes" '
 'style="width:100%;height:auto;border-radius:14px" loading="lazy">'
 '<figcaption style="font-size:.9rem;opacity:.8;margin-top:6px">Destiladores e contêineres '
 'no galpão da RECICLO Química. Foto: Divulgação</figcaption></figure>')
pagina = gp.render_artigo(art, dados)
ancora = "<p>A RECICLO Química"
assert ancora in pagina
pagina = pagina.replace(ancora, t_cards + ancora, 1)
ancora2 = "<p>Fundada em 1990"
assert ancora2 in pagina
pagina = pagina.replace(ancora2, galeria + ancora2, 1)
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
     "      <news:keywords>Morro da Fumaça, Economia</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])
