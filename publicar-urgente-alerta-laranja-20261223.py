#!/usr/bin/env python3
"""URGENTE 23/12/2026 madrugada — alerta laranja INMET Sombrio/Gaivota.
Fontes primárias verificadas ~02:24: INMET avisos 56808 (laranja, 23/12
00:00-23:59) e 56807 (amarelo, 23/12-24/12 23:59), municípios confirmados;
Defesa Civil SC onda de calor 22-26/12. Corrige também a matéria do tempo
antiga na mesma URL (bloco datado + áudio v17)."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723"  # Solemn Pillar — Clima/Tempo
SLUG = "sombrio-balneario-gaivota-alerta-laranja-inmet-tempestade-hoje-23-dezembro"
OLD = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
CAPA_SRC = BASE / "instagram/capas-urgente-20261223/media-generation-foto-jornal-stica-realista-em-0-232f6146-b93a-4774-9b63-fad47d0360e0.webp"
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
HORA = agora.strftime("%H:%M")
print("hora publicação", HORA)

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
    assert VOZ in x.stdout, "voz diferente da oficial Clima/Tempo"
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

# capa inédita foto-realista (rua sob temporal; conferida contra capas recentes
# do site e do Instagram — sem repetição, sem desenho, sem portal de entrada)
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
 "⏳ Validade deste alerta: aviso laranja (perigo) de tempestade do INMET nesta quarta-feira, 23/12/2026, das 0h às 23h59, incluindo Sombrio e Balneário Gaivota; aviso amarelo (perigo potencial) de hoje até quinta-feira, 24/12/2026, às 23h59; onda de calor da Defesa Civil de Santa Catarina até sábado, 26/12/2026. Depois disso, considere encerrado e confira a atualização mais recente.",
 "Sombrio e Balneário Gaivota estão sob aviso laranja de tempestade do Instituto Nacional de Meteorologia (INMET) durante toda esta quarta-feira (23), até as 23h59. É o nível de perigo, um degrau acima do amarelo: o aviso prevê chuva entre 30 e 60 milímetros por hora, ou de 50 a 100 milímetros ao longo do dia, ventos intensos de 60 a 100 km/h e possibilidade de queda de granizo nas duas cidades.",
 "Com esse volume de chuva e vento, o INMET aponta risco de corte de energia elétrica, estragos em plantações, queda de árvores e alagamentos. Para quem está na rua, no trabalho ou voltando para casa, a recomendação é redobrar o cuidado nos deslocamentos, evitar áreas alagadas e ficar longe de árvores, postes e estruturas que o vento possa derrubar durante as rajadas mais fortes.",
 "O tempo segue instável também na véspera de Natal. Um segundo aviso do INMET, amarelo — o nível de perigo potencial —, vale de hoje até quinta-feira (24), às 23h59, incluindo Sombrio e Balneário Gaivota, com chuva de 20 a 30 milímetros por hora, podendo chegar a 50 milímetros no dia, ventos de 40 a 60 km/h e chance de granizo. Ou seja: mesmo quando o laranja de hoje terminar, a quinta-feira ainda pede atenção.",
 "Ao mesmo tempo, a Defesa Civil de Santa Catarina mantém a onda de calor entre terça-feira (22) e sábado (26), com risco moderado a alto para calor intenso a partir desta quarta-feira (23). As máximas ficam entre 35 e 39 graus, podendo passar de 40 graus em pontos do Litoral, e os temporais isolados tendem a aparecer nas tardes e noites. É a combinação típica do verão: calor forte durante o dia e temporal no fim da tarde.",
 "Serviço — onde: Sombrio e Balneário Gaivota. Quando: alerta laranja hoje, quarta-feira (23), até as 23h59; alerta amarelo até quinta-feira (24), às 23h59; calor intenso até sábado (26). Como se proteger: em rajadas de vento, não se abrigue debaixo de árvores nem estacione perto de torres e placas; desligue aparelhos elétricos se for possível; não atravesse ruas ou pontes alagadas; hidrate-se e evite esforço no sol forte. Emergências: Defesa Civil pelo 199 e Corpo de Bombeiros pelo 193. Para receber os alertas oficiais no celular, envie o CEP da sua rua por SMS para 40199.",
 "Por Maikon Cristian — Portal LivreSom, com informações do INMET e da Secretaria de Estado da Proteção e Defesa Civil de Santa Catarina. Narração: repórter do Portal LivreSom."]
art = {
 "slug": SLUG,
 "titulo": "Sombrio e Balneário Gaivota sob alerta laranja de tempestade do INMET nesta quarta (23)",
 "subtitulo": "Aviso de perigo vale hoje até as 23h59, com chuva de até 100 mm no dia, ventos de 60 a 100 km/h e granizo; amarelo segue até quinta (24) e o calor pode passar de 40°C no Litoral",
 "resumo": "INMET coloca Sombrio e Balneário Gaivota em alerta laranja de tempestade nesta quarta (23), até as 23h59: chuva de 50 a 100 mm no dia, ventos de até 100 km/h e granizo",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Clima", "categoria_key": "clima",
 "data": "2026-12-23", "hora": HORA,
 "imagem": SLUG + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Rua de cidade do litoral sul sob temporal, com chuva intensa e árvores dobradas pelo vento. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Rua residencial de cidade pequena do litoral sul catarinense sob tempestade, com chuva intensa, céu escuro, árvores dobradas pelo vento, água acumulada no asfalto e carro com faróis acesos",
 "fonte_nome": "INMET, avisos de tempestade de 22/12/2026; Secretaria de Estado da Proteção e Defesa Civil de Santa Catarina, onda de calor de 22 a 26/12/2026",
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1, "urgente": True,
 "label": f"Clima · Sombrio e Balneário Gaivota · 23/12, {HORA}", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SLUG + ".mp3", "corpo": corpo,
}
audio(art["audio"], art["titulo"] + ". " + " ".join(corpo))

# --- correção da matéria do tempo antiga, mesma URL, sem mudar slug/data ---
old = next(d for d in dados if d["slug"] == OLD)
assert "23/12/2026" not in " ".join(old["corpo"]), "correção já aplicada?"
bloco = ("Atualização — 23/12/2026, na madrugada: o INMET elevou para laranja, o nível de perigo, o aviso de tempestade desta quarta-feira (23) em Sombrio e Balneário Gaivota, válido das 0h às 23h59, com chuva entre 30 e 60 milímetros por hora, ou de 50 a 100 milímetros no dia, ventos de 60 a 100 km/h e possibilidade de granizo, com risco de corte de energia, queda de árvores e alagamentos. Um aviso amarelo, de perigo potencial, segue valendo de hoje até quinta-feira (24), às 23h59. A Defesa Civil de Santa Catarina mantém a onda de calor até sábado (26), com risco moderado a alto para calor intenso a partir de hoje e máximas de 35 a 39 graus, podendo passar de 40 graus em pontos do Litoral. Em emergência, ligue 199 para a Defesa Civil ou 193 para o Corpo de Bombeiros.")
old["corpo"][0] = ("⏳ Validade deste alerta: aviso laranja (perigo) de tempestade do INMET nesta quarta-feira, 23/12/2026, das 0h às 23h59, incluindo Sombrio e Balneário Gaivota; aviso amarelo (perigo potencial) até quinta-feira, 24/12/2026, às 23h59; onda de calor da Defesa Civil de Santa Catarina até sábado, 26/12/2026, com pico na quinta-feira (24) e na sexta-feira (25). Depois disso, considere encerrado e confira a atualização mais recente.")
old["corpo"] = [old["corpo"][0], bloco] + old["corpo"][1:]
old["subtitulo"] = "Semana do Natal é a primeira onda de calor dos últimos meses em SC, até sábado (26); nesta quarta (23) Sombrio e Gaivota estão sob aviso laranja do INMET para tempestade, até as 23h59"
old["resumo"] = "Defesa Civil de SC trata a semana do Natal como onda de calor até sábado (26), com até 40°C na quinta (24) e na sexta (25) em pontos do Litoral Sul; quarta (23) tem alerta laranja de tempestade do INMET"
old["fonte_nome"] = "Defesa Civil de SC, onda de calor de 22 a 26/12/2026; INMET, avisos de tempestade de 22/12/2026"
old["label"] = f"Clima · Sombrio e Balneário Gaivota · 23/12, {HORA}"
old["audio"] = OLD + "-v17.mp3"
audio(old["audio"], old["titulo"] + ". " + old["corpo"][0] + " " + bloco +
      " Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")

dados.insert(1, art)  # logo depois da Alpha fixada
pagina = gp.render_artigo(art, dados)
t_cards = cards("🟠 Alerta laranja hoje — o essencial", [
 ("📍 Onde", "Sombrio e Balneário Gaivota, incluídas nominalmente no aviso do INMET"),
 ("🕛 Até quando", "Hoje, quarta-feira (23/12), das 0h às 23h59"),
 ("🌧️ Chuva e vento", "30 a 60 mm por hora, ou 50 a 100 mm no dia; ventos de 60 a 100 km/h e granizo"),
 ("⚠️ Riscos", "Corte de energia, estragos em plantações, queda de árvores e alagamentos"),
])
pagina = pagina.replace("<p>Sombrio e Balneário Gaivota estão sob aviso laranja",
                        t_cards + "<p>Sombrio e Balneário Gaivota estão sob aviso laranja", 1)
d_cards = cards("🛡️ Como se proteger hoje e amanhã", [
 ("🟡 Quinta (24)", "Aviso amarelo até as 23h59: chuva de até 50 mm no dia e ventos de 40 a 60 km/h"),
 ("🌡️ Calor", "Risco moderado a alto a partir de hoje; máximas de 35 a 39°C, acima de 40°C em pontos do Litoral"),
 ("🌳 No temporal", "Longe de árvores, postes e placas; nada de atravessar rua ou ponte alagada"),
 ("📱 Emergências", "Defesa Civil 199 · Bombeiros 193 · alertas no celular: SMS com o CEP para 40199"),
])
pagina = pagina.replace("<p>Serviço — onde: Sombrio e Balneário Gaivota. Quando: alerta laranja",
                        d_cards + "<p>Serviço — onde: Sombrio e Balneário Gaivota. Quando: alerta laranja", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{SLUG}-20261223.webp",
                        f"https://portal.livresom.com/images/{SLUG}-20261223-og.jpg")
travas(pagina, SLUG)
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina urgente", len(pagina))

pagina_old = gp.render_artigo(old, dados)
travas(pagina_old, OLD)
(BASE / "noticias" / f"{OLD}.html").write_text(pagina_old, encoding="utf-8")
print("pagina antiga corrigida", len(pagina_old))

# rodapé da home: edição regional mais recente
idx = (BASE / "index.html").read_text(encoding="utf-8")
idx2 = idx.replace("Conteúdo atualizado em 22/12/2026.", "Conteúdo atualizado em 23/12/2026.", 1)
assert idx2 != idx or "Conteúdo atualizado em 23/12/2026." in idx
(BASE / "index.html").write_text(idx2, encoding="utf-8")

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
 "      <news:keywords>Sombrio, Balneário Gaivota, Clima</news:keywords>\n    </news:news>\n  </url>\n")
idxn = sn.find("  <url>"); assert idxn > 0
if u not in sn:
    sn = sn[:idxn] + entrada + sn[idxn:]
# poda: só últimas 48h, sem duplicata/futura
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
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]], "hora", HORA)
