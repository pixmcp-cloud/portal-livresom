#!/usr/bin/env python3
"""Pauta própria 16/12/2026 20:20: gastos do Natal de Sombrio e
Balneário Gaivota em documentos oficiais, com Brusque/Maricá de contexto.
Base sincronizada com a main 6b48f9a (noticias.json 315, Alpha fixada).
Valores de registro de preços são teto estimado, nunca gasto confirmado.
Fonte citada em texto, sem link clicável."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 315, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-natal-gastos-20261216" / "regional" / raw).convert("RGB")
    w, h = im.size; alvo = 1200/800
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x, 0, x+nw, h))
    else:
        nh = int(w/alvo); y = (h-nh)//2; im = im.crop((0, y, w, y+nh))
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

M = {
  "slug": "natal-sombrio-gaivota-contratos-decoracao-shows-brusque-capivara",
  "titulo": "Natal de Sombrio e Gaivota: contratos de shows passam de R$ 573 mil em Sombrio; Gaivota registrou teto de R$ 515 mil para enfeites",
  "sub": "Documentos oficiais mostram reaproveitamento de enfeites nas duas cidades; em Sombrio, o maior contrato é o show de Guilherme & Benuto, de R$ 410 mil, e na Gaivota o valor de R$ 515.501,76 é teto estimado para compras eventuais, não gasto confirmado",
  "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
  "categoria": "Política", "categoria_key": "politica", "ordem": 195,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-a8ead334-2ca1-4e14-b241-72c127b975c5.webp",
              "rua-coberta-decoracao-natal-enfeites-reaproveitados-20261216.webp"),
  "alt": "Rua coberta decorada para o Natal à noite, com árvore natalina, estrelas iluminadas, enfeites reaproveitados e famílias passeando",
  "fonte_nome": "Diários Oficiais, prefeituras de Sombrio e Balneário Gaivota e Portal Nacional de Contratações Públicas; contexto de Brusque pelo Olhar do Vale e de Maricá pelo Jornal de Maricá",
  "fonte_url": "", "voz": "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k",
  "corpo": [
   "A capivara de bambu de Brusque, orçada em R$ 69 mil dentro de um pacote de decoração alugada de R$ 399.982, levantou a pergunta que interessa aqui: quanto Sombrio e Balneário Gaivota estão gastando com o Natal de 2026, e o que fica para as duas cidades quando as luzes apagam?",
   "Em Sombrio, a decoração da Rua Coberta foi montada com reaproveitamento. A Casa da Cultura recuperou e reformou enfeites de edições anteriores do Natal e da Páscoa, e a iluminação da Avenida Getúlio Vargas foi instalada com a Secretaria de Obras. Para comprar insumos elétricos, de iluminação e estruturas metálicas decorativas, o município fez o Pregão Eletrônico 104/2026, de registro de preços, com valor estimado de R$ 75.775,17. Registro de preços é um teto para compras eventuais: o valor estimado não prova que tudo foi comprado. O que for adquirido e o que foi reformado pode ser reaproveitado nos próximos anos.",
   "O peso maior do Natal sombriense está na programação. O contrato do show de Guilherme & Benuto, realizado em 6 de dezembro, é de R$ 410 mil. A estrutura de som e iluminação desse show custou outros R$ 37 mil, e os geradores, R$ 11.998. O show do Dazaranha, marcado para 20 de dezembro, foi contratado por R$ 50 mil. E um contrato de R$ 65 mil cobre apoio operacional, coordenação de eventos, segurança privada desarmada, vigilância noturna, brigadistas e apresentações artísticas regionais da programação oficial.",
   "Somados, esses cinco contratos localizados em documentos oficiais chegam a R$ 573.998. Esse não é o custo total do Natal de Sombrio: ficam de fora as compras de decoração feitas a partir do registro de preços e qualquer outra despesa da programação. Shows, som, geradores e segurança são serviços temporários: terminada a festa, não viram patrimônio da cidade.",
   "Em Balneário Gaivota, a decoração do 6º Natal Dunas Encantadas ocupa Avenida Santa Catarina, Avenida Beira-Mar e as passarelas, com dois querubins gigantes na Passarela Central. Servidores do Samae, da Defesa Civil, da Secretaria de Obras e de outros setores ajudaram na instalação, e centenas de peças de edições anteriores foram revitalizadas e se juntaram a enfeites novos.",
   "Para os enfeites, a Prefeitura abriu o Pregão Eletrônico 17/2026, também de registro de preços, para futura e eventual aquisição parcelada de enfeites natalinos para a Secretaria de Cultura. O valor estimado é de R$ 515.501,76, com propostas recebidas até 2 de dezembro. É importante separar as coisas: R$ 515 mil é o teto estimado do registro, não um gasto confirmado. Sem a homologação, a ata e os empenhos publicados, não dá para afirmar quanto a Gaivota efetivamente comprou ou pagou pela decoração deste ano. Se as peças forem compradas, elas ficam para o município e podem voltar nos próximos natais.",
   "A comparação com Brusque mostra modelos diferentes. Lá, o pacote de decoração de R$ 399.982 é aluguel temporário: capivara, Casa do Papai Noel e caixa de presente serão desmontadas e devolvidas, e somando três apresentações de R$ 99.790, as duas contratações chegam a R$ 499.772. Em Sombrio e na Gaivota, a decoração parte do reaproveitamento e de compras que podem ficar; o gasto temporário mais pesado, em Sombrio, está nos shows e na estrutura dos eventos.",
   "Longe daqui, Maricá, no Rio de Janeiro, virou o exemplo extremo: o presépio de areia foi retirado quatro dias depois da inauguração, após críticas, e o investimento previsto para decoração e atrações do Natal da cidade é de aproximadamente R$ 62 milhões, segundo levantamento com base no Portal da Transparência.",
   "O Portal LivreSom vai seguir acompanhando os empenhos e a homologação do registro de preços da Gaivota e as compras de decoração de Sombrio. Assim que as duas prefeituras publicarem os valores efetivamente gastos, esta matéria será atualizada com o total fechado do Natal nas duas cidades.",
   "Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom."]}

nova = {"slug": M["slug"], "titulo": M["titulo"], "subtitulo": M["sub"],
    "resumo": M["sub"][:160], "cidade": M["cidade"], "cidade_key": M["cidade_key"],
    "categoria": M["categoria"], "categoria_key": M["categoria_key"],
    "data": "2026-12-16", "hora": "20:20", "imagem": M["img"], "img_w": 1200, "img_h": 800,
    "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
    "fonte_nome": M["fonte_nome"], "fonte_url": M["fonte_url"],
    "destaque": False, "secao": "grid", "ordem": M["ordem"], "img_alt": M["alt"],
    "cidades_keys": M["cidades_keys"],
    "label": f"{M['categoria']} · Sombrio e Balneário Gaivota · 16/12, 20:20",
    "data_cat": "", "data_city": "", "corpo": M["corpo"]}
assert nova["slug"] not in {a["slug"] for a in artigos}
artigos = [alpha, nova] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
slug = M["slug"]; destino = BASE / "audios" / f"{slug}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (M["titulo"] + ". " + " ".join(M["corpo"])).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", M["voz"]],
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
assert 'assistir na fonte' not in html.lower()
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
print("OK pauta natal gastos")
