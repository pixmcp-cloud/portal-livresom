#!/usr/bin/env python3
"""Atualização com desfecho: diplomação dos 64 eleitos de SC (18/12/2026).
Mesma URL da matéria de agenda das 11:40. Fatos confirmados: Globo 18/12
(TRE-SC realizou a cerimônia nesta sexta, diplomou governador, vice,
senadores, 40 estaduais e 16 federais; posse 06/01 e 01/02/2027),
Governo SC/TRE-SC (solenidade 17h no CIC). Sem falas/incidentes inventados.
Trabalha sobre cópias da main em /tmp/diplo-stage para não sobrescrever
trabalho simultâneo local; push com trava de SHA da main."""
import html as H, importlib.util, json, subprocess, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
STAGE = Path("/tmp/diplo-stage")
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

SLUG = "ze-milton-tiago-zilli-diplomacao-64-eleitos-sc-florianopolis"
VOZ = "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"  # Irked Stewpot (Política)
HORA = "19:55"

dados = json.loads((STAGE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
artigo = next(d for d in dados if d["slug"] == SLUG)
titulo_antigo = artigo["titulo"]

artigo["titulo"] = ("Zé Milton e Tiago Zilli diplomados em Florianópolis; "
                    "TRE-SC entregou o diploma aos 64 eleitos de SC")
artigo["subtitulo"] = ("Cerimônia foi nesta sexta (18), às 17h, no CIC; ex-prefeito de Sombrio "
                       "assume como deputado federal em 1º de fevereiro de 2027 e Zilli segue na Assembleia")
artigo["resumo"] = ("A Justiça Eleitoral diplomou nesta sexta-feira (18), no CIC, em Florianópolis, "
                    "os 64 eleitos de Santa Catarina — entre eles Zé Milton, ex-prefeito de Sombrio "
                    "eleito deputado federal com 93.005 votos, e Tiago Zilli, reeleito deputado "
                    "estadual com 41.548 votos")
artigo["hora"] = HORA
artigo["label"] = f"Política · Sombrio · 18/12, {HORA}"
artigo["fonte_nome"] = ("Tribunal Regional Eleitoral de Santa Catarina (TRE-SC), "
                        "Governo de Santa Catarina e Globo")
artigo["fonte_url"] = ""
artigo["audio"] = f"{SLUG}-v2.mp3"
artigo["corpo"] = [
 "✅ Atualização das 19h55: a diplomação foi realizada nesta sexta-feira (18), às 17h, no Centro Integrado de Cultura (CIC), em Florianópolis. Zé Milton e Tiago Zilli receberam o diploma da Justiça Eleitoral, ao lado dos demais eleitos de Santa Catarina.",
 "O Tribunal Regional Eleitoral de Santa Catarina (TRE-SC) realizou nesta sexta-feira (18), no Centro Integrado de Cultura (CIC), em Florianópolis, a cerimônia de diplomação dos 64 eleitos do estado no pleito de 2026. Receberam o diploma o governador reeleito Jorginho Mello, o vice-governador Adriano Silva, os senadores eleitos Carol de Toni e Carlos Bolsonaro, os quatro suplentes de senador, 16 deputados federais e 40 deputados estaduais.",
 "Entre os diplomados estão dois nomes da nossa região. José Milton Scheffer (PP), ex-prefeito de Sombrio e deputado estadual por quatro mandatos, foi eleito deputado federal com 93.005 votos e passa a representar o Sul catarinense na Câmara dos Deputados a partir de 2027. Tiago Zilli (MDB) foi reeleito deputado estadual com 41.548 votos e segue na Assembleia Legislativa de Santa Catarina.",
 "A diplomação é o ato final do processo eleitoral: o diploma entregue pela Justiça Eleitoral certifica oficialmente quem foi eleito nas urnas e é condição indispensável para a posse no cargo.",
 "O governador e o vice tomam posse no dia 6 de janeiro de 2027. Senadores, deputados federais e deputados estaduais assumem em 1º de fevereiro de 2027, na abertura da nova legislatura no Congresso Nacional e na Assembleia Legislativa.",
]

# áudio novo (fato mudou): sino 3s + 1.15x, voz Política, arquivo novo -v2
mp3 = BASE / "audios" / artigo["audio"]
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

# volta ao topo do feed, logo após a Alpha fixada
dados = [d for d in dados if d["slug"] != SLUG]
dados.insert(1, artigo)
(STAGE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), "topo:", dados[1]["slug"])

pagina = gp.render_artigo(artigo, dados)
assert pagina.count('name="portal:audio"') == 1
assert f"/audios/{SLUG}-v2.mp3" in pagina
assert "diplomados em Florianópolis" in pagina
(STAGE / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))

# RSS regenerado a partir do noticias.json do stage
r = subprocess.run([sys.executable, str(STAGE / "tools" / "gerar-feed.py")],
                   capture_output=True, text=True, timeout=300)
print(r.stdout[-300:], r.stderr[-300:])
assert r.returncode == 0
feed = (STAGE / "feed.xml").read_text(encoding="utf-8")
assert feed.index(SLUG) < feed.index("balneario-gaivota-mais-medicos"), "diplomação não é o 1º item regional do RSS"

# sitemap-news: título novo, mesma URL e data original
sn = (STAGE / "sitemap-news.xml").read_text(encoding="utf-8")
assert H.escape(titulo_antigo) in sn
sn = sn.replace(H.escape(titulo_antigo), H.escape(artigo["titulo"]), 1)
(STAGE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemap-news ok")

log = (STAGE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
entrada = f"""
## 2026-12-18 {HORA} (Brasília) — Diplomação dos 64 eleitos de SC: atualização com desfecho (Muse)
- Matéria de agenda das 11:40 atualizada na MESMA URL (noticias/{SLUG}.html), sem mudar o link compartilhado: bloco de atualização datado no topo, título com o desfecho, corpo no passado e áudio novo em arquivo novo (audios/{SLUG}-v2.mp3, voz Política Irked Stewpot, sino 3s + 1,15x, fecha "Narração: repórter do Portal LivreSom."). Capa mantida (cerimônia de diplomação, ilustrativa).
- Fatos confirmados antes de escrever: Globo 18/12 (TRE-SC realizou a cerimônia nesta sexta e diplomou governador reeleito Jorginho Mello, vice Adriano Silva, senadores Carol de Toni e Carlos Bolsonaro, 4 suplentes, 16 deputados federais e 40 estaduais; posse governador/vice 06/01/2027 e parlamentares 01/02/2027) e aviso oficial Governo SC/TRE-SC (solenidade 17h no CIC, Florianópolis). Sem falas, incidentes ou horário de encerramento, que as fontes não deram. Fonte citada em texto, sem link de saída.
- Sincronização com a main antes de publicar (arquivos compartilhados baixados da main para área separada, sem restaurar local velho, sem force push, trava de SHA no push para não sobrescrever trabalho simultâneo de Brasil e Mundo/financeiro). Matéria de volta ao topo do feed após a Alpha fixada, RSS regenerado com a diplomação como primeiro item regional, sitemap-news com título novo na mesma URL. Sem divulgação nova em Instagram/Facebook (promoção já houve na agenda).
"""
assert "Diplomação dos 64 eleitos de SC: atualização com desfecho" not in log
(STAGE / "LOG-MESTRE-PORTAL.md").write_text(log.rstrip() + "\n" + entrada, encoding="utf-8")
print("log ok")
