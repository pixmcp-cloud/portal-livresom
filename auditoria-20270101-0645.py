import re
from pathlib import Path
B=Path.home()/"workspace/portal-livresom"
# agenda
p=B/"agenda.html"; t=p.read_text(encoding="utf-8")
t=t.replace("Validade conferida em 31/12/2026:","Validade conferida em 01/01/2027:")
t=re.sub(r'<article class="pl-show"><div class="pl-date"><b>31</b><span>dez</span></div>.*?</article>\n',"",t,flags=re.S)
assert "31 dez" not in t and "Réveillon na beira-mar" not in t
p.write_text(t,encoding="utf-8")
# shows
p=B/"shows.html"; t=p.read_text(encoding="utf-8")
old_hero=re.search(r'<figure class="pl-hero">.*?</figure>',t,re.S).group(0)
new_hero='<figure class="pl-hero"><img src="/images/verao-balneario-gaivota-programacao-shows-praia-fogos-20261220.webp" alt="Famílias na areia assistindo a show em palco na beira-mar em noite de verão"><figcaption><strong>Verão na orla</strong>Shows de janeiro em Balneário Gaivota, Arroio do Silva, Torres e Passo de Torres. Imagem ilustrativa.</figcaption></figure>'
t=t.replace(old_hero,new_hero)
t=t.replace("Grade conferida pela redação em 31/12/2026, com a programação oficial completa do Verão Balneário Gaivota e os shows confirmados do Mailing Lagoa, com cancelamentos e adiamentos confirmados na seção própria logo abaixo dos destaques. Nesta quinta-feira (31), há previsão de temporais e chuva intensa entre a tarde e a noite na região (Defesa Civil SC, boletim nº 233/2026) — a programação da virada pode mudar por chuva, vento ou decisão do organizador. Confira antes de sair de casa.",
"Grade conferida pela redação em 01/01/2027, com a programação oficial completa do Verão Balneário Gaivota e os shows confirmados do Mailing Lagoa, com cancelamentos e adiamentos confirmados na seção própria logo abaixo. Nesta sexta-feira (1º), a manhã é firme e há previsão de temporais a partir do início da tarde na região (Defesa Civil SC, boletim nº 365/2026, e aviso amarelo do INMET) — a programação ao ar livre pode mudar por chuva, vento ou decisão do organizador. Confira antes de sair de casa.")
# remove destaques section (h2 até cancelamentos)
t=re.sub(r'<h2 class="pl-sec">⭐ Destaques da temporada</h2>.*?(?=<h2 class="pl-sec" id="cancelamentos">)',"",t,flags=re.S)
# remove reveillon section (h2 até janeiro)
t=re.sub(r'<h2 class="pl-sec">🎆 Réveillon e virada do ano</h2>.*?(?=<h2 class="pl-sec">☀️ Janeiro)',"",t,flags=re.S)
assert "31 dez" not in t and "Dazaranha" not in t and "Paralamas" not in t, [x for x in ["31 dez","Dazaranha","Paralamas"] if x in t]
assert "<b>01</b><span>jan</span>" in t and "CANCELADO" in t
p.write_text(t,encoding="utf-8")
print("ok agenda/shows")
