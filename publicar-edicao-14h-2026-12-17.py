#!/usr/bin/env python3
"""Edição 14h 17/12/2026: São João do Sul (mudança de local fim de semana),
Turvo (formatura EJA 45) e Jacinto Machado (2ª FEJAM). Fontes oficiais
das prefeituras confirmadas hoje; crédito em texto, sem link de saída."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 342, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
RAW = BASE / "capas-raw-14h-20261217"
CAPAS = {
 "sao-joao-do-sul-muda-programacao-fim-de-semana-centro-comunitario-frei-adercide":
   "media-generation-photo-realistic-news-photograp-0-41665237-05dd-43f5-8083-e97e9a67ebe9.webp",
 "turvo-formatura-eja-45-estudantes-ensino-fundamental-medio":
   "media-generation-photo-realistic-news-photograp-0-3959eccf-4d51-4ec1-b2b0-bcf02f693397.webp",
 "jacinto-machado-2-fejam-mais-80-criancas-adolescentes-voleibol-futsal":
   "media-generation-photo-realistic-news-photograp-0-7c5f03b8-c0e6-47b0-96e2-8ec02f9d3ac5.webp",
}
def base(slug, titulo, subtitulo, cidade, ckey, categoria, catkey, resumo, corpo, fonte, fonte_url, ordem, alt):
    return {"slug": slug, "data": "2026-12-17", "hora": "14:00",
     "imagem": f"{slug}.webp", "img_w": 1200, "img_h": 800,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
     "titulo": titulo, "subtitulo": subtitulo, "cidade": cidade, "cidade_key": ckey,
     "cidades_keys": [ckey], "categoria": categoria, "categoria_key": catkey,
     "resumo": resumo[:160], "corpo": corpo, "fonte_nome": fonte,
     "fonte_url": fonte_url, "ordem": ordem, "img_alt": alt,
     "label": f"{categoria} · {cidade} · 17/12, 14:00"}

novas = [
 base("sao-joao-do-sul-muda-programacao-fim-de-semana-centro-comunitario-frei-adercide",
  "São João do Sul muda programação de sábado e domingo para o Centro Comunitário Frei Adercide",
  "Sexta-feira (18) segue em frente à Praça Central; no fim de semana, a programação de fim de ano passa para o centro comunitário por causa da previsão do tempo",
  "São João do Sul", "sao-joao-do-sul", "Serviço", "servico",
  "São João do Sul muda a programação de sábado (19) e domingo (20) para o Centro Comunitário Frei Adercide; sexta (18) segue na Praça Central",
  ["⏳ Validade deste serviço: programação de fim de ano de São João do Sul na sexta-feira, 18 de dezembro de 2026, em frente à Praça Central, e no sábado e domingo, 19 e 20 de dezembro de 2026, no Centro Comunitário Frei Adercide.",
   "A Prefeitura de São João do Sul mudou o local da programação de fim de ano no fim de semana. Na sexta-feira (18), a programação continua normal, em frente à Praça Central. Já no sábado e no domingo (19 e 20), as atividades passam para o Centro Comunitário Frei Adercide.",
   "Segundo a prefeitura, a mudança foi decidida pensando na segurança e no conforto de todos, considerando as condições climáticas e a previsão do tempo para o fim de semana, para melhor acolher os participantes.",
   "Serviço — São João do Sul: sexta-feira (18), programação em frente à Praça Central; sábado (19) e domingo (20), programação no Centro Comunitário Frei Adercide.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de São João do Sul. Narração: repórter do Portal LivreSom."],
  "Prefeitura de São João do Sul", "https://www.instagram.com/p/DhDiBnxpD0G/", 224,
  "Famílias reunidas em salão comunitário decorado para o Natal, com chuva vista pelas janelas"),
 base("turvo-formatura-eja-45-estudantes-ensino-fundamental-medio",
  "Formatura da EJA de Turvo celebra 45 estudantes que concluíram o Ensino Fundamental e o Médio",
  "Solenidade na noite de segunda-feira (14), na sede da EJA, reuniu formandos das turmas de julho e dezembro, familiares, professores e autoridades",
  "Turvo", "turvo", "Educação", "educacao",
  "Formatura da EJA de Turvo celebrou 45 estudantes que concluíram o Ensino Fundamental e o Ensino Médio, na noite de segunda-feira (14)",
  ["A formatura da Educação de Jovens e Adultos (EJA) de Turvo celebrou, na noite de segunda-feira (14), a conquista de 45 estudantes que concluíram o Ensino Fundamental e o Ensino Médio nas turmas de julho e dezembro.",
   "A solenidade, realizada na sede da EJA, foi promovida pela direção da escola, com o apoio da Secretaria Municipal de Educação e da Prefeitura de Turvo, e reuniu formandos, familiares, professores e autoridades.",
   "Para muitos formandos, o certificado representa um sonho retomado depois de anos conciliando os estudos com o trabalho, a família e as responsabilidades do dia a dia — e a abertura de novos caminhos, como a universidade, a qualificação profissional e o mercado de trabalho.",
   "A secretária municipal de Educação, Liandra Piazza Dal Pont, parabenizou os alunos pela coragem, dedicação e superação, e agradeceu aos professores pelo compromisso de transformar vidas por meio da educação.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Turvo e do Portal Litoral Sul. Narração: repórter do Portal LivreSom."],
  "Prefeitura de Turvo", "https://www.instagram.com/p/DhDGuJInks0/", 223,
  "Estudantes adultos de beca e capelo segurando diplomas em formatura, com familiares aplaudindo"),
 base("jacinto-machado-2-fejam-mais-80-criancas-adolescentes-voleibol-futsal",
  "2ª FEJAM reúne mais de 80 crianças e adolescentes em voleibol e futsal em Jacinto Machado",
  "Festival de Esportes foi realizado nos dias 15 e 16 de dezembro, no ginásio Governador Pedro Ivo Campos, com categorias Sub-15 masculino e feminino",
  "Jacinto Machado", "jacinto-machado", "Esporte", "esporte",
  "Mais de 80 crianças e adolescentes participaram da 2ª FEJAM em Jacinto Machado, com voleibol e futsal Sub-15, nos dias 15 e 16",
  ["Mais de 80 crianças e adolescentes participaram da segunda edição do Festival de Esportes de Jacinto Machado, a FEJAM, realizada nos dias 15 e 16 de dezembro, no ginásio Governador Pedro Ivo Campos, no Centro.",
   "O festival contou com competições de voleibol e futsal nas categorias Sub-15, masculino e feminino, em dois dias de integração, lazer e incentivo à prática esportiva entre os jovens do município.",
   "A FEJAM é promovida pela Prefeitura de Jacinto Machado, por meio do Departamento Municipal de Esportes, o DME, como parte das ações de incentivo ao esporte e à formação de novos atletas na cidade.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Jacinto Machado. Narração: repórter do Portal LivreSom."],
  "Prefeitura de Jacinto Machado", "https://www.instagram.com/p/DhDW8qmm4yt/", 222,
  "Adolescentes disputando partida de voleibol em ginásio municipal, com futsal ao fundo e torcida na arquibancada"),
]
slugs = [a["slug"] for a in artigos]
for art in novas:
    assert art["slug"] not in slugs
    out = BASE / f"images/{art['slug']}.webp"
    if not out.exists():
        im = Image.open(RAW / CAPAS[art["slug"]]).convert("RGB").resize((1200, 800))
        for q in (80, 74, 68, 62, 56, 50):
            im.save(out, "WEBP", quality=q)
            if out.stat().st_size <= 120_000: break
    print("capa", art["slug"], out.stat().st_size, flush=True)

artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

VOZES = {"Esporte": "avocado_v2:vdc_13210_pt_br"}
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for a in novas:
    voz = VOZES.get(a["categoria"], "avocado_v2:vdc_5723_pt_br_2324b424")
    audio_nome = f"{a['slug']}.mp3"
    destino = BASE / "audios" / audio_nome
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        texto = (a["titulo"] + ". " + " ".join(p for p in a["corpo"] if not p.startswith("⏳")))
        texto = texto.replace("Maikon", "Máikon")
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                            "--language", "pt_BR", "--voice", voz],
                           input=texto, capture_output=True, text=True, timeout=900)
        assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
        print("tts", audio_nome, voz, x.stdout.strip()[:200], flush=True)
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:300]
        bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
    print(audio_nome, destino.stat().st_size, round(dur, 2), flush=True)
    home[a["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{audio_nome}"}
    html = gp.render_artigo(a, artigos)
    assert html.count('name="portal:audio"') == 1 and audio_nome in html
    (BASE / "noticias" / f"{a['slug']}.html").write_text(html, encoding="utf-8")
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
print("OK edicao 14h 17/12")
