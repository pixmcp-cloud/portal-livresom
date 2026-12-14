# Rotina Instagram @portal.livresom — Log

Carrossel (feed) + story a cada 3h (08:00–20:00), com as principais notícias do Portal LivreSom. Resumo no Instagram, matéria completa só no site. Script: `gerar-post.py`. Cron: `portal-livresom-instagram-3h`.

## Fotos reais / trava de capa inédita (regra do Maikon, 10/12 23:36; correção 13/12/2026 22:46)
Manter SEMPRE o padrão visual da estreia. Capa/slide sempre INÉDITO — nunca repetir foto, nem com crop/texto/nome diferente; foto genérica de cidade nunca é padrão repetido; desenho/vetor/cartoon proibido.
- A imagem PRÓPRIA da matéria no site (foto real ou foto-realista "ilustrativa" do assunto) sempre vence — inclusive `imagem_tipo` "real".
- Biblioteca temática em `instagram/fotos-reais/` (`reveillon-praia-fogos.jpg`, Clube Candeias; `monumento-gaivota.jpg`, Gaivota Loteamentos) é só ÚLTIMO recurso, quando a matéria não tem imagem própria utilizável, e só se nunca usada. As duas já repetiram na grade (auditoria 13/12/2026: monumento em 3 capas + 8 slides internos) e estão bloqueadas no registro.
- Causa raiz corrigida em 13/12/2026: o `gerar-post.py` trocava automaticamente toda matéria de Gaivota (e réveillon) com imagem ilustrativa pela mesma foto temática, mesmo com imagem própria do assunto no site. Agora ele mantém `instagram/fotos-usadas.json` (sha256 + hash perceptual dHash — reconhece a mesma foto em outro formato/crop leve; semeado com 160 fotos já usadas, derivadas do `log.json` pela lógica antiga) e PULA/TROCA matéria cuja única imagem é repetida ou desenho, com alerta alto em stderr + `instagram/alertas-capa.log` + campo `alertas` do JSON de saída. Sem matéria válida, sai com código 2 e não marca nada no log. Interface dos crons intacta (`--n`); novos `--dry-run`, `--out-dir` e `--slugs` para teste sem marcar log/registro.
- Para o bloqueio de desenho funcionar, imagem de desenho/vetor/cartoon no site deve vir com `imagem_tipo: "desenho"` (ou crédito/alt dizendo desenho/vetor/cartoon); "ilustrativa" é tratada como foto-realista do assunto, padrão atual do site.

## 2026-12-10 23:25 — estreia
- Bio definida: "Portal LivreSom 📰 | Notícias do sul de SC e AMESC | Sombrio • Gaivota • Araranguá 🌐 portal.livresom.com"
- Link na bio: https://portal.livresom.com (título "Portal LivreSom")
- Carrossel (5 slides): https://www.instagram.com/p/Dgyp80YCX-N/ (media 18157185508553948)
  1. Rede Salvetti inaugura unidade atacadista em Balneário Gaivota
  2. Ex-Chapecoense pode ser a primeira novidade do Criciúma para 2027
  3. Passo de Torres terá Banda Indústria Nacional na virada, na beira-mar
  4. Arroio do Silva terá Jonas & Thiago, fogos e Banda Matusa na virada
  5. Réveillon de Araranguá terá show da Dazaranha no Morro dos Conventos
- Story (Salvetti): media 17963886192257458

## 2026-12-11 01:43 — lançamento junto com o portal (10 matérias novas)
- Carrossel (5 slides): media_fbid 18110960507334008
  1. Criciúma campeã inédita do Catarinense Feminino
  2. Proerd certifica 228 estudantes em Arroio do Silva
  3. Meleiro recebe nova ambulância
  4. Viva o Natal em Araranguá e Sombrio
  5. SAMAE Araranguá balanço 2026 / obras 2027
- Story: media_fbid 18113738222621030
- Regra aplicada: lançamento junto com o portal (ordem do Maikon 01:29).

## 2026-12-11 03:20 — Lançamento GTA 6 (portal + Instagram)
- Carrossel: media 18018314879995286 (GTA 6, Papai Noel Torres, Temporal sul SC, Criciúma Série A, Rodovida PRF)
- Story: media 17993118987081238 (GTA 6)
- Nota: gerador pegou o GTA 6 só depois de corrigir ordem 0→11 (ordem menor = mais antigo no gerador). Carrosséis 0317/0320 descartados.

## 2026-12-11 04:19 — Lançamento Maracajá (portal + Instagram)
- Carrossel: media 18124392724958282 (Maracajá leilão, homem embriagado Criciúma, jovem detido Criciúma, licitação rodovia Sombrio-Gaivota, MPF pedágio BR-101)
- Story: Maracajá (leilão da prefeitura)

## 2026-12-11 08:00 — Rodada 3h
- Carrossel: media 18170860429487921 (tráfico Januária Sombrio, policial penal Araranguá, pista skate Torres, PRF 80kg maconha Torres, Festa do Peixe Gaivota esclarecimento)
- Story: media 18147719821616851 (matéria principal: tráfico Januária, Sombrio)

## 2026-12-11 09:00 — Edição 09h (portal + Instagram)
- Carrossel: media 18117242713890442 (goleiro Gabriel Vasconcelos, Fototeca Criciúma, furto energia Gaivota, Gaivota 31 anos, Bom Pastor Araranguá)
- Story: media 18112842644278247 (goleiro Gabriel Vasconcelos)
- Portal: 2 matérias novas no ar e verificadas (página/MP3/imagem 200, hash MP3 igual); commit e129731; Log Mestre atualizado (f186520).

## 2026-12-11 10:45 (Brasília) — Lançamento matéria especial Telemensagem Alpha
- Carrossel: media 17929919988202715 (Telemensagem Alpha/Curiosidades, árvore de crochê Passo de Torres, fiscalização alimentos Torres, Natal Torres bairros, jovem afogado Araranguá)
- Story: media 17912861106670303 (Telemensagem Alpha)
- Slides carrossel-20261211-1341-1..5-limpo.jpg, story-20261211-1341-limpo.jpg (metadados limpos)

