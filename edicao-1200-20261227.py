#!/usr/bin/env python3
"""Edição regional das 12h de 27/12/2026.
Atualização das 12h do Bom Dia AMESC 27/12 (mesma URL): item 849 da coleta
das 11h21 — Defesa Civil SC atualiza o aviso nº 229/2026 às 10h30 deste
domingo (27), meteorologista Pedro Souza. Mapa oficial conferido
visualmente: domingo (27) 12h–23h, extremo sul/Litoral Sul costeiro
(Sombrio e Balneário Gaivota) em verde (risco baixo de alagamentos e
enxurradas pontuais), interior do Litoral Sul em amarelo; segunda (28)
12h a terça (29) 22h, todo o estado em amarelo (risco moderado de
destelhamentos, rede elétrica, galhos/árvores e alagamentos pontuais).
Sem fato novo verificado nos 17 municípios além do já publicado/coletado
(itens 843/844/845/848/850 seguem em apurar; Celesc 11h27 já publicada na
mesma URL de energia). Áudio novo -v3 só com a atualização."""
import subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (Serviço)

def gerar_audio(mp3, texto):
    if mp3.exists():
        print("audio existe", mp3.name, mp3.stat().st_size); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", mp3.name, x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert "vdc_5723" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3.name, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#7f1d1d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

bom = BASE / "noticias" / "bom-dia-amesc-2026-12-27.html"
html_bom = bom.read_text(encoding="utf-8")
assert "Atualização — 27/12/2026 hr12:00" not in html_bom

atualizacao_texto = (
 "Atualização do meio-dia deste domingo, vinte e sete de dezembro. "
 "A Defesa Civil de Santa Catarina atualizou às dez e meia da manhã o aviso de temporais número duzentos e vinte e nove de dois mil e vinte e seis. "
 "Para a tarde e a noite de hoje, do meio-dia às onze da noite, o mapa oficial coloca Sombrio, Balneário Gaivota e a faixa costeira do extremo sul catarinense em verde, "
 "risco baixo de alagamentos e enxurradas pontuais. O interior do Litoral Sul aparece em amarelo, risco moderado, e o risco alto, em laranja, fica no Meio-Oeste, nos Planaltos e no Vale do Itajaí. "
 "Isso não é céu limpo garantido: temporais típicos de verão seguem possíveis ao longo do domingo, com chuva intensa em curtos períodos, raios, rajadas de vento e granizo isolado. "
 "Entre segunda-feira e terça-feira, o tempo segue instável em todo o estado: o mapa das doze horas de segunda às dez da noite de terça coloca Santa Catarina inteira em amarelo, "
 "risco moderado de destelhamentos, danos na rede elétrica, queda de galhos e árvores e alagamentos pontuais, com temporais isolados. "
 "A orientação é acompanhar os boletins da Defesa Civil ao longo do dia. Alertas gratuitos por mensagem: envie o CEP para quarenta mil cento e noventa e nove. "
 "Emergências: Defesa Civil, um nove nove; Bombeiros, um nove três. "
 "Narração: repórter do Portal LivreSom.")
gerar_audio(BASE / "audios" / "bom-dia-amesc-2026-12-27-v3.mp3", atualizacao_texto)

bloco_bom = (
 cards("🔄 Atualização — 27/12/2026 hr12:00", [
  ("🟢 Domingo: risco baixo na costa", "Mapa da Defesa Civil SC (12h–23h): Sombrio, Gaivota e o extremo sul costeiro em verde para alagamentos/enxurradas"),
  ("🟡 Interior em amarelo", "Interior do Litoral Sul em risco moderado; laranja (alto) no Meio-Oeste, Planaltos e Vale do Itajaí"),
  ("⛈️ Temporal isolado segue possível", "Chuva intensa em curtos períodos, raios, rajadas e granizo isolado ao longo do domingo"),
  ("🟡 Segunda e terça em amarelo", "28/12 12h a 29/12 22h: todo o estado em risco moderado, com temporais isolados"),
 ]) +
 "<p><strong>Atualização — 27/12/2026 hr12:00:</strong> a Defesa Civil de Santa Catarina atualizou às 10h30 deste domingo (27) o aviso de temporais nº 229/2026, do meteorologista Pedro Souza. No mapa oficial para a tarde e a noite de hoje, válido das 12h às 23h, Sombrio, Balneário Gaivota e a faixa costeira do extremo sul catarinense aparecem em verde, risco baixo de alagamentos e enxurradas pontuais; o interior do Litoral Sul está em amarelo, risco moderado, e as áreas em laranja, de risco alto, ficam no Meio-Oeste, nos Planaltos e no Vale do Itajaí. Temporais típicos de verão seguem possíveis ao longo do domingo, com chuva intensa em curtos períodos e acumulados pontualmente elevados, acompanhados de raios, fortes rajadas de vento e eventual granizo, de forma mais isolada.</p>"
 "<p>Entre segunda-feira (28) e terça-feira (29), o tempo permanece instável em Santa Catarina, com temporais isolados, fortes rajadas de vento, chuva pontualmente intensa e eventual granizo. No mapa válido das 12h de segunda às 22h de terça, todo o estado aparece em amarelo, risco moderado de destelhamentos, danos na rede elétrica, queda de galhos e árvores e alagamentos pontuais. A Defesa Civil reforça a importância de acompanhar os boletins ao longo do dia, pelas constantes atualizações dos modelos. Alertas gratuitos por SMS enviando o CEP para 40199; emergências pelo 199, da Defesa Civil, e 193, dos Bombeiros.</p>")
ancora_bom = "<p>TEMPO: o domingo amanhece"
assert ancora_bom in html_bom
html_bom = html_bom.replace(ancora_bom, bloco_bom + ancora_bom, 1)
assert "</ul></section>" in html_bom
novas_fontes = (
 '<li><span class="pl-fonte-titulo">Defesa Civil de Santa Catarina — atualização do aviso de temporais nº 229/2026, 27/12/2026 às 10h30 (domingo 12h–23h; segunda 12h a terça 22h)</span><br>'
 '<a href="https://fonte.livresom.com/TEMPO2026-29" target="_blank" rel="nofollow noopener">fonte.livresom.com/TEMPO2026-29</a></li>')
html_bom = html_bom.replace("</ul></section>", novas_fontes + "</ul></section>", 1)
assert html_bom.count('name="portal:audio"') == 1
html_bom = html_bom.replace('content="/audios/bom-dia-amesc-2026-12-27-v2.mp3"',
                            'content="/audios/bom-dia-amesc-2026-12-27-v3.mp3"')
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in html_bom, marca
assert "TEMPO2026-29" in html_bom
bom.write_text(html_bom, encoding="utf-8")
print("bom-dia atualizado 12h", len(html_bom))
