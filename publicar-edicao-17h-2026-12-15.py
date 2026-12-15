#!/usr/bin/env python3
"""Edição das 17h de 15/12/2026: prisão com arma no Jardim Ultramar, Balneário
Gaivota (PMSC/19º BPM, fato de segunda 14, ainda não publicado); Natal da
Assistência Social de Passo de Torres (item 229 da coleta, XM News/Prefeitura);
atualização do Alalunga V (item 230, MTE investiga condições de trabalho),
preservando slug/data. Capas foto-realistas inéditas conferidas visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 268, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw_glob, destino_nome):
    src = sorted((BASE / "capas-raw-1700").glob(raw_glob))[0]
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 1200/800
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x,0,x+nw,h))
    else:
        nh = int(w/alvo); y = (h-nh)//2; im = im.crop((0,y,w,y+nh))
    im = im.resize((1200,800), Image.LANCZOS)
    destino = BASE / "images" / destino_nome
    
    if destino.exists(): print(destino.name,"ja existe"); return
    for q in (82,76,70,64,58,52,46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print(destino.name, destino.stat().st_size, "q", q, flush=True)

capa("media-generation-capa-1700-gaivota-arma-*.webp",
     "pm-prende-homem-arma-jardim-ultramar-gaivota-20261215.webp")
capa("media-generation-capa-1700-passo-natal-*.webp",
     "passo-de-torres-assistencia-social-natal-20261215.webp")

def base(slug, titulo, subtitulo, cidade, cidade_key, categoria, categoria_key,
         imagem, ordem, alt, fonte_nome, fonte_url):
    return {"slug": slug, "titulo": titulo, "subtitulo": subtitulo,
     "cidade": cidade, "cidade_key": cidade_key,
     "categoria": categoria, "categoria_key": categoria_key,
     "data": "2026-12-15", "hora": "17:00",
     "resumo": subtitulo[:160],
     "imagem": imagem, "img_w": 1200, "img_h": 800,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "fonte_nome": fonte_nome, "fonte_url": fonte_url,
     "destaque": False, "secao": "grid", "ordem": ordem,
     "img_alt": alt, "cidades_keys": [cidade_key],
     "label": f"{categoria} · {cidade} · 15/12, 17:00", "data_cat": "", "data_city": ""}

gaivota = base("pm-prende-homem-21-anos-revolver-numero-suprimido-jardim-ultramar-gaivota",
 "Polícia Militar prende homem de 21 anos com revólver de numeração suprimida no Jardim Ultramar, em Balneário Gaivota",
 "Arma calibre .32 e uma munição estavam numa mochila no banco traseiro de um VW Gol abordado na rua Maranhão, na tarde de segunda-feira (14); suspeito foi levado à Delegacia de Araranguá",
 "Balneário Gaivota", "gaivota", "Polícia", "policia",
 "pm-prende-homem-arma-jardim-ultramar-gaivota-20261215.webp", 148,
 "Policial militar revistando mochila no banco traseiro de carro cinza abordado em rua residencial, com viatura atrás",
 "Polícia Militar de Santa Catarina — 19º BPM",
 "https://pm.sc.gov.br/19bpm/noticias/pmsc-prende-homem-por-porte-ilegal-de-arma-de-fogo-em-balneario-gaivota")
gaivota["corpo"] = [
 "Um homem de 21 anos foi preso na tarde de segunda-feira (14) por porte ilegal de arma de fogo no bairro Jardim Ultramar, em Balneário Gaivota. A prisão foi feita pela Polícia Militar de Santa Catarina, por meio da 2ª Companhia do 19º Batalhão de Polícia Militar, que apreendeu um revólver com a numeração suprimida.",
 "Por volta das 15h, durante patrulhamento ostensivo pela rua Maranhão, os policiais visualizaram um VW Gol cujo condutor, ao perceber a presença da viatura, acelerou o veículo, aparentemente na tentativa de despistar a guarnição. Diante da atitude suspeita, a equipe abordou o automóvel, ocupado por três homens.",
 "Na busca veicular, os policiais encontraram, dentro de uma mochila sobre o banco traseiro, um revólver calibre .32 e uma munição. Ao verificar o armamento, constataram que a arma não possuía numeração de série visível e que também não era possível identificar a marca.",
 "O homem de 21 anos, identificado como proprietário da arma de fogo, recebeu voz de prisão e foi encaminhado à Delegacia de Polícia Civil de Araranguá, juntamente com o material apreendido, para os procedimentos legais cabíveis.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar de Santa Catarina. Narração: repórter do Portal LivreSom."]

passo = base("assistencia-social-passo-de-torres-celebra-natal-encerra-atividades-2026",
 "Assistência Social de Passo de Torres celebra o Natal e encerra as atividades de 2026 com famílias atendidas",
 "Celebração no sábado (12), no Salão da Terceira Idade, reuniu crianças, adolescentes e famílias do SCFV e do PAIF, com brincadeiras, pintura facial, almoço e Papai Noel",
 "Passo de Torres", "passo-de-torres", "Cidades", "cidades",
 "passo-de-torres-assistencia-social-natal-20261215.webp", 147,
 "Papai Noel abraçando crianças com pintura facial em salão comunitário decorado para o Natal, com famílias em mesas de almoço",
 "XM News, com informações da Prefeitura de Passo de Torres",
 "https://xmnews.com.br/assistencia-social-de-passo-de-torres-celebra-natal-e-encerra-acoes-de-2026/")
passo["corpo"] = [
 "A Secretaria Municipal de Assistência Social e Habitação de Passo de Torres encerrou as atividades de 2026 com uma celebração de Natal que reuniu crianças, adolescentes e famílias atendidas pelos serviços socioassistenciais do município. O evento ocorreu no sábado (12), no Salão da Terceira Idade, com destaque para os participantes do Serviço de Convivência e Fortalecimento de Vínculos, o SCFV, e do Serviço de Proteção e Atendimento Integral à Família, o PAIF.",
 "A programação incluiu brincadeiras, pintura facial — a cargo de Maria Priscila e Josi Apolinário —, almoço e momentos de convivência, além da presença do Papai Noel, que encantou as crianças. Além de celebrar o Natal, a iniciativa evidenciou a relevância dos espaços de convivência promovidos pela Assistência Social, que aproximam as famílias, fortalecem os laços comunitários e estimulam o sentimento de pertencimento.",
 "“Hoje é um daqueles dias em que conseguimos enxergar, em cada sorriso, em cada abraço e na alegria das nossas crianças, o verdadeiro sentido de tudo aquilo que fazemos diariamente. A Assistência Social é sobre pessoas, histórias, famílias e vínculos. Nosso compromisso é continuar oferecendo um atendimento humano, acolhedor e comprometido com quem precisa”, destacou a secretária municipal de Assistência Social e Habitação, Elizandra da Silva Martins.",
 "O prefeito Valmir Augusto Rodrigues também enfatizou a importância das ações de proteção social e do acompanhamento das famílias do município. “Cuidar das pessoas também significa estar presente, oferecer oportunidades e garantir que as famílias encontrem apoio quando precisam. Quero agradecer aos profissionais pelo empenho durante todo o ano e às famílias pela confiança nos serviços do município”, afirmou.",
 "Durante todo o ano, a secretaria desenvolve ações por meio do Centro de Referência de Assistência Social, o CRAS, do PAIF e do SCFV, com acompanhamento, orientações e atividades coletivas voltadas à prevenção de situações de vulnerabilidade, ao fortalecimento da autonomia e à garantia de direitos. O encerramento também foi uma oportunidade de agradecer aos servidores, profissionais, parceiros e famílias que participaram das ações em 2026.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Passo de Torres. Narração: repórter do Portal LivreSom."]

novas = [gaivota, passo]
slugs = {a["slug"] for a in artigos}
assert not any(n["slug"] in slugs for n in novas)

# Atualização Alalunga V (item 230), sem duplicar: preserva slug/data/ordem
alalunga = next(a for a in artigos if a["slug"] == "alalunga-v-sobreviventes-relatam-jangada-improvisada-buscas-15")
assert "15/12/2026 hr17:00" not in " ".join(alalunga["corpo"])
atualizacao = ("Atualização — 15/12/2026 hr17:00: o Ministério do Trabalho e Emprego investiga as condições de trabalho a bordo do pesqueiro Alalunga V. "
 "A Auditoria-Fiscal do Trabalho começou a apuração na sexta-feira (11), de forma independente e paralela às investigações da Marinha do Brasil e da Polícia Federal, "
 "tratando o naufrágio como acidente de trabalho, já que ocorreu durante o exercício da atividade profissional dos pescadores. Os auditores vão verificar o registro e a formalização "
 "dos vínculos, a jornada e os períodos de descanso, a qualificação e o treinamento da tripulação para emergências, o planejamento das viagens diante da previsão de mau tempo, "
 "os meios de comunicação de emergência e as medidas de prevenção, segurança e salvamento, com referência à Norma Regulamentadora nº 30, a NR-30, que estabelece regras de "
 "segurança e saúde no trabalho aquaviário. O auditor fiscal Otávio Kolowski Rodrigues, coordenador regional do Projeto de Análise de Acidentes e Doenças do Trabalho, "
 "destacou o caráter preventivo da investigação, que busca identificar possíveis falhas nas medidas de prevenção adotadas pelo empregador. "
 "Nesta terça-feira (15), a Secretaria de Estado da Saúde de Santa Catarina informou o início da transferência dos pescadores catarinenses atendidos no Hospital de Tramandaí, "
 "no Rio Grande do Sul, e as buscas pelos 15 desaparecidos continuam, no sexto dia. O balanço segue inalterado: 25 pessoas a bordo, 10 resgatadas com vida, um morto e 15 desaparecidas. "
 "(Fonte: g1, 15/12/2026.)")
alalunga["corpo"] = alalunga["corpo"][:-1] + [atualizacao, alalunga["corpo"][-1]]
if "Ministério do Trabalho" not in alalunga["fonte_nome"]:
    alalunga["fonte_nome"] += "; atualização: Ministério do Trabalho e Emprego, via g1 (15/12/2026)"

artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    
    if destino.exists(): print(destino.name,"ja existe"); return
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

VOZ_POLICIA = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong
for n in novas:
    dur = tts((n["titulo"] + ". " + " ".join(n["corpo"])).replace("Maikon", "Máikon"),
              VOZ_POLICIA, BASE / "audios" / f"{n['slug']}.mp3")
    home[n["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{n['slug']}.mp3"}
    html = gp.render_artigo(n, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{n['slug']}.mp3" in html
    (BASE / "noticias" / f"{n['slug']}.html").write_text(html, encoding="utf-8")

# Áudio regravado da atualização (-v7, nunca sobrescrever publicado)
dur = tts((alalunga["titulo"] + ". " + " ".join(alalunga["corpo"])).replace("Maikon", "Máikon"),
          VOZ_POLICIA, BASE / "audios" / f"{alalunga['slug']}-v7.mp3")
home[alalunga["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{alalunga['slug']}-v7.mp3"}
html = gp.render_artigo(alalunga, artigos)
html = html.replace(f"/audios/{alalunga['slug']}.mp3", f"/audios/{alalunga['slug']}-v7.mp3")
assert html.count('name="portal:audio"') == 1 and "-v7.mp3" in html
(BASE / "noticias" / f"{alalunga['slug']}.html").write_text(html, encoding="utf-8")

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
print("OK edicao 17h")