## 2026-12-11 11:00 — Rodada 3h BLOQUEADA (403)
- Carrossel gerado (carrossel-20261211-1357-1..5.jpg + story-20261211-1357.jpg): Sábado Mais Araranguá, Novos Caminhos, Proerd Passo de Torres, Telemensagem Alpha, goleiro Gabriel Vasconcelos.
- Publicação recusada: HTTP 403 "Instagram Account Action Required" — nada publicado; story não tentado. Slugs removidos do log.json para voltar na próxima rodada. Maikon precisa abrir o @portal.livresom no app e verificar a restrição.

## 2026-12-11 11:46 — Lançamento Surf Eficiente (portal + Instagram tentado)
- Portal: matéria publicada e verificada ao vivo (surf-eficiente-dia-nacional-surf-pessoa-deficiencia-balneario-gaivota).
- Instagram: carrossel gerado com o Surf Eficiente na frente (carrossel-20261211-1446), metadados limpos, mas publicação RECUSADA de novo pelo Instagram (HTTP 403 Account Action Required). Nada publicado; story não tentado para não insistir no bloqueio. Slugs removidos do log.json para a próxima rodada; slug da Alpha mantido no log (já publicada às 10:42). Maikon precisa abrir o @portal.livresom no app e resolver a verificação.

## 2026-12-11 12:00 — Edição 12h (portal publicado; Instagram bloqueado)
- Portal: 2 matérias novas no ar e verificadas (Operação Além da Divisa, Passo de Torres/Torres; limpeza de rios em Criciúma), com MP3 e imagem HTTP 200 e hash de MP3 igual ao local. Commit 4865aee.
- Instagram: carrossel gerado (carrossel-20261211-1507-1..5-limpo.jpg + story-20261211-1507-limpo.jpg, metadados limpos), publicação RECUSADA de novo (HTTP 403 Account Action Required). Nada publicado; story não tentado. Slugs removidos do log.json para a próxima rodada. Maikon precisa abrir o @portal.livresom no app e resolver a verificação.

## 2026-12-11 14:00 — Rodada 3h BLOQUEADA (403)
- Carrossel gerado (carrossel-20261211-1658-1..5-limpo.jpg + story-20261211-1658-limpo.jpg, metadados limpos): Operação Além da Divisa, limpeza de rios Criciúma, Surf Eficiente, goleiro Gabriel Vasconcelos, Sábado Mais Araranguá.
- Publicação recusada: HTTP 403 "Instagram Account Action Required" — nada publicado; story não tentado. Slugs removidos do log.json para a próxima rodada. Maikon precisa abrir o @portal.livresom no app e resolver a verificação.

## 2026-12-11 15:00 — Edição 15h (portal publicado; Instagram bloqueado)
- Portal: 13 matérias novas no ar e verificadas (balneabilidade IMA, hospital de Torres, reforços do Criciúma, Amrec/PEC, nascimentos IBGE na divisa, MPSC loteamentos, Operação Verão RS, câmaras Passo/São João, handebol Criciúma, Limpa Fios, Projeto Golfinho Meleiro, comarca Santa Rosa do Sul, futsal vice Copa SC), com MP3 e imagem HTTP 200 e hash de MP3 igual ao local. Commit 2486947. Alpha segue fixada no topo com selo.
- Instagram: carrossel gerado (carrossel-20261211-1813-1..5-limpo.jpg + story-20261211-1813-limpo.jpg, metadados limpos; balneabilidade, hospital Torres, Criciúma reforços, Amrec, nascimentos IBGE), publicação RECUSADA de novo (HTTP 403 Account Action Required). Nada publicado; story não tentado. Slugs removidos do log.json para a próxima rodada. Maikon precisa abrir o @portal.livresom no app e resolver a verificação.

## 2026-12-11 17:00 — Rodada 3h BLOQUEADA (403)
- Carrossel gerado (carrossel-20261211-1958, mesmos slides limpos da geração 1813: balneabilidade IMA, hospital Torres, reforços Criciúma, Amrec/PEC, nascimentos IBGE) + story-20261211-1958.
- Publicação recusada de novo: HTTP 403 "Instagram Account Action Required" — nada publicado; story não tentado. Slugs removidos do log.json para a próxima rodada. Maikon precisa abrir o @portal.livresom no app e resolver a verificação.

## 2026-12-11 18:00 — Edição 18h (portal publicado; Instagram bloqueado)
- Portal: 19 matérias novas no ar e verificadas (pesqueiro Alalunga, júri Criciúma, clima fim de semana, Natal Gaivota, Réveillon Torres, crise da banana, escola Skrabski, centro comunitário Boa Vista, DGT Torres, secretária interina Torres, prova de vida RPPS, Robalo Master, equipamentos agrícolas, AMESC 2027, castrações e Casa da Cultura Sombrio, Defesa Civil Turvo, horário São João do Sul, rodovia Alfredo Biava), com MP3 e imagem HTTP 200 e hash de MP3 igual ao local (19/19). Commit 4f2d7e2. Alpha segue fixada no topo com selo.
- Instagram: carrossel gerado uma vez (carrossel-20261211-2113-1..5-limpo.jpg + story-20261211-2113-limpo.jpg, metadados limpos; pesqueiro, júri, clima, Natal Gaivota, Réveillon Torres), publicação RECUSADA de novo (HTTP 403 Account Action Required). Nada publicado; story não tentado. Slugs removidos do instagram/log.json para a próxima rodada. Maikon precisa abrir o @portal.livresom no app e resolver a verificação.

