#!/usr/bin/env python3
"""Edição 00h 15/12/2026: Natal de Torres nos bairros (balanço do fim de
semana, Prefeitura 14/12) + simulado BR-101 Criciúma hoje 9h (item 200 da
coleta, serviço do dia). Sem fato novo em Sombrio/Gaivota nesta hora."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 253, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(src, nome):
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 3/2
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x, 0, x+nw, h))
    else:
        nh = int(w/alvo); y = (h-nh)//2; im = im.crop((0, y, w, y+nh))
    im = im.resize((1200, 800))
    destino = BASE / "images" / nome
    assert not destino.exists(), destino
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q)
        if destino.stat().st_size <= 120_000: break
    print(nome, destino.stat().st_size, "q", q, flush=True)

capa("/tmp/portal-00h/media-generation-capa-natal-torres-bairros-00h-0-4a95a06a-4be6-4fa7-9986-cfa8ebad026d.webp",
     "natal-torres-bairros-fim-de-semana-papai-noel-2026.webp")
capa("/tmp/portal-00h/media-generation-capa-simulado-br101-criciuma-0-0-8b59375a-1496-4792-822c-22797c175a55.webp",
     "simulado-br101-criciuma-produto-perigoso-2026.webp")

torres = {"slug": "natal-torres-papai-noel-bairros-fim-de-semana-praia-paraiso-itapeva-vila-sao-joao",
 "titulo": "Natal de Torres leva Papai Noel e shows locais a três bairros no fim de semana",
 "subtitulo": "Programação itinerante passou pela Praia Paraíso, pela Praia Itapeva e pela Vila São João entre sexta (11) e domingo (13); roteiro continua por Pirataba, São Braz, São Jorge e José Bonifácio",
 "cidade": "Torres", "cidade_key": "torres",
 "categoria": "Cultura", "categoria_key": "cultura",
 "data": "2026-12-15", "hora": "00:00",
 "resumo": "Papai Noel nos Bairros reúne famílias na Praia Paraíso, na Praia Itapeva e na Vila São João, com shows de artistas locais"[:160],
 "imagem": "natal-torres-bairros-fim-de-semana-papai-noel-2026.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "O Natal de Torres saiu do Centro e foi para os bairros neste fim de semana. As três primeiras paradas do roteiro Papai Noel nos Bairros reuniram famílias na Praia Paraíso, na Praia Itapeva e na Vila São João, entre a sexta-feira (11) e o domingo (13), com música ao vivo, artistas locais e a chegada do Bom Velhinho.",
  "A abertura foi na sexta-feira (11), na Associação Praia Paraíso, na Avenida Vacaria, nº 220, com show acústico de Vini Pacheco a partir das 19h e a chegada do Papai Noel às 20h. No sábado (12), a festa seguiu para a Associação Praia Itapeva, na Rua General Flores da Cunha, nº 605, começando às 19h com o Bom Velhinho e seguindo às 19h30 com a banda Good Vibes.",
  "No domingo (13), a programação chegou à Vila São João, na Praça da Igreja São José Operário. A comunidade se reuniu a partir das 18h para a missa, seguida pela visita do Papai Noel às 20h e pelo show de Ricardo Lima e Jeje às 20h30.",
  "⏳ Validade desta programação: o roteiro continua nos próximos dias por Pirataba, São Braz, São Jorge e José Bonifácio, somando-se às atividades da Praça XV de Novembro, no Centro (Prefeitura de Torres, 14/12/2026). Depois disso, considere encerrado e confira a atualização mais recente.",
  "A proposta, segundo a Prefeitura, nasceu de pedidos da própria população para descentralizar as festividades de fim de ano e levar lazer gratuito e cultura para perto das comunidades.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Prefeitura de Torres (14/12/2026)",
 "fonte_url": "https://torres.rs.gov.br/2026/12/14/aproximacao-com-a-comunidade-fim-de-semana-do-natal-de-torres-leva-papai-noel-e-shows-locais-a-tres-bairros/",
 "destaque": False, "secao": "grid", "ordem": 133,
 "img_alt": "Famílias reunidas à noite em praça de bairro com Papai Noel, crianças e músico com violão em pequeno palco, sob luzes de Natal",
 "cidades_keys": ["torres"],
 "label": "Cultura · Torres · 15/12, 00:00", "data_cat": "", "data_city": ""}

simulado = {"slug": "br101-simulado-acidente-produto-perigoso-criciuma-terca-15-km-389",
 "titulo": "BR-101 terá simulado de acidente com produto perigoso e múltiplas vítimas nesta terça (15), em Criciúma",
 "subtitulo": "Exercício da Motiva Costeira começa às 9h no km 389 da pista sentido Norte, perto do contorno da Quarta Linha, com carreta-tanque de etanol, ciclistas e vazamento simulado",
 "cidade": "Criciúma", "cidade_key": "criciuma",
 "categoria": "Trânsito", "categoria_key": "transito",
 "data": "2026-12-15", "hora": "00:00",
 "resumo": "Simulado de acidente com produto perigoso fecha o roteiro de emergência da BR-101 Sul nesta terça (15), às 9h, no km 389, em Criciúma"[:160],
 "imagem": "simulado-br101-criciuma-produto-perigoso-2026.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "⏳ Validade deste aviso: terça-feira, 15/12/2026, a partir das 9h, no km 389 da BR-101 Sul, em Criciúma (Motiva Costeira, via FETRANCESC). Depois disso, considere encerrado e confira a atualização mais recente.",
  "Quem passar pela BR-101 Sul nesta terça-feira (15) pode encontrar movimentação de equipes de emergência no km 389, em Criciúma. É o terceiro Simulado de Atendimento a Acidentes com Produto Perigoso e Múltiplas Vítimas, promovido pela Motiva Costeira a partir das 9h, na pista sentido Norte, próximo ao contorno do bairro Quarta Linha.",
  "O cenário montado para o treinamento simula um acidente grave em via marginal de pista simples: colisão traseira com uma carreta-tanque carregada de etanol, atropelamento de três ciclistas, capotamento de um automóvel, colisão secundária com outro veículo e vazamento do produto perigoso, com contenção, isolamento da área e atendimento às vítimas.",
  "Participam do exercício a Agência Nacional de Transportes Terrestres (ANTT), a Polícia Rodoviária Federal (PRF), a Defesa Civil de Santa Catarina, o Serviço Aeropolicial da Polícia Civil (SAER), o SAMU, o Corpo de Bombeiros Militar, a Polícia Científica, o Instituto do Meio Ambiente de Santa Catarina (IMA), o IBAMA, a Ambipar e a FAN Guinchos.",
  "Os simulados fazem parte do plano permanente de preparação da concessionária para ocorrências de grande porte e servem para testar, em ambiente controlado, a comunicação entre as equipes e os protocolos de resposta. Em caso de condições climáticas desfavoráveis, a atividade pode ser remarcada.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Motiva Costeira, via FETRANCESC. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "FETRANCESC, com informações da Motiva Costeira",
 "fonte_url": "https://fetrancesc.com.br/noticia/br-101-sul-em-criciuma-tera-simulado-de-atendimento-com-cenario-de-acidente-nesta-terca-feira/",
 "destaque": False, "secao": "grid", "ordem": 132,
 "img_alt": "Equipes de resgate de uniforme e capacete ao lado de carreta-tanque em via marginal de rodovia, com cones laranja, ambulância e ciclistas ao fundo",
 "cidades_keys": ["criciuma"],
 "label": "Trânsito · Criciúma · 15/12, 00:00", "data_cat": "", "data_city": ""}

novos = [torres, simulado]
slugs = {a["slug"] for a in artigos}
assert all(r["slug"] not in slugs for r in novos)
artigos = [alpha] + novos + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    assert not destino.exists(), destino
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

vozes = {torres["slug"]: "avocado_v2:vdc_5723_pt_br_2324b424",   # demais
         simulado["slug"]: "avocado_v2:melody"}                  # Trânsito
for r in novos:
    dur = tts((r["titulo"] + ". " + " ".join(r["corpo"])).replace("Maikon", "Máikon"),
              vozes[r["slug"]], BASE / "audios" / f"{r['slug']}.mp3")
    home[r["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r['slug']}.mp3"}
    html = gp.render_artigo(r, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{r['slug']}.mp3" in html
    (BASE / "noticias" / f"{r['slug']}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas brasil-e-mundo")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 00h")
