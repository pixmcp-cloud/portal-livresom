#!/usr/bin/env python3
"""Edição das 10h de segunda, 21/12/2026 — IFSC nova (549) + Jacinto (548) + tempo (552)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

def audio(slug_mp3, voz, texto):
    mp3 = BASE / "audios" / slug_mp3
    if mp3.exists():
        print("audio existe", slug_mp3); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = texto.replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", slug_mp3, x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert voz in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", slug_mp3, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"

# ---------- IFSC (nova, item 549) ----------
SLUG = "ifsc-ararangua-criciuma-cadastro-reserva-graduacao-inscricoes-gratuitas"
assert SLUG not in {d["slug"] for d in dados}
CORPO = [
 "⏳ Validade deste aviso: inscrições de segunda-feira, 21/12/2026, a 21/01/2027, e envio eletrônico de documentos até 22/01/2027 (Edital nº 35/Deing/2027/1 do IFSC). Depois disso, considere encerrado e confira a atualização mais recente.",
 "Quem concluiu o ensino médio e quer tentar uma vaga gratuita de graduação em 2027 já pode se inscrever no cadastro de reserva do Instituto Federal de Santa Catarina (IFSC). As inscrições abriram nesta segunda-feira (21), são gratuitas e valem para 56 cursos em 21 câmpus, com seleção pelo histórico escolar, sem prova. Na região, o Câmpus Araranguá oferece Design de Moda e Licenciatura em Física, os dois à noite; o Câmpus Criciúma tem Engenharia Civil, Engenharia Mecatrônica e Licenciatura em Química.",
 "É cadastro de reserva: o candidato classificado só é chamado se sobrarem vagas das chamadas regulares para ingresso no primeiro semestre de 2027. A primeira chamada está prevista para 17 de fevereiro de 2027, a partir das 18h, se houver vagas. A classificação usa as notas de Língua Portuguesa e Matemática do último ano do ensino médio, ou a certificação pelo Enem (edições de 2009 a 2016, 2025 e 2026) e pelo Encceja (2017 a 2026).",
 "Serviço — onde: Portal de Inscrições do IFSC, pela internet, escolhendo um único câmpus e curso; quem não tem internet pode usar os computadores dos câmpus, nos horários de atendimento de cada unidade. Quando: inscrições de 21 de dezembro de 2026 a 21 de janeiro de 2027; documentos até 22 de janeiro de 2027; resultado preliminar da análise documental em 10 de fevereiro de 2027. Quanto custa: nada — não há taxa de inscrição nem mensalidade. Como participar: acessar o Portal de Inscrições, clicar em “Quero me inscrever”, responder aos questionários socioeconômico e do Sistema de Cotas e enviar o histórico escolar e os documentos pelo formulário do câmpus escolhido.",
 "Por Maikon Cristian — Portal LivreSom, com informações do IFSC (Edital nº 35/Deing/2027/1). Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": SLUG,
 "titulo": "IFSC Araranguá e Criciúma: inscrições gratuitas para cadastro de reserva em graduação abrem hoje; veja os cursos",
 "subtitulo": "Seleção pelo histórico escolar, sem prova e sem taxa; em Araranguá são Design de Moda e Física, e em Criciúma, Engenharias Civil e Mecatrônica e Química",
 "resumo": "IFSC abriu nesta segunda (21) as inscrições gratuitas do cadastro de reserva para graduação em 2027, com cursos em Araranguá e Criciúma e seleção pelo histórico escolar",
 "cidade": "Araranguá", "cidade_key": "ararangua", "cidades_keys": ["ararangua", "criciuma"],
 "categoria": "Educação", "categoria_key": "educacao",
 "data": "2026-12-21", "hora": "10:00",
 "imagem": SLUG + "-20261221.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Estudantes universitários com mochilas e cadernos chegando à entrada de um câmpus de instituto federal em manhã de verão",
 "fonte_nome": "IFSC, Edital nº 35/Deing/2027/1 (cadastro de reserva para cursos de graduação 2027)",
 "fonte_url": "", "destaque": False, "secao": "grid",
 "ordem": max(d.get("ordem", 0) for d in dados) + 1,
 "label": "Educação · Araranguá · 21/12, 10:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SLUG + ".mp3", "corpo": CORPO,
}
audio(SLUG + ".mp3", "avocado_v2:vdc_5723_pt_br_2324b424", art["titulo"] + ". " + " ".join(CORPO[1:]))
dados = [dados[0], art] + dados[1:]
pagina = gp.render_artigo(art, dados)
assert pagina.count('name="portal:audio"') == 1
cards = (CARDS_CSS + '<h2 class="pl-servico-titulo">🎓 Cursos na região e prazos</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>📍 Araranguá</b><span>Design de Moda (noite, 3 anos) e Licenciatura em Física (noite, 4 anos)</span></div>'
 '<div class="pl-servico-card"><b>📍 Criciúma</b><span>Engenharia Civil (integral), Engenharia Mecatrônica (manhã) e Licenciatura em Química (noite)</span></div>'
 '<div class="pl-servico-card"><b>🗓️ Inscrições</b><span>De 21/12/2026 a 21/01/2027, pela internet, gratuitas e sem prova</span></div>'
 '<div class="pl-servico-card"><b>📄 Documentos</b><span>Envio eletrônico até 22/01/2027; resultado preliminar em 10/02/2027</span></div>'
 '<div class="pl-servico-card"><b>⚠️ Cadastro de reserva</b><span>A vaga só se confirma se sobrarem lugares; 1ª chamada em 17/02/2027, se houver vagas</span></div>'
 '</div>')
marcador = "É cadastro de reserva"
assert marcador in pagina
pagina = pagina.replace(f"<p>{marcador}", cards + f"<p>{marcador}", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{SLUG}-20261221.webp",
                        f"https://portal.livresom.com/images/{SLUG}-20261221-og.jpg")
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina ifsc", len(pagina), "ordem", art["ordem"])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-21</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-21T10:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 "      <news:keywords>Araranguá, Criciúma, Educação</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")

# ---------- JACINTO MACHADO (atualização, item 548) ----------
JAC = "jacinto-machado-processo-seletivo-94-vagas-inscricoes-27-dezembro"
upd_jac = ("Atualização — 21/12/2026 hr10:00: a Justiça suspendeu parte dos processos seletivos da Prefeitura de Jacinto Machado. "
 "Em cumprimento a decisão da Vara Única da Comarca de Turvo, na Ação Civil Pública nº 5000205-90.2025.8.24.0076, a Prefeitura comunicou "
 "a suspensão parcial do Edital nº 02/2026, de Agente Comunitário de Saúde e Agente de Combate a Endemias; a suspensão do Edital nº 03/2026, "
 "exceto para os cargos de Assistente Social e Médico Veterinário; e a suspensão integral do Edital nº 04/2026. O Edital nº 01/2026, da Educação, "
 "não está na suspensão. O comunicado oficial foi publicado no Diário Oficial dos Municípios de Santa Catarina em 18 de dezembro e divulgado pela "
 "Prefeitura nesta segunda-feira (21). As inscrições dos seletivos iam até 27 de dezembro, com prova prevista para 9 de janeiro de 2027. "
 "Quem já se inscreveu ou pagou taxa de cargo suspenso deve acompanhar os canais oficiais da Prefeitura e da banca organizadora, a Legalle Concursos, "
 "antes de pagar qualquer boleto; o Portal LivreSom atualizará esta matéria assim que houver confirmação sobre inscrições, taxas e novo cronograma. "
 "Serviço — onde: Prefeitura de Jacinto Machado e Legalle Concursos, pela internet. Quando: suspensão comunicada em 18 de dezembro de 2026 e divulgada "
 "em 21 de dezembro; inscrições dos cargos não suspensos até as 18h de 27 de dezembro de 2026. Como se orientar: confira o edital do seu cargo nos canais "
 "oficiais antes de pagar ou se deslocar para a prova.")
for r in dados:
    if r["slug"] == JAC:
        assert not any(b.startswith("Atualização — 21/12/2026 hr10:00") for b in r["corpo"])
        r["titulo"] = "Jacinto Machado: Justiça suspende parte dos processos seletivos da Prefeitura; veja os editais afetados"
        r["subtitulo"] = "Decisão da Vara Única de Turvo atinge os editais 02, 03 e 04/2026; o edital 01/2026, da Educação, segue fora da suspensão e as inscrições vão até 27 de dezembro"
        r["resumo"] = "Prefeitura de Jacinto Machado comunicou a suspensão judicial parcial dos editais 02 e 03/2026 e integral do 04/2026; edital da Educação não foi atingido"
        r["fonte_nome"] = "Prefeitura de Jacinto Machado e Diário Oficial dos Municípios/SC (comunicado de 18/12/2026)"
        r["fonte_url"] = ""
        r["autor"] = "Maikon Cristian"; r["autor_url"] = "/maikon.html"
        r["autor_foto"] = "/maikon-cristian-colunista-20261216-480.webp"
        r["audio"] = JAC + "-v2.mp3"
        r["corpo"] = ["⏳ Validade deste aviso: inscrições dos cargos não suspensos até as 18h de domingo, 27/12/2026; suspensão judicial dos editais nº 02 (parcial), 03 (exceto Assistente Social e Médico Veterinário) e 04/2026 (integral), comunicada em 18/12/2026. Depois disso, considere encerrado e confira a atualização mais recente.",
                      upd_jac] + r["corpo"][1:-1] + \
                     ["Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Jacinto Machado e do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]
        audio(JAC + "-v2.mp3", "avocado_v2:vdc_5723_pt_br_2324b424",
              r["titulo"] + ". " + upd_jac + " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
        pag_jac = gp.render_artigo(r, dados)
        assert pag_jac.count('name="portal:audio"') == 1
        cards_jac = (CARDS_CSS + '<h2 class="pl-servico-titulo">⚖️ O que foi suspenso</h2>'
         '<div class="pl-servico-cards">'
         '<div class="pl-servico-card"><b>⏸️ Edital 02/2026</b><span>Suspensão parcial — Agente Comunitário de Saúde e Agente de Combate a Endemias</span></div>'
         '<div class="pl-servico-card"><b>⏸️ Edital 03/2026</b><span>Suspenso, exceto Assistente Social e Médico Veterinário</span></div>'
         '<div class="pl-servico-card"><b>⛔ Edital 04/2026</b><span>Suspensão integral</span></div>'
         '<div class="pl-servico-card"><b>✅ Edital 01/2026</b><span>Educação — fora da suspensão; inscrições até 27/12, às 18h</span></div>'
         '</div>')
        marcador_jac = "Atualização — 21/12/2026 hr10:00: a Justiça suspendeu"
        assert marcador_jac in pag_jac
        pag_jac = pag_jac.replace(f"<p>{marcador_jac}", cards_jac + f"<p>{marcador_jac}", 1)
        (BASE / "noticias" / f"{JAC}.html").write_text(pag_jac, encoding="utf-8")
        print("jacinto pagina", len(pag_jac))

# ---------- TEMPO (atualização, item 552) ----------
TEMPO = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
upd_tempo = ("Atualização — 21/12/2026 hr10:00: a semana do Natal em Sombrio, Balneário Gaivota e em toda a AMESC será de calor intenso, "
 "com temporais típicos de verão entre a tarde e a noite, segundo o boletim nº 355/2026 da Defesa Civil de Santa Catarina, divulgado nesta "
 "segunda-feira (21) às 5h. Hoje, primeiro dia do verão — a estação começa oficialmente às 17h50 —, o tempo fica firme de manhã, as máximas "
 "passam dos 30 graus e voltam os temporais isolados entre a tarde e o início da noite, com risco baixo; a Epagri/Ciram mantém aviso válido "
 "até as 22h. Na terça-feira (22), uma frente fria vinda do Rio Grande do Sul favorece temporais a partir das áreas de divisa, com o Litoral "
 "Sul entre as regiões de destaque, risco baixo a moderado e máximas perto de 35 graus no sul. Na quarta-feira (23), o Litoral Sul pode chegar "
 "a 38 graus, com temporais entre a tarde e a noite. Na quinta (24) e na sexta-feira (25), dias típicos de verão, com máximas acima de 35 graus "
 "no sul e risco moderado a alto para ocorrências associadas ao calor intenso. "
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: semana de 21 a 25 de dezembro de 2026, com temporais principalmente à "
 "tarde e à noite; aviso da Epagri/Ciram até as 22h desta segunda (21). Como se proteger: hidrate-se, use protetor solar, evite exposição "
 "prolongada ao sol e, em rajadas de vento, não se abrigue debaixo de árvores. Em emergência, ligue 199, da Defesa Civil, ou 193, do Corpo de "
 "Bombeiros; para receber alertas por SMS, envie o CEP para 40199.")
pag = (BASE / "noticias" / f"{TEMPO}.html").read_text(encoding="utf-8")
assert "hr10:00" not in pag
ancora = "<p>Atualização — 21/12/2026 hr08:00"
assert ancora in pag
pag = pag.replace(ancora, f"<p>{upd_tempo}</p>\n        " + ancora, 1)
pag = pag.replace("/audios/" + TEMPO + "-v11.mp3", "/audios/" + TEMPO + "-v12.mp3")
assert pag.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{TEMPO}.html").write_text(pag, encoding="utf-8")
audio(TEMPO + "-v12.mp3", "avocado_v2:vdc_5723",
      "Semana do Natal em Sombrio e Balneário Gaivota: calor de até 38 graus no sul e temporais de verão à tarde. " + upd_tempo +
      " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
for r in dados:
    if r["slug"] == TEMPO:
        r["titulo"] = "Semana do Natal em Sombrio e Balneário Gaivota: calor de até 38°C no sul de SC e temporais de verão à tarde"
        r["subtitulo"] = "Boletim nº 355/2026 da Defesa Civil prevê máximas perto de 35°C na terça (22), até 38°C no Litoral Sul na quarta (23) e temporais entre a tarde e a noite"
        r["resumo"] = "Semana do Natal com calor intenso e temporais de verão à tarde em Sombrio, Balneário Gaivota e na AMESC, segundo a Defesa Civil de SC"
        r["audio"] = TEMPO + "-v12.mp3"
        r["corpo"] = [r["corpo"][0], upd_tempo] + r["corpo"][1:]
        print("tempo json atualizado")

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])
