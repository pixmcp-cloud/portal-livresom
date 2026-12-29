import json, subprocess
from pathlib import Path
BASE = Path.home()/"workspace/portal-livresom"
SLUG = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
UPD = ("Atualização — 29/12/2026 hr13:00: a Defesa Civil de Santa Catarina, no aviso nº 231/2026 elaborado às 10h desta terça-feira (29) "
       "pelo meteorologista Augusto Pereira, mantém temporais com raios entre a tarde e a noite de hoje, inclusive no Litoral, com risco baixo nas áreas em verde "
       "e moderado nas áreas em amarelo do mapa para destelhamentos, danos na rede elétrica, queda de galhos e árvores e alagamentos. "
       "Na quarta-feira (30), entre a tarde e a noite, estendendo-se até o início da madrugada de quinta-feira (31), as instabilidades se intensificam com a passagem de uma frente fria: "
       "risco moderado nas áreas em amarelo e alto nas áreas em laranja, incluindo enxurradas, com temporais acompanhados de raios, fortes rajadas de vento e queda de granizo; "
       "não se descarta tempo severo pontual no Litoral catarinense. Emergência: Defesa Civil 199 e Corpo de Bombeiros 193.")
CARDS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
         '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#9a3412);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
         '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
         '.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
         '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>'
         '<h2 class="pl-servico-titulo">⛈️ Aviso nº 231/2026 da Defesa Civil — terça-feira (29), 10h</h2>'
         '<div class="pl-servico-cards">'
         '<div class="pl-servico-card"><b>🌧️ Hoje (29)</b><span>Temporais com raios à tarde e à noite, inclusive no Litoral<br>Risco baixo (verde) a moderado (amarelo)</span></div>'
         '<div class="pl-servico-card"><b>🌡️ Quarta (30)</b><span>Frente fria à tarde/noite até a madrugada de quinta (31)<br>Risco moderado (amarelo) a alto (laranja), com enxurradas</span></div>'
         '<div class="pl-servico-card"><b>⚠️ Temporais</b><span>Raios, fortes rajadas de vento e granizo<br>Tempo severo pontual não descartado no Litoral</span></div>'
         '<div class="pl-servico-card"><b>📞 Emergência</b><span>Defesa Civil: 199<br>Corpo de Bombeiros: 193</span></div></div>')
cat = json.loads((BASE/"noticias.json").read_text())
assert cat[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
for it in cat:
    if it["slug"] == SLUG:
        assert not any("231/2026" in p for p in it["corpo"]), "ja atualizado"
        it["subtitulo"] = "Defesa Civil (aviso nº 231/2026, 10h) mantém temporais à tarde/noite desta terça (29) e risco moderado a alto na quarta (30) com frente fria; calor forte e virada com tempo seco predominante"
        it["resumo"] = "Sombrio e Balneário Gaivota: Defesa Civil prevê temporais na tarde/noite desta terça (29) e risco moderado a alto na quarta (30), com calor de até 39°C"
        it["audio"] = SLUG + "-v7.mp3"
        it["corpo"] = [UPD] + it["corpo"]
        break
else:
    raise SystemExit("slug nao encontrado")
(BASE/"noticias.json").write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n")
p = BASE/"noticias"/(SLUG+".html"); h = p.read_text()
assert "231/2026" not in h
h = h.replace('"dateModified": "2026-12-29T06:00:00-03:00"', '"dateModified": "2026-12-29T13:00:00-03:00"')
h = h.replace(f'/audios/{SLUG}-v6.mp3', f'/audios/{SLUG}-v7.mp3')
anchor = '<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#9a3412);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style><h2 class="pl-servico-titulo">⛈️ Previsão nº 363/2026'
assert anchor in h
h = h.replace(anchor, CARDS + f'<p>{UPD}</p>\n        ' + anchor, 1)
# bloco Fontes: acrescenta TEMPO2026-39 ao final da lista existente
import re
assert "</ul></section>" in h
h = h.replace("</ul></section>", '<li><span class="pl-fonte-titulo">Defesa Civil de Santa Catarina — aviso nº 231/2026, de 29/12/2026 às 10h</span><br><a href="https://fonte.livresom.com/TEMPO2026-39" target="_blank" rel="nofollow noopener">fonte.livresom.com/TEMPO2026-39</a></li></ul></section>', 1)
for bad in ["Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar", "&lt;style", "&lt;div", "&lt;h2"]:
    assert bad not in h, bad
assert h.count('name="portal:audio"') == 1
p.write_text(h)
s = BASE/"sitemap.xml"; t = s.read_text()
t = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + SLUG + r'\.html</loc>\s*<lastmod>)[^<]+', r'\g<1>2026-12-29', t)
s.write_text(t)
bruto = Path("/tmp/tempo-v7-bruto.mp3"); mp3 = BASE/"audios"/(SLUG+"-v7.mp3")
texto = ("Atualização do Portal LivreSom. A Defesa Civil de Santa Catarina, no aviso número 231 de 2026, elaborado às 10 horas desta terça-feira, dia 29, "
         "mantém temporais com raios entre a tarde e a noite de hoje, inclusive no Litoral, com risco baixo nas áreas em verde e moderado nas áreas em amarelo do mapa. "
         "Na quarta-feira, dia 30, entre a tarde e a noite, até o início da madrugada de quinta-feira, dia 31, as instabilidades se intensificam com a passagem de uma frente fria: "
         "risco moderado nas áreas em amarelo e alto nas áreas em laranja, com raios, fortes rajadas de vento e queda de granizo. "
         "Emergência: Defesa Civil, 199; Corpo de Bombeiros, 193. Narração: repórter do Portal LivreSom.")
x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR",
                    "--voice","avocado_v2:vdc_5723"], input=texto.encode(), capture_output=True)
print("tts", x.stdout.decode()[:300], x.stderr.decode()[:200]); assert x.returncode == 0 and bruto.exists()
y = subprocess.run(["python3", str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"), str(bruto), str(mp3)], capture_output=True, text=True)
print(y.stdout, y.stderr); assert y.returncode == 0 and mp3.exists()
dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)]))
vol = subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"], capture_output=True, text=True).stderr
print("dur", dur, [l for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
ha = json.loads((BASE/"home-audio.json").read_text())
ha[SLUG] = {"seconds": round(dur,2), "src": f"/audios/{SLUG}-v7.mp3"}
(BASE/"home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n")
print("OK", mp3.stat().st_size)
