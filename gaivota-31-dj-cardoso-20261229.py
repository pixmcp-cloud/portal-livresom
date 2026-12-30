import json,re,subprocess
from pathlib import Path
BASE=Path.home()/"workspace/portal-livresom"
slug="balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro"
# audio v6 só fato novo
mp3=BASE/f"audios/{slug}-v6.mp3"
if not mp3.exists():
    texto=("Atualização do Portal LivreSom. A festa dos trinta e um anos de Balneário Gaivota começou nesta terça-feira, dia vinte e nove, "
    "com o D J Cardoso como primeira atração da noite, segundo o jornalista Jorge Pimentel, no local. "
    "As imagens mostram o D J no palco e a multidão reunida para o aniversário da cidade, que também tem o bolo de trinta e um metros e show da banda G D O. "
    "Narração: repórter do Portal LivreSom.")
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice","avocado_v2:vdc_5723_pt_br_2324b424"],input=texto,capture_output=True,text=True,timeout=900)
    print(x.stdout[:400]); assert x.returncode==0 and bruto.exists(), x.stderr[:500]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400]; bruto.unlink()
print("audio",mp3.stat().st_size)
# article
p=BASE/f"noticias/{slug}.html"; s=p.read_text()
assert "DJ Cardoso, primeira atração" not in s
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#7c2d12);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#f5d67b;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
bloco=CSS+'''<h2 class="pl-servico-titulo">🎧 DJ Cardoso abre a festa dos 31 anos — terça-feira (29), 21h30</h2><div class="pl-servico-cards"><div class="pl-servico-card"><b>🎧 Primeira atração</b><span>DJ Cardoso abre a noite<br>dos 31 anos da Gaivota</span></div><div class="pl-servico-card"><b>👥 Multidão</b><span>Público reunido na festa<br>de aniversário da cidade</span></div><div class="pl-servico-card"><b>📹 No local</b><span>Vídeo: jornalista Jorge Pimentel<br>Portal LivreSom</span></div></div><p>Atualização — 29/12 às 21h30: DJ Cardoso foi a primeira atração da festa dos 31 anos de Balneário Gaivota, nesta terça-feira (29), segundo o jornalista Jorge Pimentel, no local. As imagens mostram o DJ no palco e a multidão reunida para o aniversário da cidade, que também tem o bolo de 31 metros e show da banda GDO.</p><figure style="margin:16px auto;max-width:420px"><video controls playsinline preload="metadata" poster="/images/balneario-gaivota-31-anos-dj-cardoso-capa-20261229-limpo.jpg" style="width:100%;aspect-ratio:9/16;border-radius:16px;background:#000"><source src="/videos/balneario-gaivota-31-anos-dj-cardoso-primeira-atracao-20261229.mp4" type="video/mp4"></video><figcaption>DJ Cardoso, primeira atração da festa dos 31 anos de Balneário Gaivota. Vídeo: jornalista Jorge Pimentel/Portal LivreSom</figcaption></figure><figure><img src="/images/balneario-gaivota-31-anos-multidao-dj-cardoso-20261229-limpo.webp" alt="Multidão reunida à noite na festa dos 31 anos de Balneário Gaivota" loading="lazy"><figcaption>Multidão na festa dos 31 anos de Balneário Gaivota, nesta terça-feira (29). Foto: jornalista Jorge Pimentel/Portal LivreSom</figcaption></figure>'''
# insert before first existing update cards title (bolo 20h50)
idx=s.find('<style>.pl-servico-cards')
assert idx>0
s=s[:idx]+bloco+s[idx:]
s=re.sub(r'(<meta name="portal:audio" content=")[^"]+(")',rf'\g<1>/audios/{slug}-v6.mp3\g<2>',s,count=1)
assert s.count('name="portal:audio"')==1
for marca in ("Ouça esta notícia","&lt;style","&lt;div","inteligência artificial"):
    assert marca not in s,marca
p.write_text(s)
# catalog subtitle/resumo
dados=json.loads((BASE/"noticias.json").read_text())
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
for d in dados:
    if d["slug"]==slug:
        d["subtitulo"]="DJ Cardoso foi a primeira atração da festa dos 31 anos nesta terça (29), com multidão no aniversário da cidade; bolo de 31 metros e show da GDO na programação"
        d["resumo"]="Gaivota 31 anos: DJ Cardoso abre a festa nesta terça (29) com multidão; bolo de 31 metros e GDO na programação de aniversário"
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=1)+"\n")
print("ok",len(dados))