## 2026-12-11 20:00 — Rodada 3h BLOQUEADA (403)
- Carrossel gerado (carrossel-20261211-2257-1..5-limpo.jpg + story-20261211-2257-limpo.jpg, metadados limpos): pesqueiro Alalunga, júri Criciúma, clima fim de semana, Natal Gaivota, Réveillon Torres.
- Publicação recusada de novo: HTTP 403 "Instagram Account Action Required" — nada publicado; story não tentado. Slugs removidos do log.json para a próxima rodada. Maikon precisa abrir o @portal.livresom no app e resolver a verificação.

## 2026-12-11 21:00 — Edição 21h (portal publicado; Instagram bloqueado)
- Portal: 13 matérias novas no ar e verificadas (temporais domingo Defesa Civil, roubos residências Criciúma, Ponte Anita Garibaldi, Natal Encantado Jacinto Machado, goleiro Gabriel Vasconcelos, Campus UCS Torres, Papai Noel nos Bairros Torres, Sebrae Prata Torres, monumento maçônico Torres, processo seletivo professores Criciúma, Dezembro Vermelho Araranguá, casa Próspera Criciúma, invasão Pinheirinho), 106 registros, MP3 13/13 HTTP 200 audio/mpeg com hash igual ao local, imagens HTTP 200. Commit d969427. Alpha segue fixada no topo com selo.
- Instagram: carrossel gerado uma vez (carrossel-20261212-0011-1..5-limpo.jpg + story-20261212-0011-limpo.jpg, metadados limpos; temporais domingo, roubos Criciúma, Ponte Anita Garibaldi, Natal Jacinto Machado, goleiro Vasconcelos), publicação RECUSADA de novo (HTTP 403 Account Action Required). Nada publicado; story não tentado. Slugs removidos do instagram/log.json para a próxima rodada. Maikon precisa abrir o @portal.livresom no app e resolver a verificação.

## 2026-12-11 23:00 — Rodada @portal.livresom pulada
- Fora do horário de publicação (08:00–20:00 Brasília). Nada publicado.

## 2026-12-12 00:00 — Edição da meia-noite (portal + Instagram publicados)
- Portal: 11 matérias novas no ar e verificadas (Alalunga V cinco altas, Coopera cidadão honorário, comércio Criciúma Natal, novos gestores Criciúma, Natal Solidário, Refis, nota de aluguel 2027, sensores de glicose, vereador viagem/desconto, folha Criciúma 2027, Proerd 529), 117 registros, MP3 11/11 HTTP 200 audio/mpeg com hash igual ao local, imagens HTTP 200. Commit e1fc35f. Pin da Alpha expirado: selo Fixado removido do index e destaque retirado.
- Instagram: carrossel gerado uma vez (carrossel-20261212-0308-1..5-limpo.jpg, metadados limpos; Alalunga, Coopera, comércio, gestores, Natal Solidário). post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg1Tb-dD3mZ/ — slugs mantidos no log.json. Story publicado (story-20261212-0308-limpo.jpg, media 18122072468094107).

## 2026-12-12 02:00 — Rodada @portal.livresom pulada
- Fora do horário de publicação (08:00–20:00 Brasília). Nada publicado.

## 2026-12-12 05:00 — Rodada @portal.livresom pulada
- Fora do horário de publicação (08:00–20:00 Brasília). Nada publicado.

## 2026-12-12 06:00 — Edição 06h (portal + Instagram publicados)
- Portal: 17 matérias novas no ar e verificadas (clima sábado/domingo, Alalunga V 53 anos, Papai Noel Araranguá defesa, castrações Gaivota, Proerd 437, JERVA Gaivota, permanências Criciúma, conferência AMESC, Morro dos Conventos, Natal Premiado Torres, acidente SC-290, lei vape Arroio, SIMTO Torres, Encontro Gaúcho, Rua do Balonismo, plantio Rotary, Praia da Meta), 134 registros, MP3 17/17 HTTP 200 audio/mpeg com hash igual ao local, imagens HTTP 200. Commit c4be46c.
- Instagram: carrossel gerado uma vez (carrossel-20261212-0915-1..5-limpo.jpg, metadados limpos; clima, Alalunga, Papai Noel, castrações, Proerd). post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg19bl-jCKD/ — slugs mantidos no log.json. Story publicado (story-20261212-0915-limpo.jpg, media 18138021373820775).

## 2026-12-12 08:00 — Rodada 3h @portal.livresom publicada
- Carrossel gerado uma vez (carrossel-20261212-1057-1..5-limpo.jpg, metadados limpos; JERVA Gaivota, permanências Criciúma, conferência AMESC, Morro dos Conventos, Natal Premiado Torres). post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg2Japqjs5C/ (media 18118756669864314) — slugs mantidos no log.json. Story publicado (story-20261212-1057-limpo.jpg, media 18066110711801166).

## 2026-12-12 09:00 — Edição 09h (portal + Instagram publicados)
- Portal: 7 matérias novas no ar e verificadas (2ª Promotoria MPSC Santa Rosa do Sul, Unesc Vôlei x Sesi Bauru hoje, desfiles de Natal Criciúma Rio Maina/São Luiz/Pinheirinho, Simers mediação TRT hospital de Torres, STJD multa Criciúma R$ 10 mil, Unesc Selo ODS 17 projetos, DSC Rede de Rádios sete emissoras), 141 registros, MP3 7/7 HTTP 200 audio/mpeg com hash igual ao local, imagens HTTP 200. Commit 8a33574.
- Instagram: carrossel gerado uma vez (carrossel-20261212-1207-1..5-limpo.jpg, metadados limpos; MPSC Santa Rosa, Unesc Vôlei, Natal Criciúma, Simers Torres, STJD Criciúma). post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg2RLSAjiCF/ — slugs mantidos no log.json. Story publicado (story-20261212-1207-limpo.jpg, media 18110278766565970).

