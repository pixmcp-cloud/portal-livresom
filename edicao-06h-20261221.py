#!/usr/bin/env python3
"""Edição das 06h de segunda, 21/12/2026 — Bom Dia AMESC + atualização tempo + SC-108."""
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

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert "bom-dia-amesc-2026-12-21" not in {d["slug"] for d in dados}, "Bom Dia já existe"

# ---------- BOM DIA AMESC 21/12 ----------
SLUG = "bom-dia-amesc-2026-12-21"
CORPO = [
 "⏳ Validade deste serviço: segunda-feira, 21/12/2026. Temporais isolados podem voltar entre a tarde e o início da noite, com risco baixo, segundo a Defesa Civil de Santa Catarina. Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para esta segunda-feira, 21 de dezembro de 2026, primeiro dia do verão, com prioridade para Sombrio e Balneário Gaivota.",
 "TEMPO: a segunda começa com tempo firme e poucas nuvens em Sombrio e Balneário Gaivota, com mínima de 21 graus e máxima de 29 graus nas duas cidades, segundo o modelo da MET Norway atualizado nesta madrugada. O verão começa oficialmente às 17h50 de hoje, conforme a Epagri/Ciram, e o índice ultravioleta chega ao nível extremo na Gaivota: quem for à praia deve evitar o sol entre 10h e 16h, usar protetor e se hidratar. À tarde, o calor e a umidade voltam a trazer condições para temporais isolados entre a tarde e o início da noite na região, com risco baixo para destelhamentos, queda de galhos e alagamentos pontuais, segundo o boletim nº 354/2026 da Defesa Civil de Santa Catarina. Na terça-feira (22), o Litoral Sul pode chegar aos 35 graus, e o INMET mantém aviso amarelo de tempestade para parte de Santa Catarina; o Portal LivreSom atualizará a previsão assim que a lista de municípios for confirmada.",
 "AGENDA DE HOJE — BALNEÁRIO GAIVOTA: às 10h, a Prefeitura entrega oficialmente o novo Posto de Guarda-Vidas Central, na Avenida Beira-Mar, no Centro. A estrutura de 160 metros quadrados tem sala de observação elevada, com vista panorâmica da areia e do mar, e a cerimônia é aberta à comunidade. À noite, às 18h, a Câmara de Vereadores vota a presidência da Casa; o resultado você confere aqui no Portal LivreSom.",
 "AGENDA DE HOJE — SOMBRIO: termina nesta segunda-feira o prazo para pedir isenção da taxa dos dois processos seletivos da Prefeitura, para quem tem baixa renda ou é doador de medula óssea. As inscrições dos editais de Educação, Cultura e Esportes e de Saúde e Administração seguem abertas até 6 de janeiro, pela Legalle Concursos, com taxas de 80 a 120 reais para quem não tem isenção.",
 "MANCHETES DA NOITE: Sombrio se despediu do Natal Encantado 2026 com o Calçadão lotado no show do Dazaranha, na Rua Coberta, na noite de domingo. Patrick Teixeira, de Sombrio, nocauteou Binho de Jesus aos 2 minutos e 17 segundos do terceiro round, na luta principal do FMS Fight Night 13, no Mercadão de São Paulo, e chegou a 37 vitórias na carreira. Na bocha de Balneário Gaivota, a equipe Elevadores Castelo, de Criciúma, venceu a final do Bar do Nelson e levou o prêmio de 20 mil reais.",
 "FINANCEIRO: no último pregão, sexta-feira, o dólar comercial fechou a 5 reais e 66 centavos, em queda de 0,33% no dia e de 1,59% na semana, e o Ibovespa ficou praticamente estável, aos 165.061 pontos, segundo a B3 e o UOL Economia. O mercado volta a abrir nesta segunda-feira.",
 "HORÓSCOPO: a previsão desta segunda-feira, 21 de dezembro, para os 12 signos está na página do Horóscopo do Portal LivreSom, com a taróloga Madame Astra — personalidade de cada signo, orientação para o dia, amor, trabalho e sorte, com áudio de cada signo para ouvir e compartilhar.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, da Epagri/Ciram, da MET Norway, do INMET e das prefeituras de Sombrio e Balneário Gaivota. Narração: repórter do Portal LivreSom.",
]
CARDS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>'
 '<h2 class="pl-servico-titulo">☀️ O dia em Sombrio e Balneário Gaivota</h2><div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🌡️ 21°C a 29°C</b><span>Sol e poucas nuvens hoje nas duas cidades; UV extremo na Gaivota — evite o sol das 10h às 16h</span></div>'
 '<div class="pl-servico-card"><b>🛟 10h — Gaivota</b><span>Entrega do novo Posto de Guarda-Vidas Central, na Av. Beira-Mar, Centro</span></div>'
 '<div class="pl-servico-card"><b>🏛️ 18h — Gaivota</b><span>Votação da presidência da Câmara de Vereadores</span></div>'
 '<div class="pl-servico-card"><b>📝 Sombrio</b><span>Isenção da taxa dos processos seletivos vence hoje; inscrições até 06/01</span></div>'
 '<div class="pl-servico-card"><b>⛈️ À tarde</b><span>Temporais isolados entre a tarde e o início da noite, risco baixo (Defesa Civil SC)</span></div>'
 '<div class="pl-servico-card"><b>🔥 Terça (22)</b><span>Litoral Sul pode chegar a 35°C; aviso amarelo do INMET para parte de SC</span></div>'
 '</div>')
