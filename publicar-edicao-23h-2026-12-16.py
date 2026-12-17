#!/usr/bin/env python3
"""Edição 23h de 16/12/2026. Sincronizada com a main 27f5db30c8b3
(noticias.json, feed.xml, sitemap.xml, sitemap-news.xml, home-audio.json,
LOG-MESTRE-PORTAL.md, LOG-REGRAS-PORTAL.md, ORDEM-MESTRE-EDITORIAL.md,
ORDEM-MESTRE-MUSE.md, gerar-portal.py, instagram/rotina-log.md,
utilidade.html, agenda.html e brasil-mundo.json iguais à main;
instagram/log.json local à frente pela fila do limite diário, preservado).
Itens da coleta: 263 (Balneário Gaivota, vespas na Passarela Magia da
Sereia, legenda do Gaivota em Foco de 16/12 conferida), 266 (Praia
Grande, retirada das estruturas da antiga ponte da Casa Nova, comunicado
da Prefeitura de 16/12) e 276 (Torres, Prova de Vida do RPPS encerrada,
atualização na URL original confirmada na Prefeitura de Torres em
16/12). Item 261 (Câmara da Gaivota) segue em apuração: chamada do
Jarbas Vieira sem chapa nem data, sem confirmação da Câmara. Item 277
(drenagem na comunidade do Sombrio) é de Tubarão, fora dos 17 municípios:
ignorar. Itens 273/274 (Criciúma) seguem segurados pela meta 50/10/40
(Criciúma 21,1% do total; auditoria: capas repetidas 0). Instagram em
limite diário (429, carrossel pronto aguardando 17/12 08:00): matérias
entram na fila, sem gerar carrossel. Sem Reel nesta rotina. Capas
foto-realistas inéditas conferidas visualmente. Fonte citada em texto,
sem link clicável de saída."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 323, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-2300-20261216" / raw).convert("RGB")
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"
MATERIAS = [
 {
  "slug": "vespas-passarela-magia-da-sereia-balneario-gaivota-alerta",
  "titulo": "Vespas são encontradas na Passarela Magia da Sereia, em Balneário Gaivota; orientação é manter distância",
  "sub": "Colônia foi identificada na estrutura nesta quarta (16); quem passa pelo local deve evitar se aproximar ou tentar remover o ninho, principalmente com crianças",
  "cidade": "Balneário Gaivota", "cidade_key": "gaivota", "cidades_keys": ["gaivota"],
  "categoria": "Serviço", "categoria_key": "servico", "ordem": 204,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-dddf1440-9554-425c-955a-60f84da9bb94.webp",
              "ninho-vespas-passarela-madeira-praia-20261216.webp"),
  "alt": "Ninho de vespas preso ao corrimão de madeira de passarela sobre dunas, com vespas voando ao redor e a praia ao fundo ao entardecer",
  "fonte_nome": "Gaivota em Foco, alerta divulgado em 16/12/2026",
  "fonte_url": "", "voz": VOZ,
  "corpo": [
   "⏳ Validade deste alerta: divulgado nesta quarta-feira, 16/12/2026. Mantenha distância da colônia até o manejo ser feito por profissionais capacitados.",
   "Quem circula pela Passarela Magia da Sereia, em Balneário Gaivota, precisa redobrar o cuidado. Uma colônia de vespas foi identificada na estrutura nesta quarta-feira (16) e chamou a atenção de moradores e visitantes que passam pelo local, um dos pontos de visitação do município.",
   "A presença dos insetos exige atenção principalmente de crianças e de quem possa se aproximar ou tentar mexer na colônia. A orientação é manter distância, evitar qualquer tentativa de remoção e não provocar os insetos.",
   "Em caso de necessidade, o ideal é acionar profissionais capacitados para avaliar a situação e realizar o manejo adequado do ninho, sem colocar quem usa a passarela em risco.",
   "O Portal LivreSom atualizará esta matéria assim que a Prefeitura de Balneário Gaivota confirmar o manejo da colônia e a liberação completa da passagem.",
   "Por Maikon Cristian — Portal LivreSom, com informações do Gaivota em Foco. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "praia-grande-retira-estruturas-antiga-ponte-casa-nova-recanto",
  "titulo": "Praia Grande retira estruturas da antiga ponte da Casa Nova de dentro do rio, no Recanto",
  "sub": "Limpeza feita pela Defesa Civil municipal com a Fraga Construções libera o leito e melhora a segurança de quem frequenta o local para banho",
  "cidade": "Praia Grande", "cidade_key": "praia-grande", "cidades_keys": ["praia-grande"],
  "categoria": "Cidades", "categoria_key": "cidades", "ordem": 203,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-d6923a37-5219-4ac2-9b63-b3939051ce98.webp",
              "escavadeira-retira-vigas-ponte-rio-canyons-20261216.webp"),
  "alt": "Escavadeira amarela retirando vigas velhas de madeira de dentro de rio raso, com trabalhadores de colete refletivo na margem e paredões de cânion ao fundo",
  "fonte_nome": "Prefeitura de Praia Grande, comunicado oficial de 16/12/2026",
  "fonte_url": "", "voz": VOZ,
  "corpo": [
   "O leito do rio no Recanto, em Praia Grande, está livre das estruturas da antiga ponte da Casa Nova. A Prefeitura, por meio da Coordenadoria Municipal de Defesa Civil, realizou a limpeza e a retirada do material que permanecia dentro da água e dificultava o acesso de banhistas ao local.",
   "A ação foi executada em conjunto com a empresa Fraga Construções. Segundo o coordenador da Defesa Civil, Jonathan Reis da Silva, a intervenção é importante para a segurança e a organização do espaço, muito procurado por moradores e visitantes na temporada de verão.",
   "Com a retirada das antigas estruturas, o trecho fica mais seguro para quem entra no rio e o acesso ao Recanto, um dos pontos de banho conhecidos do município dos cânions, ganha melhores condições para a alta temporada.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Praia Grande. Narração: repórter do Portal LivreSom."]},
]

# --- Atualização Torres Prova de Vida (item 276), mesma URL/data ---
torres = next(a for a in artigos if a["slug"] == "prova-vida-rpps-torres-prorrogada-15-dezembro")
assert "Atualização — 16/12/2026" not in " ".join(torres["corpo"])
torres["titulo"] = "Prazo da Prova de Vida do RPPS de Torres encerrou na terça (15); lista de quem não compareceu sai em breve"
torres["subtitulo"] = "Prefeitura vai publicar a relação dos segurados que não fizeram o procedimento; dúvidas pelo telefone (51) 3626-9150, ramal 271"
torres["resumo"] = torres["subtitulo"][:160]
torres["fonte_nome"] = "Prefeitura de Torres, comunicado oficial de 16/12/2026"
torres["fonte_url"] = ""
torres["audio"] = torres["slug"] + "-v2.mp3"
atualizacao = ("Atualização — 16/12/2026, às 23h: o prazo da Prova de Vida do Regime Próprio de Previdência Social, o RPPS de Torres, "
  "encerrou na terça-feira (15), conforme informou a Prefeitura nesta quarta-feira (16). A etapa havia sido prorrogada para dar mais "
  "tempo aos beneficiários e integra o calendário anual de atualização cadastral dos aposentados e pensionistas do município. "
  "Agora, a equipe responsável consolida os atendimentos e, em breve, será publicada nos canais oficiais da Prefeitura a lista com os "
  "nomes dos segurados que não compareceram, para acompanhamento das próximas orientações. A orientação é que aposentados, pensionistas "
  "e familiares acompanhem as atualizações no portal oficial e nas redes sociais do município. Em caso de dúvidas, o contato com o setor "
  "de RPPS, vinculado à Secretaria Municipal da Fazenda, é pelo telefone (51) 3626-9150, ramal 271.")
torres["corpo"] = [atualizacao] + torres["corpo"] + [
  "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."]

novas = []
for m in MATERIAS:
    novas.append({"slug": m["slug"], "titulo": m["titulo"], "subtitulo": m["sub"],
        "resumo": m["sub"][:160], "cidade": m["cidade"], "cidade_key": m["cidade_key"],
        "categoria": m["categoria"], "categoria_key": m["categoria_key"],
        "data": "2026-12-16", "hora": "23:00", "imagem": m["img"], "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": m["fonte_nome"], "fonte_url": m["fonte_url"],
        "destaque": False, "secao": "grid", "ordem": m["ordem"], "img_alt": m["alt"],
        "cidades_keys": m["cidades_keys"],
        "label": f"{m['categoria']} · {m['cidade']} · 16/12, 23:00",
        "data_cat": "", "data_city": "", "corpo": m["corpo"]})

slugs = {a["slug"] for a in artigos}
assert not any(n["slug"] in slugs for n in novas)
artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
def gerar_audio(slug, titulo, corpo, voz, destino):
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        texto = (titulo + ". " + " ".join(corpo)).replace("Maikon", "Máikon")
        # telefone agrupado para narração: DDD dígito a dígito + grupos
        texto = texto.replace("(51) 3626-9150, ramal 271", "5 1, 3626, 9150, ramal 271")
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                            "--text-stdin", "--language", "pt_BR", "--voice", voz],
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
    return dur

for m, nova in zip(MATERIAS, novas):
    slug = m["slug"]; destino = BASE / "audios" / f"{slug}.mp3"
    dur = gerar_audio(slug, m["titulo"], m["corpo"], m["voz"], destino)
    home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
    html = gp.render_artigo(nova, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{slug}.mp3" in html
    (BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")

destino = BASE / "audios" / torres["audio"]
dur = gerar_audio(torres["slug"], torres["titulo"], torres["corpo"], VOZ, destino)
home[torres["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{torres['audio']}"}
html = gp.render_artigo(torres, artigos)
assert html.count('name="portal:audio"') == 1 and torres["audio"] in html
(BASE / "noticias" / f"{torres['slug']}.html").write_text(html, encoding="utf-8")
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
print("OK edicao 23h")