## 2026-12-12 11:00 — Rodada 3h @portal.livresom publicada
- Carrossel gerado uma vez (carrossel-20261212-1357-1..5-limpo.jpg, metadados limpos, imagens conferidas visualmente; Unesc Selo ODS, DSC Rede de Rádios, acidente SC-290 São João do Sul, vape Arroio do Silva, SIMTO Torres). post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg2d2MAD3CS/ (media 17917582029590012) — slugs mantidos no log.json. Story publicado (story-20261212-1357-limpo.jpg, media 18108332072014085).

## 2026-12-12 12:00 — Edição 12h (portal + Instagram publicados)
- Portal: 6 matérias novas no ar e verificadas (INMET laranja segunda 14, Alalunga V hemodiálise UTI, incêndio Progresso Criciúma, taekwondo Gaivota 40 alunos, dengue Gaivota última etapa, Gaivo Açor 32º Açor), 147 registros, MP3 6/6 HTTP 200 audio/mpeg com hash igual ao local, imagens HTTP 200. Commit 43ecf11.
- Instagram: carrossel gerado uma vez (carrossel-20261212-1507-1..5-limpo.jpg, metadados limpos; INMET, Alalunga, incêndio, taekwondo, dengue). post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg2luo0Ce7r/ — slugs mantidos no log.json. Story publicado (story-20261212-1507-limpo.jpg, media 18132488831515508).

## 2026-12-12 12:52 — Carrossel corrigido do pesqueiro republicado
- Aprovação do Maikon no cartão (12:06); carrossel corrigido publicado (403 falso, verificado no perfil): https://www.instagram.com/p/Dg2q0NpE7hz/ — slide 1 com foto real do Alalunga V (crédito Igor Santiago).
- Story corrigido publicado: media 18103806797548693.
- Fecha a pendência dos 3 carrosséis arquivados em 11/12.

## 2026-12-12 13:07 — Engajamento @portal.livresom (ordem do Maikon: seguir portais/órgãos/celebridades)
- Perfil antes: 2 seguidores, 7 seguindo. Lista verificada de 44 contas em seguir-lista.md (15 portais/notícia, 16 prefeituras, 9 órgãos, 4 locais).
- Seguidas nesta rodada: 7 (@portalc1.com.br, @g1.santacatarina, @nsctotal, @ndmais, @portallitoralsuloficial, @destaque.sc, @jornalrazao). Seguindo agora: 14.
- Lote pausado: cada follow gera cartão de aprovação; cartão de @gaivotaonlinenews pendente desde ~12:58. Restam 37 na lista para continuar após "Permitir sempre".
- Não encontrados: Prefeitura Balneário Arroio do Silva, Contato Sul; Canto da Gaivota ambíguo (só chalés).

## 2026-12-12 14:00 — Rodada 3h @portal.livresom publicada
- Carrossel gerado uma vez (carrossel-20261212-1658-1..5-limpo.jpg, metadados limpos, imagens conferidas visualmente; Gaivo Açor, Grande Encontro Gaúcho Torres, Rua do Balonismo, plantio Praça dos Escoteiros, Praia da Meta utilidade pública). post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg2yZ2YE69H/ (media 18380875969244229) — slugs mantidos no log.json. Story publicado (story-20261212-1658-limpo.jpg, media 18133296017512579).

## 2026-12-12 ~15:00 — Divulgação cruzada do @portal.livresom (autorizada pelo Maikon)
- Card 1080x1920 desenhado por código (PIL + logo oficial): story-divulgacao-portal-2026-12-12.png — "Siga @portal.livresom".
- Story publicado nos 4 perfis: @telemensagemalpha media 18003342038823189; @brasil.inflaveis media 18231960601338027; @flasombrio media 18234534022328338; @foodmakersbrasil media 18128825801314844.

## 2026-12-12 15:00 — Edição 15h (portal + Instagram publicados)
- Portal: 5 matérias novas no ar e verificadas (Defesa Civil Atenção 221 temporais domingo–terça, morte de Jayme Zanatta/Farben, destroços do Alalunga V avistados, quatro reforços encaminhados do Criciúma, Jet Waves em Torres 19–20/12), 152 registros, MP3 5/5 HTTP 200 audio/mpeg com hash igual ao local, imagens HTTP 200. Commit 9d5d48e.
- Instagram: carrossel gerado uma vez (carrossel-20261212-1806-1..5-limpo.jpg, metadados limpos; Defesa Civil, Jayme Zanatta, Alalunga, reforços Criciúma, Jet Waves), legenda com marcações @defesacivilsc, @unescoficial e @criciumaoficial. post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg26SpSEz--/ — slugs mantidos no log.json. Story publicado (story-20261212-1806-limpo.jpg, media 18083316071419774).

## 2026-12-12 15:12 — Reel obras no Giassi (vídeo do Maikon)
- Vídeo do Maikon editado: ruído reduzido (highpass/lowpass/afftdn/compressor), moldura do portal (logo no topo + manchete embaixo), 1080×1920, 36s. Arquivo: reel-obras-giassi-sombrio-2026-12-12.mp4 + capa.
- Cidade: Sombrio/SC (Rádio 93 FM ao lado é emissora de Sombrio; Giassi Centro). Sem informação pública sobre a obra — gancho é o mistério. @giassisupermercados marcado (oficial verificado).
- Reel publicado: media 18076025576604060.

## 2026-12-12 15:15 — Post de apresentação no feed NÃO publicado
- Card criado (apresentacao-portal-feed.jpg, foto exclusiva do Maikon do novo portal da Gaivota), mas o cartão de aprovação foi recusado — publicação não executada, sem nova tentativa.
- 2026-12-12 17:00 BRT — carrossel publicado (403 falso, verificado no perfil) https://www.instagram.com/p/Dg3G_A9jvgv/ + story 18657844159013321; principal: Refis de Criciúma aceita adesão até 23 de dezembro, com redução de até 99% de juros e multas; 5 matérias (refis-criciuma-adesao-ate-23-dezembro, nota-fiscal-aluguel-2027-criciuma-orientacao, sensores-glicose-diabetes-adolescentes-criciuma, vereador-criciuma-viagem-internacional-desconto-salario, criciuma-folha-salarial-1-8-milhao-2027).

