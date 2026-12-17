#!/usr/bin/env python3
"""Edição 12h 17/12/2026: item 307 (CAPS Sombrio) + item 299 (ambulantes
Arroio do Silva, Decreto 188/2026) + horários de fim de ano da Prefeitura
do Arroio do Silva (fonte primária, ainda não publicado)."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 338, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
RAW = BASE / "capas-raw-12h-20261217"
novos = [
 {"slug": "sombrio-caps-aniversario-paciente-rock-vinil-cuidado",
  "raw": RAW / "media-generation-photo-realistic-news-photograp-0-4cd391b2-5006-450b-9b52-cfcda170e771.webp",
  "voz": "avocado_v2:qvd_03311",
  "titulo": "Com bolo, rock e discos de vinil, equipe do CAPS de Sombrio celebra aniversário de paciente acompanhado há anos",
  "subtitulo": "Comemoração preparada pelos profissionais do Centro de Atenção Psicossocial teve decoração temática e um par de tênis de presente",
  "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
  "categoria": "Saúde", "categoria_key": "saude",
  "resumo": "Equipe do CAPS de Sombrio fez festa de aniversário com tema rock para paciente acompanhado há mais tempo pelo serviço",
  "corpo": [
   "Um aniversário com bolo, decoração de rock e discos de vinil marcou a rotina do Centro de Atenção Psicossocial, o CAPS, de Sombrio. A equipe do serviço organizou a comemoração para um dos pacientes acompanhados há mais tempo pela unidade, que ainda recebeu um par de tênis de presente.",
   "Segundo a Prefeitura de Sombrio, a iniciativa partiu dos próprios profissionais do CAPS. A ideia foi celebrar a data do jeito que o paciente gosta, com o tema musical que faz parte da história dele.",
   "Para a equipe, momentos assim fazem parte do cuidado em saúde mental: fortalecem o vínculo entre paciente e profissionais, estimulam a autonomia e ajudam na integração social de quem é acompanhado pelo serviço.",
   "O CAPS é o serviço público de atenção psicossocial do município, voltado ao acompanhamento contínuo de pessoas em sofrimento psíquico, com atendimento multiprofissional e atividades de convivência.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Sombrio. Narração: repórter do Portal LivreSom."],
  "fonte_nome": "Prefeitura de Sombrio (@prefeituradesombrio)",
  "fonte_url": "https://www.instagram.com/p/DhDLBQYlvW-/",
  "ordem": 220,
  "img_alt": "Mesa de aniversário com bolo de chocolate, velas acesas, discos de vinil na parede e par de tênis em caixa de presente",
  "label": "Saúde · Sombrio · 17/12, 12:00"},
 {"slug": "arroio-do-silva-ambulantes-regularizar-temporada-verao-decreto-188",
  "raw": RAW / "media-generation-photo-realistic-news-photograp-0-d0b70c78-a90e-4d7f-a890-2b325e4eef0f.webp",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424",
  "titulo": "Ambulantes do Arroio do Silva devem regularizar a atuação para a temporada de verão; licença é pedida na Prefeitura",
  "subtitulo": "Decreto nº 188/2026 vale até 28 de fevereiro de 2027, exige crachá de identificação e proíbe a atividade na área central da orla",
  "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva", "cidades_keys": ["arroio-do-silva"],
  "categoria": "Serviço", "categoria_key": "servico",
  "resumo": "Ambulantes do Arroio do Silva precisam de licença temporária da Prefeitura para trabalhar na temporada, até 28/02/2027",
  "corpo": [
   "⏳ Validade deste serviço: regras da temporada de verão 2026/2027, válidas até 28 de fevereiro de 2027, conforme o Decreto nº 188/2026 da Prefeitura de Balneário Arroio do Silva.",
   "Quem pretende trabalhar como ambulante ou no comércio eventual em Balneário Arroio do Silva nesta temporada de verão precisa regularizar a atuação. As regras estão no Decreto nº 188, publicado em 11 de novembro de 2026, e valem para o período de novembro de 2026 a 28 de fevereiro de 2027, nas vias públicas e na orla marítima.",
   "Para exercer a atividade, o interessado deve solicitar a licença temporária no setor de tributos da Prefeitura, apresentando a documentação exigida, conforme informou a diretora de fiscalização, Ana Paula Damasceno Orcelli.",
   "O vendedor autorizado usa crachá de identificação padronizado pelo município, com foto, nome e a relação dos produtos liberados para venda. Quem vende alimentos também precisa cumprir as exigências sanitárias.",
   "A atividade é proibida na área central, incluindo a orla, no perímetro entre a Travessa 258, a Rua Anderson Machado Costa, e a Avenida Florianópolis, no sentido norte-sul.",
   "Serviço — Regularização: setor de tributos da Prefeitura de Balneário Arroio do Silva, das 8h às 12h e das 13h às 17h. Mais informações pelos telefones (48) 3526-1445 e (48) 92004-2964.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom."],
  "fonte_nome": "Prefeitura de Balneário Arroio do Silva",
  "fonte_url": "https://arroiodosilva.sc.gov.br/temporada-de-verao-ambulantes-devem-regularizar-atuacao-em-balneario-arroio-do-silva/",
  "ordem": 219,
  "img_alt": "Dois vendedores ambulantes com crachá de identificação caminhando na areia de praia movimentada no verão",
  "label": "Serviço · Balneário Arroio do Silva · 17/12, 12:00"},
 {"slug": "arroio-do-silva-prefeitura-horarios-fim-de-ano-natal-aniversario",
  "raw": RAW / "media-generation-photo-realistic-news-photograp-0-78344232-b5bd-4f84-967f-4b17b3f7a38c.webp",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424",
  "titulo": "Prefeitura do Arroio do Silva terá horários diferenciados no fim de ano; veja os dias de expediente e feriado",
  "subtitulo": "Atendimento fecha mais cedo na véspera de Natal e no dia 31, e não há expediente no Natal, no ponto facultativo e no aniversário do município",
  "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva", "cidades_keys": ["arroio-do-silva"],
  "categoria": "Serviço", "categoria_key": "servico",
  "resumo": "Prefeitura do Arroio do Silva divulga horários de fim de ano: 24 e 31/12 até o meio-dia; 25, 28 e 29/12 sem expediente",
  "corpo": [
   "⏳ Validade deste serviço: horários de fim de ano da Prefeitura de Balneário Arroio do Silva, de 24 a 31 de dezembro de 2026.",
   "A Prefeitura de Balneário Arroio do Silva divulgou os horários de atendimento ao público no período de fim de ano, com alterações por causa do Natal e do aniversário do município. Quem precisa resolver algum serviço municipal deve se programar.",
   "Na quinta-feira, 24 de dezembro, véspera de Natal, o expediente é das 8h às 12h. Na sexta-feira, 25 de dezembro, feriado de Natal, não há atendimento.",
   "Na segunda-feira, 28 de dezembro, é ponto facultativo. Na terça-feira, 29 de dezembro, feriado municipal pelo aniversário de Balneário Arroio do Silva, também não há expediente.",
   "Na quinta-feira, 31 de dezembro, último dia do ano, o atendimento volta a ser em horário reduzido, das 8h às 12h.",
   "A orientação da Prefeitura é que a população fique atenta aos horários e antecipe a busca pelos serviços municipais antes dos feriados.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom."],
  "fonte_nome": "Prefeitura de Balneário Arroio do Silva",
  "fonte_url": "https://arroiodosilva.sc.gov.br/atendimento-na-prefeitura-tera-horarios-diferenciados-no-fim-de-ano/",
  "ordem": 218,
  "img_alt": "Fachada de prefeitura de cidade litorânea catarinense com guirlanda de Natal na porta de vidro e palmeiras na calçada",
  "label": "Serviço · Balneário Arroio do Silva · 17/12, 12:00"},
]
arts = []
vozes = {}
for n in novos:
    slug = n.pop("slug"); raw = n.pop("raw"); vozes[slug] = n.pop("voz")
    assert slug not in [a["slug"] for a in artigos]
    out = BASE / f"images/{slug}.webp"
    if not out.exists():
        im = Image.open(raw).convert("RGB").resize((1200, 800))
        for q in (80, 74, 68, 62, 56, 50):
            im.save(out, "WEBP", quality=q)
            if out.stat().st_size <= 120_000: break
    print("capa", slug, out.stat().st_size, flush=True)
    art = {"slug": slug, "data": "2026-12-17", "hora": "12:00",
           "imagem": f"{slug}.webp", "img_w": 1200, "img_h": 800,
           "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
           "destaque": False, "secao": "grid", "data_cat": "", "data_city": "", **n}
    art["resumo"] = art["resumo"][:160]
    arts.append(art)
artigos = [alpha] + arts + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for art in arts:
    slug = art["slug"]
    destino = BASE / "audios" / f"{slug}.mp3"
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        texto = (art["titulo"] + ". " + " ".join(p for p in art["corpo"] if not p.startswith("⏳")))
        texto = texto.replace("Maikon", "Máikon")
        texto = texto.replace("(48) 3526-1445", "quatro oito, três cinco dois seis, um quatro quatro cinco")
        texto = texto.replace("(48) 92004-2964", "quatro oito, nove dois zero zero quatro, dois nove seis quatro")
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                            "--language", "pt_BR", "--voice", vozes[slug]],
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
    html = gp.render_artigo(art, artigos)
    assert html.count('name="portal:audio"') == 1
    (BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|colunistas|maikon)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 12h 17/12")
