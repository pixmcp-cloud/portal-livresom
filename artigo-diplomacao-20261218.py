#!/usr/bin/env python3
"""Matéria de agenda: diplomação dos 64 eleitos de SC (18/12/2026 17h, CIC).
Ordem Maikon 11:36: publica agora como agenda, atualiza depois das 17h na mesma URL."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

SLUG = "ze-milton-tiago-zilli-diplomacao-64-eleitos-sc-florianopolis"
IMG = SLUG + ".webp"
VOZ = "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"  # Irked Stewpot (Política)

src = next(p for p in (BASE / "capas-raw-diplomacao-20261218").glob("*")
           if p.suffix.lower() in (".webp", ".jpg", ".jpeg", ".png"))
dst = BASE / "images" / IMG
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
print("capa", dst.name, dst.stat().st_size)

artigo = {
 "slug": SLUG,
 "titulo": "Zé Milton e Tiago Zilli recebem hoje o diploma em Florianópolis; TRE-SC diploma os 64 eleitos de SC",
 "subtitulo": "Cerimônia é nesta sexta (18), às 17h, no CIC, com transmissão pelo YouTube do TRE-SC; ex-prefeito de Sombrio assume como deputado federal em 2027 e Zilli segue na Assembleia",
 "resumo": "A Justiça Eleitoral diploma nesta sexta-feira (18), às 17h, no CIC, em Florianópolis, os 64 eleitos de Santa Catarina — entre eles Zé Milton, ex-prefeito de Sombrio eleito deputado federal com 93.005 votos, e Tiago Zilli, reeleito deputado estadual com 41.548 votos",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "cidades_keys": ["sombrio"],
 "categoria": "Política", "categoria_key": "politica",
 "data": "2026-12-18", "hora": "11:40",
 "imagem": IMG, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Cerimônia oficial de diplomação de eleitos em auditório, com deputados de terno recebendo o diploma e bandeiras do Brasil e de Santa Catarina ao fundo",
 "fonte_nome": "Tribunal Regional Eleitoral de Santa Catarina (TRE-SC) e Associação Empresarial de Criciúma (Acic)",
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": 259,
 "label": "Política · Sombrio · 18/12, 11:40", "data_cat": "", "data_city": "",
 "corpo": [
  "⏳ Agenda de hoje: diplomação dos eleitos de Santa Catarina nesta sexta-feira (18), às 17h, no Centro Integrado de Cultura (CIC), em Florianópolis. A cerimônia é restrita a autoridades, diplomandos, convidados e imprensa credenciada, com transmissão pelo canal do TRE-SC no YouTube.",
  "A Justiça Eleitoral de Santa Catarina realiza nesta sexta-feira (18), às 17h, no Centro Integrado de Cultura (CIC), em Florianópolis, a diplomação dos 64 candidatos eleitos no pleito de 2026. A entrada no local se dá somente com credencial, e quem quiser acompanhar pode assistir pela transmissão no canal do TRE-SC no YouTube.",
  "Entre os diplomados estão dois nomes da nossa região. José Milton Scheffer (PP), ex-prefeito de Sombrio e deputado estadual por quatro mandatos, foi eleito deputado federal com 93.005 votos e passa a representar o Sul catarinense na Câmara dos Deputados a partir de 2027. Tiago Zilli (MDB) foi reeleito deputado estadual com 41.548 votos e segue na Assembleia Legislativa de Santa Catarina.",
  "Ao todo, serão diplomados o governador, o vice-governador, dois senadores, quatro suplentes de senador, 16 deputados federais e 40 deputados estaduais. A diplomação é o ato final do processo eleitoral: o diploma entregue pela Justiça Eleitoral certifica oficialmente quem foi eleito nas urnas e é condição indispensável para a posse no cargo.",
  "O governador e o vice tomam posse no dia 6 de janeiro de 2027. Senadores, deputados federais e deputados estaduais assumem em 1º de fevereiro de 2027, na abertura da nova legislatura no Congresso Nacional e na Assembleia Legislativa. O Portal LivreSom acompanha a cerimônia desta tarde e atualiza esta matéria com o desfecho."],
}

mp3 = BASE / "audios" / f"{SLUG}.mp3"
if not mp3.exists():
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = (artigo["titulo"] + ". " + " ".join(artigo["corpo"][1:]) +
             " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert VOZ in x.stdout, "voz retornada diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
print("audio", mp3.name, mp3.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert all(d["slug"] != SLUG for d in dados), "slug já existe"
dados.insert(1, artigo)
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

pagina = gp.render_artigo(artigo, dados)
assert pagina.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
assert SLUG not in sm
entrada = ("  <url>\n"
           f"    <loc>https://portal.livresom.com/noticias/{SLUG}.html</loc>\n"
           "    <lastmod>2026-12-18</lastmod>\n"
           "    <changefreq>daily</changefreq>\n"
           "    <priority>0.8</priority>\n  </url>\n")
(BASE / "sitemap.xml").write_text(sm.replace("</urlset>", entrada + "</urlset>", 1), encoding="utf-8")

sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
assert SLUG not in sn
entrada_n = ("  <url>\n"
             f"    <loc>https://portal.livresom.com/noticias/{SLUG}.html</loc>\n"
             "    <news:news>\n      <news:publication>\n"
             "        <news:name>Portal LivreSom</news:name>\n"
             "        <news:language>pt</news:language>\n      </news:publication>\n"
             "      <news:publication_date>2026-12-18T11:40:00-03:00</news:publication_date>\n"
             f"      <news:title>{H.escape(artigo['titulo'])}</news:title>\n"
             "      <news:keywords>Sombrio, Política</news:keywords>\n"
             "    </news:news>\n  </url>\n")
# insere como primeira entrada de notícia (antes da primeira <url> existente)
idx = sn.index("  <url>")
(BASE / "sitemap-news.xml").write_text(sn[:idx] + entrada_n + sn[idx:], encoding="utf-8")
print("sitemaps ok")