## 2026-12-12 18:00 — Edição 18h (portal + Instagram publicados)
- Portal: 5 matérias novas no ar e verificadas (morte de Edmilson, mestre do Alalunga V; Estação Verão dos Bombeiros 17/12; Unesc Vôlei x Sesi Bauru 18h30; FGTS saque calamidade 7 cidades; livro “A infância não espera”), 158 registros, Alpha fixada em 1º (ordem 60), MP3 5/5 HTTP 200 audio/mpeg com hash igual ao local. Commit b059479.
- Instagram: carrossel 20261212-2107 publicado (403 falso, verificado no perfil) https://www.instagram.com/p/Dg3O6peiRbq/ + story media 18583247254076620; marcações @cbmscoficial e @unescoficial.
- 2026-12-12 20:00 — Carrossel + story publicados no @portal.livresom. Principal: Obras no pátio do Giassi, em Sombrio. Carrossel: https://www.instagram.com/p/Dg3bnrsjsGx/ (403 falso, confirmado no perfil). Story media_fbid 18118800311591321. Matérias: obras-patio-giassi-sombrio-o-que-sera, proerd-forma-529-alunos-quatro-cidades-regiao, defesa-civil-temporais-isolados-domingo-13-sul-sc, policia-civil-roubos-residencias-criciuma-suspeito-preso, ponte-anita-garibaldi-duas-faixas-domingo-13. Marcações: @pmscoficial @defesacivilsc @pcsc.noticias.
- 2026-12-12 21:15 — Edição 21h: carrossel 20261213-0014 publicado no @portal.livresom (403 falso, confirmado no perfil) https://www.instagram.com/p/Dg3kaKOk_Bf/ + story media 18452401126193881. Principal: Dazaranha no Natal Encantado de Sombrio. Marcações: @prefeituradesombrio @prefeiturabalneariogaivota.
- 2026-12-12 23:00 — Rodada pulada: fora do horário de publicação (08:00–20:00 BRT). Nada publicado.
- 2026-12-13 00:15 — Edição 00h: carrossel 20261213-0314 publicado no @portal.livresom (403 falso, confirmado no perfil) https://www.instagram.com/p/Dg35A3pDJ3p/ + story media 18076271138685570. Principal: CACS-Fundeb de Balneário Gaivota. Marcações: @prefeiturabalneariogaivota @unescoficial.
- 2026-12-13 02:00 — Rodada pulada: fora do horário de publicação (08:00–20:00 BRT). Nada publicado.
- 2026-12-13 03:34 — Reel da madrugada barrado por limite diário (429) ganhou versão COM sinal oficial: instagram/reels/reel-20261213-madrugada-com-sinal.mp4 (63s, sino cristalino 2s + narração, slides deslocados 2s). Publicar ESTA versão quando o limite liberar, não a sem sinal. Sinal oficial: audio/sinal-oficial-2s.mp3; prefixar com ~/workspace/scripts/prefixar-sinal-portal.py.
- 2026-12-13 05:00 — Rodada pulada: fora do horário de publicação (08:00–20:00 BRT). Nada publicado.
- 2026-12-13 06h — Edição 06h: carrossel 20261213-0918 publicado (403 falso, confirmado no perfil; principal Bom dia AMESC) + story media 18187392043431014. Marcações @defesacivilsc @prefcriciuma @prefeituraararangua. Reel da madrugada (com sinal) e Reel das 06h (reel-20261213-06h-com-sinal.mp4, 45,6s, capa inédita, sinal 3s+2s) barrados por limite diário do Instagram (429) — arquivos prontos, publicar na próxima edição sem regerar, madrugada primeiro.

