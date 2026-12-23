#!/usr/bin/env python3
"""Pautas 12h 23/12/2026 (e-mail do Maikon) — 4 itens, sem mexer no feed.
1) Sombrio Decreto 152/2026: crédito suplementar R$ 300 mil Atenção Primária
   (DOM/SC ato 9168632, edição 5464, 22/12 — texto integral conferido).
2) Sombrio Lei 2.838/2026: autoriza doação Agrale 6000 D 2011 à CooperSombrio
   (DOM/SC ato 9168202 — autorização, não entrega; Fiorino de julho é outro veículo).
3) Gaivota Família Acolhedora: esclarecimento na mesma URL/capa — Lei 1.456/2026
   atende crianças/adolescentes (decisão judicial) e idosos (avaliação técnica) em
   famílias cadastradas; nota municipal citou mulheres, público que não está na lei
   do serviço; acolhimento de mulheres é institucional regionalizado (SAS/SC),
   sem afirmar acesso/vaga local. Sem endereço de abrigo, sem expectativa de acesso.
4) Superlua: serviço do Parque Astronômico de Criciúma hoje 23/12, 20h–21h, gratuito,
   sem agendamento, depende de visibilidade — na mesma URL, sem novo registro.
Capas foto-realistas inéditas (reprodução das fotos oficiais não confirmada)."""
import html as H, importlib.util, json, re, subprocess, sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps

BASE = Path(__file__).resolve().parent
TMP = BASE / ".tmp-pautas-12h-20261223"
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
HORA = agora.strftime("%H:%M")
print("hora editorial", HORA)

VOZ_SAUDE = "avocado_v2:qvd_03311"          # Peculiar Root
VOZ_PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong
VOZ_CURIOS = "avocado_v2:vd3_qvd_04433"     # Calming Shawl

def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, "voz diferente da oficial: " + x.stdout[:200]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(pagina, slug):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2", "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, (slug, marca)
    assert "/portal-leitor-compacto.css?v=4" in pagina, slug
    assert "/portal-leitor-compacto.js?v=4" in pagina, slug
    assert pagina.count('name="portal:audio"') == 1, slug
    print("travas zeradas:", slug)

