#!/usr/bin/env python3
"""Edição das 11h de segunda, 21/12/2026 — acidente fatal Retiro da União, Sombrio."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

SLUG = "sombrio-homem-29-anos-morre-acidente-retiro-da-uniao"
# imagem foto-realista inédita conferida visualmente
src = Path.home() / "workspace/imagine_media/media-generation-foto-jornal-stica-foto-realist-0-77639daa-e5de-4a73-845c-f118aa951379.webp"
im = Image.open(src).convert("RGB")
webp = BASE / "images" / f"{SLUG}-20261221.webp"
og = BASE / "images" / f"{SLUG}-20261221-og.jpg"
im.save(webp, "WEBP", quality=72, method=6)
im.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
print("imagens", webp.stat().st_size, og.stat().st_size)

def audio(slug_mp3, voz, texto):
    mp3 = BASE / "audios" / slug_mp3
    if mp3.exists():
        print("audio existe", slug_mp3); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = texto.replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", slug_mp3, x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert voz in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", slug_mp3, mp3.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert SLUG not in {d["slug"] for d in dados}

CORPO = [
 "Um homem de 29 anos morreu em um acidente de trânsito na manhã desta segunda-feira (21), no bairro Retiro da União, em Sombrio. A ocorrência foi registrada por volta das 7h59, segundo o Corpo de Bombeiros Militar de Santa Catarina, citado pelo SCTODODIA.",
 "Os bombeiros foram acionados com a informação inicial de uma vítima presa às ferragens. Ao chegar ao local, as equipes encontraram um único veículo fora da rodovia, apoiado sobre as quatro rodas. O homem estava no banco traseiro, sem cinto de segurança, com lesões graves na região da cabeça e sinais evidentes de morte, conforme o atendimento dos socorristas.",
 "Depois da retirada, o corpo ficou aos cuidados da Polícia Militar Rodoviária e da Polícia Militar. O nome da vítima e as circunstâncias que levaram o veículo a sair da pista ainda serão confirmados pelas autoridades. O Portal LivreSom atualizará esta matéria assim que houver informações oficiais sobre a identificação e a apuração do acidente.",
 "Serviço — onde: bairro Retiro da União, em Sombrio. Quando: manhã desta segunda-feira, 21 de dezembro de 2026, por volta das 7h59. Como se proteger: use o cinto de segurança também no banco traseiro, em qualquer trajeto; em emergência, ligue 193, do Corpo de Bombeiros, ou 190, da Polícia Militar.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Corpo de Bombeiros Militar de Santa Catarina, citado pelo SCTODODIA. Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": SLUG,
 "titulo": "Sombrio: homem de 29 anos morre após carro sair da pista no Retiro da União",
 "subtitulo": "Acidente foi registrado por volta das 7h59 desta segunda-feira (21); vítima estava no banco traseiro, sem cinto de segurança, segundo os bombeiros",
 "resumo": "Homem de 29 anos morreu na manhã desta segunda (21) após o carro sair da pista no bairro Retiro da União, em Sombrio, segundo o Corpo de Bombeiros",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "categoria": "Trânsito", "categoria_key": "transito",
 "data": "2026-12-21", "hora": "11:00",
 "imagem": SLUG + "-20261221.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Viatura vermelha do Corpo de Bombeiros e cones de sinalização em estrada rural, com um carro parado fora da pista ao fundo",
 "fonte_nome": "Corpo de Bombeiros Militar de Santa Catarina, citado pelo SCTODODIA",
 "fonte_url": "", "destaque": False, "secao": "grid",
 "ordem": max(d.get("ordem", 0) for d in dados) + 1,
 "label": "Trânsito · Sombrio · 21/12, 11:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SLUG + ".mp3", "corpo": CORPO,
}
audio(SLUG + ".mp3", "avocado_v2:melody", art["titulo"] + ". " + " ".join(CORPO))
dados = [dados[0], art] + dados[1:]
pagina = gp.render_artigo(art, dados)
assert pagina.count('name="portal:audio"') == 1
pagina = pagina.replace(f"https://portal.livresom.com/images/{SLUG}-20261221.webp",
                        f"https://portal.livresom.com/images/{SLUG}-20261221-og.jpg")
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina), "ordem", art["ordem"])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-21</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-21T11:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 "      <news:keywords>Sombrio, Trânsito</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])