## 2026-12-13 08:01 — rodada instagram-3h
- Carrossel 5 slides publicado (post-feed retornou 403 falso; confirmado no perfil): https://www.instagram.com/p/Dg4uQcgk0JG/ (post_id 18032021150696776)
- Story publicado: media_fbid 18501731992129251
- Matérias: volei-praia-sub17-dupla-ararangua-brasileiro-saquarema; camerata-florianopolis-concerto-natal-criciuma-17-dezembro; ciass-orcamento-2027-2-5-milhoes-seis-municipios; vaquinha-patricia-porto-passo-de-torres-cirurgia; sao-joao-do-sul-decretos-tributos-2027
- Marcações: @unescoficial, @prefeiturasul.morrogrande, @prefeiturasul.saojoaodosul
- 2026-12-13 09h — Edição 09h: carrossel 20261213-1211 publicado (403 falso, confirmado no perfil) https://www.instagram.com/p/Dg42X5TjkOE/ + story media 18135763297771944. Principal: alerta laranja do INMET em Sombrio/Gaivota. Marcações @defesacivilsc @pmscoficial @prefeituratorres @prefcriciuma. Reel da madrugada (com sinal) tentado de novo e barrado por limite diário (429) — não insistir hoje; fila: madrugada, 06h e gerar o das 09h na próxima edição.
- 2026-12-13 10:21 — Engajamento diário: perfil 6 seguidores / 261 seguindo (início) → 262 seguindo após a tentativa (sem confirmação de qual conta; não marcado na lista). Lote das 37 pendentes travou no cartão de aprovação de follow (sessão expirou aguardando; cartão segue pendente) — 0 follows confirmados nesta rodada. Posts recentes sem comentários (0 nos últimos 21) — nada a responder. Para destravar: Maikon aprovar o cartão com "Permitir sempre" para follows do @portal.livresom.
- 2026-12-13 11:00 — Rodada instagram-3h: carrossel 20261213-1357 (5 matérias, principal formaturas em Jacinto Machado) BARRADO por limite diário do Instagram (429 Daily Limit Reached); story não tentado (parar chamadas em 429). Slugs removidos do log.json para a próxima rodada republicar quando liberar. Slides/story/legenda prontos em instagram/carrossel-20261213-1357-*.jpg, story-20261213-1357.jpg, legenda-20261213-1357.txt.
- 2026-12-13 12h — Edição 12h: carrossel 20261213-1508 publicado (403 falso, confirmado no perfil) https://www.instagram.com/p/Dg5KqvECWxR/ + story media 17916421092657594. Principal: pavimentação Praia das Gaivotas. Marcações @prefeiturabalneariogaivota @criciumaoficial @prefeituraararangua @prefeituratorres. Reel da madrugada com sinal PUBLICADO (media 18394488961235159); Reel das 06h tentado em seguida e barrado por limite diário (429) — fila: 06h; gerar 09h/12h na próxima edição quando liberar, sem insistir hoje.
- 2026-12-13 13:06 — Convite Papai Noel Rua Coberta: carrossel 20261213-1611 publicado (403 falso, confirmado no perfil) https://www.instagram.com/p/Dg5R3zIjBq3/; principal convite-papai-noel-rua-coberta-sombrio-hoje-17h30, foto prefeita Gislaine Cunha divulgação/Prefeitura, marcações @prefeituradesombrio @cdlsombrio.
- 2026-12-13 13:46 — Clube de tiro Araranguá: carrossel 20261213-1650 gerado (principal clube-tiro-ararangua-arrombado-armas-furtadas) BARRADO por limite diário (429); story não tentado. Slugs removidos do log.json para republicar quando liberar, sem regerar.
- 2026-12-13 14:00 — Rodada instagram-3h: carrossel 20261213-1657 (5 matérias, principal clube de tiro arrombado em Araranguá) BARRADO por limite diário do Instagram (429 Daily Limit Reached); story não tentado (parar chamadas em 429). Slugs removidos do log.json para a próxima rodada republicar quando liberar, sem regerar. Slides/story/legenda prontos em instagram/carrossel-20261213-1657-*.jpg, story-20261213-1657.jpg, legenda-20261213-1657.txt. Marcações na legenda: @prefeituradesombrio @unescoficial @prefeituradeturvo.sc.
- 2026-12-13 14h — Reel resumo 4h: fila primeiro, tentado publicar reel-20261213-06h-com-sinal.mp4 (Bom dia AMESC, edição 6h) sem regerar; Instagram barrou de novo por limite diário (429 Daily Limit Reached). Fila mantida (06h), nenhum Reel novo gerado nesta janela; publicar na próxima janela (18h) quando liberar.
- 2026-12-13 15:00 edição horária: sem carrossel novo (limite diário 429, fila clube de tiro); slug pm-apreende-drogas-apartamento-quarta-linha-criciuma aguardando próxima janela, sem gerar.

