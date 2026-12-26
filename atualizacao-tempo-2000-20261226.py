#!/usr/bin/env python3
"""Edição regional 20h de 26/12/2026 — atualização na MESMA URL do tempo:
balanço oficial da Defesa Civil SC das 18h41 (rajadas de 87 km/h em
Araranguá, segundo tsunami meteorológico em Laguna e domingo 27 com
máximas de 30°C a 33°C e novos temporais à tarde). Slug/data/capa
preservados; blocos 18h/16h/15h/14h/13h/12h do HTML preservados."""
import html as H, json, re, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
VOZ_CLIMA = "avocado_v2:vdc_5723"
slug = "sombrio-gaivota-sabado-calor-43-graus-frente-fria-temporal-tarde-26-dezembro"
audio = slug + "-v8.mp3"

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
art = next(d for d in dados if d["slug"] == slug)
assert "hr20:00" not in json.dumps(art, ensure_ascii=False), "já atualizada"

destino = BASE / "noticias" / f"{slug}.html"
pagina = destino.read_text(encoding="utf-8")
assert "hr20:00" not in pagina and "-v7.mp3" in pagina
# parágrafos atuais do corpo (com blocos 18h/16h) para corpo/TTS sem regressão
seg = pagina[pagina.find('<div class="artigo-corpo">'):]
seg = seg[:seg.find('<section class="pl-fontes"')]
atuais = [H.unescape(re.sub(r"<[^>]+>", "", x)).strip()
          for x in re.findall(r"<p[^>]*>(.*?)</p>", seg, re.S)]
atuais = [t for t in atuais if t]
assert any("hr18:00" in t for t in atuais) and any("hr16:00" in t for t in atuais)

novos = [
 "Atualização — 26/12/2026 hr20:00: o balanço oficial da Defesa Civil de Santa Catarina, divulgado às 18h41 deste sábado (26), confirma rajadas de vento de 87 km/h em Araranguá durante a passagem dos temporais da tarde. Antes do meio-dia, os termômetros já haviam passado de 40°C em pontos do Litoral Sul; com a frente de rajada que antecedeu o temporal, a temperatura caiu de forma acentuada nas praias da região. No mesmo balanço, Laguna registrou 79 km/h e Tubarão, 74 km/h.",
 "O mar também voltou a avançar sobre a faixa de areia no Litoral Sul. No início da tarde, na Praia do Cardoso, no Farol de Santa Marta, em Laguna, a água avançou por um breve período sobre a areia e atingiu banhistas e pertences. Segundo a Defesa Civil, os marégrafos da Epagri/Ciram em Laguna e Balneário Rincão confirmam o segundo tsunami meteorológico no Litoral Sul catarinense em dois dias — o primeiro foi na tarde de quinta-feira (24), em Laguna e Imbituba. Não há confirmação de ocorrência do fenômeno em Sombrio ou Balneário Gaivota.",
 "A frente fria encerra a onda de calor ao final deste sábado (26), mas o domingo (27) ainda será quente, com máximas entre 30°C e 33°C em Santa Catarina, segundo a Defesa Civil. O tempo segue instável: ao longo do domingo, principalmente à tarde, há condições para novos temporais, com atenção para chuva intensa em curtos períodos e risco de alagamentos e enxurradas pontuais.",
 "Serviço — onde: Araranguá, Sombrio, Balneário Gaivota e demais praias do Litoral Sul; quando: temporais da tarde deste sábado (26) e novos temporais previstos para a tarde de domingo (27); como se proteger: sair da faixa de areia se o mar avançar de repente, não se abrigar debaixo de árvores, recolher objetos soltos e nunca tocar em fiação caída. Emergências: Corpo de Bombeiros 193, Defesa Civil 199 e falta de energia na Celesc pelo 0800 048 0196, ligação gratuita.",
]
corpo = novos + atuais
corpo[-1] = ("Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de "
             "Santa Catarina, do INMET, da MetSul Meteorologia, do 2linhas.com e do "
             "Jornal Razão. Narração: repórter do Portal LivreSom.")

subtitulo = ("Atualização das 20h: Defesa Civil confirma rajadas de 87 km/h em Araranguá "
             "neste sábado (26) e segundo avanço repentino do mar em Laguna; domingo (27) "
             "terá máximas de 30°C a 33°C e novos temporais à tarde")
fonte_titulo = ("Defesa Civil de Santa Catarina — temporais com rajadas de vento, tsunami "
                "meteorológico no Litoral Sul e fim da onda de calor, 26/12/2026 às 18h41")
art.update({
 "subtitulo": subtitulo,
 "resumo": ("Rajadas de 87 km/h em Araranguá e o segundo avanço repentino do mar em Laguna "
            "marcaram a tarde deste sábado (26), segundo a Defesa Civil de SC; domingo (27) "
            "segue quente, de 30°C a 33°C, com novos temporais à tarde"),
 "label": "Clima · Sombrio e Balneário Gaivota · 26/12, 05:00 · atualizado às 20:00",
 "fonte_nome": art["fonte_nome"] + ("; Defesa Civil de Santa Catarina, balanço dos temporais "
               "de 26/12 às 18h41 (rajadas de 87 km/h em Araranguá)"),
 "fontes": art["fontes"] + [{"titulo": fonte_titulo, "slug_curto": "TEMPO2026-26"}],
 "audio": "/audios/" + audio, "corpo": corpo,
})

x = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", "TEMPO2026-26",
                    fonte_titulo,
                    "https://defesacivil.sc.gov.br/temporais-com-rajadas-de-vento-tsunami-meteorologico-no-litoral-sul-e-fim-da-onda-de-calor-marcam-este-sabado-26/",
                    slug], cwd=BASE, capture_output=True, text=True)
print("fonte_curta", x.returncode, x.stdout.strip()[:200], x.stderr.strip()[:200])
assert x.returncode == 0

# ---- áudio novo v8: sino 3s + narração 1.15x, voz do Clima
mp3 = BASE / "audios" / audio
if not mp3.exists():
    texto = art["titulo"] + ". " + " ".join(corpo)
    texto = texto.replace("Maikon", "Máikon")
    texto = re.sub(r"hr(\d+):00", r"às \1 horas", texto)
    texto = re.sub(r"(\d+),(\d)°C", r"\1 graus e \2 décimos", texto)
    texto = re.sub(r"(\d+)°C", r"\1 graus", texto)
    texto = texto.replace("km/h", "quilômetros por hora")
    texto = texto.replace("BR-101", "BR cento e um")
    texto = texto.replace("0800 048 0196",
                          "zero oitocentos, zero quarenta e oito, zero cento e noventa e seis")
    texto = re.sub(r"\(@[^)]+\)", "", texto)
    texto = re.sub(r"@[\w.]+", "", texto)
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ_CLIMA],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert "vdc_5723" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
print("audio", audio, mp3.stat().st_size)

# ---- página: inserção cirúrgica (preserva blocos anteriores e cards)
CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0b3d91,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

bloco = (
 cards("🌬️ Balanço oficial das 18h41 — rajadas no Litoral Sul", [
  ("Araranguá: 87 km/h", "Rajadas registradas na passagem dos temporais da tarde deste sábado (26)"),
  ("Laguna: 79 km/h", "Tubarão registrou 74 km/h, segundo a Defesa Civil de SC"),
  ("Mais de 40°C antes do meio-dia", "Calor extremo no Litoral Sul antes da virada do tempo"),
  ("Queda acentuada à tarde", "Frente de rajada antecedeu o temporal nas praias da região"),
 ]) +
 cards("🌊 Mar avançou sobre a areia em Laguna", [
  ("Praia do Cardoso, Farol de Santa Marta", "Água avançou sobre a faixa de areia no início da tarde"),
  ("2º tsunami meteorológico em 2 dias", "Confirmado por marégrafos da Epagri/Ciram em Laguna e Balneário Rincão"),
  ("Sem confirmação na AMESC", "Não há registro confirmado do fenômeno em Sombrio ou Balneário Gaivota"),
  ("Saia da areia se o mar avançar", "Afaste-se da faixa de areia e procure local seguro"),
 ]) +
 cards("🌡️ Domingo (27) — calor e novos temporais", [
  ("Máximas de 30°C a 33°C", "Onda de calor termina, mas o domingo ainda será quente em SC"),
  ("Temporais à tarde", "Novos temporais previstos, principalmente no período da tarde"),
  ("Chuva intensa em curtos períodos", "Risco de alagamentos e enxurradas pontuais"),
  ("Bombeiros 193 · Defesa Civil 199", "Falta de energia: Celesc 0800 048 0196, ligação gratuita"),
 ]) +
 "\n        " + "\n        ".join(
   f"<p><strong>Atualização — 26/12/2026 hr20:00:</strong> {H.escape(novos[0].split(': ',1)[1])}</p>"
   if i == 0 else f"<p>{H.escape(p)}</p>" for i, p in enumerate(novos)) + "\n        ")
ancora = '<div class="artigo-corpo">\n        '
assert ancora in pagina
pagina = pagina.replace(ancora, ancora + bloco, 1)
pagina = pagina.replace(slug + "-v7.mp3", audio)
pagina = pagina.replace('"dateModified": "2026-12-26T18:00:00-03:00"',
                        '"dateModified": "2026-12-26T20:00:00-03:00"', 1)
velho_sub = ("Atualização das 18h: vendaval na praia de Balneário Gaivota é registrado por "
             "vereador visitante neste sábado (26); BR-101 tem fila entre Paulo Lopes e o "
             "Morro dos Cavalos no retorno do feriado")
assert velho_sub in pagina
pagina = pagina.replace(velho_sub, subtitulo)
li = (f'<li><span class="pl-fonte-titulo">{H.escape(fonte_titulo)}</span><br>'
      f'<a href="https://fonte.livresom.com/TEMPO2026-26" target="_blank" rel="nofollow noopener">'
      f'fonte.livresom.com/TEMPO2026-26</a></li>')
ancora_fontes = 'fonte.livresom.com/TEMPO2026-25</a></li></ul></section>'
assert ancora_fontes in pagina
pagina = pagina.replace(ancora_fontes, 'fonte.livresom.com/TEMPO2026-25</a></li>' + li + '</ul></section>', 1)
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1 and audio in pagina
assert all(x in pagina for x in ("hr20:00", "hr18:00", "hr16:00", "hr15:00",
                                 "TEMPO2026-26", "87 km/h", "Araranguá"))
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))

# ---- catálogos locais (push reconcilia sobre a main vigente)
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{audio}"}
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("home-audio", ha[slug])
subprocess.run(["python3", "tools/gerar-feed.py", "--limite", "50"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/editorial_municipal.py"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/editorial_freshness.py", "--prune-news-sitemap"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/fonte_curta.py", "validar"], cwd=BASE, check=True)
print("feed + municipal + sitemap-news + fonte_curta ok")
