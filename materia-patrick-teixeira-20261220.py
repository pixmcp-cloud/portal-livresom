#!/usr/bin/env python3
"""Matéria do Franco (feed, Esporte, Sombrio): Patrick Teixeira volta ao ringue 20/12/2026."""
import html as H, importlib.util, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageFilter

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_13210_pt_br"  # Bantering Waterfall, voz do Esporte
SLUG = "patrick-teixeira-sombrio-volta-ringue-domingo-binho-de-jesus-mercadao-sp"
HORA = "11:35"
FOTO = Path.home() / "workspace/user/media_library/image/6c/6cb26811ace56c64b8213577723c6a9f7059abb2829cbf0ca6e8cba85fb5d8cf.jpg"

def capa():
    dst = BASE / "images" / (SLUG + "-20261220.webp")
    src = Image.open(FOTO).convert("RGB")
    bg = src.resize((1200, 800)).filter(ImageFilter.GaussianBlur(30))
    arte = src.copy(); arte.thumbnail((1200, 800), Image.LANCZOS)
    bg.paste(arte, ((1200 - arte.width) // 2, (800 - arte.height) // 2))
    for q in (84, 78, 72, 66, 60, 54):
        bg.save(dst, "WEBP", quality=q, method=6)
        if dst.stat().st_size <= 120_000:
            break
    print("capa", dst.name, dst.stat().st_size)
    return dst.name

CORPO = [
 "⏳ Validade deste aviso: a luta é neste domingo, 20 de dezembro de 2026, a partir das 18h, no Mercadão de São Paulo, com transmissão do Canal Combate e do Globoplay. Depois do evento, confira nesta mesma matéria o resultado do combate.",
 "Sombrio volta a estar em evidência no cenário do boxe. O pugilista Patrick Teixeira, ex-campeão mundial da Organização Mundial de Boxe (WBO), retorna aos ringues neste domingo (20), em São Paulo, para enfrentar o baiano Carmelito “Binho” de Jesus.",
 "O confronto será a luta principal do FMS Fight Night, evento de lutas profissionais do Fight Music Show, a partir das 18h, no Mercado Municipal de São Paulo, o tradicional Mercadão, na Rua da Cantareira, 306, no Centro Histórico. A programação terá nove combates e contará com transmissão pelo Canal Combate e pelo Globoplay. A entrada é gratuita, com ingresso retirado na plataforma do evento, e o acesso do público neste domingo será exclusivamente pelo estacionamento, no Portão 12, já que o Mercadão estará fechado durante o horário das lutas.",
 "Uma trajetória que levou o nome de Sombrio ao mundo",
 "Patrick Teixeira construiu uma trajetória de destaque no boxe internacional. Nascido em Sombrio, começou a praticar a modalidade ainda adolescente, aos 13 anos. O que começou como uma alternativa para realizar o sonho de praticar artes marciais acabou se transformando em uma carreira de projeção mundial.",
 "Em 30 de novembro de 2019, Patrick entrou para a história do esporte brasileiro ao derrotar o dominicano Carlos Adames, em Las Vegas, nos Estados Unidos, por decisão unânime, conquistando o cinturão mundial interino dos super-meio-médios da WBO. Dias depois, com a subida do então campeão Jaime Munguía para a categoria dos médios, ele foi oficializado como campeão mundial da categoria.",
 "A conquista teve repercussão especial em sua cidade natal. Naquele ano, Patrick foi homenageado em Sombrio e recebeu reconhecimento público pela conquista internacional.",
 "Adversário também tem experiência internacional",
 "Do outro lado do ringue estará Carmelito “Binho” de Jesus, boxeador baiano que já foi campeão internacional da Federação Internacional de Boxe (IBF). O atleta também ganhou projeção ao enfrentar Esquiva Falcão no Fight Music Show 7, em novembro de 2025, em São Paulo, na disputa do cinturão brasileiro dos meio-pesados.",
 "O duelo deste domingo coloca frente a frente dois atletas experientes e promete movimentar o cenário nacional do boxe. Para Sombrio, a expectativa é especial: ver novamente um filho da cidade representando o Brasil em um palco de grande visibilidade no esporte.",
 "Serviço — onde: Mercadão de São Paulo (Rua da Cantareira, 306, Centro Histórico), com acesso pelo estacionamento, Portão 12. Quando: neste domingo, 20 de dezembro, a partir das 18h. Quanto: entrada gratuita, com retirada de ingresso na plataforma FMS Ingressos. Como assistir: transmissão do Canal Combate e do Globoplay.",
 "Por Franco Vasconcellos e Souza — Portal LivreSom, com informações do Fight Music Show. Narração: repórter do Portal LivreSom.",
]

def audio(titulo, corpo):
    mp3 = BASE / "audios" / (SLUG + ".mp3")
    if mp3.exists():
        print("audio existe"); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = titulo + ". " + " ".join(corpo)
    texto = texto.replace("⏳ ", "")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert VOZ in x.stdout, "voz diferente da oficial do Esporte"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
    print("audio", mp3.name, mp3.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert SLUG not in {d["slug"] for d in dados}, "já existe"
assert not any("patrick" in (d.get("titulo","")+d["slug"]).lower() for d in dados), "duplicidade Patrick"
img = capa()
art = {
 "slug": SLUG,
 "titulo": "Patrick Teixeira, de Sombrio, volta ao ringue neste domingo contra Binho de Jesus em São Paulo",
 "subtitulo": "Ex-campeão mundial da WBO faz a luta principal do FMS Fight Night no Mercadão, a partir das 18h, com transmissão do Combate e do Globoplay",
 "resumo": "Patrick Teixeira, de Sombrio e ex-campeão mundial da WBO, enfrenta Carmelito “Binho” de Jesus neste domingo (20), às 18h, no Mercadão de São Paulo, com transmissão do Combate e do Globoplay",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
 "categoria": "Esporte", "categoria_key": "esporte",
 "data": "2026-12-20", "hora": HORA,
 "imagem": img, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Patrick Teixeira com o cinturão mundial da WBO",
 "imagem_tipo": "foto",
 "img_alt": "Patrick Teixeira segurando o cinturão mundial da WBO, com bandeira sobre o ombro, em pose de boxe",
 "fonte_nome": "Fight Music Show",
 "fonte_url": "", "destaque": False, "secao": "grid", "ordem": 315,
 "label": f"Esporte · Sombrio · 20/12, {HORA}", "data_cat": "", "data_city": "",
 "autor": "Franco Vasconcellos e Souza",
 "autor_url": "/franco.html",
 "autor_foto": "/franco-vasconcellos-colunista-20261215-480.webp",
 "audio": SLUG + ".mp3",
 "corpo": CORPO,
}
audio(art["titulo"], CORPO)
dados = [dados[0], art] + dados[1:]
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])
pagina = gp.render_artigo(art, dados)
assert pagina.count('name="portal:audio"') == 1
assert "Franco Vasconcellos e Souza" in pagina and "autor-miniatura" in pagina
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina), "player compacto:", "portal-player" in pagina or "compact" in pagina)
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
assert u not in sm and u not in sn
sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-20</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada_n = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
             "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
             "      </news:publication>\n      <news:publication_date>2026-12-20T" + HORA + ":00-03:00</news:publication_date>\n"
             f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
             "      <news:keywords>Sombrio, Esporte</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
sn = sn[:idx] + entrada_n + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")
