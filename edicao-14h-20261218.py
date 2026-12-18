#!/usr/bin/env python3
"""Edição horária das 14h de 18/12/2026 — Portal LivreSom (feed AMESC).
Novas: balanço da Atenção Primária de Turvo (item 385) e previsão do verão
da Defesa Civil SC (388). Atualizações na mesma URL: aviso de temporais
(387) e calendário de verão do Arroio — Sênior +48 e futebol de areia
(373+389)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

SAUDE = "avocado_v2:qvd_03311"      # Peculiar Root
CLIMA = "avocado_v2:vdc_5723"       # Solemn Pillar
ESPORTE = "avocado_v2:vdc_13210_pt_br"  # Bantering Waterfall

RAW = {
 "turvo": "media-generation-foto-jornal-stica-foto-realist-0-02ed2496-551d-495a-bb85-dce97363dd6e.webp",
 "verao": "media-generation-foto-jornal-stica-foto-realist-0-4eb5eedb-045e-4980-9435-8ae59fe83c71.webp",
}

def capa(raw_key, slug):
    src = BASE / "capas-raw-1400-20261218" / RAW[raw_key]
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
  "raw": "verao", "voz": CLIMA, "ordem": 271,
  "slug": "verao-sul-sc-chuva-perto-media-el-nino-defesa-civil",
  "titulo": "Verão no Sul de SC deve ter chuva perto da média, mesmo com El Niño muito forte, prevê a Defesa Civil",
  "subtitulo": "Estação começa na segunda-feira (21), às 17h50, e vai até 20 de março de 2027; no Litoral, pancadas de fim de tarde e noite, com risco de alagamentos e enxurradas pontuais",
  "resumo": "A Defesa Civil de Santa Catarina prevê para o verão, de 21 de dezembro a 20 de março de 2027, chuva próxima da média mesmo com El Niño muito forte, com pancadas de fim de tarde no Litoral Sul",
  "cidade": "Sombrio", "cidade_key": "sombrio",
  "cidades_keys": ["sombrio", "gaivota", "arroio-do-silva", "passo-de-torres"],
  "categoria": "Clima", "categoria_key": "clima",
  "img_alt": "Praia do litoral sul catarinense em tarde de verão, com guarda-sóis coloridos, banhistas e nuvens carregadas se formando no céu",
  "fonte_nome": "Secretaria de Estado da Proteção e Defesa Civil de Santa Catarina (SDC/SC), com divulgação do Portal Litoral Sul",
  "label": "Clima · Sombrio e Balneário Gaivota · 18/12, 14:00",
  "corpo": [
   "⏳ Validade desta previsão: verão de segunda-feira, 21/12/2026, às 17h50, a 20/03/2027 (Defesa Civil de Santa Catarina). É previsão de estação, não de um dia específico — para temporais de curto prazo, valem os avisos diários da Defesa Civil.",
   "O verão que começa na segunda-feira (21), às 17h50, deve ter chuva próxima da média em Santa Catarina, mesmo com o El Niño mantendo intensidade muito forte. A previsão é dos meteorologistas da Secretaria de Estado da Proteção e Defesa Civil (SDC/SC), divulgada nesta sexta-feira (18).",
   "Para quem mora ou veraneia em Sombrio, Balneário Gaivota e no Litoral Sul, o desenho da estação é o conhecido: sol e calor desde cedo, nuvens que se formam rapidamente e pancadas de chuva no fim da tarde ou no início da noite. Segundo a meteorologista Nicolle Reis, da Defesa Civil, o verão é a época mais chuvosa do ano no Litoral, e é justamente no fim do dia que a chuva costuma se concentrar por aqui.",
   "O El Niño, conhecido por aumentar a chuva no Sul do Brasil, pesa menos no verão catarinense: entre dezembro e março, a precipitação ocorre de forma mais isolada, ligada ao calor e à umidade, e o fenômeno age com mais força na primavera e no outono. Na prática, devem se alternar períodos bem quentes e abafados com períodos chuvosos.",
   "O principal risco da estação, alerta a Defesa Civil, são as chuvas intensas, bem localizadas e em curto intervalo de tempo, capazes de provocar alagamentos e enxurradas pontuais — janeiro concentra historicamente o maior número de registros desse tipo no estado. Episódios de chuva muito intensa no Litoral também podem ocorrer, favorecidos pela umidade que vem do oceano.",
   "A orientação para a temporada é acompanhar as previsões e os alertas da Defesa Civil, procurar abrigo em edificação segura ao primeiro sinal de tempestade, sair do mar e da faixa de areia diante de raios e não atravessar ruas alagadas. Com o calor, vale beber água com frequência, evitar o sol nos horários mais quentes e usar protetor solar. Emergências: telefone 199.",
  ],
 },
 {
  "raw": "turvo", "voz": SAUDE, "ordem": 270,
  "slug": "turvo-atencao-primaria-balanco-2026-558-mil-consultas-telemedicina",
  "titulo": "Turvo: Atenção Primária fecha 2026 com 55,8 mil consultas médicas e telemedicina com 480 atendimentos",
  "subtitulo": "Balanço divulgado nesta sexta-feira (18) pela Prefeitura soma ainda 5.923 consultas odontológicas e 74.837 exames laboratoriais nas UBS do município",
  "resumo": "As UBS de Turvo somaram 55.814 consultas com clínico geral em 2026, e a telemedicina, iniciada em 1º de setembro, chegou a 480 atendimentos até 14 de dezembro, segundo a Prefeitura",
  "cidade": "Turvo", "cidade_key": "turvo",
  "categoria": "Saúde", "categoria_key": "saude",
  "img_alt": "Sala de espera de unidade básica de saúde com pacientes aguardando e profissional de saúde atendendo no balcão",
  "fonte_nome": "Prefeitura de Turvo",
  "label": "Saúde · Turvo · 18/12, 14:00",
  "corpo": [
   "A Atenção Primária de Turvo fecha 2026 com 55.814 consultas com clínico geral realizadas nas unidades básicas de saúde do município. O balanço do ano foi divulgado nesta sexta-feira (18) pela Prefeitura.",
   "Além das consultas médicas, as UBS somaram 5.923 consultas odontológicas e 74.837 exames laboratoriais ao longo do ano, segundo os números apresentados pela Secretaria Municipal de Saúde.",
   "Um dos destaques do balanço é a telemedicina, iniciada em 1º de setembro. Até 14 de dezembro, foram 480 consultas de clínica geral e pediatria realizadas à distância, informou a secretária de Saúde, Taise Daros.",
   "O Portal LivreSom atualizará esta matéria assim que a Secretaria de Saúde confirmar como o morador de Turvo agenda a telemedicina e em quais unidades o atendimento está disponível.",
  ],
 },
]

ATUALIZACOES = [
 {
  "slug": "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus",
  "ordem": 269, "voz": CLIMA,
  "audio_novo": "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus-v3.mp3",
  "bloco": "Atualização — 18/12/2026 hr14:00: os temporais voltam entre a noite desta sexta-feira (18) e a madrugada de sábado (19) em Santa Catarina, segundo o aviso nº 223/2026 da Defesa Civil do estado, elaborado às 10h desta sexta pelas meteorologistas Jéssica Silva e Francine Sacco. O risco é alto apenas nas áreas em laranja do mapa oficial, com intensidade maior no Extremo-Oeste e no Oeste, avançando ao Litoral na madrugada; nas demais regiões, incluindo o Sul, o risco é baixo a moderado. No sábado, seguem temporais isolados, com risco em redução. Acompanhe os avisos oficiais da Defesa Civil e, em emergência, ligue 199.",
  "fonte_extra": "",
 },
 {
  "slug": "arroio-do-silva-calendario-verao-2026-2027-ira-31-anos",
  "ordem": 268, "voz": ESPORTE,
  "audio_novo": "arroio-do-silva-calendario-verao-2026-2027-ira-31-anos-v2.mp3",
  "bloco": "Atualização — 18/12/2026 hr14:00: o Campeonato de Futebol Sintético Sênior +48 – Taça Sicredi abriu na noite de quinta-feira (17), na Praça Fábio Borges, em Balneário Arroio do Silva, com empate em 0 a 0 entre Feirão dos Calçados/Despachante JJ/AM Formaturas e Maracajá, e vitória do Unidos por 1 a 0 sobre o Master Arroio, segundo o Portal Litoral Sul. E neste sábado (19), a partir das 14h, abre o Campeonato de Futebol de Areia, nas categorias Livre e Veterano +40, valendo as Taças Salvetti e Unesc, na Arena Sobre as Ondas: às 14h, De Bem Tintas/Golfinhos x Amigos do Bereta (Veterano +40); às 15h, Ermo x Braslowa (Livre); às 16h, Marcelo Soluções/VM/UC x Amigos do Bereta (Livre); e às 17h, Garrincha x Amigos da Onça (Veterano +40). O Portal LivreSom trará os resultados da rodada de abertura nesta mesma matéria.",
  "fonte_extra": " e Portal Litoral Sul",
 },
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
        "cidades_keys": n.get("cidades_keys", [n["cidade_key"]]),
        "categoria": n["categoria"], "categoria_key": n["categoria_key"],
        "data": "2026-12-18", "hora": "14:00",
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
    art["corpo"] = [art["corpo"][0], u["bloco"]] + art["corpo"][1:]
    art["ordem"] = u["ordem"]
    art["audio"] = u["audio_novo"]
    if u["fonte_extra"] and u["fonte_extra"].strip(" e") not in art["fonte_nome"]:
        art["fonte_nome"] = art["fonte_nome"] + u["fonte_extra"]
    corpo_audio = [p for p in art["corpo"] if not p.startswith("Por Maikon")
                   and not p.startswith("Por Máikon")]
    audio(u["audio_novo"], art["titulo"], corpo_audio, u["voz"])
    atualizados.append(art)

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
                 "      <news:publication_date>2026-12-18T14:00:00-03:00</news:publication_date>\n"
                 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
                 f"      <news:keywords>{H.escape(art['cidade'])}, {H.escape(art['categoria'])}</news:keywords>\n"
                 "    </news:news>\n  </url>\n")
    marca = "  <url>\n    <loc>https://portal.livresom.com/noticias/balneario-gaivota-farmacias-antonelli-nova-unidade-avenida-interpraias.html</loc>"
    assert marca in sn
    sn = sn.replace(marca, entrada_n + marca, 1)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")
print("OK edição 14h")
