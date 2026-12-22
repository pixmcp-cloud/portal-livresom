#!/usr/bin/env python3
"""Edição das 10h de terça, 22/12/2026 — coleta 09:21:
623 Turvo esporte balanço 2026 (nova, fonte primária Prefeitura de Turvo),
624 onda de calor SDC/SC até sábado (26), até 40°C qui (24)/sex (25) no
Litoral Sul — atualização da matéria do tempo na mesma URL, áudio -v16.
Segurados: 622 (590 ligações de esgoto, cidade sem confirmação), 625/626
(Criciúma, cota 10%), 613/618/620/621 em apuração. Expediente Gaivota
(Gaivota Online, Decreto "098") já publicado com Decreto 099 — sem duplicar.
Balneabilidade IMA segue relatório nº 3, de 18/12."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
ESPORTE = "avocado_v2:vdc_13210_pt_br"
CLIMA = "avocado_v2:vdc_5723"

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

def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(pagina, slug):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2",
                  "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, (slug, marca)
    assert "/portal-leitor-compacto.css?v=4" in pagina, slug
    assert "/portal-leitor-compacto.js?v=4" in pagina, slug
    assert pagina.count('name="portal:audio"') == 1, slug

def capa(slug, src):
    im = Image.open(src).convert("RGB").resize((1200, 675))
    webp = BASE / "images" / f"{slug}-20261222.webp"
    og = BASE / "images" / f"{slug}-20261222-og.jpg"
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
IMG = Path.home() / "workspace/imagine_media"

# ---- matéria nova: Turvo esporte (item 623) ----
slug = "turvo-esporte-balanco-2026-vereadores-professores-parceiros-prefeitura"
assert slug not in {d["slug"] for d in dados}
capa(slug, IMG / "media-generation-photo-realistic-news-photograp-0-f8d5c561-5e35-4b69-a488-bb9fdf8edc50.webp")
corpo = [
 "O Departamento Municipal de Esportes de Turvo reuniu na segunda-feira (21), na sala de reuniões da Prefeitura, vereadores, professores, equipe da administração, parceiros e apoiadores para apresentar as ações de 2026 e agradecer a quem participou das atividades ao longo do ano, segundo a Prefeitura de Turvo.",
 "O encontro foi conduzido pelo secretário de Cultura, Esporte e Turismo, Marcos Monteiro, e contou com o prefeito Heriberto Schmidt, o vice-prefeito Laerte Casagrande, o presidente da Câmara, Rogério Dagostin, a vereadora Cleonice Lima, a equipe do Departamento de Esportes, professores e a diretora da Escola Jorge Schutz, Pollyana Bez Batti.",
 "A Prefeitura apresenta o encontro como o fechamento do ano do esporte municipal e anuncia um desafio maior para 2027. Os números de atendidos, as modalidades oferecidas e o investimento de 2026 ainda serão detalhados pela administração, assim como o calendário de inscrições do próximo ano — o Portal LivreSom atualizará esta matéria quando os dados forem divulgados.",
 "Serviço — onde: sala de reuniões da Prefeitura de Turvo. Quando: segunda-feira, 21 de dezembro de 2026, com divulgação na manhã desta terça (22). Como afeta o morador: é o balanço do esporte municipal de 2026 e a preparação das atividades de 2027; quem participa das escolinhas e projetos deve acompanhar o calendário de inscrições que a Prefeitura vai divulgar.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Turvo. Narração: repórter do Portal LivreSom."]
art = {
 "slug": slug,
 "titulo": "Esporte de Turvo reúne vereadores, professores e parceiros e apresenta balanço de 2026",
 "subtitulo": "Encontro na sala de reuniões da Prefeitura, na segunda (21), fechou o ano do Departamento Municipal de Esportes e projetou um desafio maior para 2027",
 "resumo": "Departamento Municipal de Esportes de Turvo apresentou as ações de 2026 a vereadores, professores e parceiros na Prefeitura, na segunda (21); números e calendário de 2027 ainda serão detalhados",
 "cidade": "Turvo", "cidade_key": "turvo", "cidades_keys": ["turvo"],
 "categoria": "Esporte", "categoria_key": "esporte",
 "data": "2026-12-22", "hora": "10:00",
 "imagem": slug + "-20261222.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Reunião de balanço do esporte municipal em sala de prefeitura, com apresentação em telão, vereadores e professores ao redor da mesa e troféus e bolas em mesa lateral",
 "fonte_nome": "Prefeitura de Turvo (22/12/2026)", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Esporte · Turvo · 22/12, 10:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
audio(art["audio"], ESPORTE, art["titulo"] + ". " + " ".join(corpo))
dados.insert(1, art)
pagina = gp.render_artigo(art, dados)
t_cards = cards("🏆 Esporte de Turvo — balanço de 2026", [
 ("📍 Prefeitura de Turvo", "Encontro na sala de reuniões, na segunda-feira (21)"),
 ("🎤 Marcos Monteiro", "Secretário de Cultura, Esporte e Turismo conduziu a apresentação"),
 ("👥 Vereadores e professores", "Prefeito, vice, Câmara, equipe do esporte e parceiros presentes"),
 ("📅 Desafio 2027", "Números de 2026 e calendário de inscrições serão detalhados pela Prefeitura"),
])
pagina = pagina.replace("<p>O encontro foi conduzido", t_cards + "<p>O encontro foi conduzido", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}-20261222.webp",
                        f"https://portal.livresom.com/images/{slug}-20261222-og.jpg")
travas(pagina, slug)
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-22</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-22T10:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]

# ---- atualização matéria do tempo (item 624, mesma URL) ----
wslug = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
w = next(d for d in dados if d["slug"] == wslug)
w["titulo"] = "Onda de calor em Sombrio e Balneário Gaivota: Defesa Civil prevê até 40°C na véspera e no dia de Natal"
w["subtitulo"] = "Semana do Natal é a primeira onda de calor dos últimos meses em SC, até sábado (26); nesta terça (22) segue o aviso laranja do INMET para temporais até as 23h59"
w["resumo"] = "Defesa Civil de SC trata a semana do Natal como onda de calor até sábado (26), com até 40°C na quinta (24) e na sexta (25) em pontos do Litoral Sul; terça (22) tem temporais isolados à tarde"
w["corpo"][0] = "⏳ Validade deste alerta: onda de calor até sábado, 26/12/2026, segundo a Defesa Civil de Santa Catarina, com pico na quinta-feira (24) e na sexta-feira (25); aviso laranja (perigo) de tempestade do INMET nesta terça-feira, 22/12/2026, até as 23h59, incluindo Sombrio e Balneário Gaivota. Depois disso, considere encerrado e confira a atualização mais recente."
atualizacao = ("Atualização — 22/12/2026 hr10:00: a semana do Natal em Sombrio, Balneário Gaivota e em toda a AMESC é de onda de calor. Segundo a Secretaria de Estado da Proteção e Defesa Civil de Santa Catarina, é a primeira onda de calor registrada no estado nos últimos meses, com temperaturas pelo menos 5 graus acima da média histórica por cinco dias consecutivos, persistindo pelo menos até sábado (26), com o Litoral entre as áreas mais afetadas. Nesta terça-feira (22), as máximas ficam entre 30 e 34 graus na maior parte do estado; na quarta-feira (23), entre 33 e 37 graus; e na quinta-feira (24), véspera de Natal, e na sexta-feira (25), os termômetros podem alcançar 40 graus em pontos do Litoral Norte, do Baixo e Médio Vale do Itajaí e do Litoral Sul. Entre terça (22) e quinta (24), frentes frias pelo oceano favorecem temporais isolados no fim da tarde e no início da noite nas regiões litorâneas, com risco baixo a moderado, conforme a meteorologista Nicolle Reis, da Defesa Civil SC — e o INMET mantém o aviso laranja de tempestade para hoje até as 23h59. Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: onda de calor até sábado, 26 de dezembro, com pico na quinta (24) e na sexta (25). Como o morador se protege: procurar ambientes abaixo de 32 graus quando possível, beber água regularmente, reduzir a exposição direta ao sol e usar roupas leves e claras, segundo a Defesa Civil; para receber alertas por SMS, envie o CEP para 40199, e em emergência ligue 199.")
if not w["corpo"][1].startswith("Atualização — 22/12/2026 hr10:00"):
    w["corpo"].insert(1, atualizacao)
w["audio"] = wslug + "-v16.mp3"
audio(w["audio"], CLIMA, w["titulo"] + ". " + w["corpo"][0] + " " + atualizacao +
      " Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina e do INMET. Narração: repórter do Portal LivreSom.")
pagina = gp.render_artigo(w, dados)
w_cards = cards("🔥 Onda de calor — Sombrio, Gaivota e AMESC", [
 ("🌡️ Até 40°C qui (24) e sex (25)", "Pico da onda de calor em pontos do Litoral Sul, segundo a Defesa Civil de SC"),
 ("📅 Até sábado (26)", "Primeira onda de calor dos últimos meses, 5°C acima da média por cinco dias"),
 ("🟠 Terça com aviso laranja", "INMET mantém perigo de tempestade hoje até as 23h59, com temporais à tarde"),
 ("💧 Proteja-se do calor", "Água regularmente, menos sol direto e roupas leves e claras; alertas por SMS no 40199"),
])
pagina = pagina.replace("<p>Atualização — 22/12/2026 hr10:00", w_cards + "<p>Atualização — 22/12/2026 hr10:00", 1)
travas(pagina, wslug)
(BASE / "noticias" / f"{wslug}.html").write_text(pagina, encoding="utf-8")
print("pagina tempo atualizada", len(pagina))

(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])
