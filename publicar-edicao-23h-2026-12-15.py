#!/usr/bin/env python3
"""Edição das 23h de 15/12/2026: posse de Jadiel Boza Della Vechia para novo
mandato na ACIVA (Araranguá, cerimônia de segunda-feira 14, fonte Portal
Carbonífera com assessoria da entidade, conferida na matéria direta).
Varredura dos 17 municípios sem outro fato novo verificado nesta hora.
Capa foto-realista inédita conferida visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 275, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

# capa
src = BASE / "capas-raw-2300/media-generation-foto-jornal-stica-foto-realist-0-9700f0dd-b600-4984-80ef-53e6b48d9777.webp"
im = Image.open(src).convert("RGB").resize((1200, 800), Image.LANCZOS)
destino = BASE / "images" / "aciva-posse-jadiel-boza-della-vechia-novo-mandato-20261215.webp"
if not destino.exists():
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print(destino.name, destino.stat().st_size, "q", q, flush=True)

aciva = {"slug": "jadiel-boza-della-vechia-posse-novo-mandato-aciva-ararangua-bienio-2027-2028",
 "titulo": "Jadiel Boza Della Vechia toma posse para novo mandato à frente da ACIVA, em Araranguá",
 "subtitulo": "Cerimônia no auditório da entidade marcou a continuidade da gestão para o biênio 2027/2028; prefeito Cesar Cesa anunciou a licitação do Centro do Empreendedor para 8 de janeiro",
 "cidade": "Araranguá", "cidade_key": "ararangua",
 "categoria": "Economia", "categoria_key": "economia",
 "data": "2026-12-15", "hora": "23:00",
 "imagem": destino.name, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "fonte_nome": "Portal Carbonífera, com assessoria da ACIVA",
 "fonte_url": "https://portalcarbonifera.com.br/jadiel-boza-della-vechia-assume-novo-mandato-a-frente-da-aciva-destacando-avancos-e-novos-projetos-empresariais/",
 "destaque": False, "secao": "grid", "ordem": 154,
 "img_alt": "Cerimônia de posse em auditório, com empresário falando ao púlpito, mesa diretora e plateia de lideranças empresariais",
 "cidades_keys": ["ararangua"],
 "label": "Economia · Araranguá · 15/12, 23:00", "data_cat": "", "data_city": ""}
aciva["resumo"] = aciva["subtitulo"][:160]
aciva["corpo"] = [
 "Jadiel Boza Della Vechia tomou posse para um novo mandato como presidente da Associação Empresarial de Araranguá e Extremo Sul Catarinense (ACIVA). A cerimônia, realizada na segunda-feira (14) no auditório da entidade, reuniu lideranças empresariais e políticas e marcou a continuidade da gestão para o biênio 2027/2028.",
 "Ao fazer um balanço da gestão anterior, Jadiel destacou avanços como a conclusão do trecho da BR-285 na Serra da Rocinha e a licitação de uma nova subestação da Celesc, iniciativas voltadas a melhorar a infraestrutura regional e fortalecer a conexão entre Santa Catarina e Rio Grande do Sul. A entidade também atuou pela liberação de recursos para a obra do prédio do curso de Medicina da UFSC em Araranguá, segundo a assessoria da ACIVA.",
 "Durante a solenidade, o prefeito de Araranguá, Cesar Cesa, anunciou a abertura da licitação para o Centro do Empreendedor, projeto defendido pela ACIVA para criar um espaço dedicado à inovação e ao empreendedorismo na região. A licitação será realizada em 8 de janeiro.",
 "A cerimônia contou com a presença da presidente eleita da Federação das Associações Empresariais de Santa Catarina (Facisc), Rita de Cassia Conti, do deputado estadual e eleito deputado federal José Milton Scheffer, do prefeito Cesar Cesa e da reitora em exercício da Unesc, Gisele Coelho Lopes.",
 "Em seu discurso, Jadiel reforçou o compromisso da ACIVA com a classe empresarial e a importância de manter diálogo contínuo com o poder público. Entre as principais pautas da nova gestão estão a federalização da SC-285 e a solução para o Morro dos Cavalos, na BR-101, além do Fórum ACIVA de Networking, que promove a interação entre empresários e potenciais parceiros.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Portal Carbonífera e da assessoria da ACIVA. Narração: repórter do Portal LivreSom."]

assert aciva["slug"] not in {a["slug"] for a in artigos}
artigos = [alpha, aciva] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    if destino.exists():
        print(destino.name, "ja existe")
    else:
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                            "--text-stdin", "--language", "pt_BR", "--voice", voz],
                           input=texto, capture_output=True, text=True, timeout=900)
        assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
        print("tts", destino.name, x.stdout.strip()[:200], flush=True)
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:300]
        bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
    return dur

VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (Economia/demais)
dur = tts((aciva["titulo"] + ". " + " ".join(aciva["corpo"])).replace("Maikon", "Máikon"),
          VOZ, BASE / "audios" / f"{aciva['slug']}.mp3")
home[aciva["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{aciva['slug']}.mp3"}
html = gp.render_artigo(aciva, artigos)
assert html.count('name="portal:audio"') == 1 and f"{aciva['slug']}.mp3" in html
(BASE / "noticias" / f"{aciva['slug']}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 23h")