art = {
 "slug": SLUG,
 "titulo": "Bom dia, AMESC: primeiro dia de verão com sol, calor de até 29°C e UV extremo em Sombrio e Balneário Gaivota — 21/12",
 "subtitulo": "Posto de Guarda-Vidas Central é entregue hoje às 10h na Gaivota, Câmara vota a presidência às 18h e isenção dos seletivos de Sombrio vence nesta segunda",
 "resumo": "Primeiro dia de verão em Sombrio e Balneário Gaivota: sol, 21°C a 29°C e UV extremo; agenda do dia, manchetes da noite, financeiro e horóscopo",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-21", "hora": "06:00",
 "imagem": "bom-dia-amesc-2026-12-21.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Bom dia AMESC — Portal LivreSom",
 "imagem_tipo": "arte-programa",
 "img_alt": "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de segunda-feira, 21 de dezembro de 2026, às 6h",
 "fonte_nome": "Defesa Civil de Santa Catarina, Epagri/Ciram, MET Norway e INMET",
 "fonte_url": "", "destaque": False, "secao": "grid",
 "ordem": max(d.get("ordem", 0) for d in dados) + 1,
 "label": "Serviço · Sombrio · 21/12, 06:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SLUG + ".mp3",
 "corpo": CORPO,
}
audio(SLUG + ".mp3", "avocado_v2:vdc_5723_pt_br_2324b424", art["titulo"] + ". " + " ".join(CORPO[1:]))
dados = [dados[0], art] + dados[1:]
pagina = gp.render_artigo(art, dados)
assert pagina.count('name="portal:audio"') == 1
marcador = "AGENDA DE HOJE — BALNEÁRIO GAIVOTA"
assert marcador in pagina
pagina = pagina.replace(f"<p>{marcador}", CARDS + f"<p>{marcador}", 1)
pagina = pagina.replace("https://portal.livresom.com/images/bom-dia-amesc-2026-12-21.webp",
                        "https://portal.livresom.com/images/bom-dia-amesc-2026-12-21-og.jpg")
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("bom dia pagina", len(pagina), "ordem", art["ordem"])

# sitemaps (só a matéria nova; atualizações mantêm URL/data)
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
assert u not in sm and u not in sn
sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-21</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada_n = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
             "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
             "      </news:publication>\n      <news:publication_date>2026-12-21T06:00:00-03:00</news:publication_date>\n"
             f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
             "      <news:keywords>Sombrio, Balneário Gaivota, Serviço</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
sn = sn[:idx] + entrada_n + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")

# ---------- ATUALIZAÇÃO TEMPO (mesma URL) ----------
TEMPO = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
upd_tempo = ("Atualização — 21/12/2026 hr06:00: o primeiro dia do verão começa com sol e poucas nuvens em Sombrio e Balneário Gaivota, "
 "com mínima de 21°C e máxima de 29°C nas duas cidades e índice ultravioleta extremo na Gaivota, segundo o modelo da MET Norway atualizado nesta madrugada. "
 "O verão começa oficialmente às 17h50 de hoje, conforme a Epagri/Ciram. À tarde, o calor e a umidade voltam a trazer condições para temporais isolados "
 "entre a tarde e o início da noite na região da AMESC, com risco baixo, segundo o boletim nº 354/2026 da Defesa Civil de Santa Catarina, elaborado no domingo (20) às 05h. "
 "Quem for à praia deve evitar o sol entre 10h e 16h pelo UV extremo, usar protetor e se hidratar. Na terça-feira (22), o Litoral Sul pode chegar aos 35°C à tarde, "
 "e o INMET mantém aviso amarelo de tempestade, de perigo potencial, para parte de Santa Catarina, com chuva de 20 a 30 milímetros por hora, ventos de 40 a 60 km/h e possibilidade de granizo. "
 "O Portal LivreSom atualizará esta matéria assim que a lista de municípios do aviso de terça for confirmada e com o novo boletim da Defesa Civil. "
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: segunda-feira, 21 de dezembro de 2026, com temporais isolados entre a tarde e o início da noite. "
 "Em emergência, ligue 199, da Defesa Civil, ou 193, do Corpo de Bombeiros.")
