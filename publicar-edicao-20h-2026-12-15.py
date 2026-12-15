#!/usr/bin/env python3
"""Edição das 20h de 15/12/2026: item 235 da coleta das 19:21 (Torres, pesquisa
Fecomércio-RS, conferida na Redação RS) + atualização do item 234 (Alalunga V,
g1) na matéria original, sem duplicar. Capa foto-realista inédita conferida."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 273, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

# capa
src = sorted((BASE / "capas-raw-2000").glob("media-generation-foto-jornal*.webp"))[0]
im = Image.open(src).convert("RGB").resize((1200, 800), Image.LANCZOS)
destino = BASE / "images" / "torres-praia-mais-procurada-verao-pesquisa-fecomercio-20261215.webp"
if not destino.exists():
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print(destino.name, destino.stat().st_size, "q", q, flush=True)

torres = {"slug": "torres-praia-gaucha-mais-procurada-verao-pesquisa-fecomercio-rs",
 "titulo": "Torres é a praia gaúcha mais procurada para o verão, aponta pesquisa da Fecomércio-RS",
 "subtitulo": "Pesquisa de Férias 2027 mostra Torres na liderança das citações, com 23,3%, à frente de Tramandaí e Capão da Canoa; litoral catarinense aparece com 34,5% das intenções",
 "cidade": "Torres", "cidade_key": "torres",
 "categoria": "Economia", "categoria_key": "economia",
 "data": "2026-12-15", "hora": "20:00",
 "imagem": destino.name, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "fonte_nome": "Redação RS, com dados da Fecomércio-RS",
 "fonte_url": "https://redacaors.com.br/litoral-rs-preferencia-turistas/",
 "destaque": False, "secao": "grid", "ordem": 152,
 "img_alt": "Praia Grande de Torres em manhã de verão, com guarda-sóis coloridos, veranistas, calçadão e as falésias de basalto ao fundo",
 "cidades_keys": ["torres"],
 "label": "Economia · Torres · 15/12, 20:00", "data_cat": "", "data_city": ""}
torres["resumo"] = torres["subtitulo"][:160]
torres["corpo"] = [
 "Torres é a praia gaúcha mais procurada para o verão 2026/2027, segundo a Pesquisa de Férias 2027 da Fecomércio-RS, divulgada nesta terça-feira (15). O município lidera as citações entre os destinos do litoral do Rio Grande do Sul, com 23,3% das menções, à frente de Tramandaí, com 21,4%, e de Capão da Canoa, com 15,7%.",
 "De acordo com o levantamento, 53,2% dos gaúchos que planejam viajar no verão pretendem visitar destinos do próprio Rio Grande do Sul — 41,3% no litoral, 8,3% em cidades do interior e 3,6% em Porto Alegre. O litoral catarinense aparece na sequência, com 34,5% das intenções, mostrando a concorrência entre os dois estados na preferência dos turistas. As viagens devem se concentrar na primeira quinzena de janeiro, período citado por 37,9% dos entrevistados que viajarão.",
 "A familiaridade com os destinos também pesa na escolha: entre os entrevistados que viajaram no verão anterior, 55,8% pretendem repetir o destino principal. Para a Fecomércio-RS, o resultado indica a força da preferência por locais já conhecidos e aponta oportunidades para os municípios turísticos ampliarem a capacidade de atrair novos visitantes.",
 "Entre as melhorias consideradas prioritárias para as cidades turísticas estão a infraestrutura de praias e calçadões, mencionada por 18,4% dos entrevistados, o melhor atendimento no comércio e nos serviços, com 13,8%, e a limpeza e a conservação dos espaços públicos, com 13,5%. A principal reclamação de quem consome no litoral é a formação de filas e a lotação dos estabelecimentos, apontada por 50,5%, seguida pelos preços elevados, com 20,8%.",
 "A Pesquisa de Férias 2027 da Fecomércio-RS foi realizada entre 30 de outubro e 14 de novembro de 2026 e ouviu 620 pessoas nas principais cidades das oito regiões geográficas intermediárias do Rio Grande do Sul. Desse total, 385 entrevistados, ou 62,1%, manifestaram intenção de viajar no verão 2026/2027.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Redação RS e dados da Fecomércio-RS. Narração: repórter do Portal LivreSom."]

assert torres["slug"] not in {a["slug"] for a in artigos}
artigos = [alpha, torres] + artigos[1:]

# Atualização Alalunga V (item 234) na matéria original
ala = next(a for a in artigos if a["slug"] == "alalunga-v-sobreviventes-relatam-jangada-improvisada-buscas-15")
atualizacao = ("Atualização — 15/12/2026 hr20:00: os dois últimos sobreviventes do naufrágio do pesqueiro Alalunga V que permaneciam internados no Rio Grande do Sul foram transferidos para Santa Catarina nesta terça-feira (15), concluindo a transferência dos pescadores catarinenses atendidos no Hospital de Tramandaí, no Litoral Norte gaúcho. Com a saída dos dois pacientes, nenhum dos pescadores resgatados permanece internado no Rio Grande do Sul; na segunda-feira (14), outro sobrevivente já havia sido encaminhado a uma unidade hospitalar catarinense, onde continuava internado. Segundo o diretor-geral do Hospital de Tramandaí, César Santos, a transferência para hospitais mais próximos de casa era um pedido dos próprios sobreviventes, que desejavam ficar perto dos familiares. O balanço segue inalterado: o Alalunga V saiu de Itajaí em 12 de novembro com 25 tripulantes e naufragou na quarta-feira (9), a cerca de 74 quilômetros da costa gaúcha; dez foram resgatados com vida, o mestre morreu no hospital no sábado (12) e 15 seguem desaparecidos, com buscas da Marinha do Brasil e da Força Aérea Brasileira em alto-mar e monitoramento da costa pelos bombeiros no sexto dia de operação. (Fonte: g1, 15/12/2026.)")
if not any("hr20:00" in p and "últimos sobreviventes" in p for p in ala["corpo"]):
    ala["corpo"] = ala["corpo"][:-1] + [atualizacao, ala["corpo"][-1]]
    if "g1 (15/12/2026)" not in ala.get("fonte_nome", ""):
        ala["fonte_nome"] = ala.get("fonte_nome", "") + "; atualização: g1 (15/12/2026)"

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

VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (Economia/Polícia)
dur = tts((torres["titulo"] + ". " + " ".join(torres["corpo"])).replace("Maikon", "Máikon"),
          VOZ, BASE / "audios" / f"{torres['slug']}.mp3")
home[torres["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{torres['slug']}.mp3"}
html = gp.render_artigo(torres, artigos)
assert html.count('name="portal:audio"') == 1 and f"{torres['slug']}.mp3" in html
(BASE / "noticias" / f"{torres['slug']}.html").write_text(html, encoding="utf-8")

# Áudio da atualização: -v8 com o texto completo atualizado
ala_mp3 = f"{ala['slug']}-v8.mp3"
dur = tts((ala["titulo"] + ". " + " ".join(ala["corpo"])).replace("Maikon", "Máikon"),
          VOZ, BASE / "audios" / ala_mp3)
home[ala["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{ala_mp3}"}
html = gp.render_artigo(ala, artigos)
# render_artigo aponta para <slug>.mp3; corrigir para a versão atualizada
html = html.replace(f"/audios/{ala['slug']}.mp3", f"/audios/{ala_mp3}")
assert html.count('name="portal:audio"') == 1 and ala_mp3 in html
(BASE / "noticias" / f"{ala['slug']}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 20h")
