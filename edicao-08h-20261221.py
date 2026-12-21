#!/usr/bin/env python3
"""Edição das 08h de segunda, 21/12/2026 — Morro Grande (nova) + balneabilidade e tempo (mesmas URLs)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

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
    bruto.unlink()
    print("audio", slug_mp3, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"

# ---------- NOVA: MORRO GRANDE PONTO FACULTATIVO ----------
SLUG = "morro-grande-prefeitura-ponto-facultativo-24-31-dezembro"
assert SLUG not in {d["slug"] for d in dados}
CORPO = [
 "⏳ Validade deste serviço: ponto facultativo na quinta-feira, 24/12/2026, e na quinta-feira, 31/12/2026. Depois dessas datas, o expediente volta ao normal, salvo novo decreto.",
 "Quem precisa resolver algo na Prefeitura de Morro Grande deve se programar: as repartições públicas municipais terão ponto facultativo nos dias 24 e 31 de dezembro de 2026, as quintas-feiras de véspera de Natal e de Ano-Novo. A medida está no Decreto nº 120/2026, de 17 de dezembro, publicado no Diário Oficial dos Municípios de Santa Catarina.",
 "O decreto vale para todas as repartições públicas municipais de Morro Grande e entrou em vigor na data da publicação. O texto não detalha quais serviços essenciais, como saúde e coleta de lixo, seguem funcionando nos dois dias; o Portal LivreSom atualizará esta matéria assim que a Prefeitura confirmar o esquema de plantão.",
 "Serviço — onde: repartições públicas municipais de Morro Grande. Quando: quinta-feira, 24 de dezembro de 2026, e quinta-feira, 31 de dezembro de 2026. Como afeta o morador: atendimentos presenciais na Prefeitura devem ser antecipados para os dias de expediente normal, antes das vésperas.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina, Decreto nº 120/2026 da Prefeitura de Morro Grande. Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": SLUG,
 "titulo": "Prefeitura de Morro Grande decreta ponto facultativo nos dias 24 e 31 de dezembro; veja o que muda",
 "subtitulo": "Decreto nº 120/2026 vale para todas as repartições municipais nas vésperas de Natal e Ano-Novo; serviços essenciais ainda serão confirmados",
 "resumo": "Morro Grande terá ponto facultativo nas repartições municipais nos dias 24 e 31 de dezembro de 2026, segundo o Decreto nº 120/2026",
 "cidade": "Morro Grande", "cidade_key": "morro-grande",
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-21", "hora": "08:00",
 "imagem": "morro-grande-prefeitura-ponto-facultativo-24-31-dezembro-20261221.webp",
 "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Prédio de prefeitura de cidade pequena do sul catarinense, com portas fechadas, rua tranquila e morros verdes ao fundo",
 "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina (Decreto nº 120/2026, Prefeitura de Morro Grande)",
 "fonte_url": "", "destaque": False, "secao": "grid",
 "ordem": max(d.get("ordem", 0) for d in dados) + 1,
 "label": "Serviço · Morro Grande · 21/12, 08:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SLUG + ".mp3",
 "corpo": CORPO,
}
audio(SLUG + ".mp3", "avocado_v2:vdc_5723_pt_br_2324b424",
      art["titulo"] + ". " + " ".join(CORPO[1:]))
dados = [dados[0], art] + dados[1:]
pagina = gp.render_artigo(art, dados)
assert pagina.count('name="portal:audio"') == 1
cards_mg = (CARDS_CSS + '<h2 class="pl-servico-titulo">🏛️ Ponto facultativo em Morro Grande</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🎄 Quinta, 24/12</b><span>Véspera de Natal — repartições municipais fechadas</span></div>'
 '<div class="pl-servico-card"><b>🎆 Quinta, 31/12</b><span>Véspera de Ano-Novo — repartições municipais fechadas</span></div>'
 '<div class="pl-servico-card"><b>📄 Decreto nº 120/2026</b><span>Publicado no Diário Oficial dos Municípios em 17/12</span></div>'
 '<div class="pl-servico-card"><b>⚠️ Serviços essenciais</b><span>Saúde e coleta ainda serão confirmados pela Prefeitura</span></div>'
 '</div>')
marcador = "O decreto vale para todas"
assert marcador in pagina
pagina = pagina.replace(f"<p>{marcador}", cards_mg + f"<p>{marcador}", 1)
pagina = pagina.replace("https://portal.livresom.com/images/morro-grande-prefeitura-ponto-facultativo-24-31-dezembro-20261221.webp",
                        "https://portal.livresom.com/images/morro-grande-prefeitura-ponto-facultativo-24-31-dezembro-20261221-og.jpg")
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("morro grande pagina", len(pagina), "ordem", art["ordem"])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
sm = sm if u in sm else sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-21</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada_n = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
             "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
             "      </news:publication>\n      <news:publication_date>2026-12-21T08:00:00-03:00</news:publication_date>\n"
             f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
             "      <news:keywords>Morro Grande, Serviço</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada_n + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")

# ---------- ATUALIZAÇÃO BALNEABILIDADE (mesma URL) ----------
BAL = "balneabilidade-ima-200-pontos-proprios-sul-sc"
upd_bal = ("Atualização — 21/12/2026 hr08:00: o relatório nº 3 da temporada 2026/2027 do Instituto do Meio Ambiente de Santa Catarina (IMA), "
 "divulgado na sexta-feira (18), com coletas de 14 de dezembro nos pontos do sul, aponta em Balneário Gaivota seis pontos próprios para banho e um impróprio: "
 "o Ponto 02 da Praia das Gaivotas, em frente à Rua Espírito Santo, no lado esquerdo do córrego. Estão próprios os pontos em frente à Avenida Abílio Joaquim da Cunha, "
 "à Rua B, à Sétima Avenida, à Avenida Crespim João Pereira, à Avenida Brasília, na Praia Turimar, e à Rua Joinville. Em Araranguá, o Ponto 01 do Morro dos Conventos "
 "está próprio. Em Balneário Arroio do Silva, são cinco pontos próprios e um impróprio, o Ponto 01, em frente à Rua Apolônio Ireno Cardoso. Em Passo de Torres, "
 "a Praia de Passo de Torres, na Rua Blumenau, está própria, e o Braço Morto do Rio Mampituba, no monitoramento complementar, está impróprio. "
 "Em todo o litoral catarinense, são 194 pontos próprios, 73,8% dos 263 monitorados, e 69 impróprios. "
 "Serviço — onde: praias monitoradas de Balneário Gaivota, Araranguá, Balneário Arroio do Silva e Passo de Torres. Quando: relatório de 18 de dezembro de 2026, "
 "válido até o próximo boletim do IMA, divulgado às sextas-feiras na temporada. Como se orientar: evite o banho nos pontos impróprios sinalizados e, segundo o IMA, "
 "não entre no mar nas primeiras 24 a 48 horas após chuva intensa, principalmente perto de saídas de canais e córregos.")
for r in dados:
    if r["slug"] == BAL:
        assert not any(b.startswith("Atualização — 21/12/2026 hr08:00") for b in r["corpo"])
        r["titulo"] = "Balneabilidade em Balneário Gaivota: 6 dos 7 pontos estão próprios para banho; veja onde evitar"
        r["subtitulo"] = "Relatório nº 3 do IMA, de 18/12, aponta ponto impróprio em frente à Rua Espírito Santo; Araranguá, Arroio do Silva e Passo de Torres também têm pontos avaliados"
        r["resumo"] = "IMA aponta 6 dos 7 pontos de Balneário Gaivota próprios para banho; o impróprio fica em frente à Rua Espírito Santo, na Praia das Gaivotas"
        r["cidade"] = "Balneário Gaivota"; r["cidade_key"] = "gaivota"
        r["cidades_keys"] = ["gaivota", "ararangua", "arroio-do-silva", "passo-de-torres"]
        r["fonte_nome"] = "Instituto do Meio Ambiente de Santa Catarina (IMA), relatório nº 3 da temporada 2026/2027, de 18/12/2026"
        r["fonte_url"] = ""
        r["label"] = "Saúde · Balneário Gaivota · 11/12, 15:00"
        r["autor"] = "Maikon Cristian"; r["autor_url"] = "/maikon.html"
        r["autor_foto"] = "/maikon-cristian-colunista-20261216-480.webp"
        r["audio"] = BAL + "-v2.mp3"
        r["corpo"] = ["⏳ Validade deste serviço: relatório nº 3 do IMA, de 18/12/2026, com coletas de 14/12/2026 no sul, válido até o próximo boletim do IMA. Depois disso, confira a atualização mais recente.",
                      upd_bal,
                      "Relatório anterior — " + r["corpo"][0]] + r["corpo"][1:] + \
                     ["Por Maikon Cristian — Portal LivreSom, com informações do Instituto do Meio Ambiente de Santa Catarina (IMA). Narração: repórter do Portal LivreSom."]
        audio(BAL + "-v2.mp3", "avocado_v2:qvd_03311",
              "Balneabilidade em Balneário Gaivota: seis dos sete pontos estão próprios para banho; veja onde evitar. " + upd_bal +
              " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
        pag_bal = gp.render_artigo(r, dados)
        assert pag_bal.count('name="portal:audio"') == 1
        cards_bal = (CARDS_CSS + '<h2 class="pl-servico-titulo">🏖️ Pontos por município — relatório de 18/12</h2>'
         '<div class="pl-servico-cards">'
         '<div class="pl-servico-card"><b>✅ Balneário Gaivota — 6 próprios</b><span>Av. Abílio Joaquim da Cunha, Rua B, Sétima Avenida, Av. Crespim João Pereira, Av. Brasília (Turimar) e Rua Joinville</span></div>'
         '<div class="pl-servico-card"><b>⛔ Gaivota — 1 impróprio</b><span>Ponto 02 da Praia das Gaivotas, em frente à Rua Espírito Santo</span></div>'
         '<div class="pl-servico-card"><b>✅ Araranguá</b><span>Ponto 01 do Morro dos Conventos próprio para banho</span></div>'
         '<div class="pl-servico-card"><b>✅ Arroio do Silva — 5 próprios</b><span>Impróprio: Ponto 01, em frente à Rua Apolônio Ireno Cardoso</span></div>'
         '<div class="pl-servico-card"><b>✅ Passo de Torres</b><span>Praia de Passo de Torres (Rua Blumenau) própria; Braço Morto do Mampituba impróprio</span></div>'
         '<div class="pl-servico-card"><b>🌊 No estado</b><span>194 de 263 pontos próprios (73,8%), segundo o IMA</span></div>'
         '</div>')
        marcador = "Relatório anterior —"
        assert marcador in pag_bal
        pag_bal = pag_bal.replace(f"<p>{marcador}", cards_bal + f"<p>{marcador}", 1)
        (BASE / "noticias" / f"{BAL}.html").write_text(pag_bal, encoding="utf-8")
        print("balneabilidade pagina", len(pag_bal))
audio(BAL + "-v2.mp3", "avocado_v2:qvd_03311",
      "Balneabilidade em Balneário Gaivota: seis dos sete pontos estão próprios para banho; veja onde evitar. " + upd_bal +
      " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")

# ---------- ATUALIZAÇÃO TEMPO (mesma URL) ----------
TEMPO = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
upd_tempo = ("Atualização — 21/12/2026 hr08:00: a semana do Natal será de calor intenso no sul de Santa Catarina, incluindo Sombrio e Balneário Gaivota. "
 "Segundo o meteorologista Piter Scheuer, em boletim divulgado pelo Sulinfoco nesta segunda-feira (21) pela manhã, as máximas da semana ficam entre 34 e 35 graus, "
 "com sol na maior parte do período, trovoadas típicas de verão e temporais mais organizados e intensos no fim de semana, pela combinação de calor e umidade. "
 "Para esta segunda-feira, a Epagri/Ciram mantém aviso de temporais isolados válido até as 22h, com chuva intensa em curto período, raios, rajadas fortes de vento "
 "e possibilidade de granizo entre a tarde e a noite; o risco é baixo, segundo a Defesa Civil de Santa Catarina. O verão começa oficialmente hoje às 17h50. "
 "A MetSul Meteorologia, na previsão da semana do Sul, também indica pancadas de verão à tarde em Santa Catarina. Na terça-feira (22), o Litoral Sul pode chegar "
 "aos 35 graus, segundo o boletim nº 354/2026 da Defesa Civil. "
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: semana de 21 a 27 de dezembro de 2026, com temporais isolados principalmente à tarde e à noite; "
 "aviso da Epagri/Ciram até as 22h desta segunda (21). Como se proteger: hidrate-se, use protetor solar, evite exposição prolongada ao sol e, em rajadas de vento, "
 "não se abrigue debaixo de árvores. Em emergência, ligue 199, da Defesa Civil, ou 193, do Corpo de Bombeiros.")
pag = (BASE / "noticias" / f"{TEMPO}.html").read_text(encoding="utf-8")
assert "hr08:00" not in pag
ancora = "<p>Atualização — 21/12/2026 hr06:00"
assert ancora in pag
pag = pag.replace(ancora, f"<p>{upd_tempo}</p>\n        " + ancora, 1)
pag = pag.replace("/audios/" + TEMPO + "-v10.mp3", "/audios/" + TEMPO + "-v11.mp3")
assert pag.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{TEMPO}.html").write_text(pag, encoding="utf-8")
audio(TEMPO + "-v11.mp3", "avocado_v2:vdc_5723",
      "Semana de calor em Sombrio e Balneário Gaivota: máximas de até 35 graus e temporais de verão à tarde. " + upd_tempo +
      " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
for r in dados:
    if r["slug"] == TEMPO:
        r["audio"] = TEMPO + "-v11.mp3"
        r["corpo"] = [r["corpo"][0], upd_tempo] + r["corpo"][1:]
        print("tempo json atualizado")

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])