pag = (BASE / "noticias" / f"{TEMPO}.html").read_text(encoding="utf-8")
assert "hr06:00" not in pag
ancora = "<p>Atualização — 21/12/2026 hr01:00"
assert ancora in pag
pag = pag.replace(ancora, f"<p>{upd_tempo}</p>\n        " + ancora, 1)
pag = pag.replace("/audios/" + TEMPO + "-v9.mp3", "/audios/" + TEMPO + "-v10.mp3")
assert pag.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{TEMPO}.html").write_text(pag, encoding="utf-8")
audio(TEMPO + "-v10.mp3", "avocado_v2:vdc_5723",
      "Tempo em Sombrio e Balneário Gaivota nesta segunda, 21 de dezembro: primeiro dia de verão, sol, calor de até 29 graus e UV extremo. " + upd_tempo +
      " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
for r in dados:
    if r["slug"] == TEMPO:
        r["audio"] = TEMPO + "-v10.mp3"
        r["corpo"] = [r["corpo"][0], upd_tempo] + [b for b in r["corpo"][1:] if not b.startswith("Atualização — 21/12/2026 hr06:00")]
        print("tempo json atualizado")

# ---------- ATUALIZAÇÃO SC-108 (mesma URL) ----------
SC = "criciuma-jovem-20-anos-morre-tres-feridos-colisao-sc-108-arquimedes-naspolini"
upd_sc = ("Atualização — 21/12/2026 hr06:00: o jovem que morreu na colisão frontal de sábado (19) na SC-108, em Criciúma, foi identificado como Emanoel Bento David, de 20 anos, "
 "condutor do Renault Clio, segundo o Giro News, com informações da Polícia Militar Rodoviária e do Portal Engeplus. O velório foi na Capela Mortuária do Cemitério do bairro São Simão, "
 "com despedida no domingo (20) às 15h e sepultamento no cemitério local. Os três ocupantes do SpaceFox seguem em atendimento no Hospital São José; o estado de saúde deles não foi divulgado oficialmente. "
 "O Portal LivreSom atualizará esta matéria assim que a Polícia Militar Rodoviária ou o hospital divulgarem novas informações.")
pag = (BASE / "noticias" / f"{SC}.html").read_text(encoding="utf-8")
assert "hr06:00" not in pag
ancora = "<p>Um jovem de 20 anos morreu"
assert ancora in pag
pag = pag.replace(ancora, f"<p>{upd_sc}</p>\n        " + ancora, 1)
pag = pag.replace("/audios/" + SC + ".mp3", "/audios/" + SC + "-v2.mp3")
assert pag.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{SC}.html").write_text(pag, encoding="utf-8")
audio(SC + "-v2.mp3", "avocado_v2:melody",
      "Criciúma: jovem morto na colisão da SC-108 é identificado; três pessoas seguem no hospital. " + upd_sc +
      " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
for r in dados:
    if r["slug"] == SC:
        r["audio"] = SC + "-v2.mp3"
        r["titulo"] = "Criciúma: jovem morto na colisão da SC-108 é identificado como Emanoel Bento David, de 20 anos; três seguem no hospital"
        r["subtitulo"] = "Acidente foi na tarde de sábado (19), no km 30,6 da Rodovia Luiz Henrique da Silveira; velório foi no domingo (20), no bairro São Simão"
        r["resumo"] = "O jovem morto na colisão frontal de sábado (19) na SC-108, em Criciúma, foi identificado como Emanoel Bento David, de 20 anos; os três ocupantes do outro carro seguem no Hospital São José"
        r["corpo"] = [r["corpo"][0], upd_sc] + r["corpo"][1:]
        print("sc108 json atualizado")

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])

# rodapé da home: só a linha da data editorial
idx_html = (BASE / "index.html").read_text(encoding="utf-8")
assert idx_html.count("Conteúdo atualizado em 20/12/2026") == 1
idx_html = idx_html.replace("Conteúdo atualizado em 20/12/2026", "Conteúdo atualizado em 21/12/2026")
(BASE / "index.html").write_text(idx_html, encoding="utf-8")
print("rodape ok")
