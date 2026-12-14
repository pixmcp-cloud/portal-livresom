#!/usr/bin/env python3
"""Edição 15h 14/12/2026: Jacinto Machado abre 4 processos seletivos,
94 vagas temporárias + cadastro reserva, inscrições 14–27/12 (editais
01–04/2026, Legalle; PCI Concursos 14/12 13:37)."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 237, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def processar(raw, img_nome):
    im = Image.open(raw).convert("RGB")
    w, h = im.size; alvo = 3/2
    if w/h > alvo:
        nw = int(h*alvo); im = im.crop(((w-nw)//2, 0, (w-nw)//2+nw, h))
    else:
        nh = int(w/alvo); im = im.crop((0, (h-nh)//2, w, (h-nh)//2+nh))
    im = im.resize((1200, 800))
    for q in (82, 76, 70, 64, 58, 52):
        im.save(BASE / "images" / img_nome, "WEBP", quality=q)
        if (BASE / "images" / img_nome).stat().st_size <= 120_000: break
    print("imagem", img_nome, (BASE / "images" / img_nome).stat().st_size, "q", q, flush=True)

processar(BASE/"images/media-generation-raw-jacinto-seletivo-15h-0-714b29a3-4ede-4593-8f54-068662052f12.webp",
          "jacinto-machado-processo-seletivo-94-vagas.webp")

r = {"slug": "jacinto-machado-processo-seletivo-94-vagas-inscricoes-27-dezembro",
 "titulo": "Jacinto Machado abre quatro processos seletivos com 94 vagas temporárias; inscrições vão até 27 de dezembro",
 "subtitulo": "Editais nº 01 a 04/2026 abrangem Educação, Saúde, Administração, SAMAE, Obras e Agricultura, com vencimentos de R$ 1.818,41 a R$ 16.707,51 e provas previstas para 9 de janeiro",
 "cidade": "Jacinto Machado", "cidade_key": "jacinto-machado",
 "categoria": "Cidade", "categoria_key": "cidade",
 "data": "2026-12-14", "hora": "15:00",
 "resumo": "Editais nº 01 a 04/2026 abrangem Educação, Saúde, Administração, SAMAE, Obras e Agricultura, com vencimentos de R$ 1.818,41 a R$ 16.707,51"[:160],
 "imagem": "jacinto-machado-processo-seletivo-94-vagas.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "⏳ Validade deste aviso: inscrições de segunda-feira, 14/12/2026, até as 18h de domingo, 27/12/2026 (editais nº 01, 02, 03 e 04/2026 do Município de Jacinto Machado). Depois disso, considere encerrado e confira a atualização mais recente.",
  "O Município de Jacinto Machado abriu quatro processos seletivos para preencher 94 vagas temporárias e formar cadastro reserva. As oportunidades contemplam cargos sem exigência de escolaridade e cargos que exigem ensino fundamental, médio, técnico ou superior, com jornadas de 10, 30 ou até 40 horas semanais, conforme o cargo, e vencimentos básicos de R$ 1.818,41 a R$ 16.707,51.",
  "O edital nº 01/2026, da Educação, Cultura e Esporte, reúne 15 vagas, entre elas monitor, motorista de transporte escolar, servente e professores de anos iniciais, educação infantil, artes, educação física, geografia, história, informática, língua espanhola, língua inglesa, língua portuguesa, matemática e projetos e oficineiros. O edital nº 02/2026, da Saúde, soma 31 vagas, a maior parte para agentes comunitários da saúde e da família das equipes ESF 01, ESF 02 e ESF 03, além de agente de combate a endemias, enfermeiro, médico e técnico de enfermagem da saúde da família.",
  "O edital nº 03/2026, de Administração, Saúde e do Serviço Autônomo de Água e Esgoto (SAMAE), é o maior, com 46 vagas para funções como agentes de controle interno, defesa civil, recursos humanos, regulação e TI, assistente social, auditores fiscais, auxiliares administrativos, eletricista, encanador, enfermeiro, farmacêutico, fisioterapeuta, médicos de várias especialidades, motoristas, nutricionista, odontólogo, pedreiro, psicólogo, técnico de enfermagem e vigia. Já o edital nº 04/2026, de Obras e Agricultura, oferece duas vagas, para operador de máquinas e implementos agrícolas e operador de máquinas pesadas.",
  "As inscrições para os quatro editais são feitas exclusivamente pelo site da Legalle Concursos, de 14 a 27 de dezembro de 2026, até as 18h do último dia, no horário de Brasília. A taxa é de R$ 80,00 para os cargos de níveis fundamental, médio e técnico e de R$ 100,00 para os de nível superior, com pagamento até 28 de dezembro. Candidatos de família de baixa renda e doadores de medula óssea podem solicitar isenção nos dias 14 e 15 de dezembro, mediante comprovação.",
  "Os editais nº 01, 02 e 03 preveem prova teórico-objetiva, eliminatória e classificatória, com aplicação prevista para 9 de janeiro de 2027; no edital nº 01 também haverá prova de títulos para fonoaudiólogo educacional, orientador educacional, professores e psicólogo educacional. O edital nº 04 prevê apenas prova prática, também prevista para 9 de janeiro. As provas serão aplicadas em Jacinto Machado, com possibilidade de realização em cidades próximas se necessário, e os locais serão divulgados nas convocações.",
  "As contratações serão temporárias, conforme a Lei Municipal nº 1.007/2025. Cada processo seletivo terá validade de dois anos, contados da publicação da homologação do resultado final, prazo que poderá ser prorrogado uma única vez por igual período, a critério da administração municipal.",
  "Por Maikon Cristian — Portal LivreSom, com informações do PCI Concursos, a partir dos editais nº 01 a 04/2026 do Município de Jacinto Machado. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "PCI Concursos (14/12/2026), a partir dos editais nº 01, 02, 03 e 04/2026 do Município de Jacinto Machado",
 "fonte_url": "https://www.pciconcursos.com.br/noticias/municipio-de-jacinto-machado-sc-abre-4-processos-seletivos-com-94-vagas-e-salarios-de-ate-16-mil",
 "destaque": False, "secao": "grid", "ordem": 116,
 "img_alt": "Candidatos adultos fazendo prova escrita em sala de aula de escola pública, com fiscal ao fundo",
 "cidades_keys": ["jacinto-machado"],
 "label": "Cidade · Jacinto Machado · 14/12, 15:00", "data_cat": "", "data_city": ""}

assert r["slug"] not in {a["slug"] for a in artigos}
artigos = [alpha, r] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=600)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300])
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
    return dur

dur = tts((r["titulo"] + ". " + " ".join(r["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723_pt_br_2324b424", BASE / "audios" / f"{r['slug']}.mp3")
home[r["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r['slug']}.mp3"}
html = gp.render_artigo(r, artigos)
assert html.count('name="portal:audio"') == 1 and f"{r['slug']}.mp3" in html
(BASE / "noticias" / f"{r['slug']}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 15h")
