#!/usr/bin/env python3
"""Edição das 21h de 15/12/2026: atualizações dos itens 236 e 237 da coleta
das 20:21 nas matérias originais, sem duplicar e sem matéria nova (varredura
dos 17 municípios sem fato novo local nesta hora)."""
import importlib.util, json, subprocess, re
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 274, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def atualizar(slug, texto, fonte_extra):
    a = next(x for x in artigos if x["slug"] == slug)
    if not any("hr21:00" in p for p in a["corpo"]):
        a["corpo"] = a["corpo"][:-1] + [texto, a["corpo"][-1]]
        if fonte_extra not in a.get("fonte_nome", ""):
            a["fonte_nome"] = a.get("fonte_nome", "") + "; atualização: " + fonte_extra
    return a

ala = atualizar("alalunga-v-sobreviventes-relatam-jangada-improvisada-buscas-15",
 "Atualização — 15/12/2026 hr21:00: o pescador Joab Hamilton da Costa, de 44 anos, conhecido como Joab da Pesca, gravou nesta terça-feira (15), em Penha, um vídeo com apelo ao presidente Luiz Inácio Lula da Silva pelo envio de um navio da Marinha para auxiliar nas buscas pelos 15 tripulantes desaparecidos do pesqueiro Alalunga V, em apoio ao pedido das famílias por mergulhadores. No vídeo, ele sugere o Navio de Socorro Submarino Guillobel, que tem equipamentos para mergulhos em profundidades significativas, ressalvando não saber se a embarcação está apta para a operação, e pede que os espectadores marquem o presidente nas redes sociais para ampliar a visibilidade do pedido. Nesta terça, a Marinha do Brasil e a Força Aérea Brasileira chegaram ao sexto dia de buscas em alto-mar, enquanto os bombeiros do litoral gaúcho varrem as praias em busca de destroços, ainda sem confirmação sobre a presença de pescadores dentro da embarcação. O balanço segue inalterado: 25 pessoas a bordo, 10 resgatadas com vida, um morto e 15 desaparecidas. (Fonte: Olhar SC, 15/12/2026.)",
 "Olhar SC (15/12/2026)")

sim = atualizar("br101-simulado-acidente-produto-perigoso-criciuma-terca-15-km-389",
 "Atualização — 15/12/2026 hr21:00: o exercício simulado de acidente com múltiplas vítimas e vazamento de produto perigoso foi realizado na manhã desta terça-feira (15), no km 389 da BR-101 Sul, em Criciúma, sem interferência no fluxo da rodovia, segundo a Motiva Costeira. O cenário simulou a colisão entre dois carros e um caminhão com produto perigoso — substituído por água para fins didáticos —, o atropelamento de três ciclistas e o bloqueio total da pista, com cinco pessoas como vítimas, entre elas uma em óbito simulado por boneco, e apoio de helicóptero no atendimento. Participaram a Agência Nacional de Transportes Terrestres (ANTT), a Polícia Rodoviária Federal (PRF), a Defesa Civil de Santa Catarina, o Serviço Aeropolicial da Polícia Civil (SAER), o SAMU, a Polícia Científica, o Instituto do Meio Ambiente de Santa Catarina (IMA), o Corpo de Bombeiros Militar, o Ibama, a FAN Guinchos e a Ambipar. O gerente de operações da Motiva Costeira, Joelson Ferreira, destacou a sincronia entre as equipes como diferencial no salvamento de vidas, e a concessionária apresentou o kit TEA, de atendimento inclusivo a adultos e crianças com Transtorno do Espectro Autista. (Fonte: CâmaraLog, com assessoria da Motiva Costeira, 15/12/2026.)",
 "CâmaraLog, com assessoria da Motiva Costeira (15/12/2026)")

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
        print("tts", destino.name, x.stdout.strip()[:300], flush=True)
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:300]
        bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
    return dur

for a, voz, mp3 in [(ala, "avocado_v2:vdc_5723_pt_br_2324b424", f"{ala['slug']}-v9.mp3"),
                    (sim, "avocado_v2:melody", f"{sim['slug']}-v2.mp3")]:
    dur = tts((a["titulo"] + ". " + " ".join(a["corpo"])).replace("Maikon", "Máikon"),
              voz, BASE / "audios" / mp3)
    home[a["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{mp3}"}
    html = gp.render_artigo(a, artigos)
    html = html.replace(f"/audios/{a['slug']}.mp3", f"/audios/{mp3}")
    assert html.count('name="portal:audio"') == 1 and mp3 in html
    assert "hr21:00" in html
    (BASE / "noticias" / f"{a['slug']}.html").write_text(html, encoding="utf-8")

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
print("OK edicao 21h")
