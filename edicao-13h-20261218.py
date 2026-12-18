#!/usr/bin/env python3
"""Edição horária das 13h de 18/12/2026 — Portal LivreSom (feed AMESC).
Novas: farmácia Antonelli na Gaivota (item 370), Acesso Sul do Arroio (382),
recolhimento de entulhos em Turvo (383). Atualizações na mesma URL:
Torres/FGTAS (376) e Arroio/futebol de areia (373)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

GONG = "avocado_v2:vdc_5723_pt_br_2324b424"      # Stalwart Gong (demais)
ESPORTE = "avocado_v2:vdc_13210_pt_br"           # Bantering Waterfall

RAW = {
 "gaivota": "media-generation-foto-jornal-stica-foto-realist-0-5d14e1a2-b844-408c-a20e-1d1711bfa1d4.webp",
 "arroio":  "media-generation-foto-jornal-stica-foto-realist-0-eba580ad-1956-4efb-8aab-1679c39a4ac1.webp",
 "turvo":   "media-generation-foto-jornal-stica-foto-realist-0-1b62cfa4-7527-49d1-a1ed-64bcb26d05c5.webp",
}

def capa(raw_key, slug):
    src = BASE / "capas-raw-1300-20261218" / RAW[raw_key]
    dst = BASE / "images" / (slug + ".webp")
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 1200 / 800
    if w / h > alvo:
        nw = int(h * alvo); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
    else:
        nh = int(w / alvo); y = (h - nh) // 2; im = im.crop((0, y, w, y + nh))
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(dst, "WEBP", quality=q, method=6)
        if dst.stat().st_size <= 120_000:
            break
    print("capa", dst.name, dst.stat().st_size, flush=True)
    return dst.name

def audio(nome_mp3, titulo, corpo, voz):
    mp3 = BASE / "audios" / nome_mp3
    if mp3.exists():
        print("audio existe", mp3.name); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = (titulo + ". " + " ".join(corpo) +
             " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.")
    texto = texto.replace("⏳ ", "")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", nome_mp3, x.stdout[:200], flush=True)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert voz in x.stdout, "voz retornada diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
    print("audio", mp3.name, mp3.stat().st_size, flush=True)

NOVAS = [
 {
  "raw": "gaivota", "voz": GONG, "ordem": 267,
  "slug": "balneario-gaivota-farmacias-antonelli-nova-unidade-avenida-interpraias",
  "titulo": "Balneário Gaivota ganha nova farmácia na Avenida Interpraias, aberta nesta sexta (18)",
  "subtitulo": "Nova unidade das Farmácias Antonelli começou a atender às 7h desta sexta, entre a Avenida Santa Catarina e a Avenida Interpraias, em frente ao Super das Frutas",
  "resumo": "As Farmácias Antonelli abriram nesta sexta-feira (18) uma nova unidade em Balneário Gaivota, na Avenida Interpraias, com atendimento desde as 7h e movimento intenso nas primeiras horas",
  "cidade": "Balneário Gaivota", "cidade_key": "gaivota",
  "categoria": "Cidade", "categoria_key": "cidade",
  "img_alt": "Fachada de vidro de farmácia recém-inaugurada em avenida litorânea, com balões verdes e brancos na porta e clientes entrando pela manhã",
  "fonte_nome": "Gaiva TV e Gaivota em Foco",
  "label": "Cidade · Balneário Gaivota · 18/12, 13:00",
  "corpo": [
   "Balneário Gaivota ganhou nesta sexta-feira (18) uma nova farmácia na Avenida Interpraias. A nova unidade das Farmácias Antonelli começou a atender às 7h da manhã e, segundo a Gaiva TV, registrou movimento intenso já nas primeiras horas de funcionamento.",
   "O ponto fica entre a Avenida Santa Catarina e a Avenida Interpraias, em frente ao Super das Frutas, conforme o Gaivota em Foco — um dos trechos de maior circulação do comércio da cidade, ainda mais com a temporada de verão começando e o fluxo de moradores e veranistas aumentando.",
   "A abertura reforça a rede de serviços de saúde e conveniência do município às vésperas do Natal e do Réveillon, período em que a população da Gaivota se multiplica. O Portal LivreSom atualizará esta matéria assim que a rede confirmar o horário completo de funcionamento da nova unidade.",
  ],
 },
 {
  "raw": "arroio", "voz": GONG, "ordem": 266,
  "slug": "arroio-do-silva-acesso-sul-obra-retomada-300-metros-pavimentacao",
  "titulo": "Arroio do Silva retoma obra do Acesso Sul; faltam cerca de 300 metros de pavimentação",
  "subtitulo": "Segunda etapa, no trecho em direção a Araranguá, voltou após a desapropriação dos terrenos do novo traçado; base fica liberada para circulação no fim de ano e conclusão é prevista para 2027",
  "resumo": "A Prefeitura de Balneário Arroio do Silva retomou a obra da 2ª etapa do Acesso Sul, no trecho em direção a Araranguá; faltam cerca de 300 metros de pavimentação, com conclusão prevista para 2027",
  "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva",
  "categoria": "Cidade", "categoria_key": "cidade",
  "img_alt": "Pavimentadora e rolo compactador aplicando capa asfáltica nova em acesso viário, com cones de sinalização e trabalhadores ao fundo",
  "fonte_nome": "Prefeitura de Balneário Arroio do Silva",
  "label": "Cidade · Balneário Arroio do Silva · 18/12, 13:00",
  "corpo": [
   "A obra da segunda etapa do Acesso Sul de Balneário Arroio do Silva foi retomada. Segundo a Prefeitura, os trabalhos voltaram no trecho em direção a Araranguá depois da conclusão da desapropriação dos terrenos do novo traçado, e faltam aproximadamente 300 metros para fechar a pavimentação.",
   "Nesta etapa, será executada a capa asfáltica do trecho restante. A base será deixada preparada para a circulação de veículos durante o fim de ano, de forma a não travar o trânsito justamente no período de maior movimento da temporada de verão.",
   "A conclusão da obra está prevista para o ano seguinte, 2027, seguida da pintura de faixas e da sinalização em toda a extensão do acesso. O prefeito Jorge Luiz Freitas acompanha a retomada dos trabalhos, informou a Prefeitura.",
   "Para quem usa o Acesso Sul no dia a dia — e para quem chega à cidade neste verão —, a orientação é redobrar a atenção no trecho em obra e respeitar a sinalização. O Portal LivreSom acompanhará a entrega da pavimentação e atualizará esta matéria com o prazo final assim que ele for confirmado.",
  ],
 },
 {
  "raw": "turvo", "voz": GONG, "ordem": 265,
  "slug": "turvo-recolhimento-moveis-velhos-entulhos-ate-hoje-18-dezembro",
  "titulo": "Turvo recolhe móveis velhos e entulhos até hoje (18); próximo recolhimento só em fevereiro",
  "subtitulo": "Serviço da Prefeitura cobre todo o perímetro urbano nesta semana; material de construção, reforma ou demolição não é recolhido e a destinação é do morador",
  "resumo": "A Prefeitura de Turvo recolhe móveis velhos, galhos e entulhos em todo o perímetro urbano até esta sexta-feira (18); o próximo recolhimento será só na primeira semana de fevereiro de 2027",
  "cidade": "Turvo", "cidade_key": "turvo",
  "categoria": "Serviço", "categoria_key": "servico",
  "img_alt": "Caminhão basculante carregado com sofá velho e galhos, com equipe de limpeza urbana recolhendo móveis descartados em rua residencial",
  "fonte_nome": "Prefeitura de Turvo",
  "label": "Serviço · Turvo · 18/12, 13:00",
  "corpo": [
   "⏳ Validade deste serviço: recolhimento até esta sexta-feira, 18/12/2026, em todo o perímetro urbano de Turvo (Prefeitura de Turvo). Depois disso, o próximo recolhimento será somente na primeira semana de fevereiro de 2027.",
   "Quem tem móvel velho, galhos ou entulho parado em casa, em Turvo, tem até hoje, sexta-feira (18), para aproveitar o recolhimento da Prefeitura. O serviço, realizado ao longo desta semana, cobre todo o perímetro urbano do município.",
   "Entram no recolhimento móveis velhos, galhos e outros entulhos. Já materiais de construção, reforma ou demolição — como tijolos, telhas, concreto, pisos e restos de cimento — não serão recolhidos: a destinação desse tipo de resíduo é responsabilidade de quem gerou.",
   "A Prefeitura avisa que o próximo recolhimento será somente na primeira semana de fevereiro de 2027. Ou seja: quem perder o prazo de hoje vai conviver com o entulho por mais de um mês — vale aproveitar a sexta-feira para deixar a casa e o pátio limpos antes do Natal.",
  ],
 },
]

ATUALIZACOES = [
 {
  "slug": "abertura-verao-torres-parque-guarita-19-dezembro",
  "ordem": 264, "voz": GONG, "audio_novo": "abertura-verao-torres-parque-guarita-19-dezembro-v5.mp3",
  "bloco": "Atualização — 18/12/2026 hr13:00: a abertura da Operação Verão Total em Torres, neste sábado (19), também terá atendimento da unidade FGTAS Móvel na Praia da Guarita, das 10h às 13h. No local, a população terá encaminhamento para vagas de emprego, orientações sobre o seguro-desemprego, informações sobre a Carteira de Trabalho Digital e ações do Programa Gaúcho de Artesanato. Para se candidatar às vagas, basta comparecer com documento que contenha CPF e foto; também é possível se candidatar pelo portal Emprega Brasil e pelo aplicativo Carteira de Trabalho Digital, segundo a Fundação Gaúcha do Trabalho e Ação Social (FGTAS).",
  "fonte_extra": " e Fundação Gaúcha do Trabalho e Ação Social (FGTAS)",
 },
 # Item 373 (futebol de areia do Arroio) SEGURADO para a edição das 14h:
 # TTS sobrecarregado, retry proibido antes de 13:49 BRT; Turvo vence hoje.
 # {
 #  "slug": "arroio-do-silva-calendario-verao-2026-2027-ira-31-anos",
#   "ordem": 263, "voz": ESPORTE, "audio_novo": "arroio-do-silva-calendario-verao-2026-2027-ira-31-anos-v2.mp3",
#   "bloco": "Atualização — 18/12/2026 hr13:00: o Campeonato de Futebol de Areia de Balneário Arroio do Silva abre neste sábado (19), na Arena Sobre as Ondas, nas categorias Livre e Veterano +40, valendo as Taças Salvetti e Unesc, com promoção do Departamento de Esportes. A primeira rodada tem quatro jogos: às 14h, De Bem Tintas/Golfinhos x Amigos do Bereta (Veterano +40); às 15h, Ermo x Braslowa (Livre); às 16h, Marcelo Soluções/VM/UC x Amigos do Bereta (Livre); e às 17h, Garrincha x Amigos da Onça (Veterano +40), segundo a Prefeitura. O Portal LivreSom trará os resultados da rodada de abertura nesta mesma matéria.",
#   "fonte_extra": "",
#  },
]

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
slugs_existentes = {d["slug"] for d in dados}

artigos = []
for n in NOVAS:
    assert n["slug"] not in slugs_existentes, n["slug"]
    img = capa(n["raw"], n["slug"])
    art = {
        "slug": n["slug"], "titulo": n["titulo"], "subtitulo": n["subtitulo"],
        "resumo": n["resumo"], "cidade": n["cidade"], "cidade_key": n["cidade_key"],
        "cidades_keys": [n["cidade_key"]],
        "categoria": n["categoria"], "categoria_key": n["categoria_key"],
        "data": "2026-12-18", "hora": "13:00",
        "imagem": img, "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "img_alt": n["img_alt"], "fonte_nome": n["fonte_nome"], "fonte_url": "",
        "destaque": False, "secao": "grid", "ordem": n["ordem"],
        "label": n["label"], "data_cat": "", "data_city": "",
        "corpo": n["corpo"],
    }
    audio(n["slug"] + ".mp3", art["titulo"], art["corpo"], n["voz"])
    artigos.append(art)

atualizados = []
for u in ATUALIZACOES:
    art = next(d for d in dados if d["slug"] == u["slug"])
    assert not any(u["bloco"][:40] in p for p in art["corpo"]), u["slug"]
    # bloco de atualização logo depois da caixa de validade (1º parágrafo)
    art["corpo"] = [art["corpo"][0], u["bloco"]] + art["corpo"][1:]
    art["ordem"] = u["ordem"]
    art["audio"] = u["audio_novo"]
    if u["fonte_extra"] and "FGTAS" not in art["fonte_nome"]:
        art["fonte_nome"] = art["fonte_nome"] + u["fonte_extra"]
    corpo_audio = [p for p in art["corpo"] if not p.startswith("Por Maikon")
                   and not p.startswith("Por Máikon")]
    audio(u["audio_novo"], art["titulo"], corpo_audio, u["voz"])
    atualizados.append(art)

# Feed: Alpha fixada, depois Gaivota > Arroio > Turvo > atualizações
ids = {a["slug"] for a in artigos} | {a["slug"] for a in atualizados}
resto = [d for d in dados[1:] if d["slug"] not in ids]
dados = [dados[0]] + artigos + atualizados + resto
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:6]])

for art in artigos + atualizados:
    pagina = gp.render_artigo(art, dados)
    assert pagina.count('name="portal:audio"') == 1, art["slug"]
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))

# Sitemaps: só as novas (atualizações já estão)
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art in artigos:
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    assert u not in sm and u not in sn
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n"
               "    <lastmod>2026-12-18</lastmod>\n"
               "    <changefreq>daily</changefreq>\n"
               "    <priority>0.8</priority>\n  </url>\n")
    sm = sm.replace("</urlset>", entrada + "</urlset>", 1)
    entrada_n = ("  <url>\n" f"    <loc>{u}</loc>\n"
                 "    <news:news>\n      <news:publication>\n"
                 "        <news:name>Portal LivreSom</news:name>\n"
                 "        <news:language>pt</news:language>\n      </news:publication>\n"
                 "      <news:publication_date>2026-12-18T13:00:00-03:00</news:publication_date>\n"
                 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
                 f"      <news:keywords>{H.escape(art['cidade'])}, {H.escape(art['categoria'])}</news:keywords>\n"
                 "    </news:news>\n  </url>\n")
    marca = "  <url>\n    <loc>https://portal.livresom.com/noticias/sombrio-prefeita-gislaine-entrega-ordem-servico-reforma-cei-crianca-feliz-raizeira.html</loc>"
    assert marca in sn
    sn = sn.replace(marca, entrada_n + marca, 1)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")
print("OK edição 13h")
