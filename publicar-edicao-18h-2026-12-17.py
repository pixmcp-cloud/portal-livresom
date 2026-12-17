#!/usr/bin/env python3
"""Edição 18h 17/12/2026: telefone de Tributos de Passo de Torres instável,
formaturas da Educação Infantil em Santa Rosa do Sul e atualização da matéria
do recurso de saúde do Arroio do Silva. Itens 326, 327 e atualização do 322
da coleta das 17:21, fontes citadas em texto, sem link de saída."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 351, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
RAW = BASE / "capas-raw-18h-20261217"
NOVAS = [
 {"slug": "passo-de-torres-telefone-tributos-instavel-email-whatsapp-alternativos",
  "raw": "passo-tributos/media-generation-photo-realistic-news-photograp-0-2c07bd2e-2876-4d1b-a6e6-04eb11a2692e.webp",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424", "ordem": 232,
  "titulo": "Telefone do Setor de Tributos de Passo de Torres está instável; veja os canais alternativos",
  "subtitulo": "Prefeitura orienta moradores a usar e-mail e WhatsApp enquanto a linha (48) 3548-0035 não completa as ligações",
  "cidade": "Passo de Torres", "cidade_key": "passo-de-torres",
  "cidades_keys": ["passo-de-torres"],
  "categoria": "Serviço", "categoria_key": "servico",
  "resumo": "Telefone do Setor de Tributos de Passo de Torres está instável; Prefeitura indica e-mail e WhatsApp alternativos para atendimento",
  "corpo": [
   "⏳ Validade deste serviço: a partir desta quinta-feira, 17 de dezembro de 2026, enquanto durar a instabilidade informada pela Prefeitura de Passo de Torres. Depois disso, considere encerrado e confira a atualização mais recente.",
   "Quem precisa falar com o Setor de Tributos da Prefeitura de Passo de Torres deve usar os canais alternativos nesta quinta-feira (17). Segundo a Prefeitura, a linha telefônica (48) 3548-0035 está com instabilidade e as ligações não estão sendo concluídas.",
   "Para atendimento, a orientação é enviar e-mail para atendimento.tributos@prefeitura-passo.sc.gov.br ou chamar no telefone e WhatsApp (48) 9833-0630. O contato do Fiscal de Tributos é o (48) 9833-0629, também por telefone e WhatsApp.",
   "O Setor de Tributos é o responsável por assuntos como IPTU, taxas municipais e certidões, serviços muito procurados no fechamento do ano. A Prefeitura não informou prazo para a normalização da linha fixa.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Passo de Torres. Narração: repórter do Portal LivreSom."],
  "fonte_nome": "Prefeitura de Passo de Torres",
  "img_alt": "Servidora municipal atendendo morador em mesa de repartição pública com computador, telefone fixo e pilhas de documentos",
  "label": "Serviço · Passo de Torres · 17/12, 18:00"},
 {"slug": "santa-rosa-do-sul-formaturas-educacao-infantil-rede-municipal",
  "raw": "santa-rosa-formatura/media-generation-photo-realistic-news-photograp-0-baf13174-bc42-48f5-9dcf-cc8ebf410d98.webp",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424", "ordem": 231,
  "titulo": "Santa Rosa do Sul forma turmas da Educação Infantil da rede municipal em dois dias de cerimônias",
  "subtitulo": "Formaturas reuniram os prés de seis escolas municipais na terça-feira (15) e na quarta-feira (16), segundo a Prefeitura",
  "cidade": "Santa Rosa do Sul", "cidade_key": "santa-rosa-do-sul",
  "cidades_keys": ["santa-rosa-do-sul"],
  "categoria": "Educação", "categoria_key": "educacao",
  "resumo": "Santa Rosa do Sul formou turmas da Educação Infantil da rede municipal em cerimônias na terça (15) e na quarta-feira (16)",
  "corpo": [
   "Santa Rosa do Sul celebrou nesta semana as formaturas da Educação Infantil da rede municipal de ensino, em dois dias de cerimônias com alunos, famílias e educadores. O registro foi divulgado pela Prefeitura nesta quinta-feira (17).",
   "Na terça-feira (15), foi a vez dos prés da EMEB Governador Pedro Ivo Campos. Na quarta-feira (16), formaram-se os alunos da EMEB Alzira Ramos de Souza, da EMEB Ana Régis Arantes, da EMEB Professor Hercílio de Faveri, da EMEB Irmã Inês Ogliari e do Pré-escolar Os Espertinhos.",
   "A formatura da Educação Infantil marca a passagem das crianças para o Ensino Fundamental e é um dos momentos mais aguardados pelas famílias no calendário escolar do município, com entrega de certificados e homenagens às turmas.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Santa Rosa do Sul. Narração: repórter do Portal LivreSom."],
  "fonte_nome": "Prefeitura de Santa Rosa do Sul",
  "img_alt": "Crianças de Educação Infantil com becas coloridas e capelos segurando certificados em palco decorado para formatura, com famílias aplaudindo",
  "label": "Educação · Santa Rosa do Sul · 17/12, 18:00"},
]
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
def gerar_audio(a, audio_nome, texto, voz):
    destino = BASE / "audios" / audio_nome
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        texto = (texto.replace("(48) 3548-0035", "quatro oito, três cinco quatro oito, zero zero três cinco")
                      .replace("(48) 9833-0630", "quatro oito, nove oito três três, zero seis três zero")
                      .replace("(48) 9833-0629", "quatro oito, nove oito três três, zero seis dois nove")
                      .replace("atendimento.tributos@prefeitura-passo.sc.gov.br", "atendimento ponto tributos, arroba, prefeitura traço passo ponto sc ponto gov ponto br"))
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                            "--language", "pt_BR", "--voice", voz],
                           input=texto.replace("Maikon", "Máikon"), capture_output=True, text=True, timeout=900)
        assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
        print("tts", audio_nome, x.stdout.strip()[:200], flush=True)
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

slugs = [a["slug"] for a in artigos]
novos = []
for n in NOVAS:
    slug = n["slug"]; assert slug not in slugs
    nova = {"slug": slug, "data": "2026-12-17", "hora": "18:00",
     "imagem": f"{slug}.webp", "img_w": 1200, "img_h": 800,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
     "titulo": n["titulo"], "subtitulo": n["subtitulo"],
     "cidade": n["cidade"], "cidade_key": n["cidade_key"],
     "cidades_keys": n["cidades_keys"], "categoria": n["categoria"],
     "categoria_key": n["categoria_key"], "resumo": n["resumo"][:160],
     "corpo": n["corpo"], "fonte_nome": n["fonte_nome"], "fonte_url": "",
     "ordem": n["ordem"], "img_alt": n["img_alt"], "label": n["label"]}
    out = BASE / f"images/{slug}.webp"
    if not out.exists():
        im = Image.open(RAW / n["raw"]).convert("RGB").resize((1200, 800))
        for q in (80, 74, 68, 62, 56, 50):
            im.save(out, "WEBP", quality=q)
            if out.stat().st_size <= 120_000: break
    print("capa", slug, out.stat().st_size, flush=True)
    novos.append((nova, n["voz"]))

# Atualização item 322 na matéria original (anti-duplicidade)
arr = next(a for a in artigos if a["slug"] == "arroio-do-silva-recurso-140-mil-saude-vereador-clailton-oliveira")
bloco = ("Atualização — 17/12/2026 hr18:00: segundo a Prefeitura, o recurso de mais de 140 mil reais "
 "para a saúde foi viabilizado por articulação do vereador Clailton Oliveira junto ao senador Jorge Seif. "
 "O anúncio foi feito no gabinete do prefeito Jorge Luiz Freitas, com a secretária de Saúde, Manoella Porto, "
 "e o secretário de Administração e Finanças, Amarante Jairo de Matos. O Portal LivreSom atualizará esta "
 "matéria assim que a Prefeitura confirmar o destino exato do valor na rede municipal e o prazo de liberação.")
if not any(p.startswith("Atualização — 17/12/2026 hr18:00") for p in arr["corpo"]):
    arr["corpo"] = [bloco] + [p for p in arr["corpo"] if "atualizará esta matéria assim que a Prefeitura e a Secretaria" not in p]
arr["audio"] = "arroio-do-silva-recurso-140-mil-saude-vereador-clailton-oliveira-v2.mp3"

artigos = [alpha] + [n for n, v in novos] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
for nova, voz in novos:
    gerar_audio(nova, f"{nova['slug']}.mp3",
                nova["titulo"] + ". " + " ".join(p for p in nova["corpo"] if not p.startswith("⏳")), voz)
gerar_audio(arr, arr["audio"], arr["titulo"] + ". " + " ".join(arr["corpo"]), "avocado_v2:qvd_03311")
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
print("OK edicao 18h 17/12")