- 13/12/2026 15:45 — Post de apresentação do @portal.livresom publicado no feed (card apresentacao-portal-feed-limpo.jpg, metadados limpos, conferido visualmente): https://www.instagram.com/p/Dg5jZ9FCZ0g/ (media 18003289734102180). Retorno 403 falso confirmado no perfil.
- 2026-12-13 17:00 — Rodada instagram-3h: carrossel 20261213-1957 publicado (403 falso, confirmado no perfil) https://www.instagram.com/p/Dg5ryWniR8J/ (post_id 18112539593128160) + story media 18087160382404572. Principal: funcionário apaga incêndio em padaria no Dembosk, Criciúma. Matérias: funcionario-apaga-incendio-camara-fria-padaria-dembosk-criciuma; pm-apreende-drogas-apartamento-quarta-linha-criciuma; clube-tiro-ararangua-arrombado-armas-furtadas; lei-sombrio-nomes-placas-inauguracao-obras-publicas; unesc-projeto-nova-sede-6-comando-regional-pm-blindagem. Marcações @pmscoficial @prefeituradesombrio @unescoficial.
- 2026-12-13 18h — Reel resumo 4h: fila primeiro, publicado reel-20261213-06h-com-sinal.mp4 (Bom dia AMESC, edição 6h; temporais Defesa Civil, Girls Run Arroio, conselho tutelar Criciúma, workshop UFSC Araranguá) sem regerar, capa reel-20261213-06h-capa-limpo.jpg. Media 17960983287274299, https://www.instagram.com/reel/Dg5ylP7uetj/ (confirmado no perfil). Fila de Reels zerada; nenhum Reel novo gerado nesta janela.
- 2026-12-13 19:59 (rodada 20:00) — carrossel 5 slides + story publicados no @portal.livresom. Carrossel media_fbid 18022337288952562, story media_fbid 18119464391171789. Post: https://www.instagram.com/p/Dg6AaeijtaF/ Matéria principal: Enfermeiras de Balneário Gaivota participam de curso de aperfeiçoamento em manejo clínico na Atenção Primária, em Florianópolis. Slugs: enfermeiras-balneario-gaivota-curso-manejo-clinico-aps-florianopolis, epagri-ciram-tendencia-natal-temporais-20-22-24-25-dezembro-sc, natal-sombrio-rua-coberta-papai-noel-familias, capitao-sanhudo-comando-bombeiros-torres-terra-areia-arroio-sal, mulher-67-anos-afogamento-piscina-imigrantes-criciuma.
- 2026-12-13 22h — Reel resumo 4h: sem fila (zerada às 18h), gerado e publicado reel-20261213-22h-limpo.mp4 (64,8s, 1080x1920, capa inédita reel-20261213-22h-capa-limpo.jpg, sino 3s+2s+narração 1.15x voz Stalwart Gong, trilha oficial a 10% sob a narração com fade-out, vinheta final oficial concatenada). Media 18119093500854424, https://www.instagram.com/reel/Dg6OkQnu4Px/ (confirmado no perfil). Matérias: natal-dunas-encantadas-balneario-gaivota-papai-noel; natal-sombrio-rua-coberta-papai-noel-familias; enfermeiras-balneario-gaivota-curso-manejo-clinico-aps-florianopolis; epagri-ciram-tendencia-natal-temporais-20-22-24-25-dezembro-sc; capitao-sanhudo-comando-bombeiros-torres-terra-areia-arroio-sal. Marcações @prefeiturabalneariogaivota @prefeituradesombrio @prefeituratorres.
- 2026-12-13 23:00 — Rodada instagram-3h pulada: fora do horário de publicação (08:00–20:00 Brasília). Nada publicado.
- 2026-12-13 23:02 — Reel Natal Dunas Encantadas (Balneário Gaivota) PUBLICADO no @portal.livresom por ordem expressa do Maikon (22:31 "Publica o Reel agora"): https://www.instagram.com/reel/Dg6VXmEuep6/ (media 18095936057224369, confirmado no perfil). Vídeo completo 203,6s com moldura de Natal de luxo, logo no topo, vinheta abertura/final, sem CapCut/palco; crédito Imagens e reportagem: Maikon Cristian; marcação @prefeiturabalneariogaivota. Arquivo publicado: video/natal-dunas-encantadas-gaivota-2026-12-13-v4-limpo-reel720.mp4 (720x1280, metadados limpos, capa -v4-capa-limpo.jpg) — as 2 tentativas em 1080x1920/37MB falharam ao finalizar o upload (HTTP 500, updateMediaBuilder 2207027 = mídia ainda processando; conferido no perfil que não tinha saído, sem duplicar); a versão 720p/25MB processou e publicou. Matéria: natal-dunas-encantadas-balneario-gaivota-papai-noel.
- 2026-12-14 00h — Edição da madrugada: carrossel 20261214-0312 (5 slides, principal Alalunga V/sobreviventes; golpe voz clonada, IMA pneus, Natal Dunas Encantadas Gaivota, Unesc Comavh) + story gerados, metadados limpos, conferidos — publicação BARRADA por limite diário do Instagram (429 Daily Limit Reached). Fila pronta guardada (arquivos -limpo + legenda), slugs mantidos no log.json, NÃO gerar novo carrossel até liberar; próxima janela publica este sem regerar e sem duplicar. Marcações na legenda: @prefeiturabalneariogaivota @unescoficial @prefeituraararangua.
- 2026-12-14 02:00 — Rodada instagram-3h pulada: fora do horário de publicação (08:00–20:00 Brasília). Nada publicado.
- 2026-12-14 05:00 — Rodada instagram-3h pulada: fora do horário de publicação (08:00–20:00 Brasília). Nada publicado.
- 2026-12-14 06h — Reel resumo 4h (Bom dia AMESC): sem fila de Reel, gerado e publicado reel-20261214-06h-limpo.mp4 (68,4s, 1080x1920, capa premium kit bom-dia-amesc.jpg com logo no topo + data 14/12/2026, reel-20261214-06h-capa-limpo.jpg; vinheta inicial 7,04s + narração direta SEM sino 1.15x voz Stalwart Gong + trilha oficial a 7% com fade-out + vinheta final v3 5,33s; metadados limpos, imagens conferidas visualmente). Media 17921347701497797, https://www.instagram.com/reel/Dg7FgMwTrAM/ (confirmado no perfil). Matérias: contador-balneario-gaivota-premio-destaques-contabilidade-crcsc-2026; alalunga-v-sobreviventes-relatam-jangada-improvisada-buscas-15; policia-civil-ararangua-alerta-golpe-voz-clonada-inteligencia-artificial; ima-recolhe-5801-pneus-inserviveis-amesc-ararangua-santa-rosa-do-sul-2026. Marcações @prefeiturabalneariogaivota @pcsc.noticias @prefeituraararangua.
- 2026-12-14 06h — Edição 06h: matérias bom-dia-amesc-2026-12-14 e inmet-amarelo-tempestade-terca-15-dezembro-sombrio-gaivota entram na fila do limite diário (429), atrás do carrossel 20261214-0312 pronto; sem gerar carrossel novo, sem duplicar. Sem Reel nesta rotina.
- 2026-12-14 07h — Edição 07h: matérias defesa-civil-temporais-segunda-14-dezembro-frente-fria-sombrio-gaivota e energia-natal-cersul-morro-grande-sabado-19-dezembro entram na fila do limite diário (429), atrás do carrossel 20261214-0312 pronto; sem gerar carrossel novo, sem duplicar. Sem Reel nesta rotina.
- 2026-12-14 08:00 — Rodada instagram-3h: publicada a FILA das 00h (carrossel 20261214-0312, 5 slides -limpo + story -limpo, sem regerar; slides/story conferidos visualmente — foto real/foto-realista inédita, sem desenho, sem repetição) no @portal.livresom. Carrossel media_fbid 18109464203374199, https://www.instagram.com/p/Dg7S3HfDl0Q/ (confirmado no perfil); story media_fbid 17986138077135567. Principal: Sobreviventes do Alalunga V relatam que não houve tempo de pegar coletes; buscas pelos 15 continuam. Matérias: alalunga-v-sobreviventes-relatam-jangada-improvisada-buscas-15; policia-civil-ararangua-alerta-golpe-voz-clonada-inteligencia-artificial; ima-recolhe-5801-pneus-inserviveis-amesc-ararangua-santa-rosa-do-sul-2026; natal-dunas-encantadas-balneario-gaivota-papai-noel; unesc-acao-comavh-parque-prefeitura-criciuma-sabado. Marcações @pcsc.noticias @prefeituraararangua @prefeiturabalneariogaivota @unescoficial; créditos Foto: IMA SC / Divulgação e Foto: Maikon Cristian / Portal LivreSom. Fila do 429 zerada; matérias das edições 06h/07h aguardam próxima rodada.
- 2026-12-14 09h — Edição 09h: carrossel 20261214-1207 (5 slides -limpo, metadados limpos, conferidos visualmente — foto-realista inédita, sem desenho, sem repetição, foto inteira encaixada) PUBLICADO no @portal.livresom, media_fbid 18151811278569123, https://www.instagram.com/p/Dg7avroE5jd/ (confirmado no perfil). Principal: verão 2026/2027 do Arroio do Silva com IRA! nos 31 anos. Matérias: arroio-do-silva-calendario-verao-2026-2027-ira-31-anos; jacinto-machado-orcamento-2027-92-milhoes-lei-1055; camerata-di-venezia-passo-de-torres-sabado-19-dezembro; livro-65-anos-sao-joao-do-sul-2-mil-exemplares; defesa-civil-temporais-segunda-14-dezembro-frente-fria-sombrio-gaivota. Marcações @prefeiturajacintomachado @prefeituradesombrio @prefeiturabalneariogaivota. Story story-20261214-1207-limpo.jpg BARRADO por limite diário (429) — fila pronta guardada, publicar na próxima janela sem regerar. Sem Reel nesta rotina.
- 2026-12-14 10h — Reel resumo 4h (Resumo da Manhã): sem fila de Reel, gerado reel-20261214-10h-limpo.mp4 (74,9s, 1080x1920, capa premium kit resumo-da-manha.jpg com horário corrigido 08:00→10:00 + data 14/12/2026, reel-20261214-10h-capa-limpo.jpg; vinheta inicial 7,04s + narração direta SEM sino 1.15x voz Stalwart Gong + trilha oficial a 7% com fade-out + vinheta final v3 5,33s; metadados limpos, capa/slides conferidos visualmente — foto-realista inédita do assunto, sem desenho, sem repetição) — publicação BARRADA por limite diário do Instagram (429 Daily Limit Reached). FILA: publicar este arquivo na próxima janela (14h) sem regerar, legenda em reels/legenda-20261214-10h.txt; não gerar outro Reel até liberar. Matérias: defesa-civil-temporais-segunda-14-dezembro-frente-fria-sombrio-gaivota; inmet-amarelo-tempestade-terca-15-dezembro-sombrio-gaivota; operacao-sala-vazia-diplomas-falsos-mpsc-gaeco-5-mil-certificados; arroio-do-silva-calendario-verao-2026-2027-ira-31-anos; jacinto-machado-orcamento-2027-92-milhoes-lei-1055. Marcações @defesacivilsc @ministeriopublicosc @prefeiturajacintomachado.
- 2026-12-14 10h — Edição 10h: story da fila das 09h (story-20261214-1207-limpo.jpg) PUBLICADO no @portal.livresom, media_fbid 18117157397206199. Em seguida, carrossel 20261214-1306 (5 slides -limpo, metadados limpos, principal motoristas de ambulância de Sombrio; matérias: sombrio-lei-adicional-alimentacao-motoristas-ambulancia-2833; sombrio-chamada-publica-agricultura-familiar-merenda-escolar-005; operacao-sala-vazia-diplomas-falsos-mpsc-gaeco-5-mil-certificados; energia-natal-cersul-morro-grande-sabado-19-dezembro; bom-dia-amesc-2026-12-14; marcação @prefeituradesombrio) BARRADO por limite diário (429) — fila pronta guardada com legenda-20261214-1306.txt e story-20261214-1306-limpo.jpg, publicar na próxima janela sem regerar e sem duplicar. Sem Reel nesta rotina.
- 2026-12-14 10:21 — Engajamento diário @portal.livresom: 0 follows disparados (pausa de 13/12 vigente — cartão de aprovação por follow sem 'Permitir sempre'; limite diário 429 nas publicações das 10h). Perfil: 22 seguidores, 316 seguindo, 48 posts. Lista cruzada com seguindo real: 25/44 já seguidas (18 marcadas hoje, seguidas fora da rotina), 19 pendentes. Prefeitura de Balneário Arroio do Silva localizada já seguida (@prefeituradoarroio) — 17 municípios completos. Sem comentários novos nos 32 posts/reels recentes, nada a responder.
- 2026-12-14 11:00 — Rodada instagram-3h: tentada a FILA das 10h (carrossel 20261214-1306, 5 slides -limpo conferidos visualmente — foto real/foto-realista inédita, sem desenho, sem repetição; legenda legenda-20261214-1100-fila1306.txt com marcações @prefeituradesombrio @ministeriopublicosc) — Instagram barrou de novo por limite diário (429 Daily Limit Reached). Story story-20261214-1306-limpo.jpg não tentado (parar chamadas em 429). Fila pronta mantida, slugs mantidos no log.json, NÃO gerar novo carrossel; publicar este na próxima janela sem regerar e sem duplicar. Principal: motoristas de ambulância de Sombrio passam a ter adicional de alimentação previsto em lei.
- 2026-12-14 11h — Edição 11h: matérias balneario-gaivota-furgao-adaptado-transporte-animais-contrato-23-2026 e balneario-gaivota-pregao-vigilantes-eventos-sessao-18-dezembro entram na fila do limite diário (429), atrás do carrossel 20261214-1306 e do Reel das 10h prontos; sem gerar carrossel novo, sem duplicar. Sem Reel nesta rotina.
- 2026-12-14 12h — Edição 12h: matéria sc-447-bloqueio-total-terca-15-dezembro-ponte-rio-sangradouro e atualização do aviso INMET de terça entram na fila do limite diário (429), atrás do carrossel 20261214-1306 e do Reel das 10h prontos; sem gerar carrossel novo, sem duplicar. Sem Reel nesta rotina.
- 2026-12-14 13h — Edição 13h: matéria camara-passo-de-torres-abono-5500-servidores-dezembro e atualizações do INMET de hoje e do Alalunga V entram na fila do limite diário (429), atrás do carrossel 20261214-1306 e do Reel das 10h prontos; sem gerar carrossel novo, sem duplicar. Sem Reel nesta rotina.
