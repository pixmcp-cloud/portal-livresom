#!/usr/bin/env python3
"""Edição 22h de 16/12/2026. Sincronizada com a main 1bcd7e418622
(noticias.json, feed.xml, sitemap.xml, sitemap-news.xml, home-audio.json,
LOG-MESTRE-PORTAL.md, LOG-REGRAS-PORTAL.md, ORDEM-MESTRE-EDITORIAL.md,
gerar-portal.py, instagram/rotina-log.md, utilidade.html e agenda.html
iguais à main; instagram/log.json local à frente por fila do limite
diário, preservado). Itens da coleta: 275 (Sombrio, cinema), 267
(Santa Rosa do Sul, Agrisul) e 268 (Timbé do Sul, terrenos), conferidos
nas legendas oficiais em 16/12. Itens 273/274 (Criciúma) segurados pela
meta 50/10/40; 261/263/266 seguem em apuração; 276 (Torres) aguarda
retorno sobre quem perdeu o prazo. Instagram em limite diário (429,
fila pronta para 17/12 08:00): matérias entram na fila, sem gerar
carrossel. Sem Reel nesta rotina. Capas foto-realistas inéditas
conferidas visualmente. Fonte citada em texto, sem link clicável."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 320, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-2200-20261216" / raw).convert("RGB")
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"
VOZ_SAUDE = "avocado_v2:qvd_03311"
MATERIAS = [
 {
  "slug": "cine-mais-arte-sombrio-programacao-semana-17-23-dezembro-vingadores",
  "titulo": "Cine Mais Arte de Sombrio divulga a programação da semana de 17 a 23 de dezembro, com Vingadores em cartaz",
  "sub": "Cinema do Shopping Outlet Japonês estreou nesta quarta (16) “Vingadores: Doutor Destino” e anunciou a nova grade, válida até a véspera de Natal; ingressos pelo site do cinema",
  "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
  "categoria": "Cultura", "categoria_key": "cultura", "ordem": 202,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-4d82ff71-e47b-4fa5-9d68-52a63486eaad.webp",
              "sala-cinema-familias-pipoca-tela-azul-20261216.webp"),
  "alt": "Famílias com baldes de pipoca entrando em sala de cinema de poltronas vermelhas, com a tela grande acesa em azul ao fundo",
  "fonte_nome": "Cine Mais Arte de Sombrio, comunicado oficial de 16/12/2026",
  "fonte_url": "", "voz": VOZ,
  "corpo": [
   "⏳ Validade deste aviso: programação da semana de 17/12/2026 a 23/12/2026, conforme o Cine Mais Arte de Sombrio. Depois disso, considere encerrado e confira a grade mais recente.",
   "Quem gosta de cinema em Sombrio já pode montar a agenda da semana. O Cine Mais Arte, no Shopping Outlet Japonês, divulgou nesta quarta-feira (16) a programação de 17 a 23 de dezembro, a última semana completa antes do Natal.",
   "O destaque da grade é “Vingadores: Doutor Destino”, que estreou nesta quarta-feira (16) no cinema sombriense, com sessões disputadas pelos fãs da Marvel e o balde de pipoca temático da estreia.",
   "Segundo o cinema, é uma semana recheada de filmes para chamar a família e os amigos. Os ingressos podem ser garantidos antecipadamente pelo site do Cine Mais Arte, no link divulgado no perfil oficial do cinema.",
   "Para quem mora em Sombrio, Balneário Gaivota e região, a programação é uma opção de lazer no fim de ano sem precisar viajar para os grandes centros. A recomendação é conferir os horários de cada sessão antes de sair de casa, porque a grade muda no dia 24.",
   "Por Maikon Cristian — Portal LivreSom, com informações do Cine Mais Arte de Sombrio. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "santa-rosa-do-sul-entrega-distribuidor-adubo-sementes-plaina-agrisul",
  "titulo": "Santa Rosa do Sul entrega distribuidor de adubo e sementes e plaina agrícola à Agrisul",
  "sub": "Equipamentos entregues nesta quarta (16) são resultado de emenda parlamentar do deputado Pezenti, com a Secretaria de Estado da Agricultura, para atender as demandas do setor agrícola",
  "cidade": "Santa Rosa do Sul", "cidade_key": "santa-rosa-do-sul", "cidades_keys": ["santa-rosa-do-sul"],
  "categoria": "Agricultura", "categoria_key": "agricultura", "ordem": 201,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-ae5a4ec5-9099-4aad-a351-e66b7f3d117a.webp",
              "trator-distribuidor-adubo-plaina-entrega-20261216.webp"),
  "alt": "Trator azul ao lado de distribuidor de adubo e sementes vermelho e plaina agrícola nova, em pátio de prefeitura com agricultores ao fundo",
  "fonte_nome": "Prefeitura de Santa Rosa do Sul, comunicado oficial de 16/12/2026",
  "fonte_url": "", "voz": VOZ,
  "corpo": [
   "A agricultura de Santa Rosa do Sul ganhou reforço nesta quarta-feira (16). A Prefeitura realizou a entrega de novos equipamentos para a Agrisul: um distribuidor de adubo e sementes e uma plaina agrícola, a lâmina usada no preparo e na conservação do solo.",
   "Segundo a Prefeitura, os equipamentos são resultado de uma emenda parlamentar do deputado Pezenti, em parceria com a Secretaria de Estado da Agricultura.",
   "A entrega representa mais um investimento voltado ao atendimento das demandas do setor agrícola do município, que tem na produção rural uma das bases da economia local.",
   "Com os implementos, a Agrisul amplia a capacidade de atender os produtores associados no preparo das lavouras e na manutenção das áreas de plantio ao longo do ano.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Santa Rosa do Sul. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "timbe-do-sul-vigilancia-sanitaria-fiscaliza-terrenos-mato-alto-prazo-30-dias",
  "titulo": "Vigilância Sanitária de Timbé do Sul intensifica a fiscalização de terrenos com mato alto, com prazo de 30 dias para limpar",
  "sub": "Proprietários estão sendo notificados pelos Correios ou nas residências; medida busca prevenir a dengue, animais peçonhentos e riscos à saúde pública — terreno sujo pode gerar multa",
  "cidade": "Timbé do Sul", "cidade_key": "timbe-do-sul", "cidades_keys": ["timbe-do-sul"],
  "categoria": "Saúde", "categoria_key": "saude", "ordem": 200,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-dd0a9961-4c94-4f5f-a764-5103e4e8a2f7.webp",
              "terreno-baldio-mato-alto-fiscalizacao-20261216.webp"),
  "alt": "Fiscal de colete refletivo com prancheta observando terreno baldio com mato alto e lixo em bairro residencial",
  "fonte_nome": "Prefeitura de Timbé do Sul, comunicado oficial de 16/12/2026",
  "fonte_url": "", "voz": VOZ_SAUDE,
  "corpo": [
   "⏳ Validade deste aviso: fiscalização em andamento desde 16/12/2026, com prazo de até 30 dias para limpeza contado de cada notificação, conforme a Prefeitura de Timbé do Sul.",
   "Quem tem terreno baldio em Timbé do Sul precisa ficar atento. A Vigilância Sanitária do município intensificou a fiscalização de terrenos com mato alto e está notificando os proprietários para que realizem a limpeza no prazo de até 30 dias.",
   "As notificações estão sendo encaminhadas por correspondência, via Correios, ou entregues diretamente nas residências, inclusive por meio de comunicados deixados por baixo das portas.",
   "Segundo a Prefeitura, a medida tem como objetivo prevenir a proliferação de insetos, especialmente do mosquito Aedes aegypti, transmissor da dengue, além de evitar a presença de animais peçonhentos e reduzir os riscos à saúde pública. A fiscalização também busca promover a conservação, a organização e a limpeza dos espaços urbanos do município.",
   "A Vigilância Sanitária reforça que manter os terrenos limpos e conservados é responsabilidade dos proprietários e uma forma de cuidar da saúde de toda a comunidade. Quem não limpar dentro do prazo pode ser multado.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Timbé do Sul. Narração: repórter do Portal LivreSom."]},
]

novas = []
for m in MATERIAS:
    novas.append({"slug": m["slug"], "titulo": m["titulo"], "subtitulo": m["sub"],
        "resumo": m["sub"][:160], "cidade": m["cidade"], "cidade_key": m["cidade_key"],
        "categoria": m["categoria"], "categoria_key": m["categoria_key"],
        "data": "2026-12-16", "hora": "22:00", "imagem": m["img"], "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": m["fonte_nome"], "fonte_url": m["fonte_url"],
        "destaque": False, "secao": "grid", "ordem": m["ordem"], "img_alt": m["alt"],
        "cidades_keys": m["cidades_keys"],
        "label": f"{m['categoria']} · {m['cidade']} · 16/12, 22:00",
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
print("OK edicao 22h")
