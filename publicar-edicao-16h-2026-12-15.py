#!/usr/bin/env python3
"""Edição das 16h de 15/12/2026: 3 balanços 2026 de Sombrio (itens 226, 227 e
228 da coleta) — Saúde, Detrasom e Esporte, conferidos na Prefeitura de
Sombrio. Capas foto-realistas inéditas conferidas visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 265, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw_glob, destino_nome):
    src = sorted((BASE / "capas-raw-1600").glob(raw_glob))[0]
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 1200/800
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x,0,x+nw,h))
    else:
        nh = int(w/alvo); y = (h-nh)//2; im = im.crop((0,y,w,y+nh))
    im = im.resize((1200,800), Image.LANCZOS)
    destino = BASE / "images" / destino_nome
    assert not destino.exists(), destino
    for q in (82,76,70,64,58,52,46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print(destino.name, destino.stat().st_size, "q", q, flush=True)

capa("media-generation-capa-1600-sombrio-saude-*.webp",
     "saude-sombrio-balanco-2026-consultas-exames-20261215.webp")
capa("media-generation-capa-1600-sombrio-detrasom-*.webp",
     "detrasom-sombrio-faixas-pedestres-placas-20261215.webp")
capa("media-generation-capa-1600-sombrio-esporte-*.webp",
     "esporte-sombrio-balanco-2026-modalidades-20261215.webp")

def base(slug, titulo, subtitulo, categoria, categoria_key, imagem, ordem, alt):
    return {"slug": slug, "titulo": titulo, "subtitulo": subtitulo,
     "cidade": "Sombrio", "cidade_key": "sombrio",
     "categoria": categoria, "categoria_key": categoria_key,
     "data": "2026-12-15", "hora": "16:00",
     "resumo": titulo[:160],
     "imagem": imagem, "img_w": 1200, "img_h": 800,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "fonte_nome": "Prefeitura de Sombrio",
     "destaque": False, "secao": "grid", "ordem": ordem,
     "img_alt": alt, "cidades_keys": ["sombrio"],
     "label": f"{categoria} · Sombrio · 15/12, 16:00", "data_cat": "", "data_city": ""}

saude = base("saude-sombrio-92-mil-consultas-171-mil-exames-balanco-2026",
 "Saúde de Sombrio registra mais de 92 mil consultas e 171 mil exames laboratoriais em 2026",
 "Balanço da Secretaria Municipal de Saúde, com indicadores até 8 de dezembro, traz ainda 1.561 teleconsultas desde outubro e 100.396 dispensações na Farmácia Municipal",
 "Saúde", "saude", "saude-sombrio-balanco-2026-consultas-exames-20261215.webp", 146,
 "Profissional de saúde de jaleco atendendo paciente idosa em unidade básica, com prateleiras de medicamentos ao fundo")
saude["corpo"] = [
 "A Secretaria Municipal de Saúde de Sombrio apresentou nesta terça-feira (15) o balanço dos serviços prestados à população em 2026. Até 8 de dezembro, foram contabilizadas 92.115 consultas médicas, odontológicas e multiprofissionais, 120.947 procedimentos e 169.513 registros de visitas e assistência domiciliar.",
 "Na área de diagnóstico, a rede realizou 171.623 exames laboratoriais e 15.379 exames de imagem, incluindo radiografias, ultrassonografias, tomografias e ressonâncias magnéticas. Também foram registradas 21.769 consultas e sessões de fisioterapia, 958 atendimentos de fonoaudiologia e 808 próteses dentárias.",
 "Uma das novidades do ano foi a implantação da telemedicina, em outubro, que já soma 1.561 teleconsultas. A Farmácia Municipal registrou 100.396 dispensações de medicamentos, e o SAMU realizou 1.918 atendimentos no período.",
 "O CAPS e as equipes multiprofissionais contabilizaram 18.943 atendimentos e atividades terapêuticas. O programa de acompanhamento de pacientes com fibromialgia contemplou 204 pessoas, e as atividades educativas e coletivas registraram 8.097 participações.",
 "Na vigilância em saúde, foram 13.729 ações de combate à dengue. O acompanhamento dos beneficiários do Bolsa Família alcançou 93,99% de cobertura no primeiro semestre. Além dos atendimentos, a secretaria investiu na aquisição de um veículo, equipamentos médicos e odontológicos, computadores, mobiliário e aparelhos de ar-condicionado, além da manutenção e reforma dos estabelecimentos de saúde.",
 "“Esses indicadores representam parte do trabalho diário das nossas equipes. São profissionais que atuam desde a prevenção até o tratamento e a reabilitação, num trabalho coletivo voltado ao fortalecimento da saúde pública e à qualidade da assistência oferecida à população de Sombrio”, destacou o secretário municipal de Saúde, Rafael dos Santos Silva.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Sombrio. Narração: repórter do Portal LivreSom."]
saude["fonte_url"] = "https://www.sombrio.sc.gov.br/2026/12/15/balanco-2026-saude-de-sombrio-registra-mais-de-92-mil-consultas-e-171-mil-exames-laboratoriais/"

detrasom = base("detrasom-sombrio-48-mil-metros-faixas-pedestres-400-placas-2026",
 "Detrasom revitaliza 4,8 mil metros quadrados de faixas de pedestres e moderniza a gestão do trânsito em Sombrio",
 "Balanço de 2026 do departamento traz ainda cerca de 400 placas implantadas ou substituídas e sistema informatizado de ordens de serviço desde setembro",
 "Trânsito", "transito", "detrasom-sombrio-faixas-pedestres-placas-20261215.webp", 145,
 "Trabalhador municipal pintando faixa de pedestres branca em rua de cidade pequena, com cones laranja e placas de sinalização")
detrasom["corpo"] = [
 "O Departamento Municipal de Trânsito de Sombrio, o Detrasom, apresentou nesta terça-feira (15) o balanço das ações de segurança viária e mobilidade urbana realizadas ao longo de 2026. Entre os principais resultados estão aproximadamente 4,8 mil metros quadrados de pintura e revitalização de faixas de pedestres e a implantação e substituição de cerca de 400 placas de sinalização em diferentes regiões do município.",
 "Os serviços contemplaram ainda a pintura de lombadas, meios-fios, rotatórias e cruzamentos, a adequação da sinalização das vagas destinadas a idosos e pessoas com deficiência, a atualização das placas de identificação de ruas e avenidas e a aplicação de sinalização com plástico a frio.",
 "O departamento também atua na organização do trânsito durante eventos culturais, religiosos e cívicos, incluindo os preparativos para o desfile de 7 de Setembro. Durante as eleições de 2026, realizou uma operação especial nas proximidades de seis escolas e do Cartório Eleitoral, para a segurança e a organização do fluxo de veículos e pedestres.",
 "O Detrasom presta ainda apoio operacional a todas as corridas de rua realizadas no município, com planejamento de trajetos, sinalização temporária, fechamento de vias e definição de rotas alternativas. Outra frente do ano foi a fiscalização de veículos, máquinas e carcaças abandonados em vias públicas, voltada à recuperação dos espaços urbanos.",
 "Na modernização da gestão, desde setembro o departamento utiliza um sistema informatizado que permite o registro dos serviços por protocolo, o acompanhamento das ordens de serviço, o controle das demandas concluídas e pendentes, o registro fotográfico, o georreferenciamento das intervenções e a emissão de relatórios gerenciais — ferramenta que, segundo a Prefeitura, contribui para a organização das demandas, o planejamento das intervenções e a transparência na execução dos serviços públicos.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Sombrio. Narração: repórter do Portal LivreSom."]
detrasom["fonte_url"] = "https://www.sombrio.sc.gov.br/2026/12/15/balanco-2026-detrasom-revitaliza-48-mil-m%c2%b2-de-faixas-de-pedestres-e-moderniza-a-gestao-do-transito-em-sombrio/"

esporte = base("esporte-sombrio-33-mil-participacoes-18-modalidades-balanco-2026",
 "Esporte de Sombrio soma mais de 3,3 mil participações em eventos e 18 modalidades em 2026",
 "Balanço do Departamento Municipal de Esportes traz os grandes eventos do ano, o Campeonato Municipal de Futebol Amador com 32 equipes e as competições educacionais",
 "Esporte", "esporte", "esporte-sombrio-balanco-2026-modalidades-20261215.webp", 144,
 "Crianças e adolescentes treinando futsal e vôlei em ginásio poliesportivo municipal, orientados por treinador")
esporte["corpo"] = [
 "Com mais de 3,3 mil participações em eventos esportivos, 18 modalidades ofertadas pelo Projeto Futuro do Esporte e mais de 20 competições educacionais realizadas, o Departamento Municipal de Esportes de Sombrio, o DME, vinculado à Secretaria Municipal de Educação, Cultura e Esportes, apresentou nesta terça-feira (15) o balanço de 2026, com ações voltadas à formação de atletas, ao incentivo à atividade física e à integração da comunidade.",
 "De acordo com Fábio Rocha, gerente do DME, ao longo do ano foram promovidos e apoiados grandes eventos esportivos, como o Obstacle Race, com 950 atletas; o Sombrio por Elas, com 900 participantes; o Pé na Estrada, com 550; a Night Run, com 500; o Pedala Sombrio, com 350; e o Desafio Santo Antônio de Ciclismo, com 100.",
 "O Campeonato Municipal de Futebol Amador, uma das principais competições do calendário esportivo do município, reuniu 32 equipes distribuídas em três divisões, valorizando os clubes, os atletas e a tradição do futebol amador sombriense.",
 "No esporte educacional, foram realizadas mais de 20 competições, incluindo os Jogos Escolares de Sombrio, nas categorias Sub-14 e Sub-17, e as Olimpíadas Municipais de Sombrio, voltadas aos estudantes da categoria Sub-11.",
 "Pelo Projeto Futuro do Esporte, o município ofertou 18 modalidades, com escolinha e rendimento: voleibol, futsal, futebol, handebol, basquete, badminton, vôlei de praia, futevôlei, xadrez, tênis de mesa, atletismo, taekwondo, judô, skate, jiu-jitsu, tênis de quadra, beach tennis e beach soccer, com oportunidades de iniciação esportiva e desenvolvimento de habilidades para crianças e adolescentes.",
 "Sombrio também esteve presente em competições regionais e estaduais, com atletas de diferentes faixas etárias: participou de competições da LAVM e da LUD, dos Joguinhos Abertos de Santa Catarina, com cinco modalidades, da Olimpíada Estudantil Catarinense, com quatro, e dos Jogos Escolares do Vale de Araranguá, o JERVA, com 11 modalidades.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Sombrio. Narração: repórter do Portal LivreSom."]
esporte["fonte_url"] = "https://www.sombrio.sc.gov.br/2026/12/15/balanco-2026-esporte-movimenta-sombrio-com-competicoes-eventos-e-formacao-de-atletas/"

novas = [saude, detrasom, esporte]
slugs = {a["slug"] for a in artigos}
assert not any(n["slug"] in slugs for n in novas)
artigos = [alpha] + novas + artigos[1:]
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

vozes = {saude["slug"]: "avocado_v2:qvd_03311",        # Saúde: Peculiar Root
         detrasom["slug"]: "avocado_v2:melody",        # Trânsito: Dynamic Sparkler
         esporte["slug"]: "avocado_v2:vdc_13210_pt_br"}  # Esporte: Bantering Waterfall
for n in novas:
    dur = tts((n["titulo"] + ". " + " ".join(n["corpo"])).replace("Maikon", "Máikon"),
              vozes[n["slug"]], BASE / "audios" / f"{n['slug']}.mp3")
    home[n["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{n['slug']}.mp3"}
    html = gp.render_artigo(n, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{n['slug']}.mp3" in html
    (BASE / "noticias" / f"{n['slug']}.html").write_text(html, encoding="utf-8")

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
print("OK edicao 16h")
