#!/usr/bin/env python3
"""Edição 18h de 16/12/2026. Sincronizada com a main 3306ffec81bd
(noticias.json/feed/home-audio/sitemaps/Log Mestre/rotina-log iguais à
main; colunas.json local difere e não é tocado). Varredura dos 17
municípios, Sombrio e Balneário Gaivota primeiro: sem fato novo
verificado em Sombrio/Gaivota e demais municípios nesta hora além do
já publicado/coletado; entra o balanço 2026 do 9º BPM de Criciúma
(coleta item 254, tapa-brecha da meta 50/10/40) e o desdobramento do
Alalunga V sete dias depois, com ato das famílias nesta quinta (17).
Capas foto-realistas inéditas conferidas visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 306, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-1800-20261216" / raw).convert("RGB")
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

MATERIAS = [
 {
  "slug": "alalunga-v-sete-dias-15-desaparecidos-familias-ato-quinta-itajai",
  "titulo": "Alalunga V: sete dias depois, 15 pescadores seguem desaparecidos e famílias fazem ato nesta quinta em Itajaí",
  "sub": "Marinha mantém as buscas no litoral gaúcho e apura as causas do naufrágio; responsável pela embarcação anunciou assistência financeira e psicológica aos familiares",
  "cidade": "Sul de SC", "cidade_key": "sul-de-sc", "cidades_keys": [],
  "categoria": "Polícia", "categoria_key": "policia", "ordem": 187,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-623626c2-51e4-445c-b48e-ce9c476385b3.webp",
              "familias-pescadores-porto-amanhecer-20261216.webp"),
  "alt": "Familiares de pescadores reunidos ao amanhecer em frente a prédio público no porto, com barcos de pesca ao fundo",
  "fonte_nome": "Portal Norte SC (16/12/2026) e La Itajaí (16/12/2026)",
  "fonte_url": "https://portalnortesc.com.br/o-que-se-sabe-e-o-que-ainda-falta-explicar/",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424",
  "corpo": [
   "⏳ Validade deste aviso: ato das famílias nesta quinta-feira, 17 de dezembro de 2026, às 9h, em frente à sede da Marinha em Itajaí. Depois disso, considere encerrado e confira a atualização mais recente.",
   "O desaparecimento do barco pesqueiro Alalunga V completa sete dias nesta quarta-feira (16), e 15 pescadores continuam desaparecidos. A embarcação, registrada em Itajaí, desapareceu na manhã de quarta-feira (9), nas proximidades de Tramandaí, no litoral do Rio Grande do Sul, com 25 tripulantes a bordo.",
   "Dez tripulantes foram encontrados com vida na tarde de quinta-feira (10) pelo pesqueiro Eduarda II e encaminhados para unidades de saúde de Tramandaí e Imbé. Um deles, Edmilson Paulo da Silva, conhecido como Bebê, de 53 anos, morreu no sábado (12), após complicações durante a internação.",
   "A Marinha do Brasil mantém as buscas pelos 15 desaparecidos no litoral gaúcho, com apoio da Força Aérea Brasileira, e conduz a investigação para esclarecer as circunstâncias do naufrágio. Durante a operação, as equipes localizaram objetos que podem estar relacionados à embarcação, entre eles um colete salva-vidas, uma caixa de madeira, um tapete e pedaços de madeira. Na coletiva de sexta-feira (11), a Marinha informou que cerca de 70 militares participavam das buscas.",
   "As famílias dos pescadores marcaram um ato para esta quinta-feira (17), às 9h, em frente à sede da Marinha em Itajaí. O responsável pela embarcação, Giovanni Perciavalle, anunciou um pacote de medidas de assistência financeira e suporte psicológico aos familiares dos 15 tripulantes desaparecidos, com atendimentos de equipe multidisciplinar nos dias 17 e 18 de dezembro e um canal direto de comunicação sobre o andamento das buscas coordenadas pela Marinha.",
   "A causa do naufrágio ainda não foi apontada e depende da conclusão do inquérito. O Portal LivreSom acompanha o caso desde o resgate dos dez sobreviventes e atualizará esta matéria assim que a Marinha divulgar novas informações sobre as buscas.",
   "Por Maikon Cristian — Portal LivreSom, com informações do Portal Norte SC e do La Itajaí. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "criciuma-roubos-caem-53-por-cento-2026-balanco-9-bpm",
  "titulo": "Criciúma registra queda de 53% nos roubos em 2026, segundo balanço do 9º Batalhão da Polícia Militar",
  "sub": "Foram 81 roubos no ano, contra 173 em 2025; furtos de fiação caíram 55% entre maio e novembro e a PM fez 11.614 atendimentos até 2 de dezembro",
  "cidade": "Criciúma", "cidade_key": "criciuma", "cidades_keys": ["criciuma"],
  "categoria": "Polícia", "categoria_key": "policia", "ordem": 186,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-37ba4671-0ac7-44e4-8b4a-7604f848c87e.webp",
              "coletiva-batalhao-policia-militar-microfones-20261216.webp"),
  "alt": "Oficial da Polícia Militar falando a microfones de imprensa em coletiva, com viatura policial ao fundo",
  "fonte_nome": "Rádio 92 Rock Pop Criciúma (16/12/2026) e Portal Engeplus (16/12/2026)",
  "fonte_url": "https://www.92rockpop.com.br/criciuma-registra-queda-de-53-nos-roubos-em-2026/",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424",
  "corpo": [
   "Criciúma registrou queda de 53% nos roubos em 2026, segundo o balanço operacional apresentado nesta quarta-feira (16) pelo 9º Batalhão de Polícia Militar. Foram 81 roubos no ano, contra 173 em 2025 e 166 em 2024. Os dados foram divulgados em coletiva de imprensa pela manhã pelo comandante da unidade, tenente-coronel Mário Luiz Silva.",
   "Os furtos de fiação elétrica também caíram: entre maio e novembro foram 223 ocorrências, diante de 497 no mesmo período de 2025, uma diminuição de 55%. No acumulado de janeiro a novembro, a queda foi de 29%, passando de 669 para 474 registros.",
   "Até 2 de dezembro, o batalhão realizou 11.614 atendimentos em Criciúma, uma média de 34,6 ocorrências por dia, aproximadamente um chamado a cada 42 minutos. Ao longo de 2026, foram 1.755 atendimentos de violência doméstica, média de 5,2 por dia.",
   "No combate ao tráfico, a Polícia Militar apreendeu mais de 325 quilos de drogas em Criciúma em 2026 e registrou 218 ocorrências de tráfico de drogas no município, conforme o balanço apresentado pela corporação.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Rádio 92 Rock Pop Criciúma e do Portal Engeplus. Narração: repórter do Portal LivreSom."]},
]

novas = []
for m in MATERIAS:
    novas.append({"slug": m["slug"], "titulo": m["titulo"], "subtitulo": m["sub"],
        "resumo": m["sub"][:160], "cidade": m["cidade"], "cidade_key": m["cidade_key"],
        "categoria": m["categoria"], "categoria_key": m["categoria_key"],
        "data": "2026-12-16", "hora": "18:00", "imagem": m["img"], "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": m["fonte_nome"], "fonte_url": m["fonte_url"],
        "destaque": False, "secao": "grid", "ordem": m["ordem"], "img_alt": m["alt"],
        "cidades_keys": m["cidades_keys"],
        "label": f"{m['categoria']} · {m['cidade']} · 16/12, 18:00",
        "data_cat": "", "data_city": "", "corpo": m["corpo"]})

slugs = {a["slug"] for a in artigos}
assert not any(n["slug"] in slugs for n in novas)
artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for m, nova in zip(MATERIAS, novas):
    slug = m["slug"]; destino = BASE / "audios" / f"{slug}.mp3"
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        texto = (m["titulo"] + ". " + " ".join(m["corpo"])).replace("Maikon", "Máikon")
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                            "--text-stdin", "--language", "pt_BR", "--voice", m["voz"]],
                           input=texto, capture_output=True, text=True, timeout=900)
        assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
        print("tts", slug, x.stdout.strip()[:300], flush=True)
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:300]
        bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
    home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
    html = gp.render_artigo(nova, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{slug}.mp3" in html
    (BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|maikon|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 18h")