def capa(src_rel, slug):
    src = ImageOps.exif_transpose(Image.open(TMP / src_rel)).convert("RGB").resize((1200, 675))
    destino = BASE / "images" / f"{slug}-20261223.webp"
    if not destino.exists():
        for q in (80, 74, 68, 62, 56, 50, 44):
            src.save(destino, "WEBP", quality=q, method=6)
            if destino.stat().st_size <= 120000:
                break
    og = BASE / "images" / f"{slug}-20261223-og.jpg"
    if not og.exists():
        src.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
    print("capa", destino.name, destino.stat().st_size, "og", og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
novos = []

def base_art(slug, titulo, subtitulo, resumo, cat, catkey, ordem, credito, alt, fonte, corpo):
    return {
     "slug": slug, "titulo": titulo, "subtitulo": subtitulo, "resumo": resumo,
     "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
     "categoria": cat, "categoria_key": catkey,
     "data": "2026-12-23", "hora": HORA,
     "imagem": slug + "-20261223.webp", "img_w": 1200, "img_h": 675,
     "imagem_credito": credito, "imagem_tipo": "ilustrativa", "img_alt": alt,
     "fonte_nome": fonte, "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem,
     "label": f"{cat} · Sombrio · 23/12, {HORA}", "data_cat": "", "data_city": "",
     "autor": "Maikon Cristian", "autor_url": "/maikon.html",
     "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
     "audio": slug + ".mp3", "corpo": corpo,
    }

# ---------- 1) SOMBRIO: R$ 300 MIL ATENÇÃO PRIMÁRIA ----------
slug1 = "sombrio-credito-suplementar-300-mil-atencao-primaria-saude-decreto-152-2026"
assert slug1 not in slugs, "slug1 ja existe"
capa("media-generation-foto-jornal-stica-realista-hor-0-62742d7d-f0db-4344-a040-fdd25f3bf8d7.webp", slug1)
corpo1 = [
 "A Prefeitura de Sombrio abriu um crédito suplementar de R$ 300 mil para a Atenção Primária em Saúde. O Decreto nº 152/2026, assinado pela prefeita Gislane Dias da Cunha e publicado na terça-feira, 22 de dezembro, no Diário Oficial dos Municípios de Santa Catarina, reforça o orçamento vigente do Fundo Municipal de Saúde, com o valor integral destinado à dotação da Atenção Primária.",
 "Segundo o decreto, os recursos vêm do provável excesso de arrecadação — o que o município arrecadou acima do previsto — e a abertura do crédito tem base na Lei Orçamentária nº 2.790, de 17 de dezembro de 2025. O ato entrou em vigor na data da publicação.",
 "Na prática, o crédito suplementar é uma autorização para reforçar a dotação da Atenção Primária ainda no orçamento de 2026: é o dinheiro que sustenta a porta de entrada do SUS no município, como as unidades de saúde e as equipes de Saúde da Família. Não se trata do orçamento de 2027, já publicado em lei própria, e a abertura do crédito, por si só, não comprova despesa executada nem pagamento realizado.",
 "Para o morador, nada muda no acesso: o atendimento segue nas unidades de saúde do município, nos canais habituais da Secretaria Municipal de Saúde. O Portal LivreSom acompanha a execução do reforço e atualiza esta matéria quando houver informação oficial sobre a aplicação dos recursos.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom.",
]
a1 = base_art(slug1,
 "Sombrio abre crédito suplementar de R$ 300 mil para a Atenção Primária em Saúde",
 "Decreto nº 152/2026, publicado em 22 de dezembro, reforça o Fundo Municipal de Saúde com recursos do provável excesso de arrecadação, ainda no orçamento de 2026",
 "Sombrio abriu crédito suplementar de R$ 300 mil para a Atenção Primária em Saúde pelo Decreto nº 152/2026, com recursos do provável excesso de arrecadação",
 "Saúde", "saude", ordem_max + 2,
 "Profissional de saúde aferindo a pressão de uma paciente idosa em unidade de saúde. Imagem ilustrativa",
 "Profissional de saúde de jaleco aferindo a pressão arterial de uma senhora idosa sentada em unidade básica de saúde",
 "Diário Oficial dos Municípios de Santa Catarina — Decreto nº 152/2026, Prefeitura de Sombrio (22/12/2026)",
 corpo1)
audio(a1["audio"], a1["titulo"] + ". " + " ".join(corpo1), VOZ_SAUDE)
novos.append((a1, cards("🩺 Crédito para a Atenção Primária de Sombrio", [
 ("💰 R$ 300 mil", "Valor integral para a dotação da Atenção Primária em Saúde do Fundo Municipal de Saúde"),
 ("📜 Decreto nº 152/2026", "Assinado pela prefeita Gislane Dias da Cunha e publicado em 22 de dezembro, em vigor desde a publicação"),
 ("📈 Provável excesso de arrecadação", "Recursos do que o município arrecadou acima do previsto, com base na Lei Orçamentária nº 2.790/2025"),
 ("🏥 Orçamento de 2026", "Reforço de dotação autorizada — não é o orçamento de 2027 nem comprova despesa já executada"),
]), "<p>A Prefeitura de Sombrio abriu"))

# ---------- 2) SOMBRIO: LEI AUTORIZA DOAÇÃO DE CAMINHÃO À COOPERSOMBRIO ----------
slug2 = "sombrio-lei-2838-autoriza-doacao-caminhao-agrale-2011-coopersombrio"
assert slug2 not in slugs, "slug2 ja existe"
capa("media-generation-foto-jornal-stica-realista-hor-0-1c5108cb-e29e-42b3-923d-07bf28a82cc9.webp", slug2)
corpo2 = [
 "Uma lei municipal autoriza a Prefeitura de Sombrio a doar um caminhão à CooperSombrio, a Cooperativa Mista de Agricultores Familiares de Sombrio. A Lei nº 2.838/2026 foi aprovada pela Câmara de Vereadores em 14 de dezembro, sancionada pela prefeita Gislane Dias da Cunha em 15 de dezembro e publicada na terça-feira, 22 de dezembro, no Diário Oficial dos Municípios de Santa Catarina, entrando em vigor na publicação.",
 "O veículo especificado na lei é um caminhão Agrale 6000 D, de cabine fechada, ano de fabricação e modelo 2011, a diesel, de cor branca, que consta do registro patrimonial da Prefeitura. A doação deve ser feita mediante termo de doação de uso específico, e o setor de Patrimônio do município fica autorizado a dar a baixa patrimonial correspondente.",
 "Pela lei, o caminhão será de uso exclusivo das atividades de apoio aos agricultores familiares de Sombrio, no auxílio ao transporte dos produtos deles, e as ações decorrentes não resultarão em ônus para o município. A lei é a autorização para a doação: a efetivação depende da assinatura do termo, e o Portal LivreSom atualiza esta matéria quando houver confirmação oficial da entrega.",
 "O caminhão é um veículo diferente da Fiat Fiorino que a cooperativa recebeu em julho deste ano, em ato da Prefeitura com recursos de emenda parlamentar. São dois reforços distintos para o trabalho da CooperSombrio junto aos agricultores familiares da região.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina e da Prefeitura de Sombrio. Narração: repórter do Portal LivreSom.",
]
a2 = base_art(slug2,
 "Sombrio: lei autoriza doação de caminhão Agrale 2011 à CooperSombrio",
 "Lei nº 2.838/2026, sancionada em 15 de dezembro e publicada em 22, prevê termo de doação de uso específico para apoiar o transporte de produtos da agricultura familiar",
 "Lei nº 2.838/2026 autoriza a Prefeitura de Sombrio a doar um caminhão Agrale 6000 D 2011 à CooperSombrio para apoiar o transporte da agricultura familiar",
 "Agricultura", "agricultura", ordem_max + 1,
 "Caminhão branco carregado com caixas de hortaliças ao lado de horta de agricultura familiar. Imagem ilustrativa",
 "Caminhão branco de carroceria de madeira carregado com caixas de hortaliças verdes ao lado de uma horta, com agricultores trabalhando ao fundo",
 "Diário Oficial dos Municípios de Santa Catarina — Lei nº 2.838/2026, Prefeitura de Sombrio (22/12/2026); Prefeitura de Sombrio (julho/2026)",
 corpo2)
audio(a2["audio"], a2["titulo"] + ". " + " ".join(corpo2), VOZ_PADRAO)
novos.append((a2, cards("🚛 Caminhão para a CooperSombrio", [
 ("📜 Lei nº 2.838/2026", "Aprovada pela Câmara em 14 de dezembro, sancionada em 15 e publicada em 22 de dezembro"),
 ("🚚 Agrale 6000 D 2011", "Caminhão de cabine fechada, a diesel, cor branca, do patrimônio da Prefeitura"),
 ("🌱 Uso exclusivo", "Apoio aos agricultores familiares de Sombrio, no transporte dos produtos, sem ônus para o município"),
 ("✍️ Autorização, não entrega", "A doação depende do termo de doação de uso específico; a entrega ainda precisa de confirmação oficial"),
]), "<p>Uma lei municipal autoriza"))

for art, *_ in reversed(novos):
    dados.insert(1, art)
print("topo:", [d["slug"] for d in dados[:8]])

# ---------- 4) SUPERLUA: SERVIÇO DO PARQUE ASTRONÔMICO DE CRICIÚMA ----------
SLUG_LUA = "superlua-natalina-quarta-23-dezembro-sombrio-balneario-gaivota"
UPD_LUA = (f"Atualização — 23/12/2026 hr{HORA}: quem quiser observar a Superlua com estrutura nesta quarta-feira (23) "
 "tem uma opção gratuita na região. O Parque Astronômico Municipal Albert Einstein, em Criciúma, abre os portões "
 "hoje, das 20h às 21h, para a observação do fenômeno, sem necessidade de agendamento, conforme a Prefeitura de "
 "Criciúma. A realização depende das condições climáticas e da visibilidade do céu e pode ser cancelada se o tempo "
 "não colaborar. Em Sombrio e Balneário Gaivota, a observação segue a olho nu, de graça, a partir do anoitecer, "
 "olhando para o horizonte leste, sobre o mar; a Lua cheia atinge o pico às 22h28, no horário de Brasília.")
SUB_LUA_OLD = ("Última Superlua do ano, a Lua Fria, pode parecer até 14% maior e 30% mais brilhante; "
               "observação é gratuita, a olho nu, a partir do anoitecer olhando para o horizonte leste")
SUB_LUA = ("Última Superlua do ano, a Lua Fria, pode parecer até 14% maior e 30% mais brilhante; em Criciúma, "
           "o Parque Astronômico abre hoje das 20h às 21h, de graça e sem agendamento, se o céu colaborar")

# ---------- 3) FAMÍLIA ACOLHEDORA: ESCLARECIMENTO NA MESMA URL ----------
SLUG_FAM = "balneario-gaivota-inaugura-familia-acolhedora-sexta-turimar"
UPD_FAM = (f"Atualização — 23/12/2026 hr{HORA}: para o morador não confundir os serviços, vale o que diz a lei que "
 "reorganizou o Família Acolhedora em Balneário Gaivota. A Lei Municipal nº 1.456, de 27 de maio de 2026, destina o "
 "Serviço de Acolhimento em Família Acolhedora a crianças e adolescentes de 0 a 18 anos incompletos e a pessoas "
 "idosas a partir de 60 anos, em situação de risco ou com vínculos familiares fragilizados ou rompidos. O "
 "acolhimento é temporário e acontece na casa de uma família previamente cadastrada, selecionada, capacitada e "
 "acompanhada pela equipe técnica — não é um abrigo na sede inaugurada, e a família acolhedora não se confunde com "
 "adoção ou guarda definitiva. Para crianças e adolescentes, o acolhimento depende de decisão ou autorização "
 "judicial; para pessoas idosas, de avaliação técnica da equipe do serviço, com comunicação aos órgãos competentes "
 "quando necessário. A nota oficial da inauguração citou também mulheres vítimas de maus-tratos ou violência "
 "doméstica, público que não está previsto na lei do Família Acolhedora: o acolhimento de mulheres em situação de "
 "violência é um serviço institucional regionalizado, distinto do acolhimento familiar, conforme a Secretaria de "
 "Estado da Assistência Social, Mulher e Família. Se a nova sede também faz acolhimento ou encaminhamento "
 "especializado de mulheres é um esclarecimento que a Secretaria Municipal de Assistência Social ainda precisa "
 "confirmar oficialmente; o Portal LivreSom atualiza esta mesma matéria assim que houver essa confirmação. "
 "Quem estiver em risco imediato deve ligar 190; "
 "para orientação e denúncia de violência contra a mulher, o Ligue 180 atende de graça, todos os dias.")
SUB_FAM_OLD = ("Sede na Rua Espírito Santo, nº 1125, foi entregue nesta sexta-feira (18); serviço acolhe crianças, "
               "adolescentes e idosos em famílias cadastradas")
SUB_FAM = ("Sede na Rua Espírito Santo, nº 1125, foi entregue na sexta-feira (18); pela lei municipal, o acolhimento "
           "em famílias cadastradas é para crianças, adolescentes e idosos — entenda quem pode ser atendido e como")

def atualizar(slug, upd, sub_old, sub_new, ancora, cards_html, audio_nome, audio_texto, voz,
              fonte_add, resumo_add=None):
    pag_path = BASE / "noticias" / f"{slug}.html"
    pag = pag_path.read_text(encoding="utf-8")
    assert "Atualização — 23/12/2026" not in pag, slug + " ja atualizado"
    assert sub_old in pag, slug + " subtitulo"
    pag = pag.replace(sub_old, sub_new)
    assert ancora in pag, slug + " ancora"
    pag = pag.replace(ancora, cards_html + f"<p>{upd}</p>\n        " + ancora, 1)
    pag = re.sub(r'"dateModified": "[^"]+"',
                 f'"dateModified": "2026-12-23T{HORA}:00-03:00"', pag, count=1)
    velho_audio = re.search(r'portal:audio" content="/audios/([^"]+)"', pag).group(1)
    pag = pag.replace("/audios/" + velho_audio, "/audios/" + audio_nome)
    travas(pag, slug)
    pag_path.write_text(pag, encoding="utf-8")
    print("pagina atualizada", slug, len(pag), "audio", velho_audio, "->", audio_nome)
    for r in dados:
        if r["slug"] == slug:
            r["subtitulo"] = sub_new
            if resumo_add:
                r["resumo"] = r["resumo"].rstrip(".") + resumo_add
            r["audio"] = audio_nome
            r["label"] = r["label"].split(" · atualizado")[0] + f" · atualizado 23/12, {HORA}"
            if fonte_add not in r.get("fonte_nome", ""):
                r["fonte_nome"] = r.get("fonte_nome", "") + fonte_add
            corpo = r.get("corpo") or []
            r["corpo"] = [upd] + corpo
            break
    else:
        raise SystemExit("slug nao encontrado " + slug)
    audio(audio_nome, audio_texto, voz)

atualizar(SLUG_LUA, UPD_LUA, SUB_LUA_OLD, SUB_LUA,
          "<p>⏳ Validade desta informação",
          cards("🔭 Superlua hoje (23) — onde observar", [
           ("🌕 Pico às 22h28", "Lua cheia desta quarta-feira, 23 de dezembro, no horário de Brasília — a maior Superlua de 2026"),
           ("🔭 Criciúma: 20h às 21h", "Parque Astronômico Municipal Albert Einstein aberto hoje, de graça e sem agendamento"),
           ("☁️ Depende do céu", "A observação no parque pode ser cancelada se o tempo e a visibilidade não colaborarem"),
           ("🌊 Sombrio e Gaivota", "A olho nu, de graça, a partir do anoitecer, olhando para o horizonte leste, sobre o mar"),
          ]),
          SLUG_LUA + "-v2.mp3",
          "Superlua antes do Natal: hoje, quarta-feira, 23 de dezembro, o Parque Astronômico de Criciúma abre das "
          "20h às 21h para observação gratuita, sem agendamento, se o céu colaborar. " + UPD_LUA +
          " Por Maikon Cristian — Portal LivreSom, com informações do Observatório Nacional e da Prefeitura de "
          "Criciúma. Narração: repórter do Portal LivreSom.",
          VOZ_CURIOS,
          "; Prefeitura de Criciúma (22/12/2026)",
          resumo_add=". Em Criciúma, o Parque Astronômico abre hoje (23), das 20h às 21h, para observação gratuita sem agendamento, se o céu colaborar.")

atualizar(SLUG_FAM, UPD_FAM, SUB_FAM_OLD, SUB_FAM,
          "<p>Atualização — 18/12/2026",
          cards("🏠 Família Acolhedora da Gaivota — quem a lei atende", [
           ("🧒 Crianças e adolescentes", "De 0 a 18 anos incompletos, afastados do convívio familiar — o acolhimento depende de decisão ou autorização judicial"),
           ("👵 Pessoas idosas", "A partir de 60 anos, com direitos ameaçados ou vínculos fragilizados — depende de avaliação técnica da equipe"),
           ("👨‍👩‍👧 Na casa da família acolhedora", "Acolhimento temporário em família cadastrada, selecionada e capacitada — não é abrigo na sede nem adoção"),
           ("⚠️ Mulheres em violência", "Não estão previstas na lei deste serviço; o acolhimento delas é institucional regionalizado, outro serviço. Risco imediato: 190. Orientação: Ligue 180"),
          ]),
          SLUG_FAM + "-v3.mp3",
          "Balneário Gaivota: Família Acolhedora, quem a lei atende e como funciona o acolhimento. " + UPD_FAM +
          " Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota, da Lei "
          "Municipal número 1.456, de 2026, e da Secretaria de Estado da Assistência Social, Mulher e Família. "
          "Narração: repórter do Portal LivreSom.",
          VOZ_PADRAO,
          "; Lei Municipal nº 1.456/2026 (DOM/SC, 27/05/2026); Secretaria de Estado da Assistência Social, Mulher e Família (SAS/SC)")

# ---------- páginas novas + sitemaps ----------
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art, t_cards, ancora in novos:
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, art["slug"]
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['slug']}-20261223.webp",
                            f"https://portal.livresom.com/images/{art['slug']}-20261223-og.jpg")
    travas(pagina, art["slug"])
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>",
            f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n"
            "    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n"
     f"      <news:publication_date>2026-12-23T{HORA}:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    if u not in sn:
        sn = sn[:idx] + entrada + sn[idx:]

for slug in (SLUG_LUA, SLUG_FAM):
    u = f"https://portal.livresom.com/noticias/{slug}.html"
    sm = re.sub(r"(<loc>" + re.escape(u) + r"</loc>\s*<lastmod>)[^<]+(</lastmod>)",
                r"\g<1>2026-12-23\g<2>", sm)

limite = agora - timedelta(hours=48)
blocos = re.findall(r"  <url>.*?\n  </url>\n", sn, re.S)
vistos, manter, removidos = set(), [], []
for b in blocos:
    loc = re.search(r"<loc>([^<]+)</loc>", b).group(1)
    dt = datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>", b).group(1))
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=5):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", removidos)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:8]])
print("HORA_FINAL", HORA)
