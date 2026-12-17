#!/usr/bin/env python3
"""Edição 00h de 17/12/2026. Sincronizada com a main ac6624690eeb
(noticias.json, feed.xml, sitemaps, home-audio.json, horoscopo.html,
instagram/rotina-log.md, agenda.html e utilidade.html iguais à main;
LOG-MESTRE local à frente pela entrada das 23:35, fundido no push).
Item 278 da coleta (Defesa Civil SC, 16/12, conferido na fonte oficial):
inscrições do PDCE 2027 até sexta-feira (18/12). Varredura Sombrio/
Gaivota sem fato novo além do já publicado. Instagram em limite diário
(429, fila para 17/12 08:00): matéria entra na fila, sem carrossel novo.
Sem Reel nesta rotina. Capa foto-realista inédita conferida visualmente.
Fonte citada em texto, sem link clicável de saída."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 325, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-0000-20261217" / raw).convert("RGB").resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

CIDADES = ["sombrio", "gaivota", "ararangua", "arroio-do-silva", "criciuma", "ermo",
           "jacinto-machado", "maracaja", "meleiro", "morro-grande", "passo-de-torres",
           "praia-grande", "santa-rosa-do-sul", "sao-joao-do-sul", "timbe-do-sul",
           "torres", "turvo"]
nova = {
 "slug": "defesa-civil-na-escola-2027-inscricoes-terminam-sexta-18-dezembro",
 "titulo": "Escolas da AMESC têm até sexta-feira (18) para se inscrever no Programa Defesa Civil na Escola 2027",
 "subtitulo": "Podem participar escolas com 6º e/ou 7º ano, turmas da EJA e instituições do terceiro setor com alunos de 10 a 15 anos; quem perder o prazo terá nova etapa de 1º a 28 de fevereiro de 2027",
 "resumo": "", "cidade": "AMESC", "cidade_key": "regiao",
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-17", "hora": "00:00",
 "imagem": capa("media-generation-foto-jornal-stica-foto-realist-0-88cbf8d1-8ccf-4d9d-893c-dcae46d7581c.webp",
                "defesa-civil-na-escola-sala-aula-mapa-riscos-20261217.webp"),
 "img_w": 1200, "img_h": 800, "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "fonte_nome": "Secretaria de Estado da Proteção e Defesa Civil de Santa Catarina, comunicado oficial de 16/12/2026",
 "fonte_url": "", "destaque": False, "secao": "grid", "ordem": 205,
 "img_alt": "Professora apresentando mapa de riscos da comunidade a alunos em sala de aula, com mochila de emergência aberta sobre a mesa",
 "cidades_keys": CIDADES,
 "label": "Serviço · AMESC · 17/12, 00:00", "data_cat": "", "data_city": "",
 "corpo": [
  "⏳ Validade deste serviço: inscrições abertas até sexta-feira, 18/12/2026 (Defesa Civil de Santa Catarina). Depois disso, a nova etapa vai de 1º a 28 de fevereiro de 2027.",
  "Escolas e professores de Sombrio, Balneário Gaivota e dos demais municípios da AMESC têm até esta sexta-feira (18) para se inscrever no Programa Defesa Civil na Escola (PDCE) 2027. A iniciativa da Secretaria de Estado da Proteção e Defesa Civil de Santa Catarina, em parceria com a Secretaria de Estado da Educação, leva às salas de aula conteúdos de autoproteção e gestão de desastres.",
  "Podem participar escolas que ofertam o 6º e/ou o 7º ano do Ensino Fundamental, turmas da Educação de Jovens e Adultos (EJA) e instituições do terceiro setor que atendem alunos de 10 a 15 anos no contraturno. A inscrição vale tanto para quem vai participar pela primeira vez quanto para quem já integra o programa, e é feita pelo formulário disponível no site da Proteção e Defesa Civil de Santa Catarina.",
  "Quem perder o prazo desta semana não fica de fora: uma segunda etapa de inscrições será aberta de 1º a 28 de fevereiro de 2027. Dúvidas podem ser encaminhadas para o e-mail escola@defesacivil.sc.gov.br, segundo a Defesa Civil.",
  "Para os professores, a Defesa Civil oferece capacitação on-line de 80 horas, entre abril e outubro, realizada ao mesmo tempo em que o conteúdo é aplicado em sala, com apoio do material pedagógico do programa. Docentes já certificados em edições anteriores não precisam refazer o curso, mas devem se cadastrar para acessar o repositório de materiais e participar das ações do próximo ano.",
  "Ao longo de 2026, o programa formou 89.872 estudantes de 6º e 7º anos em 289 municípios catarinenses, que aprenderam a reconhecer os riscos do lugar onde vivem e a se proteger em caso de desastres, em atividades integradas ao currículo, visitas e experimentos.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Secretaria de Estado da Proteção e Defesa Civil de Santa Catarina. Narração: repórter do Portal LivreSom."]}
nova["resumo"] = nova["subtitulo"][:160]
assert nova["slug"] not in {a["slug"] for a in artigos}
artigos = [alpha, nova] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
slug = nova["slug"]; destino = BASE / "audios" / f"{slug}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (nova["titulo"] + ". " + " ".join(nova["corpo"])).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", x.stdout.strip()[:300], flush=True)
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
print("OK edicao 00h 17/12")
