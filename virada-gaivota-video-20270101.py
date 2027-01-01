import json, re
from pathlib import Path
BASE = Path.home() / "workspace/portal-livresom"
p = BASE / "noticias/reveillon-gaivota-tres-dias.html"
h = p.read_text(encoding="utf-8")
assert "reveillon-gaivota-2027-completo-web.mp4" not in h

h = h.replace(
 'content="https://portal.livresom.com/images/reveillon-gaivota-orla-otim.webp"',
 'content="https://portal.livresom.com/images/reveillon-gaivota-virada-2027-og-20270101.jpg"')
h = h.replace('<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="800">',
 '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">')
h = h.replace('"image": [\n    "https://portal.livresom.com/images/reveillon-gaivota-orla-otim.webp"\n  ]',
 '"image": [\n    "https://portal.livresom.com/images/reveillon-gaivota-virada-2027-og-20270101.jpg"\n  ]')
h = h.replace('"dateModified": "2027-01-01T06:00:00-03:00"', '"dateModified": "2027-01-01T12:06:00-03:00"')
h = h.replace('<meta name="portal:audio" content="/audios/reveillon-gaivota-tres-dias-v3.mp3">',
 '<meta name="portal:audio" content="/audios/reveillon-gaivota-tres-dias-v4.mp3">')
h = h.replace('''<figure class="artigo-cover">
      <img src="../images/reveillon-gaivota-orla-otim.webp" alt="Festa de Réveillon na beira-mar de Balneário Gaivota">
      <figcaption>Imagem ilustrativa</figcaption>
    </figure>''',
 '''<figure class="artigo-cover">
      <img src="../images/reveillon-gaivota-virada-2027-fogos-capa-20270101.webp" alt="Fogos da virada para 2027 em Balneário Gaivota, filmados pelo repórter Maikon Cristian">
      <figcaption>Fogos da virada em Balneário Gaivota. Imagens e reportagem: Maikon Cristian</figcaption>
    </figure>''')

bloco = '''<style>.pl-virada-video{max-width:480px;margin:16px auto}.pl-virada-video video{width:100%;aspect-ratio:9/16;background:#000;border-radius:16px;display:block}.pl-virada-video figcaption,.pl-virada-foto figcaption{font-size:.9rem;text-align:center;margin-top:8px;opacity:.85}.pl-virada-foto{max-width:720px;margin:16px auto}.pl-virada-foto img{width:100%;height:auto;border-radius:16px;display:block}</style><h2 class="pl-servico-titulo">🎆 A virada por dentro: vídeo completo da festa na Gaivota</h2><p>Atualização — 01/01/2027 hr12:06: o Portal LivreSom publica o vídeo completo da virada em Balneário Gaivota, filmado pelo repórter Maikon Cristian de dentro da festa. Ele acompanhou a chegada de 2027 com a esposa Marilda e o filho Pietro, brindando com espumante sem álcool, encontrou o colunista Jorge Pimentel e subiu ao palco para mostrar a banda e a multidão na beira-mar. Os fogos foram filmados de perto, do início ao fim, e entram inteiros no vídeo abaixo, com 12 minutos.</p><figure class="pl-virada-video"><video controls playsinline preload="metadata" poster="../images/reveillon-gaivota-virada-2027-fogos-capa-20270101.webp" src="/videos/campo/reveillon-gaivota-2027/reveillon-gaivota-2027-completo-web.mp4"></video><figcaption>Vídeo completo da virada em Balneário Gaivota. Imagens e reportagem: Maikon Cristian</figcaption></figure><p>No palco, Maikon mostrou o público que lotou a Terceira Avenida e a Avenida Beira-Mar mesmo com chuva, e registrou o encontro com Jorge Pimentel, colunista do Portal LivreSom e apresentador da festa. Em família, o brinde foi com espumante sem álcool, e o Pietro fechou a noite desejando feliz ano novo.</p><figure class="pl-virada-foto"><img src="../images/familia-maikon-marilda-pietro-ano-novo-2027-20270101.webp" alt="Maikon Cristian com a esposa Marilda e o filho Pietro celebrando a chegada de 2027" loading="lazy"><figcaption>Maikon, Marilda e Pietro celebrando a chegada de 2027. Foto: arquivo da família</figcaption></figure><p>O histórico desta matéria, com o desfecho da virada e a programação divulgada, segue abaixo.</p>
        '''
assert '<div class="artigo-corpo">' in h
h = h.replace('<div class="artigo-corpo">\n        ', '<div class="artigo-corpo">\n        ' + bloco, 1)
for bad in ["Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar", "&lt;style", "&lt;div", "&lt;h2"]:
    assert bad not in h, bad
assert h.count('name="portal:audio"') == 1
p.write_text(h, encoding="utf-8")

cat = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
for x in cat:
    if x["slug"] == "reveillon-gaivota-tres-dias":
        x["imagem"] = "reveillon-gaivota-virada-2027-fogos-capa-20270101.webp"
        x["imagem_credito"] = "Imagens e reportagem: Maikon Cristian"
        x["imagem_tipo"] = "real"
        x["img_w"], x["img_h"] = 1080, 1920
        x["img_alt"] = "Fogos da virada para 2027 em Balneário Gaivota, filmados pelo repórter Maikon Cristian"
        x["resumo"] = "Vídeo completo da virada em Balneário Gaivota: Maikon Cristian filmou os fogos de perto, do início ao fim, subiu ao palco e mostrou a multidão na beira-mar; multidão lotou a Terceira Avenida mesmo com chuva"
        x["label"] = "Litoral · Balneário Gaivota · 10/12 · atualizado às 12:06 de 01/01"
        x["audio"] = "reveillon-gaivota-tres-dias-v4.mp3"
        x["corpo"].insert(0, "Atualização — 01/01/2027 hr12:06: o Portal LivreSom publica o vídeo completo da virada em Balneário Gaivota, filmado pelo repórter Maikon Cristian de dentro da festa, com a esposa Marilda e o filho Pietro, espumante sem álcool, encontro com o colunista Jorge Pimentel, imagens do palco com a banda e a multidão, e os fogos filmados de perto, do início ao fim.")
(BASE / "noticias.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("ok", len(cat), cat[0]["slug"])
