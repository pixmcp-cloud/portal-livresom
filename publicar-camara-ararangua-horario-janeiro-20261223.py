#!/usr/bin/env python3
"""Publica Câmara de Araranguá horário especial janeiro/2027 (23/12/2026)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
ML = Path.home() / "workspace/user/media_library"
S = "ararangua-camara-horario-especial-janeiro-2027-portaria-074-posse-mesa-diretora"
HORA = "13:20"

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
                  "&lt;style", "&lt;div", "&lt;h2", "/leitor-noticias.", "/portal-player-editorial."):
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

src = ImageOps.exif_transpose(Image.open(
    ML / "image/d4/d42b7a8c7e8fc88f9fe8335e82d378225d4f563f57c0fd26734318875af8361c.jpg")).convert("RGB")
w, h = src.size; alvo = int(w * 9 / 16)
topo = max(0, min(h - alvo, int((h - alvo) * 0.45))) if h > alvo else 0
im = src.crop((0, topo, w, topo + alvo)).resize((1200, 675))
salvar_webp(im, BASE / "images" / f"{S}-20261223.webp")
og = BASE / "images" / f"{S}-20261223-og.jpg"
if not og.exists(): im.resize((1200, 630)).save(og, "JPEG", quality=85, optimize=True)
print("og", og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert not any(d["slug"] == S for d in dados), "duplicidade"
ordem_max = max(d.get("ordem", 0) for d in dados)

corpo = [
 "A Câmara de Vereadores de Araranguá terá horário especial de funcionamento entre os dias 11 e 31 de janeiro de 2027, conforme estabelece a Portaria nº 074/2026.",
 "Durante o período, o atendimento ao público e as atividades administrativas ocorrerão de segunda a sexta-feira, das 7h às 13h.",
 "O Legislativo está atualmente em recesso e retomará suas atividades no dia 11 de janeiro, já com o horário especial. A medida foi oficializada nesta quarta-feira (23).",
 "No calendário legislativo de 2027, as sessões ordinárias da Câmara de Vereadores terão início no dia 1º de fevereiro, às 19h, no Plenário Altícimo Tournier.",
 "Antes disso, no dia 4 de janeiro, às 19h, será realizada sessão solene para a posse da nova Mesa Diretora, responsável pela condução dos trabalhos legislativos no biênio 2027-2028.",
 "A nova composição da Mesa Diretora será formada por Paulinho Souza, presidente; Carlos da Funerária, 1º vice-presidente; Neno Fontoura, 2º vice-presidente; Douglas Michels, 1º secretário; e Samuca, 2º secretário.",
 "Redação Portal LivreSom, com informações da Câmara de Vereadores de Araranguá. Narração: repórter do Portal LivreSom."]
art = {
 "slug": S, "data": "2026-12-23", "hora": HORA,
 "titulo": "Câmara de Araranguá terá horário especial de atendimento durante o mês de janeiro",
 "subtitulo": "De 11 a 31 de janeiro de 2027, atendimento ao público será de segunda a sexta, das 7h às 13h; posse da nova Mesa Diretora é dia 4 de janeiro",
 "resumo": "Câmara de Araranguá define horário especial em janeiro de 2027, das 7h às 13h, e sessão solene de posse da Mesa Diretora no dia 4",
 "cidade": "Araranguá", "cidade_key": "ararangua", "cidades_keys": ["ararangua"],
 "categoria": "Política", "categoria_key": "politica",
 "imagem": S + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Recepção e protocolo da Câmara de Vereadores de Araranguá. Foto: Divulgação",
 "imagem_tipo": "foto",
 "img_alt": "Balcão de recepção e protocolo da Câmara de Vereadores de Araranguá, com o Balcão da Cidadania ao fundo",
 "fonte_nome": "Câmara de Vereadores de Araranguá (Portaria nº 074/2026)",
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": f"Política · Araranguá · 23/12, {HORA}",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S + ".mp3", "corpo": corpo, "ordem": ordem_max + 1,
}
audio(art["audio"], "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k",
      art["titulo"] + ". " + " ".join(corpo))
dados[1:1] = [art]
t_cards = cards("🏛️ Câmara de Araranguá — o essencial", [
 ("🕖 11 a 31 de janeiro", "Horário especial: segunda a sexta, das 7h às 13h (Portaria nº 074/2026)"),
 ("🌴 Recesso e retorno", "Legislativo em recesso; atividades voltam em 11 de janeiro, já no horário especial"),
 ("🎖️ Posse da Mesa — 4/01, 19h", "Sessão solene: Paulinho Souza presidente; Carlos da Funerária 1º vice; Neno Fontoura 2º vice; Douglas Michels 1º secretário; Samuca 2º secretário"),
 ("📅 Sessões ordinárias", "Começam em 1º de fevereiro, às 19h, no Plenário Altícimo Tournier"),
])
pagina = gp.render_artigo(art, dados)
ancora = "<p>A Câmara de Vereadores de Araranguá terá"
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
     "      <news:keywords>Araranguá, Política</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])
