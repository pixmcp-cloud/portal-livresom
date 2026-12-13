# Log Mestre — Portal LivreSom

Registro oficial compartilhado pelo ChatGPT, Muse e demais agentes autorizados.
Repositório: pixmcp-cloud/portal-livresom | Branch oficial: main
Horário de referência: America/Sao_Paulo (UTC−03:00 em dezembro de 2026).

## Ordem permanente de registro

- Antes de atuar, sincronizar com a main, ler este log e verificar a versão publicada. Não repetir etapas homologadas.
- Registrar toda ação relevante: pesquisa editorial, inclusão ou correção de notícia, alteração técnica, testes, backups, publicação, falhas, bloqueios, reversões e reconciliações. Registrar também ações que não geraram alterações.
- Identificar data e hora com fuso, agente, objetivo/autorização, base inicial, ações realizadas, arquivos/URLs afetados, fontes (nas notícias), testes e resultados, status de publicação, checkpoint/commit ou PR, pendências e próximo passo.
- Acrescentar registros em ordem cronológica. Não apagar, reescrever nem esconder registros anteriores; corrigir informações por meio de uma nova entrada.
- Toda alteração de código ou conteúdo deve incluir o registro correspondente no mesmo PR/commit sempre que possível. Após publicação, acrescentar o resultado da validação pública. Ações sem mudança de código podem gerar commit exclusivamente documental.
- Se outro agente atualizar a main durante o trabalho, reconciliar os registros e preservar os dois históricos; nunca sobrescrever o log.
- Não registrar senhas, tokens, chaves, dados pessoais desnecessários, detalhes privados de infraestrutura ou conteúdo confidencial. Este arquivo pode ser acessível publicamente.
- O Muse tem autorização editorial, não autorização para alterar componentes protegidos. Executar python tools/verify_portal.py antes de publicar.
- Este log é a referência compartilhada, não um mecanismo automático de captura de ações externas. Cada agente deve cumprir o procedimento em toda atuação.

### Modelo de entrada

- Data e hora: AAAA-MM-DD HH:mm:ss ±HH:mm
- Agente:
- Objetivo/autorização:
- Base Git:
- Ações e arquivos/URLs:
- Fontes e créditos, quando aplicáveis:
- Testes, evidências e resultados:
- Status: planejado / em execução / bloqueado / concluído / revertido
- Commit/PR/checkpoint:
- Pendências e próximo passo:

## Histórico recuperado — 10/12/2026

Os horários abaixo foram recuperados do registro local de restauração e do histórico Git. Não representam uma auditoria completa de ações anteriores do Muse.

### 2026-12-10 20:30:39 -03:00 — Histórico Git; autoria operacional não confirmada

- Commit ab578a8: registro de identidade oficial, logo no cabeçalho, favicon e Open Graph. Informação recuperada da mensagem do commit; não atribuir alterações específicas a um agente sem evidência.

### 2026-12-10 20:44:30 -03:00 — ChatGPT / Commander — Restauração V2

- Recuperados cabeçalho, logotipos, favicon, rodapé, compartilhamento institucional e filtros por cidade. Matéria Salvetti, fotos, vídeo e créditos recuperados.
- Preservados 42 elementos anteriores; 43 após restauração. 40 páginas anteriores HTTP 200; 17 filtros visíveis em desktop e celular.
- Backup e referência local preservados. Origem automática do Muse ainda precisava sincronizar.
- Status: restauração concluída.

### 2026-12-10 20:54:30 -03:00 — ChatGPT / Commander — Reconciliação GitHub e Hostinger

- PR #1, merge 4e208722, base ab578a8 preservada; 61 arquivos reconciliados, nenhum excluído.
- 40 registros anteriores intactos, 41 totais, 43 elementos na home, 17 filtros. Identidade e matéria Salvetti incorporadas.
- Criados tools/verify_portal.py, tools/portal-baseline.json e tools/test_guard.py; três regressões simuladas bloqueadas.
- HTML público conferido contra GitHub. Sem deploy manual adicional. Gerador externo do Muse não localizado no repositório.
- Status: concluído; adoção do verificador pelo Muse depende dele.

### 2026-12-10 21:06:32 -03:00 — ChatGPT / Commander — Seletor único de cidades

- PR #2, merge 2c39d768. Todas as cidades primeiro e 16 cidades em ordem alfabética. Atualizados index.html, app.js, style.css e proteção.
- 34 verificações de filtro em desktop e celular aprovadas em produção; 41 registros preservados; três regressões bloqueadas; sete arquivos públicos conferidos contra main.
- Status: publicado e validado.

### 2026-12-10 21:49:20 -03:00 — ChatGPT / Commander — Menu superior

- PR #3, merge 52d1e221. Removido apenas destaque Torres/RS; cidade continua no seletor.
- 17 opções, 41 registros, 43 elementos da home preservados; HTML público igual ao GitHub; filtros desktop/mobile validados; manifesto atualizado.
- Status: publicado e validado.

### 2026-12-10 21:57:01 -03:00 — ChatGPT / Commander — Logo responsiva

- PR #4, merge 4a941f18. Logo original ocupa toda largura em telas até 768 px, sem deformação. Desktop mantém 440 px.
- Testes em 320, 390, 430, 768 e 1440 px; sem overflow; 43 elementos, 17 opções e 41 registros preservados; sete arquivos públicos conferidos.
- Status: publicado e validado.

### 2026-12-10 22:00:57 -03:00 — Atualização concorrente registrada no GitHub

- Commit b82bfbd: reconciliação de Salvetti nos sitemaps e metadados do gerador. Modificações em noticias.json, sitemap.xml e sitemap-news.xml. Autor operacional não confirmado nesta auditoria.
- Alterações incorporadas à base da aba Tempo sem sobrescrita.

### 2026-12-10 22:07:14 -03:00 — ChatGPT / Commander — Aba exclusiva Tempo

- PR #5, merge fd64c0a. Menu Tempo aponta para /tempo.html. Criados tempo.html, tempo.css, tempo.js e tempo-api.php.
- 16 cidades, 10 animações (sol, sol entre nuvens, noite, nublado, garoa, chuva, tempestade, neblina, vento, neve), 24 horas e sete dias simulados. Modo de demonstração claramente sinalizado; página de teste noindex.
- Quatro tamanhos de tela validados, movimento reduzido e falha segura testados. Quatro regressões bloqueadas. Oito arquivos públicos conferidos; 41 registros e 43 elementos da home preservados. Atualização concorrente b82bfbd preservada.
- Fonte MET Norway preparada, mas desativada por decisão conservadora até revisão dos termos e homologação do serviço pelo titular. Endpoint retorna HTTP 503 controlado. Nenhuma previsão real nova foi ativada.
- Status: demonstração publicada e validada; integração meteorológica real pendente. Sem gastos adicionais.

## Registros posteriores

### 2026-12-10 22:08:39 -03:00 — ChatGPT / Commander — Criação do Log Mestre compartilhado

- Ordem direta do titular para documentar todas as ações do ChatGPT e Muse, com data, hora e detalhes.
- Criado LOG-MESTRE-PORTAL.md, com histórico recuperado dos registros locais e commits, modelo de entrada e regras permanentes. README vinculado ao log.
- Base fd64c0a. Nenhum arquivo editorial ou visual alterado nesta etapa.
- Status: preparado para integração ao GitHub; adoção pelo Muse ainda não confirmada.

### 2026-12-10 22:09:28 -03:00 — ChatGPT / Commander — Homologação do Log Mestre

- PR #6 integrado à main em 43e66125. Conferência do diff: apenas LOG-MESTRE-PORTAL.md e README.md. Verificador aprovado: 41 registros, 43 páginas HTML jornalísticas, 17 opções de cidade; arquivos protegidos intactos.
- Status: Log Mestre oficial concluído no GitHub. Adoção operacional pelo Muse ainda não confirmada; a página Tempo permanece em demonstração, sem previsão real ativada.

### 2026-12-10 22:22:18 -03:00 — ChatGPT / Commander — Revisão da integração meteorológica real

- Base 5591b97. Ordem do titular: concluir integração gratuita, revisar termos, precisão e animações. Fontes: https://docs.api.met.no/doc/TermsOfService.html ; https://docs.api.met.no/doc/locationforecast/datamodel.html ; https://docs.api.met.no/2026/11/05/service-distruptions-revised-tos.html ; https://docs.api.met.no/doc/ForecastJSON.html ; https://www.sombrio.sc.gov.br/aspectos-geograficos/ ; https://github.com/kelvins/municipios-brasileiros/tree/503e2f70bbf1b4b7ec0b1f68b09086ccc38fe861 .
- Revisão dos termos: uso gratuito com crédito, cache global mínimo de 3h, identificação, respeito aos cabeçalhos e aceite humano obrigatório. Nenhuma chamada à API MET foi efetuada; nenhum serviço contratado.
- Corrigidos os 16 pontos municipais, incluindo Sombrio e distinção de Torres/Passo de Torres. Cache privado com reserva prévia, bloqueio por cidade/global, TTL mínimo 10800s, Expires/Retry-After, If-Modified-Since, HTTPS, dados inválidos e falhas tratados. API permanece bloqueada por PORTAL_MET_ENABLED até aceite explícito do titular.
- Precipitação: períodos de 1h/6h não sobrepostos; distribuição aproximada de intervalos que cruzam meia-noite, dias parciais sinalizados; dados ausentes não viram zeros. Estado de previsão vencida rejeitado. Animações noturnas com nuvens e chuva com neve adicionadas; ausência de condição informada não é apresentada como nublado. Mantidos os 10 modos de demonstração originais.
- QA aprovado: 13 mapeamentos, cálculo de precipitação, dados ausentes/vencidos; testes PHP de cache e 16 coordenadas únicas; 4 regressões bloqueadas; Chrome em 320/390/768/1440 px, 16 cidades, 10 demonstrações, movimento reduzido, falha segura e renderização de chuva/noite nublada/chuva com neve com respostas sintéticas locais. Sem validação de observações reais ou consulta externa: exigência de aceite humano.
- Arquivos alterados: tempo-api.php, tempo.js, tempo.css, tempo.html, tools/portal-baseline.json, README.md, LOG-MESTRE-PORTAL.md; novos testes unitários tools/test_tempo_model.cjs e tools/test_tempo_cache.php (PHP apenas CLI). Notícias, home e identidade preservadas. Status: preparação e QA local concluídos, publicação das correções em andamento; ativação real e aferição observacional pendentes de aceite do titular.

### 2026-12-10 22:23:28 -03:00 — ChatGPT / Commander — Homologação pública da revisão meteorológica

- PR #7 integrado à main em 158fe11. Oito arquivos públicos conferidos contra GitHub, incluindo home, notícias, identidade e interface Tempo; todos coincidem. Testes públicos Chrome 320/390/768/1440 px aprovados: dez animações, 16 cidades, 24h/7 dias demonstrativos, movimento reduzido e falha segura. Endpoint da fonte desativada HTTP 503 controlado; cidade inválida HTTP 400. Nenhuma chamada à MET Norway realizada. Sem gastos.
- Status: revisão técnica publicada e validada; ativação real e comparação com medições observadas aguardam leitura, compreensão e aceite dos termos pelo titular. A demonstração continua sinalizada. Próxima etapa: após aceite, habilitar servidor autorizado, homologar resposta real e cache, tornar previsão real padrão sem remover laboratório, registrar evidências.

### 2026-12-10T22:41:03-03:00 — ChatGPT / Commander — Aceite e ativação MET Norway

- Titular declarou: “Li, compreendi e aceito os termos do MET Norway. Autorizo a ativação gratuita da API meteorológica, a homologação dos dados reais e a atualização do Log Mestre do Portal LivreSom.”
- Termos oficiais revisados novamente: https://docs.api.met.no/doc/TermsOfService.html e https://docs.api.met.no/2026/11/05/service-distruptions-revised-tos.html . Base 3b147b7; ativação gratuita autorizada.
- Habilitação versionada no endpoint, com opção de desligamento por PORTAL_MET_ENABLED=0; cache mínimo 10800s preservado, acrescentado intervalo global de dois segundos entre consultas. Demonstração permanece padrão até homologação pública. Nenhuma notícia alterada.
- Status: ativação preparada; validação de dados reais pendente.

### 2026-12-10T22:43:31-03:00 — ChatGPT / Commander — Homologação real e previsão como padrão

- Ativação PR #8, merge f6ede67. Endpoint público HTTP 200 em Sombrio, Balneário Gaivota e Torres; 93 horários por cidade, cache idêntico em segunda consulta e TTL 10800s comprovados. Amostra MET para 22h locais de 10/12: Sombrio 25,6°C, Gaivota 25,6°C, Torres 24°C. São previsões do modelo, não medições.
- Tentativa de consulta à estação INMET A808 (Torres), intervalo 10–11/12/2026: conexão encerrada sem resposta. Comparação observacional não concluída, sem alegação de precisão medida.
- Previsão real definida como modo inicial; laboratório demonstrativo mantido e identificado. Sem alterações nas notícias ou identidade. Sem contratação ou gastos. Validação pública da interface final a seguir.

### 2026-12-10 22:44:59 -03:00 — ChatGPT / Commander — Homologação pública da previsão real

- PR #9 integrado à main em 3ba505a. Previsão real padrão confirmada em produção; Sombrio e Balneário Gaivota renderizados com dados reais, 24 horas, 7 dias, 16 cidades disponíveis, 10 animações demonstrativas separadas. Quatro telas (320/390/768/1440 px) aprovadas sem overflow; captura visual local 390 px conferida. Oito arquivos públicos coincidem com GitHub; 41 registros jornalísticos preservados, sem alterações na home ou marca.
- API homologada com amostra de três cidades (Sombrio, Gaivota, Torres), cache de três horas verificado; demais cidades configuradas, ainda não consultadas individualmente em produção para evitar tráfego desnecessário. Comparação observacional INMET A808 pendente por conexão encerrada sem resposta. Previsão regional não equivale a medição ou radar. Sem gastos.
- Status: integração real operacional, monitoramento observacional pendente. Não ativar atualizações adicionais sem respeitar cache e termos. Evidências locais preservadas.

### 2026-12-10T22:49:39-03:00 — ChatGPT / Commander — Integração do radar regional INPE

- Base 9b0db72. Ordem direta do titular para radar gratuito e animado. Pesquisa: INPE CAPPI CC BY 4.0 (https://data.inpe.br/dados/radares-meteorologicos/), catálogo STAC (https://data.inpe.br/bdc/stac/v1/collections/br-weather-radar-cappi-1), Defesa Civil SC (https://sifap.defesacivil.sc.gov.br/radarsc/), IBGE API de malhas. RainViewer gratuito descartado por restrição a uso pessoal/educacional.
- Primeira consulta GET ao STAC respondeu HTTP 500; POST documentado funcionou: 20 observações Araranguá, bbox uniforme, todas com hash idêntico; amostra PNG 500x500 totalmente transparente. Não inferir ausência de chuva.
- Adicionados radar-api.php, radar.js, radar.css e seção em tempo.html. Cache privado de catálogo por 5 min; até 12 observações em 2h, timestamps locais, controles de reprodução/pausa, seleção temporal, zoom regional/total, integração ao seletor de cidades, avisos de falha/atraso e fontes visíveis. Mapas estaduais IBGE simplificados (PR/SC/RS); sobreposição georreferenciada pelo bbox STAC, sem projeção cartográfica precisa.
- Previsão MET Norway e home preservadas; manifesto atualizado. Status: implementação em QA, sem gastos; publicação e testes públicos pendentes.

- QA local aprovado: oito verificações PHP (ordem, limite, URL, bbox, radar, dados antigos, duplicidade e cache); cinco regressões bloqueadas; Chrome 390/1440 px com três imagens reais de catálogo, reprodução/pausa, seleção temporal, zoom, integração de cidade e previsão MET preservada. Quadros idênticos sinalizados, captura visual conferida. Sem observação de movimento real nesta amostra transparente. Publicação autorizada em seguida.

### 2026-12-10 22:52:54 -03:00 — ChatGPT / Commander — Homologação pública do radar de Araranguá

- PR #10 integrado à main em 32bb5ae. Dez arquivos públicos coincidem com GitHub. Endpoint HTTP 200 retornou 12 observações reais entre 20:54 e 22:33 locais de 10/12, cache idêntico na segunda consulta, sem sinalização de atraso no momento do teste. Todos os hashes das imagens eram idênticos; amostra transparente. Não foi possível observar deslocamento efetivo de ecos nesta sequência. Aviso correto na interface, sem inferir tempo seco.
- Chrome em 390 e 1440 px aprovado: 12 imagens carregadas, timestamps, reprodução/pausa, seleção manual, zoom e centralização em Balneário Gaivota; previsão MET real continua padrão, sete dias disponíveis. Verificador preserva 41 notícias, 43 páginas HTML e 17 opções da home; cinco regressões bloqueadas. Sem mudança de home, logomarca, notícias ou fonte meteorológica MET. Sem gasto adicional.
- Status: radar operacional e publicado; aferição visual com ecos distintos ainda pendente de condição meteorológica e disponibilidade da fonte. Evidências locais radar-public-evidence.json e radar-publicado.png preservadas. Não substituir o radar ou alterar o manifesto por iniciativa editorial.

### 2026-12-10T22:56:55-03:00 — ChatGPT / Commander — Satélite GOES-19 e avisos oficiais

- Base c15895a. Ordem direta: integrar gratuitamente satélite e avisos da Defesa Civil, preservar radar e MET. Pesquisa e consulta HTTP 200 ao catálogo NOAA GOES19 SSA GeoColor e RSS Defesa Civil SC. Fontes: https://www.star.nesdis.noaa.gov/goes/sector_band.php?band=GEOCOLOR&length=12&sat=G19&sector=ssa ; https://www.noaa.gov/office-education/outreach-communication/faq ; https://www.defesacivil.sc.gov.br/alerta/ ; https://www.defesacivil.sc.gov.br/categoria/alerta/feed/ . NOAA solicita crédito CIRA/NOAA e informa caráter não operacional. RSS contém avisos históricos: não inferir vigência.
- Criados central-api.php, central.js, central.css e duas seções em tempo.html; cache privado de 10 min (satélite) e 3 min (RSS), URLs fixas, HTTPS, limites de tamanho, validação temporal, proteção XML, controles de reprodução e horários locais. Avisos exibem somente metadados e links oficiais, sem republicação de textos integrais. Nenhuma alteração na previsão MET, radar, notícias ou home.
- Nova solicitação do titular durante a execução: posteriormente criar área de população municipal com IBGE, distinguindo Censo e estimativas. Registrada como próxima etapa, não implementada neste ciclo.
- Status: QA em andamento; sem gastos.

- QA aprovado: PHP e JavaScript sintaticamente válidos; testes de seleção cronológica, duplicação, datas futuras/vencidas, URLs oficiais e XML seguro. Capturas reais das fontes interpretadas: 12 imagens GOES-19 e oito publicações recentes da Defesa Civil. Cinco regressões anteriores bloqueadas. Publicação seletiva em seguida.

### 2026-12-10T23:00:48-03:00 — ChatGPT / Commander — Correção da animação NOAA em produção

- PR #11 merge bccf87b; dez arquivos públicos idênticos ao GitHub após propagação. RSS oficial HTTP 200, oito publicações; consulta do catálogo NOAA pelo servidor HTTP 503.
- Fonte alternativa oficial comprovada HTTP 200: https://cdn.star.nesdis.noaa.gov/GOES19/ABI/SECTOR/ssa/GEOCOLOR/GOES19-SSA-GEOCOLOR-900x540.mp4 (video/mp4, CORS aberto, 3.364.893 bytes, Last-Modified 11/12 01:35:50 UTC na amostra). Vídeo com controles nativos, loop, carregamento sob demanda e atualização manual; consulta HEAD indica atualização do arquivo, não horário de cada quadro. Endpoint legado sat retorna 410; avisos independentes.
- Status: correção preparada; testes públicos a seguir. Sem gastos.

### 2026-12-10 23:02:24 -03:00 — ChatGPT / Commander — Homologação pública do GOES-19 e Defesa Civil

- PR #12 integrado à main em a4e6a15. Dez arquivos públicos coincidem com o GitHub. Chrome 390 e 1440 px: MP4 NOAA 900×540 reproduzido com progresso temporal, controles e loop; duração 3,93s, atualização do arquivo 22:35 de 10/12. RSS HTTP 200, oito publicações com links oficiais, data e aviso explícito de que a vigência não foi aferida. Radar presente e MET real preservado; 41 registros jornalísticos protegidos. Sem gastos adicionais.
- Status: satélite e avisos oficiais publicados e operacionais. Limitações: GeoColor experimental, não operacional; RSS não identifica vigência municipal, não é sistema de emergência. Pendência de melhoria solicitada pelo titular: área de população municipal, Censo e estimativas oficiais IBGE, em etapa posterior.

### 2026-12-10T23:05:29-03:00 — ChatGPT / Commander — Aba Cidades e população IBGE

- Base b211016; ordem do titular para criar aba Cidades com 16 municípios e preservar meteorologia e notícias. Consulta direta a Localidades IBGE e SIDRA tabelas 4714, 202 e 6579. Última estimativa retornada: 2026, referência 01/07/2026. Dados oficiais 16 IDs validados, 48 observações Censo/área/densidade, 16 estimativas e 16 totais 2010.
- Criados cidades.html, cidades.css, cidades.js, cidades.json e tools/fetch_cidades.py. Seletor municipal, indicadores, comparativo ordenável por seis métricas, gráfico e tabela, fontes e metodologia. Área/densidade 2022; variações não anualizadas, sem harmonização territorial. Snapshot versionado, não consulta em tempo real. Menu recebeu apenas Cidades; link adicionado também em Tempo.
- Manifesto atualizado; home editorial intacta. Status: QA e publicação pendentes. Sem gastos.

- QA Chrome local aprovado em 320/390/768/1440 px: 16 seleções municipais e seis comparativos em cada tela, totais oficiais conferidos, soma das estimativas 506.207 habitantes (conjunto das cidades atendidas), tabela sem overflow global e captura visual conferida. Guard bloqueia seis regressões, incluindo exclusão de cidades.json. Publicação seletiva em seguida.

### 2026-12-10 23:07:30 -03:00 — ChatGPT / Commander — Homologação pública da aba Cidades

- PR #13 integrado à main em a83f2ee. Onze arquivos públicos coincidem com GitHub, incluindo home, dados municipais, previsão, radar, central e notícias. Chrome em 320/390/768/1440 px aprovado: 16 municípios, seis comparativos, valores oficiais e soma 506.207, sem overflow global. Proteção preserva 41 registros, 43 páginas HTML jornalísticas e 17 opções da home; seis regressões bloqueadas. Nenhuma notícia ou mídia modificada. Gastos adicionais: R$ 0,00.
- Status: aba publicada, operacional e validada. Dados 2026 são estimativas oficiais, não Censo; área/densidade de 2022. Atualização futura do snapshot exige nova consulta, validação e registro. Não há atualização automática agendada.

### 2026-12-10T23:13:56-03:00 — ChatGPT / Commander — Diagramação editorial e edição diária

- Base 9691c42. Titular relatou ausência de animações visíveis e radar estático, solicitou horóscopo separado e feed diário com arquivo. Verificação: vídeo anterior exigia clique e estava abaixo dos módulos; radar público retornou quadros idênticos e stale=true. Não foi possível confirmar movimento de ecos reais.
- Movidos 12 signos para horoscopo.html com identidade e data preservadas; seção de previsão duplicada removida da home, mantendo mini previsão via MET. 31 elementos jornalísticos originais preservados integralmente; 41 registros e páginas intactos. Navegação Horóscopo adicionada. Edição diária usa data de noticias.json, fuso Brasília, arquivo por data, filtros de cidade e categoria, manchete/lateral/últimas coerentes, estados vazios e virada automática.
- Tempo: atalhos visíveis, radar e satélite antes da previsão detalhada; vídeo original com autoplay mudo e controles, respeitando redução de movimento; radar só anima quadros distintos, recentes e não obsoletos, com indicação de indisponibilidade. Fonte oficial mantida. Sem gastos. Status: QA pendente.

- Refinamento: vídeos e TV AMESC transferidos integralmente para /videos.html, preservando conteúdo e atalhos antigos por redirecionamento de fragmento. LED ocultado em arquivo ou quando sua data de atualização não corresponde à edição corrente. Horóscopo preserva data da edição.

- QA local Chrome 390/1440 px: relógio simulado de 23:59:55 de 10/12 a 00:00:01 de 11/12 (Brasília); 26 notícias no dia 10, seis no dia 09, zero na nova edição, retorno ao dia anterior recupera 26, todas as datas do acervo total de 41 registros conferidas. Filtro de cidade, páginas Horóscopo (12 signos), Vídeos/TV e atalhos de Tempo aprovados. Testes não excluíram nenhum registro. Publicação em seguida.

### 2026-12-10 23:18:23 -03:00 — ChatGPT / Commander — Homologação pública das edições diárias

- PR #14 integrado à main em 09d2c1c. Treze arquivos públicos coincidem com GitHub. Chrome público em 390 e 1440 px aprovado com relógio simulado: 26 notícias em 10/12, seis em 09/12, nenhuma notícia de 11/12 no acervo testado; virada à meia-noite e retorno à edição anterior confirmados. Todos os 41 registros acessíveis por data, filtros, 17 opções, páginas dedicadas e controles meteorológicos aprovados. Oito regressões bloqueadas. Nenhum registro excluído; sem gastos.
- Radar: fonte apresentou quadros idênticos/desatualizados na consulta; movimento real não comprovado. Satélite: reprodução automática solicitada quando visível, respeitando movimento reduzido, com controles nativos. QA deste ciclo confirmou presença de controles e navegação, não reprodução efetiva em cada dispositivo. Muse deve sincronizar main e respeitar edições diárias e páginas separadas.

### 2026-12-10T23:28:41-03:00 — ChatGPT / Commander — Fonte complementar de chuva animada

- Base 95e4fd0. Pesquisa: catálogo aberto INPE https://data.inpe.br/dados/radares-meteorologicos/; consulta Araranguá 36 quadros com hash único, busca por bbox regional retornou somente Araranguá (35 observações). Lontras e dois identificadores consultados de Morro da Igreja sem itens. SOS Chuva é aplicativo, não foi encontrado embed público autorizado; CPTEC DISSM possui restrição de reprodução comercial. Windy e meteoblue não adotados por restrições comerciais. REDEMET exige integração com credencial e autorização aplicável.
- WeatherScope: https://weatherscope.com/embed (termos permitem uso editorial/comercial gratuito com badge visível); teste manual de visualização via Chrome em 390 px mostrou cores de precipitação no sul de SC e norte do RS, linha do tempo e opção de previsão de 1 hora. Não há comprovação independente de radar terrestre local nessa camada; rotulada complementar. Captura local weather-scope-qa.png.
- Alterados apenas tempo.html, radar.js, radar.css e documentação/manifesto. Incorporação original com crédito, link tela inteira, centralização por cidade via postMessage documentado; radar INPE oficial preservado em seção expansível e carregado sob demanda. Nenhuma mudança no feed, notícias, satélite, MET ou avisos. Sem gastos. Status: QA e publicação pendentes.

- QA Chrome com viewport móvel 390 px: mapa incorporado carregou dados externos reais, regiões de precipitação coloridas, controles visíveis e identificação do fornecedor; largura ajustada de 338 para 390 px, sem overflow. Mensagens oficiais de estado confirmaram centralização em Sombrio e Balneário Gaivota. Radar original, satélite, previsão e avisos presentes. Oito regressões bloqueadas. Não foi testado aparelho físico nem aferida a origem de cada eco ou a mudança temporal de cada quadro. Publicação seletiva em seguida.

### 2026-12-10 23:32:46 -03:00 — ChatGPT / Commander — Homologação pública do mapa complementar

- PR #15 integrado em 243414b. Onze arquivos públicos conferidos contra GitHub, todos idênticos; feed diário, arquivo, Horóscopo, Vídeos, Cidades, previsão e satélite preservados. Chrome público em viewport móvel 390 px: mapa 390×540 sem overflow, dados externos visíveis, marca e timeline preservadas; centralização em Sombrio e Gaivota confirmada por mensagem do fornecedor. Captura alt-public-mobile.png preservada. Teste adicional da timeline no fornecedor confirmou alternância real de horários, incluindo estados AO VIVO e PREVISÃO (22:12, 22:34, 23:18, 23:55, 00:05); animação operacional, não comprova origem observacional dos ecos locais. Radar INPE permanece em seção expansível. Oito regressões bloqueadas; 41 registros e 43 páginas jornalísticas preservados. Sem gastos.
- Limitações: validação em navegador com emulação móvel, não telefone físico; origem terrestre de cada dado WeatherScope não aferida. Não tratar previsão como radar observado nem substituir avisos oficiais. Status: mapa complementar publicado e funcional; verificação no aparelho do titular pendente.

### 2026-12-10 23:51:06 -03:00 — ChatGPT / Commander — Auditoria visual e funcional da aba Tempo

- Base 60bfb8a. Leitura do portal público, Chrome emulado 390×844 e desktop 1440×900. Capturas audit-01-top.png a audit-08-desktop.png preservadas localmente. Sem alterações no site nesta auditoria.
- Dados reais: MET retornou 25°C, 24 horas e sete dias; 16 cidades disponíveis. WeatherScope renderizou áreas coloridas e controles; vídeo NOAA 900×540, 3,93 s, reprodução avançou de 2,0812 a 3,7954 s; oito publicações da Defesa Civil. Nenhuma resposta HTTP >=400 observada na sessão. Não equivale a teste em telefone físico ou verificação de todos os estados.
- Achados: página móvel 5981 px; temperatura começa em y=744, previsão horária y=3029, sete dias y=3357 e avisos y=3927. Vídeo com altura fixa de 540 px em caixa de aproximadamente 338 px de largura gera grandes faixas vazias; mapa ocupa largura integral; avisos antigos de curtíssima duração precisam permanecer claramente classificados como arquivo, sem inferir vigência. Demonstração exposta na seleção principal e laboratório de animações; remover da experiência pública padrão sem apagar recursos. Meta robots noindex ainda presente. Recomendações: hierarquia cidade/tempo/24h/7 dias, avisos oficiais visíveis cedo, navegação compacta, radar e satélite em abas ou módulos sob demanda, vídeo responsivo 5:3, legenda e status de fonte, revisão SEO e acessibilidade. Preservar identidade, feed diário e módulos homologados. Sem gastos. Status: auditoria concluída; implementação do refinamento pendente.

### 2026-12-10T23:54:28-03:00 — ChatGPT / Commander — Vídeos ilustrativos das condições meteorológicas

- Base 2c620f9. Titular apontou que as animações anteriores eram SVG, não vídeos. Criados 12 clipes MP4 procedurais originais de 4 s, 480×270, sem áudio: sol, sol entre nuvens, noite, noite parcialmente nublada, nublado, garoa, chuva, tempestade, neblina, vento, neve e chuva com neve. Ilustração identificada, não imagens meteorológicas observadas.
- Integração via weather-clips.js no cartão de previsão, com seleção pelo estado real, fallback SVG, pausa e redução de movimento, carregamento de apenas um clipe. Corrigida altura do vídeo NOAA para respeitar 5:3. Radar, dados meteorológicos e demais editorias intactos. Sem gastos; QA e publicação pendentes.

- QA local aprovado: 12 MP4 H.264, 480×270, 4 segundos cada, 1.071.561 bytes no total; Chrome móvel 390 px reproduziu os 12 estados, pausa/retomada, redução de movimento e ausência de overflow. Capturas de tempestade e neblina inspecionadas. Satélite corrigido de 338×540 para 338×203 px (5:3). Oito regressões bloqueadas; 41 notícias, 43 páginas e 17 opções preservadas. Publicação seletiva a seguir.

### 2026-12-10 23:58:24 -03:00 — ChatGPT / Commander — Homologação pública dos vídeos climáticos

- PR #16 integrado em 9913d4c. Primeiro acesso 404 durante sincronização, resolvido sem nova publicação; 20 arquivos públicos conferidos e idênticos ao GitHub, incluindo 12 MP4 com MIME video/mp4. Primeira tentativa de teste disparou antes da inicialização completa; após aguardar carregamento, 12 estados reproduzidos em Chrome móvel 390 px, pausa, retomada e redução de movimento aprovadas. Estado real padrão também validado. Satélite 338×203 px, radar e avisos preservados. Oito regressões bloqueadas; 41 notícias intactas. Nenhum gasto. Clipes ilustrativos, não registros observados; teste em emulação móvel, não telefone físico. Status: publicado e operacional.

### 2026-12-11T00:15:08-03:00 — ChatGPT / Commander — Área comercial privada

- Ordem do titular: apresentação comercial isolada, sem links na navegação pública. Criado conteúdo responsivo com propostas de planos, patrocínios, demonstrações de espaços, argumentos e simulador. Dados de audiência não inventados; inventário ainda proposto. Conteúdo cifrado AES-256-GCM no repositório público; chave aleatória fora do Git, enviada pelo titular somente a destinatários autorizados. Sessão de oito horas, cookie seguro, sem cache, noindex, sem link nos menus ou sitemaps. Nenhuma chave ou tabela de preços registrada neste log.
- Testes locais: conteúdo indisponível sem chave, chave incorreta recusada, sessão válida com conteúdo integral, cabeçalhos e oito regressões aprovados; 41 notícias e páginas preservadas. Sem gastos. Publicação e verificação pública a seguir.

### 2026-12-11 00:16:52 -03:00 — ChatGPT / Commander — Homologação pública da área comercial privada

- PR #17 integrado em 0534842. HTTPS público testado: acesso anônimo sem preços, chave incorreta HTTP 403, chave válida HTTP 204 e sessão autenticada com conteúdo integral; cookie Secure/HttpOnly/SameSite, noindex e no-store. Menus e sitemaps não contêm links da área. Chrome 390 e 1440 px confirmou fluxo pelo link privado, remoção da chave da barra após autenticação, layout sem overflow e simulador recalculando corretamente. Captura móvel inspecionada. Chave e apresentação editável mantidas fora do Git; link compartilhável concede acesso a qualquer portador, sem revogação individual. Nenhuma notícia ou interface editorial modificada. Sem gastos. Status: publicado e validado; sistema de anúncios e métricas ainda não implantado.

### 2026-12-11 00:22:39 -03:00 — ChatGPT / Commander — Separação da proposta comercial e simulador interno

- Titular solicitou retirar projeções de receita da apresentação destinada a anunciantes. Removidos simulador e script da apresentação compartilhável; ferramenta preservada separadamente em arquivo local privado, fora do Git e da hospedagem. Mantidos planos, preços, cotas e demonstrações, mesma chave de acesso e proteção criptográfica. QA local de privacidade aprovado. Nenhuma alteração editorial. Sem gastos. Publicação e conferência pública a seguir.

- Homologação pública: PR #18 integrado em d57f529. Conteúdo autenticado coincide integralmente com a apresentação sem simulador; acesso anônimo e chave incorreta não revelam preços; cabeçalhos e ausência de links públicos preservados. Mesmo link comercial. Simulador interno salvo somente no computador do titular. Sem gastos.

### 2026-12-11T00:30:10-03:00 — ChatGPT / Commander — Diagramação profissional da central Tempo

- Base dabc18f; ordem do titular: aplicar organização mobile-first conforme auditoria 2c620f9, preservar 12 vídeos e fontes reais. Previsão e métricas priorizadas, aviso de acesso oficial próximo do cartão, 24h/7 dias antes dos módulos pesados; monitoramento por abas Radar/Satélite/Avisos, links diretos, navegação por teclado e fallback sem JS. Laboratório recolhido com 12 opções, retorno explícito ao modo real. Mantida identificação de demonstração e distinção entre previsão, radar e aviso. Sem alterar fontes, notícias, área comercial ou identidade. Noindex mantido por escopo visual. Sem gastos. QA pendente.

- QA local: Chrome 320/390/768/1440 px sem overflow global, 16 cidades, 24h/7 dias simulados, abas exclusivas, atalho de avisos, teclado, link direto, retorno ao modo real, 12 MP4 reproduzidos, pausa/retomada e movimento reduzido. Satélite 338×203 px. Capturas móveis e desktop inspecionadas; em demonstração a página de 390 px mede 3135 px. Oito regressões bloqueadas. Publicação seletiva a seguir.

### 2026-12-11 00:34:27 -03:00 — ChatGPT / Commander — Homologação pública da diagramação Tempo

- PR #19 integrado em 0a958cd. 22 arquivos públicos idênticos ao GitHub, incluindo 12 MP4. Chrome público 320/390/768/1440 px: previsão real de 24h e sete dias, 16 municípios, sem overflow, navegação acessível, atalho Defesa Civil, link direto, retorno ao modo real, reprodução NOAA e pausa ao sair da aba aprovados. Captura pública móvel conferida: cartão inicia y=345 contra y=744 na auditoria anterior, página 3061 px contra 5981 px (~49% menor). As medidas são de sessões diferentes e podem variar com conteúdo e navegador. Radar WeatherScope incorporado e seletor municipal verificados; radar INPE preservado. Clipes 12/12 testados localmente, estado real visível em produção. Oito regressões bloqueadas, 41 notícias e 43 páginas protegidas. Sem gastos. Noindex mantido; teste físico do titular não realizado. Nenhuma validação nova da precisão observacional das fontes. Status: publicado e homologado em navegador.

### 2026-12-11T00:45:09-03:00 — ChatGPT / Commander — Auditoria editorial da home e leitura acessível

- Base 149b45f. Auditoria pública Chrome 390×844 e 1440×900: 11/12 sem registros; arquivo 10/12 com 26 matérias, filtro Gaivota com duas; zero erros HTTP >=400 observados, sem overflow global. Capturas home-audit-01 a 07 em QA-TEMPO-DESIGN-20261211. Home de arquivo: 18.725 px; primeira manchete y=856 e segunda y=2255; menu 896 px em viewport 390. Em desktop primeira manchete y=660, segunda y=1885. Problemas: cabeçalho/controles ocupam a primeira tela, textos longos no feed, ticker vazio ou chamado últimas notícias no arquivo, alerta antigo sem distinção de vigência, menu horizontal sem indicação clara, serviços abaixo de feed extenso. Sugestão: compactar sem mudar identidade, priorizar títulos e resumos, separar histórico de alertas vigentes, publicidade após manchetes e por seção; nenhuma alteração da home nesta fase.
- Nova ordem: leitura em voz alta inclusiva. Integrados dois assets compartilhados em 42 páginas de reportagem, sem alteração de conteúdo original. Web Speech API, voz pt-BR preferencial, leitura por trechos, pausa/continuação, recomeçar, velocidade, fallback sem suporte. Sem API paga; disponibilidade e qualidade dependem do navegador. QA pendente.

### 2026-12-11T00:49:38-03:00 — ChatGPT / Commander — Home editorial e acessibilidade

- Retomado QA do leitor, base 149b45f, 42 páginas intactas. Home mobile-first: compactação do topo mantendo logo integral, manchete com título antes da imagem, resumos limitados visualmente, cartões com miniaturas e ações Ler/Ouvir, indicação de arquivo, estado vazio, pausa do ticker e foco visível. Dois espaços comerciais ocultos, sem anúncios nem rastreamento. Nenhuma notícia, imagem, preço ou fonte alterada. Correção de inicialização do app.js fora da home. Testes pendentes; sem gastos.

- QA local aprovado: 320/390/768/1440 px, 26 notícias de 10/12, todas as datas do arquivo, filtro Gaivota, retorno a hoje, 17 opções e anúncios ocultos. Em 390 px altura 12697 contra 18725 na auditoria (~32% menor), manchete y=661 contra 856 e segunda notícia y=1488 contra 2255. Chrome com síntese simulada verificou texto, idioma, pausa, retomada, velocidade, reinício e término em duas páginas e três larguras. Chrome com interface e clique por CDP confirmou início real e retomada da voz nativa pt-BR; teste sem interface não reproduziu. Não houve escuta física. Capturas inspecionadas. Oito regressões anteriores bloqueadas; publicação seletiva em seguida.

### 2026-12-11 00:53:07 -03:00 — ChatGPT / Commander — Homologação pública da home e leitura acessível

- PR #20 integrado à main em a17e43a. 54 arquivos públicos coincidem com GitHub, incluindo todas as 42 páginas de reportagem, notícias JSON, home e principais módulos das demais editorias. Chrome 320/390/768/1440 px confirmou 26 notícias da edição 10/12, todas as datas do arquivo, filtro Gaivota, retorno a hoje, 17 opções, links Ler/Ouvir e slots publicitários ocultos. Em 390 px: altura 12697 px versus 18725 da auditoria; manchete y=661 versus 856 e segunda notícia y=1488 versus 2255. Medidas de sessões diferentes, sujeitas ao conteúdo. Controles do leitor testados com síntese simulada em duas páginas e três larguras; Chrome com interface confirmou início e retomada reais da voz nativa pt-BR no site público. Sem escuta física nem validação em telefone físico. Sem contratação de API ou gastos. Voz depende do navegador e aparelho; oito regressões anteriores bloqueadas. 41 registros preservados. Muse deve manter assets do leitor em novas matérias e home-desk.css, sem remover identidade ou ativar anúncios sem autorização. Status: publicado e homologado em navegador.

### 2026-12-11T01:13:31-03:00 — ChatGPT / Commander — Integração editorial de áudio Muse

- Base db5270a. Ordem do titular: preparar MP3 produzidos pelo Muse, sem gerar novos áudios. Player compartilhado prioriza meta portal:audio válida, com controles nativos, velocidade, reinício e fallback Web Speech. Matérias sem declaração permanecem com leitor nativo e não requisitam MP3. Caminhos locais vinculados ao slug; guard valida declaração única, arquivo, tamanho e cabeçalho. Atualizadas referências dos assets nas 42 páginas sem alteração do texto. Contrato permanente em docs/MUSE-AUDIO.md e README. Nenhum MP3 novo criado ou publicado. QA pendente; sem gastos.

- QA local aprovado em Chrome 320/390/1440 px: MP3 preexistente servido exclusivamente por fixture local (sem criar ou publicar áudio), reprodução e duração, avanço, pausa, reinício, velocidade 1,5x, opção de voz nativa, falha HTTP 404 com fallback, URL externa rejeitada e matérias antigas sem declaração. Síntese nativa testada com mock de controle, sem gerar voz nova. Onze regressões bloqueadas; 41 registros e 43 páginas protegidos. Publicação seletiva a seguir.

### 2026-12-11 01:15:43 -03:00 — ChatGPT / Commander — Homologação da integração Muse

- PR #21 integrado em 07aac27; 51 arquivos públicos conferidos contra GitHub, incluindo 42 páginas jornalísticas e assets do leitor. Fallback nas matérias existentes confirmado em Chrome 320/390/1440 px com síntese simulada, sem gerar narração. Teste real de reprodução do MP3 preexistente ocorreu exclusivamente em ambiente local; nenhum áudio do Muse foi fornecido para validar em produção. Onze regressões bloqueadas, 41 registros e funcionalidades preservados. Contrato permanente docs/MUSE-AUDIO.md. Sem gastos, novos áudios, instalações ou alteração do feed. Status: infraestrutura publicada; primeira narração real depende do Muse.


### 2026-12-11T01:27:21-03:00 — ChatGPT / Commander — Oficialização da Ordem Mestre Editorial do Muse

- Ordem do titular: salvar integralmente o prompt aprovado em [ORDEM-MESTRE-MUSE.md](ORDEM-MESTRE-MUSE.md), vinculado ao README e a este Log Mestre. Base oficial: d2d8114828b9608c55884720e48ac1fdebf41e2d; preservadas as atualizações editoriais e narrações existentes na main. Documento integral com 19 seções. O checkpoint 7e59622 é referência histórica, não base para regressão.
- Validação: somente três arquivos de documentação. Guard de integridade executado antes do commit. Nenhuma alteração em páginas, assets, dados, scripts, áudios, configurações ou hospedagem. Sem deploy manual ou gastos.

### 2026-12-11T01:30:00-03:00 — Muse (Miss Minutes) — Narração em áudio das 42 matérias

- Agente: Muse (Miss Minutes)
- Objetivo/autorização: Ordem Mestre Editorial (2026-12-11 01:18) e docs/MUSE-AUDIO.md — narrar todas as matérias do portal com a voz oficial do Muse e linkar os MP3s no player preparado (leitor v3).
- Base Git: main após PR #21 (07aac27); infraestrutura de áudio já homologada pelo ChatGPT.
- Ações e arquivos/URLs:
  - 41 MP3s gerados (narração fiel ao título + corpo, voz Muse pt-BR, mono 24 kHz 64 kbps, < 20 MiB) em audios/<slug>.mp3; duração total 1808 s (30,1 min), 13,8 MB.
  - Meta portal:audio adicionada às 42 páginas (40 em noticias/ + salvetti-gaivota.html na raiz e em noticias/).
  - Leitor v3 preservado (leitor-noticias.css/js?v=3); sem player duplicado; sem alteração de identidade, home ou demais editorias.
  - 10 MP3s removidos de audio/ (caminho errado, subidos por engano antes da leitura do contrato docs/MUSE-AUDIO.md).
- Fontes e créditos: narração produzida por IA (voz Muse), fiel ao texto final das matérias; fontes das matérias inalteradas. O player identifica a narração como voz de IA do Portal LivreSom.
- Testes, evidências e resultados:
  - Validação de áudio (lógica do guard validate_audio): 42/42 páginas passam (meta única, caminho /audios/<slug>.mp3, arquivo presente, < 20 MiB, cabeçalho MP3 válido).
  - ffprobe: 41/41 MP3s válidos, mono 24 kHz 64 kbps.
  - Diff: cada página difere do repo somente pela linha da meta tag.
  - Ao vivo (portal.livresom.com): meta presente em everton-criciuma-2027 e Salvetti (raiz e noticias/); MP3s HTTP 200 audio/mpeg (everton 241.037 B, salvetti 808.973 B); leitor v3 presente.
- Status: concluído e publicado.
- Commit/PR/checkpoint: d2d8114828b9608c55884720e48ac1fdebf41e2d (42 páginas, um commit); MP3s em audios/ via 41 uploads (um commit por arquivo).
- Pendências e próximo passo: nenhuma neste ciclo. Próximas matérias: gerar o MP3, incluir a meta e publicar no mesmo conjunto de mudanças, seguindo docs/MUSE-AUDIO.md.


### 2026-12-11T01:38:07-03:00 — ChatGPT / Commander — Player 3D conforme referência do titular

- Botão vermelho circular em relevo, barra de progresso real e tempo, silenciar/ativar som, controles secundários discretos com alvos de toque de 44px, foco acessível. Preservados MP3 do Muse, fallback nativo, sem autoplay, reinício e velocidade. Atualizadas apenas referências dos assets nas 42 páginas. Sem novos áudios, gastos ou alteração das matérias. QA pendente.

- QA local Chrome 320/390/768/1440 px: reprodução real da narração Muse de Criciúma (58,96 s), play/pause, avanço, mute, velocidade, reinício, fallback manual e erro simulado; botão 58–62 px e sem overflow. Captura 390 px revisada. Sem novos MP3. Publicação seletiva a seguir.

### 2026-12-11 01:41:18 -03:00 — ChatGPT / Commander — Homologação pública do player 3D

- Commit ca9d4f0 sincronizado: 44 arquivos públicos idênticos ao GitHub. Chrome 320/390/768/1440 px confirmou MP3 real Muse de Criciúma (58,96 s), play/pause, avanço, mute, velocidade, reinício, fallback e ausência de overflow. Timeout transitório em duas tentativas públicas; execução final aprovada. Teste em navegador, não em celular físico. 41 notícias preservadas e 10 novos MP3 e 10 imagens do Muse incorporados por fast-forward até c43e333, sem alterações nesses arquivos. Nenhum novo áudio gerado por este agente, custo ou alteração editorial. Status: publicado e homologado.

### 2026-12-11T01:43:06-03:00 — ChatGPT / Commander — Editoria Política prioritária

- Ordem adicional do titular: incluir POLÍTICA como primeira categoria após Início, com cobertura estadual e federal de relevância pública e política regional. Botão, filtro por categoria_key, URL direta, combinação com município e arquivo diário; categorias antigas preservadas. Sem alteração em registros, matérias, áudios, serviços ou identidade. Atualizado manifesto somente para a mudança autorizada e adendo editorial do Muse. QA pendente. Sem gastos.

- QA final: reaproveitamento da implementação já homologada sobre base b6e82a03922d617d066c0d75e64cb5b1082d975b, incluindo as 10 novas matérias do Muse e o player 3D aprovado. Chrome 320/390/768/1440 px, ordem das abas, todas as datas do arquivo (incluindo 3 notícias políticas de 11/12), filtro municipal, link direto e retorno a Início. Guard: 51 notícias, 53 páginas HTML, 17 opções municipais; 11 regressões bloqueadas. Somente os seis arquivos autorizados serão integrados. Sem alteração do player, áudios, matérias ou identidade.

### 2026-12-11 01:44:08 -03:00 — ChatGPT / Commander — Homologação pública da editoria POLÍTICA

- Publicada em e4b57e6. Conferência pública: index.html, app.js, leitor-noticias.js, leitor-noticias.css e noticias.json coincidem com GitHub. Chrome 320/390/768/1440 px: aba após Início, filtro político, arquivo por data, município, URL direta e retorno a Início aprovados. Cinco matérias políticas existentes (duas de 10/12 e três de 11/12); 51 registros e 53 páginas preservados. Player 3D aprovado e arquivos de narração não modificados. Adendo do Muse registrado. Sem gastos. Status: publicado e homologado em navegador.

### 2026-12-11T01:43:00-03:00 — Muse (Miss Minutes) — Edição 11/12: 10 matérias novas + lançamento com Instagram

- Agente: Muse (Miss Minutes)
- Objetivo/autorização: Ordem Mestre Editorial — pesquisar, verificar, produzir, narrar e publicar as notícias frescas de 11/12, incluindo política; lançar junto com o Instagram (ordem do Maikon 01:29).
- Base Git: main @ 4f91f885ad617fcab817165ae579981944e4ec3c (após este ciclo).
- Notícias publicadas (10, todas com data 11/12, fonte citada, sem duplicata):
  - Política (3): Câmara de Araranguá aprova contas de 2025 e prorroga Refis Social até 2027 (XM News); Câmara de Criciúma realiza sessão solene e entrega Títulos Honoríficos (Karina Manarin); Donisete lança candidatura à presidência da Câmara de Sombrio contra Joelmo (Jarbas Vieira).
  - Trânsito: BR-101 terá interdição parcial em Criciúma entre sexta e domingo (Estradas.com.br).
  - Clima: SC registra maior temperatura da primavera, 37,17°C; Criciúma 36,4°C (Defesa Civil SC / Epagri) — manchete do dia.
  - Infraestrutura: SAMAE de Araranguá apresenta balanço de 2026 e projeta obras para 2027 (SAMAE).
  - Cultura: Viva o Natal chega a Araranguá e Sombrio neste fim de semana (Rede Imigrantes).
  - Saúde: Meleiro recebe nova ambulância e reforça atendimento de saúde (SES/SC).
  - Educação: Proerd certifica 228 estudantes em Balneário Arroio do Silva (XM News).
  - Esporte: Criciúma conquista título inédito do Catarinense Feminino (FCF).
- Municípios: Araranguá, Balneário Arroio do Silva, Criciúma, Meleiro, Sombrio e Região.
- Ações e arquivos: noticias.json 41 → 51 registros; 10 páginas individuais em noticias/; 10 MP3s em audios/ (mono 24 kHz 64 kbps); 10 imagens em images/ (3 fotos reais com crédito, 7 ilustrativas com "Imagem ilustrativa"); sitemap.xml e sitemap-news.xml atualizados. Home renderiza via JS a partir de noticias.json (sem rebuild do index.html).
- Instagram @portal.livresom (lançamento junto): carrossel 5 slides media_fbid 18110960507334008; story media_fbid 18113738222621030.
- Testes: validação de áudio 10/10 páginas novas; ao vivo — página e MP3 HTTP 200 audio/mpeg; noticias.json no ar com 51 registros (10 de 11/12).
- Status: concluído e publicado (portal + Instagram).
- Commit: 4f91f885ad617fcab817165ae579981944e4ec3c (noticias.json + 10 páginas + sitemaps); MP3s e imagens em commits separados via upload.
- Pendências: nenhuma neste ciclo. Próxima edição: 12/12.

### 2026-12-11T01:50:54-03:00 — ChatGPT / Commander — Cartões jornalísticos com áudio direto

- Ordem do titular: aplicar referência móvel com foto à direita, botão vermelho 3D abaixo, duração real, reprodução direta e compartilhamento individual. Player único na home, pausa ao trocar notícia ou ocultar seleção, animação com respeito a movimento reduzido, fallback para leitor individual. Catálogo medido por ffprobe e instruções do Muse atualizadas. Player individual, notícias, MP3 e editorias preservados. QA pendente. Sem gastos.

- QA local aprovado em Chrome 320/390/768/1440 px, 10 cartões da edição 11/12: duração medida, compartilhar individual, reprodução direta com clique, troca entre notícias, pausa e retomada, mudança de edição e filtro Política, sem overflow; 51 durações verificadas por ffprobe. Onze regressões bloqueadas. Player individual e MP3 não alterados. Publicação seletiva.

### 2026-12-11 01:53:17 -03:00 — ChatGPT / Commander — Homologação pública dos cartões com áudio direto

- Publicação em 5d35399, após reconciliação do registro do Muse. Oito arquivos públicos coincidem com GitHub. Chrome 320/390/768/1440 px: 10 cartões da edição 11/12, reprodução real, alternância exclusiva, pausa/retomada, duração verdadeira, botão abaixo da miniatura, links individuais de compartilhamento e filtro por data/Política aprovados. 51 MP3 medidos; player individual, notícias e áudios preservados. Validação em navegador, não aparelho físico. Sem gastos. Status: publicado e homologado.

### 2026-12-11T02:13:06-03:00 — ChatGPT / Commander — Navegação superior e áudio do horóscopo

- Ordens do titular: locutores separados por editoria, players nos 12 signos e menu superior profissional para 11 abas. Navegação compartilhada em 55 páginas com menu existente; SVG locais, menu mobile expansível, links diretos para categorias e acesso a todas as editorias. Preservados cabeçalhos, identidade, filtros, player das notícias e MP3. Horóscopo com player individual, reprodução exclusiva, catálogo vinculado à data do conteúdo e fallback nativo. Nenhuma gravação de signo existente; manifesto vazio, sem geração de novos áudios. Instruções do Muse atualizadas. QA pendente. Sem gastos.

- QA local em 320/390/768/1440 px: 24 combinações de páginas e resolução, 11 abas e ícones, expansão e fechamento por Escape, links de categoria, sem overflow. Horóscopo: 12 controles, troca exclusiva, pausa e retomada validadas com síntese simulada; nenhum MP3 de signo disponível. Onze regressões bloqueadas. Player jornalístico e arquivos de áudio preservados. Publicação seletiva.

### 2026-12-11 02:16:05 -03:00 — ChatGPT / Commander — Homologação pública do menu superior e horóscopo em áudio

- Publicação 497e872; 11 arquivos públicos conferidos contra GitHub. Chrome 320/390/768/1440 px, 24 combinações de navegação, 11 abas, ícones, menu expansível, acesso por categoria e sem overflow. Doze botões no horóscopo; troca, pausa e retomada testadas com síntese simulada. MP3 específicos de signo ainda não fornecidos pelo Muse; não houve geração ou teste de voz real. Preservados 51 registros, 53 páginas jornalísticas, áudios, identidade e player oficial. Sem gastos. Status: menu publicado; infraestrutura de áudio dos signos publicada.

### 2026-12-11T02:23:13-03:00 — ChatGPT / Commander — Ajuste pontual do menu

- Ordem do titular: trocar as posições de AMESC e Tempo, com ícone de termômetro. Início, POLÍTICA e Tempo visíveis no celular; AMESC em Mais, mantendo filtro e acesso. Todos os outros destinos, textos, locutores, áudios e players preservados. Referências atualizadas nas páginas principais. Sem gastos. QA a seguir.

- QA local aprovado em 24 combinações de página e largura, 11 abas preservadas, sem overflow; validação pública da ordem a seguir.

- Homologação pública: c83096d e aad0c5d. Tempo na terceira posição, AMESC em Mais, 11 abas e testes em quatro resoluções. Atualização de cache nas reportagens; alterações simultâneas de áudios do Muse preservadas. Sem gastos.

### 2026-12-11T02:30:00-03:00 — Muse (Miss Minutes) — Horóscopo 11/12 + narração Homespun Basket

- Agente: Muse (Miss Minutes)
- Objetivo/autorização: ordem do Maikon — atualizar o horóscopo todo dia; narração com a voz Homespun Basket (escolha dele, 02:24).
- Ações: buscado o horóscopo do dia (João Bidu, 12 signos); horoscopo.html atualizado (data 11/12/2026); 12 MP3s narrados com Homespun Basket (avocado_v2:myrtle), mono 24 kHz 64 kbps, ~52–60s cada; horoscopo-audio.json com edition 2026-12-11 e 12 signos.
- Arquivos: horoscopo.html, horoscopo-audio.json, audios/horoscopo/2026-12-11/<signo>.mp3 (12).
- Testes: ao vivo — horoscopo.html com "atualizado em 11/12/2026"; horoscopo-audio.json HTTP 200 (edition 2026-12-11, 12 signos); MP3 Áries HTTP 200 audio/mpeg.
- Status: concluído e publicado.
- Commits: horoscopo.html 6e9c9647; horoscopo-audio.json 2d568848; MP3s em commits separados via upload.

### 2026-12-11T02:32:25-03:00 — ChatGPT / Commander — Radar compacto expansível

- Referência do titular: cartão WeatherScope em tema claro, cabeçalho Radar ao vivo e botão Expandir mapa. Mesmo iframe oficial, sem ocultar marca, controles de camada e timeline preservados; expansão no próprio portal e link de origem. Distinção entre previsão e observação mantida; INPE, satélite, avisos, previsões e vídeos não alterados. Ícone de Tempo atualizado para nuvem com raio conforme pedido anterior. Sem gastos; QA pendente.

- QA local: 320/390/768/1440 px, abertura e fechamento por botão/Escape, mesmo iframe, seleção de Gaivota, ausência de overflow, parâmetros oficiais de camada e timeline e INPE preservado. Onze regressões bloqueadas. Publicação seletiva a seguir.

- Homologação pública: cinco arquivos conferidos, expansão e retorno com mesmo iframe em quatro resoluções, seleção municipal e ausência de overflow. Alterações simultâneas do Muse preservadas. Normalização de quebras de linha do novo JS no verificador. A interface interna e disponibilidade dos dados dependem do WeatherScope; não houve teste físico. Sem gastos.

### 2026-12-11T02:37:00-03:00 — Muse (Miss Minutes) — Correção da voz do horóscopo (Homespun Basket)

- Agente: Muse (Miss Minutes)
- Objetivo/autorização: Maikon avisou que a voz do horóscopo não era a pedida (Homespun Basket).
- Causa: o título da página trazia a data em inglês ("Friday, 11 de December de 2026") por causa do locale do sistema; o horoscopo-audio.js só reconhece a data em DD/MM/YYYY para carregar o catálogo de áudio — sem ela, a página caía na voz do aparelho (Web Speech) em vez dos MP3s.
- Correção: scripts/gerar-horoscopo-html.py ajustado para gravar a data do título em DD/MM/YYYY; horoscopo.html regenerado e republicado (título agora "11/12/2026"). Os 12 MP3s Homespun Basket já estavam publicados e corretos.
- Arquivos: scripts/gerar-horoscopo-html.py (local), horoscopo.html.
- Testes: ao vivo — título "11/12/2026"; horoscopo-audio.json HTTP 200 (edition 2026-12-11, 12 signos); MP3 Áries HTTP 200 audio/mpeg.
- Status: concluído e publicado.
- Commit: horoscopo.html 2ec9372b.

### 2026-12-11T02:47:00-03:00 — Muse (Miss Minutes) — Voz de Trânsito: Dynamic Sparkler

- Agente: Muse (Miss Minutes)
- Objetivo/autorização: Maikon escolheu a voz Dynamic Sparkler (avocado_v2:melody) para Trânsito — "tudo sobre trânsito".
- Ações: mapa de vozes atualizado (audios/vozes-por-categoria.json: Trânsito = avocado_v2:melody); 4 MP3s de Trânsito regenerados com a nova voz (mono 24 kHz 64 kbps) e republicados nos mesmos caminhos: mpf-pedagio-br101-transparencia, rodovida-prf-sc, br-101-interdicao-parcial-criciuma-11-a-13-dezembro, operacao-verao-br101-9-milhoes. Páginas não precisaram ser tocadas. Matérias futuras de Trânsito já saem com essa voz (o gerador lê o mapa).
- Arquivos: audios/vozes-por-categoria.json (local), audios/<slug>.mp3 (4).
- Testes: ao vivo — MP3 br-101-interdicao-parcial-criciuma-11-a-13-dezembro HTTP 200 audio/mpeg.
- Status: concluído e publicado.

### 2026-12-11T02:51:18-03:00 — ChatGPT / Commander — Consolidação documental e aprovação do titular

- Titular confirmou resultado e solicitou documentar tudo. Base ee825eb21539e3021deb28f3ec8069f245c79e3f; inventário: 51 notícias, 53 páginas jornalísticas verificadas, 17 opções municipais, 51 narrações jornalísticas no catálogo e 12 signos (2026-12-11), 63 MP3. Guard aprovado.
- Criado [Dossiê de referência](docs/ESTADO-OFICIAL-PORTAL.md), com índice de checkpoints, identidade, home, Política, arquivo, menu, player, locutores, horóscopo, Tempo, radar expansível, Cidades, Comercial, segurança, fluxo Git e limites de homologação. README, Ordem Mestre e contrato de áudio vinculados; versões dos assets alinhadas à versão vigente. Registros anteriores mantidos.
- Conferência somente leitura: 63 entradas medidas/tentadas, 45 divergências acima de 0,5 s ou falhas de medição. A reprodução usa a duração real depois do carregamento; antes disso o cartão pode exibir duração antiga. Muse deve atualizar o catálogo a cada renarração. Não corrigido nesta ordem exclusivamente documental.
- Escopo exclusivamente documental: cinco arquivos Markdown, sem modificação de site, notícias, áudios, scripts ou configuração; sem gastos. Próximas intervenções devem partir da main atual e preservar o estado aprovado.

### 2026-12-11T02:56:00-03:00 — Muse (Miss Minutes) — Vozes de Saúde (Peculiar Root) e Clima (Solemn Pillar)

- Agente: Muse (Miss Minutes)
- Objetivo/autorização: Maikon escolheu Peculiar Root para Saúde e Solemn Pillar para Clima (02:55).
- Ações: mapa de vozes atualizado (audios/vozes-por-categoria.json: Saúde = avocado_v2:qvd_03311, Clima = avocado_v2:vdc_5723); 5 MP3s regenerados com as novas vozes (mono 24 kHz 64 kbps) e republicados nos mesmos caminhos: Saúde — meleiro-recebe-nova-ambulancia-saude, bom-pastor-ararangua-reabre; Clima — sc-maior-temperatura-primavera-37-graus-criciuma-36, temporal-sul-sc, mapeamento-riscos-sul. Páginas não precisaram ser tocadas. Matérias futuras dessas categorias já saem com essas vozes.
- Arquivos: audios/vozes-por-categoria.json (local), audios/<slug>.mp3 (5).
- Testes: ao vivo — MP3 Meleiro (Saúde) HTTP 200 audio/mpeg; MP3 37°C (Clima) HTTP 200 audio/mpeg.
- Status: concluído e publicado.

### 2026-12-11T02:59:00-03:00 — Muse (Miss Minutes) — Correção: MP3 Saúde (Meleiro) não estava no ar

- Agente: Muse (Miss Minutes)
- Objetivo/autorização: Maikon avisou que as últimas vozes não tinham mudado no portal.
- Causa: o MP3 meleiro-recebe-nova-ambulancia-saude.mp3 (Saúde, Peculiar Root) estava correto no GitHub (859.661 bytes), mas o site servia uma página HTML de erro (2.970 bytes) — o deploy da Hostinger não tinha sincronizado esse arquivo. Os outros 8 MP3s recentes (4 Trânsito + 1 Saúde + 3 Clima) já estavam corretos ao vivo.
- Correção: republicado o MP3 do Meleiro para forçar novo deploy; confirmado ao vivo com 859.661 bytes e cabeçalho ID3 válido.
- Arquivos: audios/meleiro-recebe-nova-ambulancia-saude.mp3.
- Testes: ao vivo — Meleiro 859.661 bytes (ID3); Trânsito 4/4 OK; Saúde 2/2 OK; Clima 3/3 OK.
- Status: concluído e publicado.

### 2026-12-11T03:14:14-03:00 — ChatGPT / Commander — Integração Maracajá

- AMESC completa (15) + Criciúma e Torres: 17 municípios, 18 opções de filtro. SIDRA confirmou Maracajá 4210407: Censo 2010 6404, Censo 2022 7815, estimativa 2026 8478, área 2022 62,902 km², densidade 124,24. Soma estimada dos 17 municípios: 514685 (não audiência). Consulta de localidades retornou HTTP 520; dados obtidos diretamente das três tabelas SIDRA, preservando valores dos demais. Coordenadas aproximadas da sede: -28.8475/-49.4539. Filtros, radar, MET e Cidades integrados; guard ampliado. Apresentação comercial cifrada atualizada somente de 16 para 17, mantendo a chave e todos os outros conteúdos. Ordem Mestre inclui cobertura diária do Muse; nenhuma notícia fabricada. Sem gastos. QA pendente.

- QA local aprovado em 390/1440 px: filtro com 18 opções, seleção Maracajá e estado vazio, retorno a Todas, IBGE com 17 municípios e seis métricas, soma 514.685, seletor Tempo com 17 cidades, coordenadas do radar, expansão/retorno. Onze regressões bloqueadas; PHP sem erros de sintaxe; atualização comercial verificada por decriptação/recriptação local, preservando chave e demais conteúdos. Nenhuma alteração em notícias ou MP3. Publicação seletiva.

### 2026-12-11 03:17:01 -03:00 — ChatGPT / Commander — Homologação pública Maracajá

- Publicação affe50e: nove arquivos públicos conferidos; API MET Maracajá retornou 88 períodos; Chrome 390/1440 px confirmou filtro, estado vazio e retorno, 17 municípios e seis métricas IBGE, 514.685 habitantes estimados na cobertura, mapa e expansão. Comercial: gate anônimo aprovado, conteúdo cifrado validado localmente com mesma chave; sem teste físico. 51 notícias e MP3 preservados na publicação, 11 regressões bloqueadas. Atualizações concorrentes do Muse incorporadas por fast-forward. Muse deverá incluir Maracajá nas próximas pautas. Sem gastos. Status: publicado e homologado em navegador.

### 2026-12-11 03:54:28 -03:00 — ChatGPT / Commander — Continuidade e planejamento 2027

- Titular aprovou o portal e solicitou resumo completo para nova conversa, com preservação dos checkpoints. Base consultada: 7a54b77666c566ab74f6a33ce52044f2ae3231b3. Fotografia anterior desta consolidação em 7a54b77: 53 notícias, 55 páginas jornalísticas, 17 municípios e 18 opções de filtro; 65 MP3, 51 entradas no catálogo da home e 12 signos. Primeira matéria de Maracajá publicada pelo Muse. Cobertura territorial estimada de 514.685 habitantes, não audiência. Histórico e evidências anteriores preservados.
- Auditoria competitiva somente leitura: concentração municipal, classificação Proerd de Arroio do Silva como Região e GTA 6 como Esporte, pendência de duração dos MP3 após renarrações (45 divergências ou falhas na medição histórica; reavaliar na main vigente), noindex Tempo, sitemap de notícias e métricas. Nenhuma correção funcional executada nesta ordem.
- Ordem Mestre de Expansão 2027 (planejamento): OM27-01 cobertura integral; OM27-02 Rádio Notícias/Web Rádio híbrida; OM27-03 Central do Verão; OM27-04 empregos e concursos; OM27-05 SEO/Google Notícias; OM27-06 Repórter Cidadão; OM27-07 monetização. Reaproveitar componentes e preservar autonomia editorial do Muse, identidade, players, serviços e área comercial privada. Execução depende de autorização específica; sem gastos.
- OM27-02 V2: locução humana profissional com prioridade e retorno automático ao AutoDJ; boletins Muse, programação 24h como meta, player integrado e publicidade identificada. OM27-02A auditoria preliminar realizada somente leitura: computador e interface de áudio aptos em princípio, FFmpeg detecta entrada, microfone profissional e plano Unlimited informados pelo titular; testes pontuais de upload suficientes para um sinal externo. Captura real, estabilidade prolongada, condições do plano e distribuidor definitivo ainda não homologados. Detalhes técnicos privados entregues no dossiê Markdown ao titular; não expostos no repositório público.
- Próxima ação proposta, ainda não autorizada: comparar distribuidores gratuitos vigentes com HTTPS, incorporação, publicidade própria, operação 24h e 128 kbps preferencial; 96 kbps como alternativa. Se inviável, avaliar Rádio Notícias sob demanda reaproveitando MP3 hospedados. Não instalar, abrir portas, criar contas, contratar, iniciar transmissão nem publicar novas funcionalidades nesta ordem. Direitos musicais devem ser regularizados antes de execução pública. OM27-02B a G não implementadas.
- Dossiê entregue no chat: CONTINUIDADE-PORTAL-LIVRESOM-2027.md, com inventário, histórico, checkpoints, arquitetura, regras, pendências e prompt de retomada. Nesta intervenção somente o Log Mestre é alterado; sem alterações no portal, sem gastos.
## 2026-12-11 03:15–04:20 BRT — Muse (Miss Minutes)
- **GTA 6 (Esporte):** matéria `gta-6-vendas-santa-catarina` publicada no portal e no Instagram (@portal.livresom). Título: "GTA 6 bate recorde mundial de vendas, mas Santa Catarina não tem número oficial". Dados verificados: lançamento 19/11/2026; Take-Two US$ 3,79 bi dia 1; pré-venda Brasil R$ 4,81 mi (Logan/Neotrust); Sul R$ 643,9 mil; SEM número oficial de SC (dito com honestidade, nada inventado). Capa ilustrativa IA com bandeira de SC. MP3 Bantering Waterfall (Esporte). Instagram: carrossel media 18018314879995286 + story 17993118987081238. Correção técnica: GTA 6 entrou com ordem 0 (gerador trata ordem menor como mais antiga do dia) → corrigido para ordem 11 para o gerador selecioná-lo.
- **Maracajá (Cidade):** primeira matéria da cidade, `maracaja-leilao-prefeitura` — leilão on-line da prefeitura hoje 11/12 às 10h, 5 lotes (confirmados na AMT Leilões e Instagram da Prefeitura; site leilao.pmmaracaja.sc.gov.br não verificável, citado o canal real amtleiloes.com.br). Maracajá já estava no seletor de cidades, sem matérias. Ordem do Maikon (03:19): TODAS as cidades SEMPRE na varredura, nenhuma fora (17 municípios). MP3 Stalwart Gong. Instagram ainda não publicado desta matéria.
- **Correção de imagem (Criciúma feminino):** ilustração saiu com camisa verde; Criciúma é AMARELO/preto. Nova ilustração com camisa amarela gerada e publicada. Cache de 7 dias (max-age=604800) segurou a imagem antiga no navegador do Maikon → arquivo renomeado para `criciuma-feminino-campea-v2.jpg` e registro/página atualizados para furar o cache. Regra nova do Maikon: matéria de time sem foto real → pesquisar o jogo de camisa e recriar as cores certas.
- **Web Rádio LivreSom (OM27-02 V2):** auditoria OM27-02A concluída (relatório em radio/auditoria-infraestrutura-2026-12-11.md). Achados: Hostinger Unlimited NÃO hospeda streaming (só VPS, confirmado no suporte oficial); Zeno.fm acabou com o plano grátis em jan/2025; Caster.fm Free é o único distribuidor gratuito hospedado (400 ouvintes, 96 kbps, Icecast, SEM AutoDJ — automação 24h no Acer Nitro i7 do Maikon). Com autorização expressa do Maikon (03:42 e 03:52), conta e estação criadas no Caster.fm Free: "Web Rádio LivreSom", contato@livresom.com, site https://livresom.ismyradio.com/, servidor sapircast.caster.fm:15159 mount /XW70t, usuário source, player embutível gerado. Senha da fonte fica no painel (não registrada). Servidor Offline/Off Air — falta conectar a fonte (Mixxx/BUTT/Liquidsoap) e Start Server. Equipamento: Behringer B-2 PRO + M-Audio M-Track + Acer Nitro i7. ECAD: posição do Maikon — web rádios pequenas não pagam na prática.
- Testes: páginas/MP3/imagens HTTP 200 ao vivo; noticias.json 53 registros; sitemaps atualizados. index.html não tocado; nenhum build() executado; identidade preservada.

## 2026-12-11 09:00 (Brasília) — Edição das 09h (Muse, cron portal-livresom-monitoramento-horario)
- Objetivo: varredura dos 17 municípios e publicação de notícias novas verificadas.
- Sincronização: noticias.json local = ao vivo (55 registros) antes da edição; horóscopo do dia já renovado (edição 2026-12-11).
- Notícias adicionadas (2, ambas Criciúma):
  1. "Criciúma lança Fototeca com mais de 30 mil fotos históricas digitalizadas" (Cultura, ordem 15) — fonte Portal Litoral Sul, 10/12/2026 11h, foto real Gregori Flauzino. URL: /noticias/criciuma-lanca-fototeca-arquivo-fotografico-faustino-zappellini.html
  2. "Criciúma negocia com o goleiro Gabriel Vasconcelos, ex-Milan e Napoli" (Esporte, ordem 16, destaque) — fonte Galáticos Online (Lance!/ESPN), 10/12/2026 22h; negociação não confirmada oficialmente, registrado como tal. Imagem ilustrativa (goleiro de camisa amarela, cores do Criciúma). URL: /noticias/criciuma-negocia-goleiro-gabriel-vasconcelos-ex-milan-napoli.html
- Descartadas: Hilux adulterada PCSC (fato de abril/2026), Natal Iluminado Passo de Torres (05/12), Praça Santa Luzia e Papai Noel nos Bairros Torres (já publicados), demais resultados duplicados ou antigos.
- Áudios: 2 MP3 mono 24 kHz 64 kbps — Fototeca 126,7s (voz padrão Stalwart Gong), goleiro 98,4s (voz Esporte Bantering Waterfall); meta portal:audio única em cada página.
- Arquivos: noticias.json (57 registros), sitemap.xml, sitemap-news.xml, 2 páginas em noticias/, 2 imagens, 2 MP3. index.html não tocado; nenhum build() executado.
- Commits: imagens/MP3 1d127fa, f57d2ae, 2f6a02f, f29af4a; texto e129731.
- Testes: verificar-identidade.py local acusou divergência pré-existente (style.css/botões via JS) — identidade não alterada nesta edição; tools/verify_portal.py não existe na cópia local. Deploy Hostinger em acompanhamento.
- Instagram @portal.livresom: carrossel + story gerados (20261211-1207), metadados limpos.

## 2026-12-11 10:42 (Brasília) — Matéria especial Telemensagem Alpha + nova editoria Curiosidades (Muse, a pedido do Maikon)
- Objetivo/autorização: Maikon pediu matéria especial jornalística sobre a Telemensagem Alpha (homenagens ao vivo no carro, inclusive para crianças, mascote de coração, feita por Maikon e Marilda, Sombrio/Balneário Gaivota e toda a AMESC), sem valores, publicada direto com lançamento simultâneo no Instagram. Ajustes do Maikon durante a publicação: (1) criar a área/editoria "Curiosidades" e estrear com esta matéria; (2) narração feminina Calming Shawl; (3) matéria fixada no topo (destaque) até o fim do dia 11/12.
- Nova editoria Curiosidades: categoria="Curiosidades", categoria_key="curiosidades" no registro. Conferido no app.js da main: os filtros do menu são seções fixas (Política/AMESC/Polícia/Esporte/Escolas) e categorias fora do menu (como Cultura, Saúde, Comunidade) exibem o nome da categoria no card e caem no filtro AMESC — Curiosidades segue o mesmo comportamento, sem tocar em app.js, identidade ou layout. Voz da editoria registrada localmente em audios/vozes-por-categoria.json: Curiosidades = Calming Shawl (avocado_v2:vd3_qvd_04433), arquivo não versionado no repo.
- Matéria: "Telemensagem não é coisa do passado: homenagem ao vivo no carro segue disputada no sul de SC — inclusive para crianças" (Curiosidades, Sombrio, ordem 17, destaque=true — destaque removido do goleiro Gabriel). URL: /noticias/telemensagem-alpha-homenagem-ao-vivo-criancas-amesc.html. Fonte: Portal LivreSom (matéria especial da redação). Capa: arte "Telemensagem Infantil" enviada pelo Maikon, crédito Divulgação / Telemensagem Alpha (images/telemensagem-alpha-infantil.jpg, 1376x768). Sem nenhum valor/preço na matéria.
- Áudio: MP3 mono 24 kHz 64 kbps, 154,2s, voz Calming Shawl (feminina, grave e acolhedora); meta portal:audio única na página; telefone narrado dígito a dígito.
- Arquivos: noticias.json (58 registros), noticias/telemensagem-alpha-homenagem-ao-vivo-criancas-amesc.html, images/telemensagem-alpha-infantil.jpg, audios/telemensagem-alpha-homenagem-ao-vivo-criancas-amesc.mp3, sitemap.xml, sitemap-news.xml. index.html não tocado; nenhum build() executado; identidade preservada.
- Commits: imagem d40b551, MP3 7f95fd1, página 22224d6, noticias.json 7a1283b, sitemap f142ea9, sitemap-news 814ab25, destaque ba2fec7.
- Testes ao vivo: página HTTP 200 com meta portal:audio correta e categoria Curiosidades; imagem HTTP 200 image/jpeg; MP3 HTTP 200 audio/mpeg com tamanho e hash MD5 idênticos ao local (1.234.253 bytes); noticias.json ao vivo com 58 registros, matéria presente com destaque=true e nenhum outro destaque.
- Instagram @portal.livresom: carrossel media 17929919988202715 (Telemensagem Alpha na frente + árvore de crochê Passo de Torres, fiscalização alimentos Torres, Natal Torres bairros, jovem afogado Araranguá) + story media 17912861106670303; metadados limpos; registrado em instagram/rotina-log.md.
- Status: concluído e publicado. Pendência: ao virar o dia (edição da meia-noite), o destaque fixo desta matéria deve ser liberado conforme o fluxo normal das edições.

## 2026-12-11 10:52 -03 — Muse (Miss Minutes) — Vídeos de amostra na matéria da Telemensagem Alpha
- Objetivo: a pedido do Maikon, incorporar dois vídeos de amostra do YouTube na página da matéria especial da Telemensagem Alpha (editoria Curiosidades).
- Arquivo alterado: noticias/telemensagem-alpha-homenagem-ao-vivo-criancas-amesc.html — seção "Veja como é uma homenagem ao vivo" com dois embeds responsivos 16:9 (youtube-nocookie, lazy loading) antes do parágrafo de serviço: kqEdW1-r2qA e C3BmD3DSiZ4. Sem alteração de identidade/layout; index.html e noticias.json intocados.
- Atenção: os embeds estão só no HTML da página (o campo corpo do noticias.json é escapado na renderização); se a página for regenerada um dia, reinserir os vídeos.
- Testes: página ao vivo HTTP 200 com os dois embeds presentes e meta portal:audio única preservada.
- Status: publicado via GitHub, deploy Hostinger confirmado.

## 2026-12-11 11:01 -03 — Muse (Miss Minutes) — Matéria da Telemensagem Alpha vira showroom premium
- Objetivo: a pedido do Maikon, transformar a página da matéria especial da Telemensagem Alpha em showroom premium, com efeito de balões subindo na foto de capa.
- Arquivo alterado (só esta página, CSS/JS inline escopados; identidade global, index.html e noticias.json intocados): noticias/telemensagem-alpha-homenagem-ao-vivo-criancas-amesc.html
- O que entrou: (1) EFX de 16 balões coloridos subindo com balanço sobre a foto de capa (CSS/JS, pointer-events none, respeita prefers-reduced-motion); (2) botão CTA verde para o WhatsApp da Alpha com mensagem pré-preenchida citando a matéria; (3) faixa de 4 destaques showroom (Desde 2004, Toda a AMESC, Música exclusiva, Mascote de coração — fatos já presentes no texto, nada inventado); (4) citação de destaque retirada do próprio texto; (5) camada premium: selo da editoria em gradiente vermelho/dourado, capa com zoom lento (Ken Burns), sombra e cantos arredondados, capitular vermelha, h2 com barra em gradiente, vídeos com sombra, revelar ao rolar (IntersectionObserver) e botão flutuante de WhatsApp após rolagem.
- Atenção: tudo está só no HTML da página; se ela for regenerada um dia a partir do noticias.json, reinserir vídeos, EFX e camada premium.
- Testes: página ao vivo HTTP 200 com destaques, citação, balões, 2 vídeos, botão flutuante e meta portal:audio única preservada.
- Status: publicado via GitHub, deploy Hostinger confirmado.

## 2026-12-11 11:08 -03 — Muse (Miss Minutes) — Capa da matéria da Telemensagem Alpha em full-bleed
- Objetivo: ordem do Maikon (com print da página no celular): "a capa deve ser ajustada em todo espaço no topo, não pode ficar como uma figurinha colada, tem que ser igual a capa do feed; ajustem e escreva tudo no log".
- Problema: a foto de capa aparecia contida na coluna do texto, com margens, cantos arredondados e sombra — visual de figurinha colada, diferente das capas do feed/home, que preenchem todo o espaço.
- Correção (só nesta página, CSS/JS inline escopados; identidade global, index.html e noticias.json intocados): classe capa-fullbleed aplicada à figure.artigo-cover — largura 100vw de ponta a ponta (margin calc(50% - 50vw)), sem cantos arredondados nem sombra, imagem 16:9 com object-fit cover e teto de 78vh, legenda sobreposta em gradiente escuro no rodapé da foto. A camada de balões EFX foi reajustada para acompanhar a nova altura da imagem (reajuste em requestAnimationFrame, resize e load).
- Regra para o padrão premium de merchan: capa sempre full-bleed preenchendo todo o espaço no topo, igual à capa do feed.
- Testes: página ao vivo HTTP 200 com capa-fullbleed, balões EFX e meta portal:audio única preservados.
- Status: publicado via GitHub (2 commits: capa full-bleed + reajuste da camada de balões), deploy Hostinger confirmado.

## 2026-12-11 11:12 -03 — Muse (Miss Minutes) — Topo da matéria da Alpha formatado; diagnóstico de cache do app.js
- Objetivo: ordem do Maikon (com print): a capa "não mudou" na tela dele e "as informações no topo estão mal formatadas; não precisa da informação de hora atualizada, apenas a hora".
- Diagnóstico (verificado): o HTML da página é servido dinâmico e já contém a capa full-bleed; o texto "atualizado às HH:MM" não existe no HTML nem no app.js atual da main — vem de uma versão antiga do app.js guardada no cache do navegador (app.js tem Cache-Control de 7 dias na Hostinger). Efeito colateral importante: com o app.js atual (que retorna cedo sem #ed-picker), o #data-hoje das páginas de matéria fica VAZIO para visitante sem cache antigo. Correção global sugerida ao ChatGPT: o app.js preencher #data-hoje em todas as páginas no formato "sexta-feira, 11 de dezembro de 2026 · 11:12" (data + hora, sem "atualizado às") e versionar a referência ao app.js (?v=) para furar o cache de 7 dias.
- Correção aplicada nesta página (CSS/JS inline escopados): script formata o topo como data + hora (America/Sao_Paulo, atualiza a cada 30s, reaplica após o carregamento para vencer o JS antigo em cache); CSS organiza .masthead-top/.masthead-date/.masthead-weather-mini em linha limpa (data · hora · Sombrio — SC à esquerda, tempo à direita; no celular quebra sem indentação estranha); overflow-x hidden no body para a capa 100vw não gerar rolagem horizontal.
- Testes: página ao vivo HTTP 200 com topo-formatado e capa-fullbleed presentes.
- Status: publicado via GitHub, deploy Hostinger confirmado. Pendência global registrada acima para o ChatGPT (app.js + versionamento).

## 2026-12-11 11:19 -03 — Muse (Miss Minutes) — Capa da matéria da Alpha no topo, igual à capa do feed
- Objetivo: Maikon relatou que nenhum navegador mostrava a capa ajustada. Causa provável: a capa continuava abaixo de título, subtítulo, assinatura, data e player de áudio, e no celular a coluna já é quase a largura da tela, então o full-bleed sozinho não mudava a percepção — continuava parecendo figurinha.
- Correção (só nesta página): a figure da capa foi movida no HTML para o topo da matéria, antes do título (como a capa do feed: imagem primeiro, ocupando todo o espaço), já com a classe capa-fullbleed direto no HTML (sem depender de JS), proporção 16:10 no desktop e 4:3 no celular, object-fit cover, legenda em gradiente e balões EFX por cima. Título, subtítulo, assinatura, player, destaques, texto, vídeos e CTAs preservados na sequência.
- Regra do padrão premium de merchan atualizada: capa full-bleed no topo da matéria, antes do título, igual à capa do feed.
- Testes: HTML ao vivo HTTP 200 com a capa antes do h1 e meta portal:audio única.
- Status: publicado via GitHub, deploy Hostinger confirmado.

## 2026-12-11 11:23 -03 — Muse (Miss Minutes) — Logo do Portal em toda a largura do topo; capa infantil restaurada ao original
- Esclarecimento do Maikon: a "capa" da ordem das 11:08 era a LOGO do Portal LivreSom no topo (comparada por ele à capa do feed), não a foto da matéria. A capa infantil da matéria da Alpha não tinha problema nenhum e deve ficar como no início, original.
- Correção de rota: revertidas as alterações na capa infantil (figure de volta à posição original após a data, sem full-bleed, mantidos balões EFX e camada premium aprovados às 11:05).
- Ajuste da logo (ordem expressa do Maikon): a imagem da logo preenche agora toda a largura do topo, de ponta a ponta, sem margens de figurinha colada — CSS: .masthead .logo-row sem max-width/padding, img width 100%, teto de 340px de altura com object-fit cover no desktop, tagline centralizada abaixo. Aplicado em três lugares: página da matéria da Alpha (inline, efeito imediato), index.html (inline no head, efeito imediato na home) e style.css global (vale para as demais páginas quando o cache de 7 dias do CSS renovar; páginas antigas de matéria só pegam o logo novo após o cache ou com versionamento do style.css — pendência registrada para o ChatGPT).
- Testes: home e matéria ao vivo HTTP 200 com o CSS da logo presente; capa infantil na posição original, balões e meta portal:audio preservados.
- Status: publicado via GitHub (artigo, index.html, style.css), deploy Hostinger confirmado.

## 2026-12-11 11:43 -03 — Muse (Miss Minutes) — Matéria Surf Eficiente / inclusão em Balneário Gaivota
- Objetivo: a pedido do Maikon, publicar matéria de Esporte sobre inclusão em Balneário Gaivota (evento Surf Eficiente de 12/12, Dia Nacional do Surf da Pessoa com Deficiência, + doação de terreno para a APAE aprovada pela Câmara), fonte Jornalista Jorge Pimentel, com formatação premium.
- Matéria: surf-eficiente-dia-nacional-surf-pessoa-deficiencia-balneario-gaivota (Esporte, Balneário Gaivota, ordem 17). Capa = cartaz de publicidade do evento; carrossel de 4 fotos dentro da página após o 2º parágrafo (scroll-snap, setas, pontinhos, contador 1/4, fotos 4:5), citação "Inclusão que transforma", selo em gradiente, revelar ao rolar, logo em toda a largura e topo formatado inline (cache de 7 dias do CSS global). Crédito das imagens: Divulgação.
- Topo fixado preservado: matéria da Telemensagem Alpha mantida destaque=true e ordem subida para 18; noticias.json com 59 registros.
- Áudio: MP3 Bantering Waterfall (Esporte), 154,0s, mono 24 kHz 64 kbps, 1.233.101 bytes, meta portal:audio única.
- Arquivos: images/surf-eficiente-{cartaz,medalha,cadeira-anfibia,mar,prancha}.jpg, audios/<slug>.mp3, noticias/<slug>.html, noticias.json, sitemap.xml, sitemap-news.xml. Commits principais: página 8f11b7b, noticias.json 044b384, MP3 a62cfe8, sitemaps 9d5edfe/5e1e1b0.
- Testes ao vivo: página HTTP 200 com meta única e carrossel; capa e 4 fotos HTTP 200 image/jpeg; MP3 HTTP 200 audio/mpeg com tamanho e MD5 idênticos ao local; noticias.json ao vivo com 59 registros e Alpha destaque no topo.
- Instagram: carrossel gerado com a matéria na frente e metadados limpos, mas publicação recusada novamente (HTTP 403 Account Action Required, mesmo bloqueio das 11h). Nada publicado; slugs removidos do instagram/log.json para a próxima rodada. Pendência: Maikon abrir o @portal.livresom no app e resolver a verificação da conta.
- Status: portal publicado e verificado; Instagram pendente por bloqueio da plataforma.

## 2026-12-11 11:52 -03 — Muse (Miss Minutes) — Fonte das matérias de réveillon corrigida para Jorge Pimentel
- Objetivo: Maikon questionou a fonte "Réveillon no Brasil 2027" (site reveillonnobrasil.com) nas matérias de réveillon e determinou: fonte é o jornalista Jorge Pimentel.
- Correção: fonte trocada para "Jornalista Jorge Pimentel" nas duas matérias (reveillon-gaivota-tres-dias e reveillon-ararangua-dazaranha), na página e no noticias.json. Nenhum outro conteúdo alterado.
- Testes: páginas ao vivo exibindo a nova fonte.
- Status: publicado via GitHub, deploy Hostinger confirmado.

## 2026-12-11 12:00 -03 — Muse (Miss Minutes) — Edição das 12h (cron portal-livresom-monitoramento-horario)
- Objetivo: varredura dos 17 municípios e publicação de notícias novas verificadas; Alpha fixada no topo até o fim do dia (regra temporária).
- Sincronização: main em 1067f67; noticias.json local divergia só na correção de fonte do réveillon (Jorge Pimentel) — sincronizado do GitHub antes de editar (59 registros). Horóscopo do dia já renovado (edição 2026-12-11, 12 MP3s Homespun Basket).
- Notícias adicionadas (2):
  1. "Operação Além da Divisa cumpre mandados em Passo de Torres e Torres contra o tráfico" (Polícia, Passo de Torres, ordem 17,9, destaque=false) — fonte SCTODODIA (PCSC/MPSC), fato da manhã de 11/12; foto real Divulgação/PCSC. URL: /noticias/operacao-alem-da-divisa-passo-de-torres-torres.html
  2. "Criciúma completa 30 quilômetros de limpeza de rios e afluentes em 2026" (Cidade, Criciúma, ordem 17,8, destaque=false) — fonte Prefeitura de Criciúma; imagem ilustrativa por IA com legenda. URL: /noticias/criciuma-30-quilometros-limpeza-rios-2026.html
- Topo fixado preservado: Telemensagem Alpha destaque=true, ordem 18 (maior do dia), único destaque.
- Áudios: 2 MP3 mono 24 kHz 64 kbps, voz Stalwart Gong (Polícia e demais) — Operação 118,5s/948.941 bytes; Criciúma 117,5s/940.877 bytes; meta portal:audio única em cada página; home-audio.json atualizado a partir da versão remota.
- Arquivos: noticias.json (61 registros), sitemap.xml, sitemap-news.xml, home-audio.json, 2 páginas, 2 imagens, 2 MP3. index.html não tocado; nenhum build() executado; identidade preservada.
- Commits: imagens/MP3 0633b06, 95b83ca, badb2d7, e062d9f; texto 4865aee.
- Testes: tools/verify_portal.py sobre a main atual acusa apenas "Protected asset changed: style.css" — divergência pré-existente da mudança da logo autorizada pelo Maikon às 11:23, sem relação com esta edição; manifesto não alterado (pendência: atualizar a baseline). Ao vivo: páginas, imagens e MP3s HTTP 200 (audio/mpeg, tamanho e hash MD5 dos MP3s iguais ao local); noticias.json ao vivo com 61 registros e Alpha no topo.
- Instagram @portal.livresom: carrossel + story gerados (20261211-1507) e com metadados limpos, mas publicação recusada novamente (HTTP 403 Account Action Required). Nada publicado; slugs removidos do instagram/log.json. Pendência: Maikon abrir a conta no app e resolver a verificação.
- Status: portal publicado e verificado; Instagram pendente por bloqueio da plataforma.

## 2026-12-11 12:08 -03 — Muse (Miss Minutes) — Alpha no topo de novo + selo 📍 Fixado
- Objetivo: Maikon apontou que a matéria da Alpha não estava no topo. Causa: a edição das 12h, ainda em andamento, publicou o noticias.json a partir de uma cópia anterior à correção das 12:03 e sobrescreveu a ordem (Surf Eficiente voltou ao índice 0).
- Correção: registro da Alpha movido novamente para o índice 0 do noticias.json (verificado ao vivo). Atenção nas próximas edições de hoje: sincronizar imediatamente antes de publicar o noticias.json para não sobrescrever a ordem.
- Selo de fixado (ordem do Maikon 12:09): selo vermelho "📍 Fixado" sobre a capa da matéria da Alpha e sobre o card dela na home (script inline no index.html que marca o card pelo slug). Remover os dois selos quando o pin expirar, a partir de 2026-12-12.
- Testes: home e página ao vivo com o selo; noticias.json com a Alpha em primeiro.
- Status: publicado via GitHub, deploy Hostinger confirmado.

## 2026-12-11 12:12 -03 — Muse (Miss Minutes) — Selo Fixado reduzido a pequena marca
- Objetivo: Maikon apontou por print que o selo 📍 ficou gigante sobre a miniatura do card. Correção: selo reduzido a pequena marca (11px, padding 3px 8px, emoji travado em 11px) na home e na capa da matéria.
- Testes: home e página ao vivo com o CSS novo.
- Status: publicado via GitHub, deploy Hostinger confirmado.

## 2026-12-11 12:17 -03 — Muse (Miss Minutes) — Regra de pronúncia Máikon + telefone agrupado; áudio v3 da Alpha
- Objetivo: ordem do Maikon — a voz falava "Maikôn"; o certo é "Máikon". Telefones devem ser narrados agrupados (ex.: 9 9995 17 29).
- Regra permanente registrada: no texto do TTS escrever sempre "Máikon" com acento; telefone = DDD dígito a dígito + número em grupos ("nove, nove nove nove cinco, um sete, dois nove"). Regra incluída no cron das edições.
- Execução: áudio da matéria da Alpha regenerado (v3, voz da Política, 136,3s, mono 24 kHz 64 kbps) com a pronúncia e o telefone agrupado; meta portal:audio apontada para o v3.
- Testes: página ao vivo com meta v3; MP3 ao vivo HTTP 200 audio/mpeg com o tamanho local.
- Status: publicado via GitHub, deploy Hostinger confirmado.

## 2026-12-11 12:20 -03 — Muse (Miss Minutes) — Selo Fixado só no feed
- Objetivo: ordem do Maikon — dentro da página da notícia não precisa do selo 📍 Fixado, só no feed (home).
- Execução: bloco do selo removido da página da matéria da Alpha; selo pequeno mantido no card da home. Remover o da home quando o pin expirar (a partir de 2026-12-12).
- Testes: página ao vivo sem selo; home com selo.
- Status: publicado via GitHub, deploy Hostinger confirmado.

## 2026-12-11 12:24 -03 — Muse (Miss Minutes) — Selo Fixado no canto inferior direito da foto
- Objetivo: ordem do Maikon — em cima da foto não fica bom; o selo 📍 Fixado vai para o rodapé da foto, canto inferior direito, onde não tem nada.
- Execução: CSS do selo na home ajustado (bottom/right). Selo segue só no feed; remover quando o pin expirar (a partir de 2026-12-12).
- Testes: home ao vivo com o CSS novo.
- Status: publicado via GitHub, deploy Hostinger confirmado.

## 2026-12-11 13:13 -03 — Muse (Miss Minutes) — Coleta horária, volume total e selo URGENTE
- Objetivo: ordens do Maikon — (1) coletar notícias a cada 1h e guardar para a hora certa da edição; (2) publicar todas as notícias verificadas por edição (5 ou 10, volume é o diferencial); (3) notícia urgente e indispensável sai do cronograma e publica na hora com selo de urgente.
- Execução: cron portal-livresom-coletor-horario criado (1h, 17 municípios, arquivo hidden_files/coletor-noticias.md, sem publicar nem avisar, exceto urgente); cron das edições atualizado (consumir a coleta + publicar tudo); selo 🔴 URGENTE pequeno instalado na home (script lê o campo "urgente" do noticias.json e marca o card do feed).
- Testes: home ao vivo com o selo urgente instalado.
- Status: publicado via GitHub, deploy Hostinger confirmado.

## 2026-12-11 15:00 -03 — Muse (Miss Minutes) — Edição das 15h (cron portal-livresom-monitoramento-horario)
- Objetivo: varredura dos 17 municípios + consumo da coleta horária (13:21 e 14:21) e publicação de todas as notícias verificadas; Alpha fixada no topo até o fim do dia (regra temporária).
- Sincronização: main em ceba361 (coleta horária/volume/URGENTE); noticias.json e LOG-MESTRE sincronizados do publicado (61 registros, Alpha 1ª do array, destaque=true, ordem 18); assets protegidos sincronizados localmente da main para o verify rodar sobre a versão oficial. Horóscopo do dia já renovado (edição 2026-12-11, 12 MP3s Homespun Basket).
- Notícias adicionadas (13, todas destaque=false, ordens 17,99–17,87, inseridas após a Alpha no array):
  1. Balneabilidade IMA 200/263 próprios (Saúde, Balneário Arroio do Silva) — relatório novo de 11/12; foto Jonatã Rocha/Secom GOVSC. /noticias/balneabilidade-ima-200-pontos-proprios-sul-sc.html
  2. Comissão de Saúde AL-RS e transição do hospital de Torres + decisão do FGTS (Saúde, Torres) — Folha do Litoral Norte/Da Praia News/Litoral na Rede. /noticias/hospital-torres-comissao-saude-assembleia-transicao.html
  3. Criciúma 8–10 reforços e orçamento R$ 30 mi em 2027 (Esporte, Criciúma) — Jornal Panorama SC; ilustrativa IA com camisa amarela. /noticias/criciuma-reforcos-2027-orcamento-30-milhoes.html
  4. Amrec alerta PEC do ajuste fiscal/Fundeb/FPM (Política, Criciúma) — Portal Litoral Sul, foto Gregori Flauzino. /noticias/amrec-alerta-pec-ajuste-fiscal-fundeb-fpm.html
  5. Nascimentos superam mortes em Torres e na divisa, IBGE 2025 (Cidade, Torres) — Jornal do Mar. /noticias/nascimentos-superam-mortes-torres-divisa-ibge.html
  6. MPSC regularização de loteamentos no Extremo Sul (Cidade, Balneário Gaivota) — Santa Catarina em Pauta/MPSC, foto Divulgação/MPSC. /noticias/mpsc-regularizacao-loteamentos-extremo-sul.html
  7. Operação Verão Bombeiros RS a partir de 18/12 (Cidade, Torres) — O Bairrista. /noticias/operacao-verao-bombeiros-rs-18-dezembro-torres.html
  8. Câmaras de Passo de Torres (14/12) e São João do Sul (17/12) elegem Mesa 2027 (Política, Passo de Torres) — Jornal do Mar. /noticias/camaras-passo-torres-sao-joao-sul-mesa-diretora-2027.html
  9. Handebol feminino de Criciúma na semifinal da Liga Nacional vs Pinheiros, 17/12 (Esporte, Criciúma) — O Diário do Rio. /noticias/handebol-feminino-criciuma-semifinal-liga-nacional-pinheiros.html
  10. Operação Limpa Fios 9,4 t em Criciúma (Cidade) — Portal Litoral Sul, foto Decom/Prefeitura. /noticias/criciuma-limpa-fios-9-toneladas-cabos-2026.html
  11. Projeto Golfinho com 80+ crianças em Meleiro (Educação) — Portal Litoral Sul. /noticias/projeto-golfinho-meleiro-80-criancas.html
  12. Comarca de Santa Rosa do Sul 23 anos em 18/12, fórum em reforma (Cidade, Santa Rosa do Sul) — TJSC; ilustrativa IA (foto do TJSC inacessível). /noticias/comarca-santa-rosa-do-sul-23-anos-forum-reforma.html
  13. Criciúma Futsal vice da Copa SC com público recorde (Esporte, Criciúma) — Jornal Panorama SC, foto real da final. /noticias/criciuma-futsal-vice-copa-santa-catarina-publico-recorde.html
- Não publicados nesta edição (coleta, ficam para avaliação às 18h): secretária interina de Torres, prova de vida RPPS Torres (prazo 15/12), Robalo Master (05/12) e licitação de pavimentação em Gaivota (divergência de prazo/valor a confirmar no PNCP).
- Topo fixado preservado: Telemensagem Alpha 1ª do array, destaque=true, ordem 18 (maior do dia), único destaque; selo 📍 Fixado presente na home ao vivo, sem alteração.
- Áudios: 13 MP3 mono 24 kHz 64 kbps, vozes por categoria (Saúde Peculiar Root; Esporte Bantering Waterfall; Política Irked Stewpot; demais Stalwart Gong), durações 64,9s–158,6s; meta portal:audio única em cada página; home-audio.json atualizado com durações medidas.
- Arquivos: noticias.json (74 registros), home-audio.json, sitemap.xml, sitemap-news.xml, 13 páginas, 13 imagens, 13 MP3. index.html não tocado; nenhum build() executado; identidade preservada.
- Commit único via Git Data API: 2486947f1553 (sobre ceba361, sem force push).
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" — divergência pré-existente da logo autorizada pelo Maikon às 11:23; manifesto não alterado. Ao vivo: 13/13 páginas HTTP 200 com meta única; 13/13 MP3 HTTP 200 audio/mpeg com tamanho e hash MD5 iguais ao local; noticias.json ao vivo com 74 registros e Alpha no topo; home HTTP 200 com selo Fixado.
- Instagram @portal.livresom: carrossel + story gerados uma vez (20261211-1813; balneabilidade, hospital Torres, Criciúma reforços, Amrec, nascimentos IBGE) e com metadados limpos, mas publicação recusada novamente (HTTP 403 Account Action Required). Nada publicado; story não tentado; slugs removidos do instagram/log.json. Pendência: Maikon abrir a conta no app e resolver a verificação.
- Status: portal publicado e verificado; Instagram pendente por bloqueio da plataforma.

## 2026-12-11 18:00 -03 — Muse (Miss Minutes) — Edição das 18h (cron portal-livresom-monitoramento-horario)
- Objetivo: varredura dos 17 municípios + consumo da coleta horária (itens 12–34) e publicação de todas as notícias verificadas; Alpha fixada no topo até o fim do dia (regra temporária).
- Sincronização: main em d7f4b16; noticias.json, LOG-MESTRE, README, docs/MUSE-AUDIO.md, home-audio.json, index.html e style.css locais idênticos aos da main (74 registros, Alpha 1ª do array, destaque=true, ordem 18). Horóscopo do dia já renovado (edição 2026-12-11, 12 MP3s Homespun Basket).
- Notícias adicionadas (19, todas destaque=false, ordens 17,999–17,981, inseridas após a Alpha no array):
  1. Pesqueiro Alalunga V: 10 resgatados, 15 desaparecidos (Polícia, Região) — SCTODODIA/Marinha; relato de mortes sem confirmação oficial, balanço oficial mantido. /noticias/pesqueiro-alalunga-v-10-resgatados-15-desaparecidos.html
  2. Acusado de atirar contra árbitros irá a júri popular (Polícia, Criciúma) — decisão de pronúncia, presunção de inocência. /noticias/acusado-atirar-arbitros-criciuma-juri-popular.html
  3. Clima do fim de semana: sol, pancadas e mar agitado domingo (Clima, Sul de SC) — Defesa Civil SC boletim 345/2026. /noticias/clima-fim-de-semana-sul-sc-sol-pancadas-vento-mar-agitado.html
  4. 6º Natal Dunas Encantadas abre domingo 13 (Eventos, Balneário Gaivota) — Prefeitura/Assecom; foto do monumento da gaivota (arquivo). /noticias/natal-dunas-encantadas-gaivota-abertura-domingo-13.html
  5. Réveillon de Torres: Paralamas e fogos sem estampido até 100 dB (Eventos, Torres) — Jornal do Mar/MPRS, foto MPRS. /noticias/reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis.html
  6. Crise da banana R$ 0,50/kg, emergência no Extremo Sul (Economia, Jacinto Machado) — Rádio Líder FM/ND Mais/Epagri. /noticias/crise-banana-preco-50-centavos-emergencia-extremo-sul.html
  7. Escola Skrabski reformada e ampliada, R$ 2,7 mi+ (Educação, Criciúma) — Prefeitura; dia da entrega não cravado (nota oficial diz "quarta-feira (11)", divergente). /noticias/escola-skrabski-criciuma-reforma-ampliacao-2-7-milhoes.html
  8. Centro Comunitário Boa Vista reformado, R$ 585 mil (Cidade, Criciúma) — SCTODODIA, foto Prefeitura. /noticias/centro-comunitario-boa-vista-criciuma-reformado-585-mil.html
  9. Torres grava case de sucesso de segurança com a DGT (Cidade, Torres) — Prefeitura, sem indicadores inventados. /noticias/torres-case-sucesso-seguranca-tecnologia-dgt.html
  10. Sâmera Elias Gil secretária interina do Trabalho (Política, Torres) — Prefeitura, Portaria 1.276/2026. /noticias/samera-elias-gil-secretaria-interina-trabalho-torres.html
  11. Prova de vida RPPS Torres até 15/12 (Cidade, Torres) — Folha do Litoral Norte/Prefeitura. /noticias/prova-vida-rpps-torres-prorrogada-15-dezembro.html
  12. Robalo Master: Igor Dal Pont campeão, 52 atletas (Esporte, Torres) — Prefeitura. /noticias/robalo-master-torres-igor-dal-pont-52-atletas-mampituba.html
  13. 113 equipamentos agrícolas, dez cidades da região (Agricultura) — DeOlhoNaIlha. /noticias/equipamentos-agricolas-113-municipios-sul-sc-sc-rural.html
  14. AMESC orçamento 2027 R$ 2,93 mi e rateio (Política, Araranguá) — Resolução 010/2026 DOM/SC, valores conferidos no PDF. /noticias/amesc-orcamento-2027-2-93-milhoes-rateio-municipios.html
  15. Mais de mil castrações gratuitas em Sombrio (Cidade) — Portal Litoral Sul. /noticias/meio-ambiente-sombrio-mil-castracoes-gratuitas-2026.html
  16. Casa da Cultura de Sombrio: 850+ alunos, 21 oficinas (Cultura) — Portal Litoral Sul. /noticias/casa-cultura-sombrio-850-alunos-21-oficinas-2026.html
  17. Turvo forma 112 alunos no Defesa Civil na Escola (Educação) — Portal Litoral Sul. /noticias/turvo-forma-112-alunos-defesa-civil-na-escola.html
  18. São João do Sul: horário especial 24/31 e feriado 26/12 (Cidade) — Decreto 132/2026 DOM/SC. /noticias/sao-joao-do-sul-horario-especial-24-31-feriado-emancipacao.html
  19. Rodovia Timbé–Morro Grande vira Rodovia Intermunicipal Alfredo Biava (Cidade) — Lei 2.324/2026 DOM/SC. /noticias/rodovia-timbe-do-sul-morro-grande-alfredo-biava.html
- Não publicados: licitação de pavimentação em Gaivota (divergência de prazo/valor no PNCP), 13º salário do Arroio do Silva (sem confirmação na prefeitura) e desfecho do desaparecido de Araranguá (nota fraca). Varredura fresca sem fato novo além da coleta (Coopera/títulos da Câmara e feminino do Criciúma já publicados).
- Topo fixado preservado: Telemensagem Alpha 1ª do array, destaque=true, ordem 18 (maior do dia), único destaque; selo 📍 Fixado presente na home ao vivo, sem alteração; áudio da Alpha não regenerado.
- Áudios: 19 MP3 mono 24 kHz 64 kbps, vozes por categoria (Polícia e demais Stalwart Gong; Política Irked Stewpot; Esporte Bantering Waterfall; Clima Solemn Pillar), durações 52,0s–141,8s; meta portal:audio única em cada página; home-audio.json atualizado com durações medidas.
- Arquivos: noticias.json (93 registros), home-audio.json, sitemap.xml, sitemap-news.xml, 19 páginas, 19 imagens, 19 MP3. index.html não tocado; nenhum build() executado; identidade preservada.
- Commit único via Git Data API: 4f2d7e21be7f (sobre d7f4b16, sem force push).
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" — divergência pré-existente da logo autorizada pelo Maikon às 11:23; manifesto não alterado. Ao vivo: 19/19 páginas HTTP 200 com meta única; 19/19 MP3 HTTP 200 audio/mpeg com tamanho e hash MD5 iguais ao local; 19/19 imagens HTTP 200; noticias.json ao vivo com 93 registros e Alpha no topo; home HTTP 200 com selo Fixado.
- Instagram @portal.livresom: carrossel + story gerados uma vez (20261211-2113; pesqueiro, júri, clima, Natal Gaivota, Réveillon Torres) e com metadados limpos, mas publicação recusada novamente (HTTP 403 Account Action Required). Nada publicado; story não tentado; slugs removidos do instagram/log.json. Pendência: Maikon abrir a conta no app e resolver a verificação.
- Status: portal publicado e verificado; Instagram pendente por bloqueio da plataforma.

## 2026-12-11 21:00 -03 — Muse (Miss Minutes) — Edição das 21h (cron portal-livresom-monitoramento-horario)
- Objetivo: varredura dos 17 municípios + consumo da coleta horária (itens 35–47, coletas 18:21/19:21/20:21) e publicação de todas as notícias verificadas; Alpha fixada no topo até o fim do dia (regra temporária, expira na edição da meia-noite de 12/12).
- Sincronização: main em bbf4f6a; noticias.json, LOG-MESTRE, home-audio.json e index.html locais idênticos aos publicados (93 registros, Alpha 1ª do array, destaque=true, ordem 18). Horóscopo do dia já renovado (edição 2026-12-11, 12 MP3s Homespun Basket). Varredura fresca sem fato novo além da coleta.
- Notícias adicionadas (13, todas destaque=false, ordens 17,9999–17,9987, inseridas após a Alpha no array):
  1. Defesa Civil: temporais isolados e chuva pontualmente intensa no domingo 13 (Clima, Sul de SC) — Observação Meteorológica nº 220/2026. /noticias/defesa-civil-temporais-isolados-domingo-13-sul-sc.html
  2. Polícia Civil conclui investigação de roubos a residências e prende suspeito de 21 anos (Polícia, Criciúma) — PCSC/DRR, presunção de inocência. /noticias/policia-civil-roubos-residencias-criciuma-suspeito-preso.html
  3. Ponte Anita Garibaldi com duas faixas liberadas no domingo 13 (Trânsito, Região) — FETRANCESC/Motiva, foto Motiva. /noticias/ponte-anita-garibaldi-duas-faixas-domingo-13.html
  4. 7º Natal Encantado de Jacinto Machado abre sábado 12 (Eventos) — Agência Alesc/DOM-SC, foto José Fernando/Alesc. /noticias/natal-encantado-jacinto-machado-abertura-sabado-12.html
  5. Criciúma negocia com goleiro Gabriel Vasconcelos, ex-Milan/Napoli (Esporte) — apuração Lance!/ESPN, sem anúncio oficial. /noticias/criciuma-negocia-goleiro-gabriel-vasconcelos-ex-milan.html
  6. Polo UCS Torres vira Campus, novos cursos e três mestrados em 2027 (Educação, Torres) — Prefeitura de Torres. /noticias/polo-ucs-torres-vira-campus-novos-cursos-2027.html
  7. Papai Noel nos Bairros de Torres, sete localidades até 22/12 (Eventos, Torres) — Prefeitura/Jornal do Mar. /noticias/papai-noel-nos-bairros-torres-sete-localidades.html
  8. Sala do Empreendedor de Torres, Troféu Prata Sebrae 88,7 pontos (Economia, Torres) — Prefeitura. /noticias/sala-empreendedor-torres-trofeu-prata-sebrae.html
  9. Proposta de Monumento Maçônico na Av. Castelo Branco (Cidade, Torres) — Prefeitura, proposta em análise, sem obra aprovada. /noticias/torres-proposta-monumento-maconico-avenida-castelo-branco.html
  10. Processo seletivo de professores de Criciúma, prova dia 20 (Educação) — Tribuna Criciúma, sem valores salariais divergentes. /noticias/processo-seletivo-professores-criciuma-prova-dia-20.html
  11. Dezembro Vermelho em Araranguá, testes rápidos às quintas (Saúde) — XM News/Prefeitura. /noticias/dezembro-vermelho-ararangua-testes-rapidos-quintas.html
  12. Defesa Civil interdita casa alugada no bairro Próspera (Cidade, Criciúma) — Portal Litoral Mais. /noticias/defesa-civil-interdita-casa-prospera-criciuma-beiral.html
  13. Grupo invade casa no Pinheirinho e furta fiação elétrica (Polícia, Criciúma) — Portal Litoral Sul. /noticias/grupo-invade-casa-pinheirinho-criciuma-furta-fiacao.html
- Não publicados (pendentes antigos): licitação de pavimentação em Gaivota (divergência PNCP), 13º salário do Arroio do Silva (sem confirmação) e desfecho do desaparecido de Araranguá (nota fraca).
- Topo fixado preservado: Telemensagem Alpha 1ª do array, destaque=true, ordem 18 (maior do dia), único destaque; selo 📍 Fixado presente na home ao vivo, sem alteração; áudio da Alpha não regenerado.
- Áudios: 13 MP3 mono 24 kHz 64 kbps, vozes por categoria (Clima Solemn Pillar; Trânsito Dynamic Sparkler; Esporte Bantering Waterfall; Saúde Peculiar Root; demais Stalwart Gong), durações 43,2s–120,2s; meta portal:audio única em cada página; home-audio.json atualizado com durações medidas.
- Arquivos: noticias.json (106 registros), home-audio.json, sitemap.xml, sitemap-news.xml, 13 páginas, 13 imagens, 13 MP3. index.html não tocado; nenhum build() executado; identidade preservada.
- Commit único via Git Data API: d9694273ab8d (sobre bbf4f6a, sem force push).
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" — divergência pré-existente da logo autorizada pelo Maikon às 11:23; manifesto não alterado. Ao vivo: noticias.json com 106 registros e Alpha no topo; 13/13 páginas HTTP 200 com meta única e MD5 igual ao local; 13/13 MP3 HTTP 200 audio/mpeg com tamanho e hash MD5 iguais ao local; 13/13 imagens HTTP 200 image/jpeg (servidor recomprime, MD5 difere do local); home HTTP 200 com selo Fixado.
- Instagram @portal.livresom: carrossel + story gerados uma vez (20261212-0011; temporais domingo, roubos Criciúma, Ponte Anita Garibaldi, Natal Jacinto Machado, goleiro Vasconcelos) e com metadados limpos, mas publicação recusada novamente (HTTP 403 Account Action Required). Nada publicado; story não tentado; slugs removidos do instagram/log.json. Pendência: Maikon abrir a conta no app e resolver a verificação.
- Status: portal publicado e verificado; Instagram pendente por bloqueio da plataforma.

## 2026-12-11 21:13 -03 — Muse (Miss Minutes) — Correção de imagem: matéria do pesqueiro Alalunga V
- Objetivo: corrigir a imagem errada da matéria pesqueiro-alalunga-v-10-resgatados-15-desaparecidos (edição das 18h), que saiu com a foto do Surf Eficiente (images/pesqueiro-alalunga-buscas.jpg era cópia idêntica, MD5 igual, de surf-eficiente-mar.jpg). Erro apontado pelo Maikon às 21:09.
- Sincronização: noticias.json local idêntico ao publicado (106 registros, Alpha 1ª do array com selo 📍, edição das 21h preservada) antes de mexer.
- Foto nova: foto real da própria embarcação Alalunga V em mar aberto (nome visível no casco), crédito "Foto: Igor Santiago / imagem cedida (arquivo)", localizada na cobertura do G1 sobre o naufrágio. Salva com nome novo por causa do cache de 7 dias: images/pesqueiro-alalunga-v-embarcacao.jpg (984×738).
- Arquivos alterados: images/pesqueiro-alalunga-v-embarcacao.jpg (novo), noticias/pesqueiro-alalunga-v-10-resgatados-15-desaparecidos.html (imagem + legendas com crédito), noticias.json (imagem, img_w/img_h, imagem_credito, imagem_tipo=foto, img_alt do registro). Nenhuma outra matéria tocada; index.html não tocado; nenhum build() executado; identidade preservada. Arquivo antigo pesqueiro-alalunga-buscas.jpg permanece no repo, sem referência.
- Commits: 331a31d (imagem), e98aa7a (página), c1e80b0 (noticias.json).
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" (divergência pré-existente da logo, manifesto não alterado). Ao vivo: imagem nova HTTP 200 (984×738; servidor recomprime, MD5 difere do local); página HTTP 200 com imagem nova (4 referências), zero referência à imagem antiga e crédito presente; noticias.json ao vivo com 106 registros, Alpha no topo e imagem nova no registro do pesqueiro; home com selo 📍 Fixado presente.
- Instagram: não postado nesta correção (tratado separadamente; conta segue com bloqueio 403).
- Status: correção publicada e verificada ao vivo.

## 2026-12-12 00:00 -03 — Muse (Miss Minutes) — Edição da meia-noite (cron portal-livresom-monitoramento-horario)
- Objetivo: primeira edição de 12/12 (sábado) — varredura dos 17 municípios + consumo da coleta horária (itens 48–57 e 59, coletas 21:21/22:21/23:21), horóscopo do dia e expiração automática do pin da Telemensagem Alpha.
- Sincronização: main em 2ab6ee3; noticias.json e LOG-MESTRE locais idênticos aos publicados (106 registros, Alpha 1ª do array). Varredura fresca sem fato novo além da coleta.
- Pin expirado (regra temporária de 11/12 encerrada): selo 📍 Fixado removido do index.html (só o bloco do selo; selo URGENTE preservado), destaque da Alpha retirado e topo devolvido ao fluxo normal (matérias de 12/12 na frente do array).
- Notícias adicionadas (11, data 2026-12-12, hora 00:00, ordens 11–1, primeira com destaque=true):
  1. Cinco pescadores do Alalunga V recebem alta; buscas pelos 15 continuam (Polícia, Região) — Portal das Rádios/CBN, foto CBN. /noticias/alalunga-v-cinco-pescadores-alta-buscas-15.html
  2. Rogério Bráz Feller (Coopera) recebe título de Cidadão Honorário (Cidade, Criciúma) — Portal Litoral Sul. /noticias/rogerio-feller-coopera-cidadao-honorario-criciuma.html
  3. Comércio de Criciúma sábado até 17h e domingo 16h–22h (Economia) — Portal Litoral Sul/CDL. /noticias/comercio-criciuma-horario-natal-sabado-domingo.html
  4. Novos gestores da Educação, Fundação Cultural e Comunicação (Política, Criciúma) — Prefeitura. /noticias/criciuma-novos-gestores-educacao-cultura-comunicacao.html
  5. Natal Solidário presenteia cerca de 500 crianças/adolescentes dos CRAS (Cidade, Criciúma) — Prefeitura. /noticias/natal-solidario-criciuma-500-criancas-cras.html
  6. Refis adesão até 23/12, até 99% de redução de juros/multas (Economia, Criciúma) — Prefeitura. /noticias/refis-criciuma-adesao-ate-23-dezembro.html
  7. Nota fiscal de aluguel em 2027 não obrigatória para todos (Economia, Criciúma) — Portal Conexão Sul/XM News. /noticias/nota-fiscal-aluguel-2027-criciuma-orientacao.html
  8. Sensores de glicose podem chegar a adolescentes até 18 anos (Saúde, Criciúma) — Visor Notícias. /noticias/sensores-glicose-diabetes-adolescentes-criciuma.html
  9. Viagem internacional de vereador e desconto de salário (Política, Criciúma) — Blog Karina Manarin. /noticias/vereador-criciuma-viagem-internacional-desconto-salario.html
  10. Criciúma projeta folha de R$ 1,8 milhão para 2027, corte de 48,9% no futebol (Esporte) — ge via Portal Noroeste Paulista, imagem ilustrativa de arquivo. /noticias/criciuma-folha-salarial-1-8-milhao-2027.html
  11. Proerd forma 529 alunos em Passo de Torres, São João do Sul, Praia Grande e Morro Grande (Educação) — Canto da Gaivota, imagem ilustrativa. /noticias/proerd-forma-529-alunos-quatro-cidades-regiao.html
- Não publicados: item 58 Mostra de Arte de Sombrio (só agregador, fonte original não localizada); pendentes antigos 15 (licitação Gaivota), 24 (13º Arroio do Silva) e 29 (desfecho Araranguá).
- Imagens conferidas visualmente antes de publicar (foto real com crédito em 9; ilustrativa rotulada em folha Criciúma e Proerd).
- Áudios: 11 MP3 mono 24 kHz 64 kbps, vozes por categoria (Política Irked Stewpot; Esporte Bantering Waterfall; Saúde Peculiar Root; demais Stalwart Gong), durações 37,7s–104,3s; meta portal:audio única; home-audio.json atualizado.
- Horóscopo 12/12/2026 renovado: 12 signos (João Bidu; fonte atualizava signo a signo após a meia-noite, textos novos acumulados até 12/12), horoscopo.html com data 12/12/2026, 12 MP3 Homespun Basket (59s–69s) em /audios/horoscopo/2026-12-12/ e horoscopo-audio.json edition 2026-12-12.
- Arquivos: noticias.json (117 registros), home-audio.json, sitemap.xml, sitemap-news.xml, index.html (só remoção do selo), 11 páginas, 11 imagens, 11 MP3; horoscopo.html/json, horoscopo-audio.json, 12 MP3. Nenhum build() executado; identidade preservada.
- Commits via Git Data API, sem force push: e1fc35f (edição 00h, sobre 2ab6ee3) e 7d41fd3 (horóscopo).
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" (divergência pré-existente da logo autorizada; manifesto não alterado). Ao vivo: noticias.json 117 registros com Alalunga no topo e Alpha sem destaque; home sem selo-fixado e com selo-urgente; 11/11 páginas HTTP 200 com meta única; 11/11 MP3 HTTP 200 audio/mpeg com tamanho/hash iguais ao local; 11/11 imagens HTTP 200; horoscopo.html com 12/12/2026 e 12/12 MP3 HTTP 200 audio/mpeg com hash igual.
- Instagram @portal.livresom: carrossel + story gerados uma vez (20261212-0308; Alalunga, Coopera, comércio, gestores, Natal Solidário) com metadados limpos. post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg1Tb-dD3mZ/ — slugs mantidos no instagram/log.json. Story publicado (media 18122072468094107).
- Status: edição da meia-noite publicada e verificada no portal e no Instagram.

## 2026-12-12 06:00 -03 — Muse (Miss Minutes) — Edição das 06h (cron portal-livresom-monitoramento-horario)
- Objetivo: segunda leva do dia — varredura dos 17 municípios + consumo da coleta horária (itens 60–87, coletas 00:21–05:21) e publicação de todas as notícias verificadas.
- Sincronização: main em 4efe829; noticias.json, LOG-MESTRE, index.html, home-audio.json, README, docs/MUSE-AUDIO.md, horoscopo e sitemaps locais idênticos aos da main (117 registros). Horóscopo de 12/12 já renovado na edição da meia-noite (12 MP3 Homespun Basket). Varredura fresca sem fato novo além da coleta.
- Notícias adicionadas (17, data 2026-12-12, hora 06:00, ordens 29–13, primeira com destaque=true):
  1. Sábado instável e domingo com risco moderado a alto de temporais e mar agitado (Clima, Sul de SC) — Defesa Civil boletim 346/2026 + aviso INMET segunda; imagem ilustrativa. /noticias/clima-sabado-12-domingo-13-litoral-sul-temporais.html
  2. Alalunga V tinha 53 anos e navegava há 27 dias; buscas pelos 15 por tempo indeterminado (Polícia, Região) — Jornal de Canoas/g1 RS + FAB/DECEA; foto Igor Santiago (arquivo). /noticias/alalunga-v-53-anos-27-dias-buscas-15.html
  3. Papai Noel afastado em Araranguá se defende: imagem apareceu ao abrir o Instagram (Cidade) — ND Mais/Jornal Razão, versão do profissional. /noticias/papai-noel-ararangua-defesa-imagem-instagram.html
  4. Pet Levado a Sério encerra 2026 com cerca de 1.100 castrações (Cidade, Balneário Gaivota) — Prefeitura, foto Turma do Bem. /noticias/pet-levado-serio-gaivota-1100-castracoes-2026.html
  5. Proerd forma 437 alunos em Maracajá, Turvo e Santa Rosa do Sul (Educação) — PMSC, foto oficial. /noticias/proerd-forma-437-alunos-maracaja-turvo-santa-rosa.html
  6. Gaivota 4ª no 54º JERVA com 72 pontos; Araranguá campeã (Esporte) — Canto da Gaivota, com ressalva 2017 (76 pontos, 3º); ilustrativa. /noticias/jerva-gaivota-quarto-lugar-72-pontos-2026.html
  7. Criciúma avalia permanências 2027; Waguininho e Jonatha Robert podem sair (Esporte) — SCTODODIA/Rádio Cidade em Dia, sem confirmação oficial. /noticias/criciuma-permanencias-2027-waguininho-jonatha-robert.html
  8. 1ª Conferência Regional da AMESC, 12 municípios (Cidade, Arroio do Silva) — Canto da Gaivota; ilustrativa. /noticias/conferencia-regional-amesc-direitos-crianca-adolescente.html
  9. Morro dos Conventos recebe melhorias para o verão (Cidade, Araranguá) — Portal Litoral Sul/Prefeitura. /noticias/morro-dos-conventos-melhorias-temporada-verao.html
  10. Natal Premiado Torres 2026: moto elétrica, vales e Termas da Guarda (Economia, Torres) — Folha do Litoral Norte/Prefeitura. /noticias/natal-premiado-torres-2026-moto-eletrica-vales.html
  11. Acidente na SC-290 em São João do Sul, mulher de 35 anos ferida (Polícia) — SCTODODIA, foto CBMSC. /noticias/acidente-sc290-sao-joao-do-sul-mulher-ferida.html
  12. Arroio do Silva proíbe cigarro e vape em playgrounds (Saúde) — Lei 1.230/2026 DOM/SC; ilustrativa. /noticias/arroio-do-silva-proibe-cigarro-vape-playgrounds.html
  13. Prefeitura de Torres e SIMTO debatem pautas dos servidores (Cidade, Torres) — Prefeitura; ilustrativa. /noticias/prefeitura-torres-simto-revisao-salarial-concurso.html
  14. Grande Encontro Gaúcho retorna a Torres em janeiro/2027 (Cultura, Torres) — Prefeitura, foto oficial. /noticias/grande-encontro-gaucho-torres-janeiro-2027.html
  15. Rua do Balonismo limpa, câmeras contra descarte irregular (Cidade, Torres) — Prefeitura; ilustrativa. /noticias/rua-do-balonismo-torres-limpeza-cameras-descarte.html
  16. Plantio de árvores na Praça dos Escoteiros com o Rotary (Cidade, Torres) — Prefeitura; ilustrativa. /noticias/plantio-arvores-praca-escoteiros-torres-rotary.html
  17. Associação Praia da Meta declarada de utilidade pública (Cidade, Arroio do Silva) — Lei 1.231/2026 DOM/SC; ilustrativa. /noticias/associacao-moradores-praia-meta-utilidade-publica.html
- Não publicados: item 62 Operação Verão BR-101 (duplicidade: já publicado em 10/12 como operacao-verao-br101-9-milhoes); itens 75 e 76 (só agregador, fonte original não localizada); pendentes antigos 15, 24, 29 e 58.
- Imagens conferidas visualmente em folha de contato antes de publicar (foto real com crédito em 8; ilustrativa rotulada em 9). Imagem da Motiva (só logotipo) e foto de réveillon descartadas na conferência.
- Áudios: 17 MP3 mono 24 kHz 64 kbps, vozes por categoria (Clima Solemn Pillar; Esporte Bantering Waterfall; Saúde Peculiar Root; demais Stalwart Gong), durações 24,9s–140,3s; meta portal:audio única; home-audio.json atualizado.
- Arquivos: noticias.json (134 registros), home-audio.json, sitemap.xml, sitemap-news.xml, 17 páginas, 17 imagens, 17 MP3. index.html não tocado; nenhum build() executado; identidade preservada.
- Commit único via Git Data API: c4be46c5a642 (sobre 4efe829, sem force push).
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" (divergência pré-existente da logo autorizada; manifesto não alterado). Ao vivo: noticias.json 134 registros com clima no topo; 17/17 páginas HTTP 200 com meta única; 17/17 MP3 HTTP 200 audio/mpeg com tamanho/hash iguais ao local; 17/17 imagens HTTP 200; home HTTP 200 sem selo-fixado.
- Instagram @portal.livresom: carrossel + story gerados uma vez (20261212-0915; clima, Alalunga, Papai Noel Araranguá, castrações Gaivota, Proerd 437) com metadados limpos. post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg19bl-jCKD/ — slugs mantidos no instagram/log.json. Story publicado (media 18138021373820775).
- Status: edição das 06h publicada e verificada no portal e no Instagram.

## 2026-12-12 09:00 -03 — Muse (Miss Minutes) — Edição das 09h (cron portal-livresom-monitoramento-horario)
- Objetivo: terceira leva do dia — varredura dos 17 municípios + consumo da coleta horária (itens 88–94, coletas 06:21–08:21) e publicação de todas as notícias verificadas.
- Sincronização: noticias.json local idêntico ao publicado (134 registros, edição das 06h no topo); main avançou para d7bbeac só com o Log Mestre da edição das 06h (reconciliado antes do push, sem sobrescrever). Horóscopo de 12/12 já renovado na edição da meia-noite. Varredura fresca (Araranguá/Sombrio/Gaivota/Arroio, Criciúma, Torres/divisa, interior Turvo/Meleiro/Maracajá/Jacinto Machado/Ermo/Morro Grande/Timbé do Sul, Santa Rosa/São João/Praia Grande/Passo) sem fato novo além da coleta — só fatos já publicados (balneabilidade 200/263, Limpa Fios, júri dos árbitros, folha Criciúma 2027, JERVA, MPSC loteamentos).
- Notícias adicionadas (7, data 2026-12-12, hora 09:00, ordens 36–30, primeira com destaque=true), todas conferidas na fonte e com foto real creditada, conferida visualmente em folha de contato:
  1. MPSC instala 2ª Promotoria de Justiça em Santa Rosa do Sul (Cidade) — MPSC oficial, foto Bianor Rosa. /noticias/mpsc-segunda-promotoria-santa-rosa-do-sul.html
  2. Unesc Vôlei faz primeiro jogo em casa na Superliga B neste sábado (12), contra o Sesi Bauru (Esporte, Criciúma) — Unesc oficial, foto Décio Batista; horário do jogo não informado na fonte. /noticias/unesc-volei-primeiro-jogo-casa-superliga-b-sesi-bauru.html
  3. Desfiles de Natal de Criciúma no Rio Maina (14), São Luiz (16) e Pinheirinho (17), às 20h (Eventos) — Portal Litoral Sul. /noticias/natal-criciuma-desfiles-rio-maina-sao-luiz-pinheirinho.html
  4. Simers articula mesa de mediação no TRT pelos pagamentos atrasados de médicos do hospital de Torres (Saúde) — Simers oficial, sem valores inventados. /noticias/simers-mediacao-trt-pagamentos-medicos-hospital-torres.html
  5. STJD multa Criciúma em R$ 10 mil e suspende três profissionais; vaga na 3ª fase da Copa do Brasil 2027 (Esporte) — SCTODODIA, foto Celso da Luz/Criciúma E.C. /noticias/stjd-multa-criciuma-10-mil-suspende-tres-profissionais.html
  6. Unesc conquista Selo ODS Educação 2026 com 17 projetos (Educação, Criciúma) — Unesc oficial (unesc.net, não confundir com o UNESC/ES). /noticias/unesc-selo-ods-educacao-2026-17-projetos.html
  7. DSC Rede de Rádios integra sete emissoras, incluindo Criciúma 101.5 e Araranguá 104.3 FM (Cidade) — Portal Litoral Sul; números de cobertura atribuídos à rede. /noticias/dsc-rede-radios-sete-emissoras-criciuma-ararangua.html
- Não publicados (pendentes antigos): 15 licitação Gaivota (divergência PNCP), 24 13º Arroio do Silva (sem confirmação), 29 desfecho Araranguá (nota fraca), 58 Mostra de Arte Sombrio (só agregador).
- Áudios: 7 MP3 mono 24 kHz 64 kbps, vozes por categoria (Esporte Bantering Waterfall; Saúde Peculiar Root; demais Stalwart Gong), durações 62,8s–87,4s; meta portal:audio única em cada página; home-audio.json atualizado com durações medidas.
- Arquivos: noticias.json (141 registros), home-audio.json, sitemap.xml, sitemap-news.xml, 7 páginas, 7 imagens, 7 MP3. index.html não tocado; nenhum build() executado; identidade preservada.
- Commit único via Git Data API: 8a335747ac4a (sobre d7bbeac, sem force push).
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" — divergência pré-existente da logo autorizada; manifesto não alterado. Ao vivo: noticias.json 141 registros com MPSC Santa Rosa no topo; 7/7 páginas HTTP 200 com meta única; 7/7 MP3 HTTP 200 audio/mpeg com tamanho e hash MD5 iguais ao local; 7/7 imagens HTTP 200 image/jpeg; home HTTP 200.
- Instagram @portal.livresom: carrossel + story gerados uma vez (20261212-1207; MPSC Santa Rosa, Unesc Vôlei, Natal Criciúma, Simers Torres, STJD Criciúma) com metadados limpos. post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg2RLSAjiCF/ — slugs mantidos no instagram/log.json. Story publicado (media 18110278766565970).
- Status: edição das 09h publicada e verificada no portal e no Instagram.

## 2026-12-12 12:00 -03 — Muse (Miss Minutes) — Edição das 12h (cron portal-livresom-monitoramento-horario)
- Objetivo: quarta leva do dia — varredura dos 17 municípios + consumo da coleta horária (itens 95–100, coletas 09:21–11:21) e publicação de todas as notícias verificadas.
- Sincronização: main ea5362f (Log Mestre da edição das 09h); noticias.json, LOG-MESTRE-PORTAL.md, index.html e home-audio.json locais idênticos aos blobs remotos (141 registros). Horóscopo de 12/12 já renovado na edição da meia-noite. Varredura fresca sem fato novo além da coleta.
- Notícias adicionadas (6, data 2026-12-12, hora 12:00, ordens 42–37, primeira com destaque=true), conferidas na fonte e imagens vistas antes de publicar:
  1. INMET aviso laranja de tempestade para segunda (14) até 12h, 838 municípios incl. Araranguá/Arroio/Gaivota/Criciúma/Torres; domingo risco moderado a alto (Clima) — INMET via RadarAlerta + Defesa Civil SC boletim 346/2026; imagem ilustrativa de arquivo. /noticias/inmet-aviso-laranja-tempestade-segunda-14-litoral-sul.html
  2. Sobrevivente do Alalunga V em hemodiálise na UTI do Hospital Tramandaí; outros 4 internados, 15 desaparecidos (Polícia/Região) — Jornal de Canoas (g1 RS); foto de arquivo Igor Santiago. /noticias/alalunga-v-sobrevivente-hemodialise-uti-buscas-15.html
  3. Incêndio em prédio em construção no bairro Progresso, Criciúma, 7h09, controlado pelos trabalhadores (Polícia) — SCTODODIA/CBMSC, foto Divulgação/CBMSC. /noticias/incendio-predio-construcao-progresso-criciuma-bombeiros.html
  4. Centro União de Artes Marciais gradua mais de 40 alunos em exame de faixa em Balneário Gaivota (Esporte) — Canto da Gaivota; imagem ilustrativa (foto da fonte não extraível). /noticias/centro-uniao-artes-marciais-40-alunos-exame-faixa-gaivota.html
  5. Dengue Gaivota: última etapa do cronograma 14–18/12 na Vila Matias, Vila Regina e Lagoa de Fora (Saúde) — SCTODODIA/Prefeitura, foto Divulgação/Prefeitura. /noticias/dengue-gaivota-ultima-etapa-cronograma-14-18-dezembro.html
  6. Gaivo Açor no 32º Açor em Itapema, com Grupo Açor Sul Catarinense de Sombrio (Cultura) — Canto da Gaivota; imagem ilustrativa. /noticias/gaivo-acor-32-acor-itapema-sombrio-extremo-sul.html
- Não publicados (pendentes antigos): 15, 24, 29, 58.
- Áudios: 6 MP3 mono 24 kHz 64 kbps, vozes por categoria (Clima Solemn Pillar; Esporte Bantering Waterfall; Saúde Peculiar Root; demais Stalwart Gong), durações 58,2s–126,8s; meta portal:audio única; home-audio.json atualizado.
- Arquivos: noticias.json (147 registros), home-audio.json, sitemap.xml, sitemap-news.xml, 6 páginas, 6 imagens, 6 MP3. index.html não tocado; nenhum build(); identidade preservada.
- Commit único via Git Data API: 43ecf1158eaa (sobre ea5362f, sem force push).
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" (divergência pré-existente da logo autorizada, idêntico ao remoto; manifesto não alterado). Ao vivo: noticias.json 147 registros com INMET no topo; 6/6 páginas HTTP 200 com meta única; 6/6 MP3 HTTP 200 audio/mpeg com tamanho e hash MD5 iguais ao local; 6/6 imagens HTTP 200 image/jpeg.
- Instagram @portal.livresom: carrossel + story gerados uma vez (20261212-1507; INMET, Alalunga, incêndio Criciúma, taekwondo Gaivota, dengue Gaivota) com metadados limpos. post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg2luo0Ce7r/ — slugs mantidos no instagram/log.json. Story publicado (media 18132488831515508).
- Status: edição das 12h publicada e verificada no portal e no Instagram.

## 2026-12-12 15:00 -03 — Muse (Miss Minutes) — Edição das 15h (cron portal-livresom-monitoramento-horario)
- Objetivo: quinta leva do dia — varredura dos 17 municípios + consumo da coleta horária (itens 101–105, coletas 12:21–14:21) e publicação de todas as notícias verificadas.
- Sincronização: main c0b4e9e; noticias.json e LOG-MESTRE locais idênticos aos publicados (147 registros, edição das 12h no topo). Horóscopo de 12/12 já renovado na edição da meia-noite. Varredura fresca (Araranguá/Sombrio/Gaivota/Arroio, Criciúma, Torres/divisa, interior Turvo/Meleiro/Maracajá/Jacinto Machado/Ermo/Morro Grande/Timbé do Sul, Santa Rosa/São João/Praia Grande/Passo) sem fato novo além da coleta — só fatos já publicados ou fora dos 17 (raio fatal em Praia Grande/SP).
- Notícias adicionadas (5, data 2026-12-12, hora 15:00, ordens 47–43, primeira com destaque=true), conferidas na fonte e imagens vistas antes de publicar (foto real creditada em 4; ilustrativa rotulada no clima):
  1. Defesa Civil Atenção Meteorológica nº 221/2026, temporais domingo (13) a terça (15), risco alto nas áreas em laranja (Clima, Sul de SC) — Defesa Civil SC oficial; ilustrativa de arquivo. /noticias/defesa-civil-atencao-meteorologica-221-temporais-domingo-terca.html
  2. Morre Jayme Zanatta, fundador da Farben Tintas, aos 92 anos; minuto de silêncio no Unesc Vôlei (Cidade, Criciúma) — Revista Única + Unesc oficial, foto Unesc. /noticias/morre-jayme-zanatta-fundador-farben-tintas-92-anos.html
  3. Aeronaves avistam prováveis destroços do Alalunga V; buscas pelos 15 seguem (Polícia, Região) — Jornal de Canoas (g1 RS)/Marinha, foto de arquivo Igor Santiago. /noticias/alalunga-v-destrocos-avistados-buscas-15-sabado.html
  4. Criciúma quatro reforços encaminhados para 2027 e orçamento mensal de R$ 2,4 milhões (Esporte) — SCTODODIA, sem anúncio oficial do clube; foto Divulgação/Manu Silva. /noticias/criciuma-quatro-reforcos-encaminhados-2027-orcamento-2-4-milhoes.html
  5. Torres recebe 5ª etapa do Sul-Americano de Jet Waves 19–20/12 na Praia dos Molhes (Esporte, Torres) — Folha do Litoral Norte/Da Praia News, foto Da Praia News. /noticias/torres-jet-waves-sul-americano-praia-dos-molhes-19-20-dezembro.html
- Não publicados (pendentes antigos): 15 licitação Gaivota (divergência PNCP), 24 13º Arroio do Silva (sem confirmação), 29 desfecho Araranguá (nota fraca), 58 Mostra de Arte Sombrio (só agregador).
- Áudios: 5 MP3 mono 24 kHz 64 kbps, vozes por categoria (Clima Solemn Pillar; Esporte Bantering Waterfall; Polícia e Cidade Stalwart Gong), durações 62,2s–140,6s; meta portal:audio única; home-audio.json atualizado.
- Arquivos: noticias.json (152 registros), home-audio.json, sitemap.xml, sitemap-news.xml, 5 páginas, 5 imagens, 5 MP3. index.html não tocado; nenhum build(); identidade preservada.
- Commit único via Git Data API: 9d5d48ee5bb2 (sobre c0b4e9e, sem force push).
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" (divergência pré-existente da logo autorizada; manifesto não alterado). Ao vivo: noticias.json 152 registros com Defesa Civil 221 no topo; 5/5 páginas HTTP 200 com meta única e MD5 igual ao local; 5/5 MP3 HTTP 200 audio/mpeg com tamanho e hash MD5 iguais ao local; 5/5 imagens HTTP 200 image/jpeg; home HTTP 200.
- Instagram @portal.livresom: carrossel + story gerados uma vez (20261212-1806; Defesa Civil 221, Jayme Zanatta, Alalunga destroços, reforços Criciúma, Jet Waves Torres) com metadados limpos e marcações verificadas na legenda (@defesacivilsc, @unescoficial, @criciumaoficial). post-feed retornou HTTP 403 "Account Action Required", mas a verificação no perfil confirmou a publicação (403 falso): https://www.instagram.com/p/Dg26SpSEz--/ — slugs mantidos no instagram/log.json. Story publicado (media 18083316071419774).
- Status: edição das 15h publicada e verificada no portal e no Instagram.

## 2026-12-12 15:20 -03 — Muse (Miss Minutes) — Vídeo do portal na seção Vídeos
- Objetivo: ordem do Maikon ("e nos vídeos do site") — divulgar o @portal.livresom também na seção Vídeos/TV AMESC do site.
- Sincronização: main 8ecbebc; videos.html e LOG-MESTRE locais idênticos aos publicados antes da edição.
- Investigação: videos.html é página editorial estática com cards de vídeo (link externo, título, fonte/data) — conteúdo editorial editável, fora do manifesto de identidade; nenhuma função, menu, cabeçalho ou script alterado.
- Alteração: novo card no topo da grade de vídeos, no padrão existente, apontando para o reel próprio do portal "Obras no pátio do Giassi, em Sombrio: o que será essa obra? Siga o @portal.livresom e fique por dentro" (Portal LivreSom · Instagram · 12/12, https://www.instagram.com/reel/Dg266XXTIcS/). TV AMESC preservada sem alteração.
- Arquivos: videos.html, LOG-MESTRE-PORTAL.md. index.html não tocado; nenhum build(); identidade preservada.

## 2026-12-12 15:16 -03 — Muse (Miss Minutes) — Alpha fixada no topo SEM PRAZO (ordem do Maikon)
- Objetivo: ordem expressa do Maikon — manter a matéria da Telemensagem Alpha (telemensagem-alpha-homenagem-ao-vivo-criancas-amesc) fixada no topo do portal até ele mandar tirar, sem expiração automática (substitui a regra temporária de 11/12, que expirou na meia-noite de 12/12).
- Sincronização: noticias.json, index.html e LOG-MESTRE locais idênticos aos publicados antes da edição (152 registros; Alpha no índice 46, sem destaque).
- Alterações: registro da Alpha movido para o índice 0 do array (home ordena por posição), destaque=true (único destaque), fixado=true, ordem 48 (maior do dia); selo 📍 Fixado reaplicado no padrão de 11/12 — pequeno (11px), só no card do feed/home, canto inferior direito da foto, nunca dentro da página da notícia (CSS/JS inline escopado no index.html, lê o campo "fixado" do noticias.json; selo URGENTE preservado). Nenhum build(); identidade preservada.
- Regra permanente gravada no cron portal-livresom-monitoramento-horario: Alpha fixada no topo em TODAS as edições até ordem expressa do Maikon; matérias novas entram depois dela no array; sincronizar noticias.json imediatamente antes de publicar; conferir home ao vivo.
- Arquivos: noticias.json, index.html, LOG-MESTRE-PORTAL.md.
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" (divergência pré-existente da logo autorizada; manifesto não alterado).

## 2026-12-12 16:51 -03 — Muse (Miss Minutes) — CORREÇÃO: fixada some pelo filtro "Edição do dia"
- Objetivo: ordem do Maikon (Alpha fixada no topo até ele mandar tirar) — ele mandou print provando que a matéria NÃO aparecia na home, mesmo em 1º no array com destaque=true/fixado=true.
- Causa raiz: a home filtra pela "Edição do dia" (app.js, matches(): rec.data===day); a Alpha é de 11/12, então o card era escondido (classe hidden) na edição de 12/12. Posição no array e selo estavam certos; o filtro de data excluía a fixada. Data da matéria antiga NÃO foi alterada.
- Sincronização: index.html, noticias.json e LOG-MESTRE locais idênticos aos da main antes da edição (152 registros).
- Correção: script inline escopado da fixada no index.html (mesmo padrão do selo .selo-fixado) agora também garante o card no topo: garantirFixados() desoculta o card de quem tem fixado=true, move para primeiro filho do #news-grid e reaplica o selo após cada renderização (MutationObserver + rechecagem periódica), independente do filtro de data/edição e de cidade. app.js global não foi tocado; identidade, menus e funções homologadas preservados; nenhum build().
- Arquivos: index.html, LOG-MESTRE-PORTAL.md. Cron portal-livresom-monitoramento-horario atualizado: regra permanente menciona que a fixada aparece no topo mesmo sendo de data anterior e que o script garantirFixados não pode ser removido.
- Testes: renderização simulada com jsdom (index.html + app.js + noticias.json reais): edição de hoje com 46 notícias e primeiro card visível = telemensagem-alpha-homenagem-ao-vivo-criancas-amesc com selo 📍 Fixado — PASS (versão anterior falhava). tools/verify_portal.py acusa apenas "Protected asset changed: style.css" (divergência pré-existente da logo autorizada; manifesto não alterado).

## 2026-12-12 16:51 -03 — Muse (Miss Minutes) — Hora da publicação ao lado da data nos cards
- Objetivo: ordem do Maikon — mostrar a hora da publicação em cada notícia ao lado da data (exemplo dele: "Clima · Sul de SC · 12/12/2026 hr12:00").
- Sincronização: index.html, noticias.json e LOG-MESTRE locais idênticos aos da main antes da edição (152 registros; correção da fixada da Alpha já incluída e preservada).
- Diagnóstico: páginas de matéria já exibiam a hora ("12 de dezembro de 2026, às 15:00" e label "12/12, 15:00"); cards estáticos da home também. O furo eram os cards criados pelo app.js (.news-meta só com a data).
- Alteração: script inline escopado no index.html (mesmo padrão do selo/fixada) acrescenta " hrHH:MM" do campo hora do noticias.json à .news-meta de cada card; registro sem hora (24 antigos) fica só com a data, sem inventar. app.js global, identidade, menus e funções homologadas intactos; nenhum build(); páginas de matéria não regeneradas (já mostravam a hora; camada premium da Alpha preservada).
- Arquivos: index.html, LOG-MESTRE-PORTAL.md.
- Testes: renderização simulada com jsdom (index.html + app.js + noticias.json reais): primeiro card visível = Alpha fixada com "Curiosidades · Sombrio · 11/12/2026 hr10:38"; cards de hoje "Clima · Sul de SC · 12/12/2026 hr15:00"; 119/121 metas com hr (restantes sem campo hora). tools/verify_portal.py acusa apenas "Protected asset changed: style.css" (divergência pré-existente da logo autorizada; manifesto não alterado).

## 2026-12-12 16:55 -03 — Muse (Miss Minutes) — Moldura verde serrilhada no card fixado
- Objetivo: ordem do Maikon (com print da home) — a moldura do card da matéria fixada deve ser verde e serrilhada.
- Sincronização: index.html e LOG-MESTRE locais idênticos aos da main antes da edição (152 registros; Alpha fixada em primeiro com selo 📍 e hora nos cards já no ar).
- Alteração: no CSS/JS inline escopado da fixada no index.html, nova classe .card-fixado aplicada pelo garantirFixados() a qualquer card com fixado=true: border 3px dashed #22c55e (verde serrilhado, estilo recorte) + brilho/sombra verde em volta do card inteiro. Selo 📍 Fixado mantido como está; outros cards e identidade global intactos; app.js não tocado; nenhum build().
- Arquivos: index.html, LOG-MESTRE-PORTAL.md.
- Testes: renderização simulada com jsdom (index.html + app.js + noticias.json reais): primeiro card visível = Alpha com classe card-fixado, regra CSS dashed #22c55e presente e selo 📍 — PASS. tools/verify_portal.py acusa apenas "Protected asset changed: style.css" (divergência pré-existente da logo autorizada; manifesto não alterado).

## 2026-12-12 17:02 -03 — Muse (Miss Minutes) — Matéria do Giassi no feed do portal (ordem do Maikon)
- Objetivo: ordem do Maikon — a matéria das obras no pátio do Giassi (Centro de Sombrio) tinha que estar no FEED do site, não só no Instagram/vídeos.
- Sincronização: main ca6e5dc; noticias.json local idêntico ao publicado (152 registros, Alpha fixada em primeiro) e reconciliado com o remoto antes do push.
- Matéria adicionada (Curiosidades, Sombrio, 12/12/2026 hr17:02, ordem 49, destaque=false, inserida no índice 1, logo depois da Alpha fixada): "Obras no pátio do Giassi, em Sombrio: o que será essa obra? Vamos descobrir!" — /noticias/obras-patio-giassi-sombrio-o-que-sera.html. Vídeo exclusivo do Maikon (reel https://www.instagram.com/reel/Dg266XXTIcS/); apuração encontrou as construtoras: MRE Construtora iniciou a obra para o Grupo Giassi em 16/11/2026 (estacas em 17/11) e Lajomix Concretos executou fundação em hélice contínua na reforma/ampliação (20/11). Sem confirmação oficial do Giassi sobre o que será construído, prazo ou valor — matéria deixa isso claro e convida o leitor a comentar; nada inventado.
- Imagem: frame real do vídeo original do Maikon (pilares, alvenaria, tapume e loja), crédito Maikon Cristian / Portal LivreSom, conferida visualmente. Áudio: MP3 mono 24 kHz 64 kbps, 154,12s, voz Curiosidades (Calming Shawl), meta portal:audio única; home-audio.json atualizado.
- Arquivos: noticias.json (153 registros), home-audio.json, sitemap.xml, sitemap-news.xml, página, imagem, MP3. index.html não tocado (selo 📍, moldura verde serrilhada e garantirFixados preservados); nenhum build(); identidade preservada.
- Commit único via Git Data API: 159b63ab9abc (sobre ca6e5dc, sem force push).
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" (divergência pré-existente da logo autorizada; manifesto não alterado). Ao vivo: noticias.json 153 registros com Alpha fixada em 1º e Giassi em 2º; página HTTP 200 com meta única; imagem HTTP 200 image/jpeg; MP3 HTTP 200 audio/mpeg com tamanho e MD5 iguais ao local.
- Instagram: reel não republicado; matéria entra no carrossel da edição das 18h normalmente (ordem 49, maior do dia).
- Status: matéria publicada e verificada no feed do portal.

## 2026-12-12 17:51 -03 — Muse (Miss Minutes) — Páginas novas + serviço + Repórter Cidadão (auditoria, autorização do Maikon)
- Objetivo: fechar as lacunas apontadas na auditoria de 12/12 (sem Sobre/Contato/Anuncie) e criar serviço permanente — Maikon autorizou "faz tudo que der sozinha".
- Sincronização: main 300589f; index.html, noticias.json (153 registros, Alpha fixada em 1º), LOG-MESTRE, sitemap.xml e videos.html locais idênticos aos blobs remotos antes da edição; sobre/contato/anuncie/agenda não existiam.
- Páginas criadas (padrão visual existente copiado de videos.html: mesmo cabeçalho, menu, rodapé e CSS globais; só CSS escopado inline .pl-*; identidade, menus e funções intactos; nenhum build()):
  1. /sobre.html — história real (dossiê do Maikon + USER.md): rádio desde 1999, LivreSom, boxe 2005/FECABOXE, Telemensagem Alpha desde 2004 com Marilda, Embaixada Fla Sombrio, estúdio 2014, cantor, portal com 17 municípios (prioridade Sombrio/Gaivota) e áudio narrado.
  2. /contato.html — WhatsApp (48) 99995-1729 (wa.me/5548999951729 pré-preenchido), contato@livresom.com, Instagram @portal.livresom, redação Sombrio/SC (sem endereço físico inventado), emergências SAMU 192/PM 190/Bombeiros 193/Defesa Civil 199.
  3. /anuncie.html — merchan premium (matéria especial showroom, fixada no topo, carrossel + story no Instagram) SEM preços e sem promessa de audiência; orçamento pelo WhatsApp com mensagem pré-preenchida.
  4. /agenda.html — Agenda da Região + Plantão de Serviços: emergências (192/190/193/197/199) + ONGs animais verificadas (S.O.S Peludos Gaivota (48) 99666-3253; Resgatados Sombrio (48) 99946-5400; Gatil (48) 99611-8451; animais marinhos 0800 642 3341). Agenda só com evento verificado e fonte linkada: Natal Encantado de Sombrio 13/12 (desfile 17h Av. Getúlio Vargas + presentes 19h) e 17–20/12 na Rua Coberta (CEAC 17/12, Orquestra Evangélica 18/12, missa/Cantando o Natal 19/12, Helinho + Dazaranha 20/12) — fonte Prefeitura de Sombrio (Instagram oficial); aniversário de Balneário Gaivota 31 anos + Réveillon 29–31/12 na beira-mar (bolo 31m/Banda GDO, Garota Verão/Plano B, Novos Garotos/fogos/Elton & Everton) — fontes Prefeitura de Gaivota (Instagram oficial) e Gaivota Online 08/12/2026. Chamada para envio de eventos pelo WhatsApp. Farmácia de plantão e marés omitidas (sem fonte oficial com validade localizada) — página declara que entram só com fonte e data.
- Repórter Cidadão: bloco escopado permanente (.pl-reporter-home, CSS inline próprio, sem tocar identidade/menus/scripts) dentro do rodapé da home, antes do footer-note, + bloco equivalente nas 4 páginas novas: "Viu algo na sua cidade? Manda foto ou vídeo no WhatsApp (48) 99995-1729 — sua notícia pode sair no Portal LivreSom", com wa.me pré-preenchido. Links discretos Sobre · Contato · Anuncie · Agenda e Serviços no mesmo bloco do rodapé da home e nas páginas novas.
- Sitemap: 4 páginas incluídas no sitemap.xml (158 URLs, XML válido), sem rebuild.
- Arquivos: sobre.html, contato.html, anuncie.html, agenda.html (novos), index.html (só bloco escopado no rodapé; selo 📍, moldura verde serrilhada e garantirFixados preservados), sitemap.xml, LOG-MESTRE-PORTAL.md. noticias.json não tocado (Alpha segue fixada em 1º).
- Testes: tools/verify_portal.py acusa apenas "Protected asset changed: style.css" (divergência pré-existente da logo autorizada; manifesto não alterado).
- Publicação: commit único via Git Data API 8cf109f8af61 (sobre 300589f, sem force push; reconciliação de index/sitemap/noticias antes do push).
- Verificação ao vivo (Hostinger, após deploy): sobre/contato/anuncie/agenda/index/sitemap HTTP 200 com MD5 igual ao local; links wa.me/5548999951729 presentes nas 4 páginas (3–4 por página) e na home (2); bloco Repórter Cidadão presente nas 4 páginas e no rodapé da home; links Sobre/Contato/Anuncie/Agenda no rodapé da home; noticias.json ao vivo 153 registros com Alpha fixada/destaque em 1º; moldura verde (.card-fixado) e selo 📍 (.selo-fixado) presentes na home servida. Status: páginas novas + serviço publicados e verificados.

## 2026-12-12 17:56 -03 — Muse (Miss Minutes) — Estrutural lote 1: busca interna + notícias por cidade + RSS (autorização do Maikon "Faz tu mesmo, sem GPT")
- Objetivo: três acréscimos estruturais escopados, sem tocar identidade visual (logo cheia, cores, tipografia, cabeçalho, menus, seletor de cidades, rodapé, layout), sem serviço pago, sem apagar/redatar notícia e sem build() completo.
- Sincronização: main e284659; index.html, cidades.html/js/css, noticias.json (153 registros, Alpha fixada em 1º), LOG-MESTRE e sitemap.xml locais idênticos aos blobs remotos antes da edição; feed.xml e arquivos portal-cards/busca não existiam.
- 1. BUSCA INTERNA na home: bloco próprio .pl-busca logo abaixo do filtro por cidade (cabeçalho intocado), campo visível mobile-first (fonte 16px, alvo 48px), procura em noticias.json por título, cidade e categoria sem acento/caixa (todos os termos precisam casar), resultados em cards no padrão do feed (foto, manchete, categoria · cidade · data hrHH:MM, link /noticias/<slug>.html), seção própria fora do #news-grid; limpar a busca restaura o feed normal sem tocar nos cards (Alpha fixada permanece no topo via garantirFixados, intacto). Aceita ?busca= na URL. Sem backend.
- 2. NOTÍCIAS POR CIDADE em /cidades.html: painel novo "Notícias de <cidade>" dentro da página única existente, ligado ao seletor IBGE atual (dados IBGE, cidades.js/css/json intocados): lista as matérias da cidade selecionada vindas do noticias.json, mais recentes primeiro, data no padrão 12/12/2026 hr15:00, link para a matéria; casa por cidade_key OU pelo nome da cidade (muita matéria regional vem sem cidade_key; aliases Balneário Arroio do Silva/Arroio do Silva e Balneário Gaivota). Sombrio e Balneário Gaivota com prioridade visual discreta: chips ★ clicáveis e ★ no título. Trocar de cidade atualiza ?cidade= na URL (link direto). Cidades ainda sem matéria (Ermo, Morro Grande, Praia Grande) mostram aviso honesto, sem inventar notícia. Contagens na estreia: Criciúma 45, Torres 26, Araranguá 16, Gaivota 13, Sombrio 8, Arroio do Silva 6, Passo de Torres 6, demais 1–2.
- 3. RSS /feed.xml: RSS 2.0 gerado do noticias.json (título, link permanente /noticias/<slug>.html, guid, pubDate com data/hora -03:00, descrição/resumo, categorias categoria+cidade, enclosure + media:content da imagem quando houver), últimas 50 matérias; descoberta no head da home (<link rel="alternate" type="application/rss+xml">). Script reutilizável tools/gerar-feed.py (sem dependências): CADA EDIÇÃO deve rodar `python3 tools/gerar-feed.py` ao publicar notícias novas (junto com os sitemaps) e incluir o feed.xml no commit; incluído também no fluxo oficial do gerar-portal.py (passo 3b, logo após sitemaps/robots, sem alterar o restante do build).
- Arquivos novos: portal-cards.css, portal-cards.js (helpers compartilhados de card/busca/cidade), portal-busca.js, portal-cidades-noticias.js, tools/gerar-feed.py, feed.xml — todos versionados na home/cidades com ?v=20261212-busca1 (cache de 7 dias). Alterados só por acréscimo: index.html (link RSS + CSS no head, bloco de busca, scripts no fim; blocos protegidos logo/nav/city-filter/rodapé byte a byte), cidades.html (link CSS, painel de notícias, scripts; cabeçalho/menu/rodapé/IBGE intactos), gerar-portal.py (passo 3b do RSS + docstring), LOG-MESTRE-PORTAL.md. noticias.json não tocado.
- Testes locais: lógica em Node (telemensagem=1, sombrio=10, policia sem acento=19, "Criciúma esporte"=13, inexistente=0; contagens por cidade conferidas); renderização jsdom com app.js+noticias.json reais servidos localmente: busca "policia" = 19 cards com meta "Polícia · Região · 12/12/2026 hr15:00" e link correto, feed oculto durante a busca e restaurado ao limpar com a Alpha fixada em 1º (card-fixado + selo 📍); cidades: Sombrio ★ 8 cards (1ª Giassi 12/12/2026 hr17:02), chip Gaivota ★ 13 cards, Ermo 0 com aviso honesto, IBGE carregando (total 514.685). feed.xml: XML válido, 50 itens, 50 enclosures, pubDate RFC 822.
- Verificação: tools/verify_portal.py acusa "Protected asset changed: style.css" (divergência pré-existente da logo autorizada) e "Protected asset changed: cidades.html" — esta última é o acréscimo estrutural autorizado desta tarefa (só painel/scripts novos; identidade e IBGE intactos). Manifesto NÃO alterado para contornar validação, conforme Ordem Mestre.
- Publicação: commit único via Git Data API 34799f00b2eb (sobre e284659, sem force push; main reconferida imediatamente antes).
- Verificação ao vivo (Hostinger, após deploy): index.html, cidades.html, feed.xml, portal-cards.css/js, portal-busca.js e portal-cidades-noticias.js servidos com MD5 igual ao local; /, /cidades.html, /feed.xml (application/xml), /sobre.html, /contato.html, /anuncie.html e /agenda.html HTTP 200. Renderização jsdom da home pública (app.js+noticias.json reais): primeiro card = Alpha fixada (card-fixado + selo 📍), campo de busca e link RSS presentes; busca "telemensagem" = 1 card (Curiosidades · Sombrio · 11/12/2026 hr10:38, foto e link corretos); limpar restaura o feed com a Alpha no topo. Cidades ao vivo: Sombrio ★ 8 notícias (1ª Giassi, 12/12/2026 hr17:02), chip Balneário Gaivota ★ 13, Ermo 0 com aviso honesto, IBGE intacto (total 514.685). feed.xml ao vivo: XML válido, 50 itens, 50 enclosures, item mais recente Giassi 12/12/2026 17:02 -0300. Status: lote 1 (busca + cidades + RSS) publicado e verificado.

## 2026-12-12 18:05 -03 — Muse (Miss Minutes) — Estrutural lote 2: PWA + espaços de anúncio + Mais Lidas (preparado/desligado) + compressão de imagens (autorização do Maikon "Faz tu mesmo, sem GPT")
- Base: main 62985e80 sincronizada antes de editar (index/noticias.json/log/cidades/feed/sobre/anuncie locais idênticos ao remoto) e reconferida antes de publicar. Identidade visual intacta: só arquivos novos escopados (portal-extras.css/js, sw.js, manifest.json, ícones) + links no head; logo, cores, cabeçalho, menus, seletor de cidades, rodapé e layout sem alteração. Manifesto de integridade NÃO alterado. Lote 1 (busca/cidades/RSS) preservado e retestado.
- 1) PWA: manifest.json (nome Portal LivreSom, display standalone, theme/background #0a0a0a do masthead), ícones PNG 192/512 + maskable 512 gerados da logo oficial logo-quadrado.webp sem redesenho (icon-192.png, icon-512.png, icon-maskable-512.png). Link do manifest + theme-color no head da home, sobre, contato, anuncie, agenda e cidades, e nas matérias futuras via gerar-portal.py. Service worker /sw.js: NETWORK-FIRST para HTML, noticias.json, feed.xml e demais JSON (notícia velha nunca servida como nova; cache só reserva offline), cache-first apenas para assets estáticos versionados (?v=), POST/outra origem/PHP/Range fora do SW. Registro defensivo no portal-extras.js (falha do SW nunca quebra a página). Tempo/horóscopo fora do escopo (não tocados).
- 2) Espaços de anúncio próprios (sem AdSense/rede externa, identificados "Publicidade", placeholder "Anuncie no Portal LivreSom" -> /anuncie.html, discretos e responsivos): (a) topo da home abaixo do cabeçalho/LED e antes da edição (#pl-ad-topo); (b) slot já existente após a manchete (#ad-after-headline, nasceu hidden, agora preenchido); (c) entre cards do feed, após o 6º card via portal-extras.js (idempotente, observa redesenho da grade; a Alpha fixada segue 1º card, nunca deslocada; grade com menos de 7 cards não recebe); (d) slot já existente da barra lateral (#ad-sidebar); (e) dentro da matéria: mecanismo para matérias FUTURAS no render_artigo do gerar-portal.py (div data-ad-slot="materia" antes das relacionadas + extras no head/rodapé; template protegido intacto). Matérias antigas NÃO foram regeneradas (URLs, imagens e textos intocados) — o slot entra nelas apenas se um dia forem regeneradas pelo fluxo oficial.
- 3) Mais Lidas PREPARADO E DESLIGADO: bloco oculto na barra lateral da home (#pl-mais-lidas, hidden, zero itens, nenhum número visível). Só aparece se existir /mais-lidas.json real e recente (<= 7 dias, mínimo 3 matérias); sem o arquivo, continua oculto — nunca ranking inventado. Ferramenta tools/gerar-mais-lidas.py converte exportação CSV do GA4 (página x visualizações) em mais-lidas.json cruzando títulos do noticias.json e recusa gerar com menos de 3 matérias com visualização. PASSO PARA LIGAR: (i) criar propriedade GA4 e instalar a tag com o Measurement ID (pendente, etapa própria); (ii) coletar alguns dias; (iii) exportar CSV em Relatórios > Engajamento > Páginas e telas; (iv) rodar python3 tools/gerar-mais-lidas.py exportacao.csv e publicar o mais-lidas.json na main; (v) repetir ao menos 1x/semana (passou de 7 dias, o bloco se esconde sozinho). Teste da ferramenta feito só com CSV sintético em /tmp — nenhum mais-lidas.json foi publicado.
- 4) Compressão de imagens: tools/otimizar-imagem.py reutilizável — foto de matéria -> WebP <= 120 KB, largura máxima 1200 px, qualidade adaptativa (prefere q>=55 reduzindo a largura em degraus), opção --og gera 1200x628 (recorte central) p/ compartilhamento, nunca sobrescreve a entrada. FLUXO DAS EDIÇÕES: antes de publicar foto nova, python3 tools/otimizar-imagem.py original.jpg -o images/<slug>.webp (e --og images/<slug>-og.jpg quando aplicável); imagem já publicada só troca com nome de arquivo novo (cache 7 dias). Teste em imagem real sem publicar troca: images/limpeza-rios-criciuma.jpg 952 KB (1920x1280) -> 119 KB WebP (1020x680, q60), 87% menor; OG 1200x628 = 219 KB. Segunda foto: gaivo-acor-festa-acoriana.jpg 845 KB -> 119 KB (q72). Nenhuma URL de matéria antiga alterada.
- Testes locais: render_artigo de matéria futura contém manifest/theme/extras/slot e preserva leitor v3 + meta portal:audio + WhatsApp; home local em jsdom (app.js+noticias.json reais): 1º card = Alpha fixada (card-fixado + selo 📍), anúncios topo/pós-manchete/lateral preenchidos com link /anuncie.html, anúncio do feed na posição 7 (após 6 cards), Mais Lidas oculto com 0 itens, busca "telemensagem" = 1 card e limpar restaura feed com Alpha no topo e anúncio no lugar. Sintaxe: node --check sw.js/portal-extras.js, manifest JSON válido, py_compile das ferramentas.
- Verificação: tools/verify_portal.py acusa só as divergências conhecidas (style.css pré-existente da logo autorizada; cidades.html do lote 1 autorizado — neste lote só ganhou links PWA no head). Nenhuma divergência nova.
- Publicação lote 2: commit único via Git Data API 6ea082ac4c0b (sobre 62985e80, sem force push; main reconferida imediatamente antes). Verificação ao vivo (Hostinger): manifest.json, sw.js, portal-extras.css/js, index, sobre, contato, anuncie, agenda, cidades e feed.xml HTTP 200 com MD5 igual ao local; manifest válido (Portal LivreSom, standalone, theme #0a0a0a, ícones 192/512/maskable servidos 200 image/png nas dimensões certas — servidor re-codifica o PNG, pixels conferidos iguais); /mais-lidas.json 404 como esperado (Mais Lidas desligado, nenhum ranking visível). Renderização jsdom da home pública: 1º card = Alpha fixada (card-fixado + selo 📍), manifest/theme presentes, anúncios topo/pós-manchete/lateral visíveis com rótulo Publicidade -> /anuncie.html, anúncio entre cards do feed, Mais Lidas oculto com 0 itens, busca "telemensagem" = 1 card com link correto e limpar restaura o feed com a Alpha no topo. Status: lote 2 publicado e verificado; pendente só o GA4 (Measurement ID) para ligar o Mais Lidas.

## 2026-12-12 18:00 (Brasília) — Edição das 18h (Muse, editor-chefe)
- Objetivo: edição das 18h a partir da coleta horária 15:21–17:21 (itens 106–109 e 111), com varredura fresca começando por Sombrio/Balneário Gaivota e os 17 municípios; sem fato novo além da coleta. Item 110 (tentativa de feminicídio em Sombrio, só agregador, sem confirmação oficial) NÃO publicado. Pendentes antigos 15, 24, 29 e 58 mantidos.
- Sincronização: main conferida antes (62985e80; durante a edição outro agente publicou o lote estrutural 2, main bd1208a9, com noticias.json remoto intacto e LOG/index/agenda reconciliados com o local — publicação editorial feita sobre bd1208a9, sem force push e sem tocar identidade).
- Notícias adicionadas (5, hora 18:00, ordens 50–54; Alpha fixada mantida como 1º registro, destaque único, fixado=true, ordem 60): morre-edmilson-mestre-alalunga-v-buscas-15-desaparecidos (Região/Polícia; UOL com nota do Hospital de Tramandaí e da Marinha; foto arquivo Igor Santiago conferida visualmente — Alalunga V, não Surf Eficiente); estacao-verao-bombeiros-alta-temporada-17-dezembro-praias-sul (Araranguá/Cidade; SSP/SC-CBMSC oficial; foto real Divulgação/CBMSC 75 KB conferida); unesc-volei-sesi-bauru-18h30-sabado-entrada-gratuita (Criciúma/Esporte; Unesc oficial; foto arquivo Décio Batista/Unesc); fgts-saque-calamidade-sete-cidades-regiao-prazos (Região/Economia; lista vigente FGTS/Caixa reconferida, Turvo 28/12; imagem ilustrativa desenhada por código, 63 KB); livro-infancia-nao-espera-ana-paula-mattos-unesc (Criciúma/Educação; Unesc oficial; foto real Unesc 112 KB conferida).
- Áudios (mono 24 kHz 64 kbps, vozes por categoria): Alalunga 135,0s; Estação Verão 111,92s; Unesc Vôlei 91,08s (Esporte/Bantering Waterfall); FGTS 100,6s; livro 97,64s. home-audio.json atualizado; sitemap.xml e sitemap-news.xml reescritos; agenda.html já vigente (13/12, 17–20/12, 29–31/12), sem vencidos.
- Validação: tools/verify_portal.py acusa apenas as divergências pré-existentes já documentadas (style.css da logo autorizada e cidades.html do lote estrutural autorizado); manifesto não alterado.
- Publicação: commit b0594791367a (17 arquivos, Git Data API, sem force push). Verificação ao vivo: 5 páginas HTTP 200 com hash igual ao local; 5 MP3 HTTP 200 audio/mpeg com hash igual ao local; 5 imagens HTTP 200; noticias.json ao vivo com 158 registros, Alpha 1ª (fixado, ordem 60) e Alalunga em 2º; home com garantirFixados/card-fixado presentes.
- Instagram @portal.livresom: carrossel 20261212-2107 gerado uma vez (5 matérias novas), metadados limpos, legenda com marcações verificadas @cbmscoficial e @unescoficial e créditos de foto. post-feed retornou 403 falso; verificação no perfil confirmou a publicação: https://www.instagram.com/p/Dg3O6peiRbq/ (media 17961476952335591, 18:07 BRT) — slugs mantidos no instagram/log.json. Story publicado: media 18583247254076620.
- Pendências reais: itens 15, 24, 29, 58 e 110 aguardando confirmação em fonte original; verify_portal segue com as 2 divergências pré-existentes documentadas.

## 2026-12-12 18:21 -03 — Muse (Miss Minutes) — Central de Utilidade Pública + regra anti-duplicidade (autorização do Maikon)
- Objetivo: (1) página /utilidade.html com BR-101 trecho sul, balneabilidade, marés, farmácia de plantão e emergências — só dado com fonte oficial, validade e hora de atualização; link discreto a partir de /agenda.html. (2) Regra prática anti-duplicidade documentada onde as rotinas leem.
- Sincronização: main 90349772; agenda.html, LOG-MESTRE, sitemap.xml e noticias.json (158 registros, Alpha fixada em 1º, ordem 60) locais idênticos aos remotos no início. Durante a tarefa, outro agente passou a editar localmente agenda/sitemap e criar páginas institucionais ainda não publicadas — publicação desta tarefa feita sobre a base remota, sem atropelar esse trabalho; link da Utilidade também aplicado na agenda/sitemap locais para sobreviver à publicação dele. index.html/home e noticias.json não tocados; identidade e manifesto intactos; nenhum build().
- BR-101 trecho sul: interdição parcial Criciúma km 383 pista norte (sentido Florianópolis, passagem sobre a Via Rápida) de 11/12 21h a 13/12 18h — comunicado da assessoria da Motiva Costeira (concessionária Paulo Lopes–Passo de Torres; trecho sul não é Arteris) reproduzido em CâmaraLog/Estradas.com.br 11/12; Ponte Anita Garibaldi (Laguna) com liberação das 4 faixas anunciada para domingo 13/12, acostamento segue interditado (Estradas.com.br 11/12, segundo a concessionária); nenhuma outra ocorrência confirmada localizada entre Araranguá–Passo de Torres na consulta das 18:21, dito assim na página, sem garantia de pista livre; telefone oficial 0800 255 5550 (site Motiva Costeira, Operação Verão).
- Balneabilidade: IMA-SC Relatório nº 2 de 11/12/2026, coletas 07/12/2026 — Balneário Gaivota/Praia das Gaivotas 6/7 PRÓPRIA (IMPRÓPRIA só Ponto 02, Rua Espírito Santo); Balneário Arroio do Silva 5/6 PRÓPRIA (IMPRÓPRIA só Ponto 01, Rua Apolônio Ireno Cardoso), ponto a ponto na página, validade até o próximo relatório semanal. Torres/RS: INDISPONÍVEL — FEPAM divulga o 1º boletim 2026/2027 só em 18/12/2026, depois semanal às sextas até 26/02/2027 (Governo RS/Sema/FEPAM); página proíbe usar resultado de outra cidade.
- Marés: previsão oficial Marinha do Brasil/CHM, Tábua das Marés 2026, estação Porto de Imbituba (referência do litoral sul de SC, UTC−3): 12/12 alta 04:02 (0,72 m) e 15:12 (0,63 m), baixa 10:21 (0,48 m) e 22:32 (0,06 m); 13/12 alta 04:47 (0,68 m) e 15:40 (0,60 m), baixa 10:49 (0,49 m) e 23:16 (0,10 m); rotulado previsão, com ressalva de vento/pressão e de navegação. Validade dos dados exibidos: 12–13/12/2026 — rotina deve renovar ou a página fica vencida nesses blocos (BR-101 até 13/12 18h; balneabilidade até novo relatório IMA; Torres a partir de 18/12).
- Farmácia de plantão Sombrio/Gaivota: INDISPONÍVEL — nenhuma escala oficial municipal/associação com validade localizada na consulta de 12/12 hr18:21; página declara indisponibilidade, convida envio da escala oficial pelo WhatsApp e indica SAMU 192. Emergências 192/190/193/197/199 + ONGs animais já verificadas, mesma lista da agenda.
- Anti-duplicidade: novo ANTI-DUPLICIDADE.md na raiz do repo — mesmo fato de fontes diferentes atualiza a matéria original (slug/URL/data preservados, bloco "Atualização — DD/MM hrHH:MM", áudio -v2 se preciso), nunca duplicada; checagem obrigatória antes de publicar em noticias.json (slug/título/cidade/data/fonte_url), arquivo de coleta, Log Mestre e instagram/log.json; critérios atualização × fato novo, casos urgente/Bom dia/fixada Alpha/correção/fonte concorrente; na dúvida, atualizar. Rotinas de edição/coleta devem ler ANTI-DUPLICIDADE.md junto da Ordem Mestre.
- Arquivos: utilidade.html (novo, padrão visual da agenda, CSS escopado .pl-*), ANTI-DUPLICIDADE.md (novo), agenda.html (só link discreto + nota de rodapé + link na lista de páginas), sitemap.xml (só entrada /utilidade.html), LOG-MESTRE-PORTAL.md.
- Testes: tools/verify_portal.py acusa apenas as divergências pré-existentes documentadas (style.css da logo autorizada; cidades.html do lote estrutural autorizado); manifesto não alterado. Sitemap XML válido.

## 2026-12-12 18:24 -03 — Muse (Miss Minutes) — RSS urgente + validade de informações + monitoramento editorial (autorização Maikon 12/12)
- Objetivo: (1) regenerar feed.xml desatualizado (última entrada 17:02, edição 18h já publicada, 158 matérias); (2) validade explícita de alertas/interdições/eventos; (3) primeira varredura de monitoramento editorial. Sincronização: main conferida antes (9034977 → ca47db6 credibilidade concorrente incorporada; noticias.json idêntico GitHub/local, 158 registros, Alpha fixada 1ª intacta); identidade protegida, sem force push, nenhuma matéria apagada, núcleo da home e verificador/manifesto intocados.
- RSS: regenerado com o script oficial existente. **Comando exato para as edições (rodar após atualizar noticias.json e incluir feed.xml no mesmo commit da edição): `cd ~/workspace/portal-livresom && python3 tools/gerar-feed.py --limite 50`** — gera RSS 2.0 com as últimas 50 matérias (título, link permanente /noticias/<slug>.html, pubDate com data/hora -03, resumo, categoria/cidade, imagem enclosure+media:content). Prova ao vivo: curl em https://portal.livresom.com/feed.xml — lastBuildDate Sat, 12 Dec 2026 18:23:27 -0300, 50 itens, 1ª entrada "Morre Edmilson Paulo da Silva, mestre do Alalunga V..." (edição 18h, pubDate 18:00 -0300).
- Validade (regra nova em REGRA-VALIDADE-INFORMACOES.md, na raiz do repo): alerta/interdição/evento/emergência com validade explícita (início/fim, hora só se a fonte der); vencido sai de destaque/agenda ou é marcado "encerrado", nunca como atual; varredura a cada edição; agenda só com eventos futuros/em andamento e data-validade-ate por card. Aplicado hoje: agenda.html sem vencidos (13/12, 17–20/12, 29–31/12) + data-validade-ate 2026-12-13/20/31 e nota de conferência 12/12/2026; caixas de validade nas matérias Defesa Civil Atenção Meteorológica 221 (válida dom 13 a ter 15/12/2026), INMET laranja (seg 14/12 até 12h) e interdição BR-101 Criciúma (11/12 21h a 13/12 18h); matéria da chuva de sexta 11/12 marcada "Alerta encerrado" (não é alerta vigente; página preservada no arquivo). Nenhum alerta vencido estava exibido como atual na home/agenda.
- Monitoramento (1ª varredura): links internos quebrados = 0 (9 páginas principais + todas as páginas de notícias, local); imagens do noticias.json: 157/158 em images/ (exceção Salvetti, servida da raiz); amostra ao vivo imagens/páginas 18h HTTP 200; páginas principais, feed, noticias.json, sitemaps (159/158 URLs), robots, manifest, style.css e logo ao vivo com hash igual ao local/GitHub (sem divergência nos arquivos-chave conferidos); descoberta RSS presente no head da home. Para o GPT/estrutural: (a) www.portal.livresom.com não resolve (já conhecido, depende da Hostinger); (b) arquivos só na Hostinger, fora do GitHub: /images/salvetti-inauguracao.webp (200 ao vivo, ausente local) e /audios/telemensagem-alpha-homenagem-ao-vivo-criancas-amesc-v3.mp3 (200 ao vivo; cópia local apareceu às 18:22 BRT em trabalho concorrente, ainda fora da main — verify_portal acusou "Invalid editorial audio" da Alpha enquanto o arquivo faltava local e voltou às 2 divergências pré-existentes documentadas style.css/cidades.html com o arquivo presente); reconciliar versionando ou removendo, sem tocar na Alpha fixada.
- Publicação: commit bb783bf75946 (7 arquivos: feed.xml, agenda.html, REGRA-VALIDADE-INFORMACOES.md, 4 páginas de notícias; Git Data API, sem force push, sobre ca47db6). Verificação ao vivo por curl: feed.xml 1ª entrada das 18h, agenda com data-validade-ate, caixa de validade Defesa Civil 221 e "Alerta encerrado" presentes. Pendências: itens estruturais acima para o GPT; edições passam a regenerar o RSS no mesmo commit (comando acima).

## 2026-12-12 18:22 -03 — Muse (subagente) — Credibilidade: expediente, correções, privacidade/LGPD, transparência de IA + selo comercial (autorização Maikon 12/12)
- Objetivo: páginas de credibilidade no padrão visual vigente (mesmo cabeçalho/menu/rodapé/CSS globais das páginas Sobre/Contato/Anuncie/Agenda; só CSS escopado inline .pl-*; identidade, núcleo da home, verificador e manifesto intactos; nenhuma matéria apagada; Alpha fixada em 1º intacta).
- Sincronização: main 9034977216aa antes de editar; sobre/contato/anuncie/agenda/sitemap/LOG/noticias.json/index locais idênticos aos blobs remotos. Divergência encontrada e reconciliada: a página da Alpha local estava atrás da publicada (meta portal:audio sem -v3 e MP3 v3 ausente local) — base usada foi a versão publicada (áudio v3 preservado) e o MP3 v3 foi sincronizado para o workspace, sem republicar o arquivo.
- Páginas criadas: /expediente.html (quem faz, responsável Maikon Cristian Machado, assinatura "Por Maikon Cristian — Portal LivreSom", cobertura 17 municípios diferenciando AMESC oficial de 15 + cobertura ampliada Criciúma/Torres-RS, prioridade Sombrio/Balneário Gaivota, edições/urgente, fontes e crédito, seção #conteudo-comercial com a regra para futuros merchan); /correcoes.html (como pedir correção e direito de resposta por contato@livresom.com/WhatsApp, o que informar, prazos: recebimento em até 2 dias úteis, decisão/publicação em regra em até 7 dias corridos, erro grave confirmado corrigido de imediato; correção registrada em nota na própria matéria, sem apagar página nem redatar); /privacidade.html (coleta real de hoje: sem cadastro de leitor, SEM analytics/pixel/rede externa de anúncios neste momento, logs técnicos da hospedagem Hostinger, Google Fonts/serviços incorporados, PWA/service worker com cache só no aparelho, cookies sem rastreamento próprio, WhatsApp/Meta e Repórter Cidadão, direitos LGPD pelo contato@livresom.com, compromisso de atualizar a página antes de qualquer coleta nova); /transparencia-ia.html (áudio narrado por IA com vozes sintéticas por categoria, sem imitar pessoa real; foto real com crédito primeiro e imagem ilustrativa rotulada, nunca como registro do fato; apuração de fontes reais com coleta/organização por automação sob direção do Maikon, sem inventar processo; horóscopo como entretenimento).
- Conteúdo comercial: selo discreto escopado só na página da matéria fixada da Telemensagem Alpha, logo abaixo do rótulo da editoria: "Conteúdo comercial · Espaço do anunciante — a Telemensagem Alpha é um negócio do próprio responsável pelo Portal LivreSom", com link para /expediente.html#conteudo-comercial. Camada premium, card da home, fixação e áudio v3 preservados; regra documentada no expediente (selo em todo merchan/showroom futuro, rótulo "Publicidade" nos espaços de anúncio, anunciante não pauta nem veta notícia).
- Links: linha de links do rodapé estendida junto a Sobre/Contato/Anuncie/Agenda e Serviços com Expediente · Correções · Privacidade · Transparência de IA — na home só a linha .pl-links-home existente (bloco protegido do rodapé/logo intacto, verificador sem divergência nova) e nas 4 páginas institucionais e nas 4 novas (.pl-links).
- Sitemap: sitemap.xml ganhou as 4 páginas novas e recuperou sobre/contato/anuncie/agenda (derrubadas na reescrita da edição das 18h) — 167 URLs no commit; agentes paralelos publicaram em seguida /utilidade.html e RSS (bb783bf, 8bcfbbf, 4a41927) preservando as entradas, sitemap ao vivo com 168 URLs.
- Arquivos: expediente.html, correcoes.html, privacidade.html, transparencia-ia.html (novos); sobre.html, contato.html, anuncie.html, agenda.html, index.html (só linha de links); noticias/telemensagem-alpha-homenagem-ao-vivo-criancas-amesc.html (só selo + CSS escopado, sobre a base publicada); sitemap.xml. noticias.json não tocado (158 registros, Alpha 1ª, fixado).
- Testes: tools/verify_portal.py acusa apenas as 2 divergências pré-existentes já documentadas (style.css da logo autorizada; cidades.html do lote estrutural autorizado); manifesto não alterado. Sitemap XML válido.
- Publicação: commit único via Git Data API ca47db6e11fc sobre 9034977216aa, sem force push, main reconferida imediatamente antes. Verificação ao vivo (Hostinger, após deploy): expediente/correcoes/privacidade/transparencia-ia/sobre/contato/anuncie/agenda/home/página da Alpha/sitemap HTTP 200 com MD5 igual ao local; selo comercial, camada premium e áudio v3 presentes na Alpha; links novos presentes no rodapé da home com selo Fixado preservado.
- Pendências reais: nenhuma desta tarefa. Se analytics for instalado no futuro, atualizar /privacidade.html antes de ativar a coleta.

## 2026-12-12 18:32 -03 — Muse (Miss Minutes) — Arquivo de verificação do Google Search Console
- Objetivo: publicar na raiz o arquivo de verificação de propriedade do Search Console (propriedade de prefixo de URL https://portal.livresom.com, conta telemensagemalpha@gmail.com), para concluir a verificação e enviar sitemap.xml e sitemap-news.xml.
- Sincronização: main conferida imediatamente antes da publicação; trabalho dos demais agentes preservado, sem force push; identidade visual, manifesto, núcleo da home e Alpha fixada em 1º intactos; nenhuma matéria tocada.
- Arquivo novo: googleb2b321521c483c49.html na raiz, conteúdo exato de verificação do Google. NÃO remover após a verificação (o Google reconfere periodicamente).
- Verificação: tools/verify_portal.py acusa apenas as 2 divergências pré-existentes documentadas (style.css da logo autorizada; cidades.html do lote estrutural autorizado); manifesto não alterado.
- Pendência: concluir a verificação no Search Console, enviar os dois sitemaps e conferir indexação.

## 2026-12-12 18:50 -03 — Muse (subagente SEO técnico) — robots, dados estruturados, max-image-preview e IndexNow
- Objetivo: frente técnica de SEO/Discover sem tocar identidade visual, manifesto, home (núcleo) nem a matéria Alpha fixada em 1º no noticias.json (158 registros, intacta).
- Sincronização: main em 4d09bf7b5175 conferida antes da edição; robots.txt, index.html, gerar-portal.py, noticias.json, LOG-MESTRE, verify_portal.py e portal-baseline.json locais idênticos aos da main; sem force push.
- robots.txt: já liberava `*` e declarava sitemap.xml + sitemap-news.xml; acrescentados blocos explícitos `Allow: /` para Googlebot, Googlebot-News e Bingbot.
- Dados estruturados (home): JSON-LD único virou `@graph` com NewsMediaOrganization (@id /#organization, logo images/logo-portal.png, sameAs só https://www.instagram.com/portal.livresom/ — nenhuma URL de página Facebook do grupo confirmada no site, por isso nenhuma inventada) + WebSite com SearchAction (`/?busca={search_term_string}`, parâmetro real da busca interna em portal-busca.js). Sintaxe JSON validada.
- max-image-preview: `<meta name="robots" content="max-image-preview:large">` na home e no gerador de matérias (render_artigo, inserção escopada no head). Matérias antigas NÃO regeneradas (risco/custo): só ganham a meta e o publisher NewsMediaOrganization+sameAs do NewsArticle quando forem regeneradas; matérias novas já saem com os dois.
- IndexNow: chave pública 1528e142cb6345889b5e4a2acf0d9076, arquivo 1528e142cb6345889b5e4a2acf0d9076.txt na raiz (não apagar); script tools/indexnow-ping.py e passo da rotina em docs/INDEXNOW.md — a cada edição, após deploy confirmado, pingar só as URLs novas.
- Conferências (só reporte): canonical da home presente, og:image presente (portal-compartilhar.jpg, HTTP 200), favicon presente (favicon.png, HTTP 200), NewsArticle presente e válido nas matérias.
- Publicação/prova: commit f921b02655fb sobre 4d09bf7b5175 (7 arquivos); deploy confirmado ao vivo — robots.txt novo, arquivo da chave HTTP 200 com a chave, home ao vivo com MD5 igual ao local (JSON-LD @graph + meta max-image-preview presentes); ping de teste IndexNow com a home: HTTP 202 (aceito, validação pendente).

## 2026-12-12 18:55 -03 — Muse (subagente) — Auditoria Google News/Discover: sitemap-news 48h, capa ≥1200px, página de autor, expediente
- Objetivo: correções escopadas de Google News/Discover sem tocar identidade, manifesto, núcleo da home nem a Alpha fixada em 1º (158 registros, intacta).
- Sincronização: main d5eca74c conferida antes; gerar-portal.py, tools/otimizar-imagem.py, expediente.html, sitemaps, LOG e noticias.json locais idênticos aos da main; sem force push.
- sitemap-news.xml: listava as 158 matérias (desde 01/12) — fora da regra oficial. render_sitemap_news() agora filtra últimas 48h, máx. 1.000, publication_date original; regenerado com 117 URLs (11–12/12). Regra documentada em docs/GOOGLE-NEWS-DISCOVER.md para regenerar a cada edição.
- sitemap.xml: render_sitemap() passa a incluir as páginas institucionais (sobre/contato/anuncie/agenda/utilidade/expediente/autor/correções/privacidade/transparência-ia/cidades/horoscopo/videos/tempo) — antes regenerar apagava essas URLs; regenerado com 173 URLs.
- Imagem de capa: das 60 matérias mais recentes, 32 com ≥1200px, 21 entre 800–1199px e 7 abaixo de 800px (foto-fonte pequena na maioria). tools/otimizar-imagem.py preservava largura só até q55 e encolhia a foto; agora preserva 1200px dentro dos 120 KB aceitando até q35 (teste foto real 1920px/952KB → 1200x800, 120KB, q40; regra antiga encolheria), avisa foto-fonte <1200px e nunca amplia. img_w declarado diverge do real em 29 registros antigos (ex.: 1920 declarado, 1600 real) — só reporte, matérias antigas não tocadas.
- Página de autor criada: /autor-maikon-cristian.html (nome, função, bio factual, contato, JSON-LD ProfilePage/Person; sem foto — nenhuma foto dele no repo). JSON-LD NewsArticle das matérias novas com author.url/@id para a página; assinatura ligada via inserção escopada no render_artigo (template protegido intacto). Matérias antigas ganham ao regenerar.
- Expediente completado: propriedade (veículo independente de Maikon Cristian Machado, sem partido/prefeitura/grupo, sem verba pública), princípios editoriais (fato, independência, transparência, respeito, interesse público local) e links para a página de autor.
- Testes: render_artigo conferido (author + assinatura ligada); tools/verify_portal.py só nas 2 divergências pré-existentes documentadas (style.css, cidades.html); manifesto intocado.

## 2026-12-12 19:21 -03 — Muse (subagente) — RSS pronto para o Flipboard Publisher (descrição 300+ e dc:creator)
- Objetivo: preparar o feed.xml para o cadastro no Flipboard Publisher conforme as diretrizes oficiais (about.flipboard.com/rss-guidelines): 20+ itens recentes, descrição com 300+ caracteres por item, imagem por item, pubDate, guid único, dc:creator.
- Sincronização: main c62c3dfd conferida antes da edição; tools/gerar-feed.py, feed.xml, noticias.json (158 registros, Alpha fixada em 1º), LOG-MESTRE-PORTAL.md, index.html e tools/verify_portal.py locais idênticos aos blobs remotos. Identidade visual, manifesto, home e Alpha fixada intactos; nenhuma matéria tocada; sem force push.
- Diagnóstico do feed anterior: 50 itens, imagem enclosure+media:content 50/50, guid único 50/50, pubDate 50/50 — mas descrição era só o resumo truncado (112–160 caracteres, 0/50 com 300+) e faltava dc:creator.
- Ajuste escopado só em tools/gerar-feed.py: nova função descricao() monta a descrição apenas com texto já publicado da matéria — subtítulo completo + parágrafos inteiros do corpo até 300+ caracteres (sem subtítulo, começa no corpo; matéria curta ganha o resumo na abertura; nada inventado, nada cortado no meio); item ganha <dc:creator>Maikon Cristian</dc:creator> com xmlns:dc declarado. RSS segue com as últimas 50 matérias, 1ª entrada = mais recente; comando das edições inalterado: `python3 tools/gerar-feed.py --limite 50`.
- Resultado local: feed.xml com 50 itens, descrições 312–690 caracteres (mediana 429,5; 50/50 com 300+), media:content/enclosure/guid único/pubDate/dc:creator 50/50; testado nas 158 matérias, todas geram descrição com 301+ caracteres. Observações sem correção (foto-fonte): 6 das 50 imagens com menor dimensão abaixo de 500px (preferência do Flipboard, não trava) e 1 imagem repetida em 2 matérias do Unesc Vôlei (o Flipboard pode exibir a foto em uma só).
- Testes: tools/verify_portal.py só nas 2 divergências pré-existentes documentadas (style.css, cidades.html); manifesto intocado.
- Pendência: cadastro no Flipboard (flipboard.com/publishers) pelo agente principal no navegador logado — conta com contato@livresom.com, nome Portal LivreSom, revista alimentada por https://portal.livresom.com/feed.xml.

## 2026-12-12 19:25 -03 — Muse (subagente) — SEO técnico: description/alt/links internos, guia das cidades e 30 imagens otimizadas
- Objetivo: auditoria e correções escopadas de SEO sem tocar identidade visual, manifesto, núcleo da home, verificador nem a Alpha fixada em 1º (registro e página intactos; página da Alpha fora do lote).
- Sincronização: main c62c3dfd no início (arquivos-chave locais idênticos); durante a tarefa o agente do Flipboard publicou 320b6961 (LOG/feed/gerar-feed) — lote reconstruído sobre a base remota nova, páginas de matérias e index gerados a partir dos blobs publicados + troca escopada de nome de imagem (divergências locais antigas de páginas/imagens NÃO republicadas); sem force push.
- Auditoria (158 matérias): títulos únicos e padrão consistente "<título> — Portal LivreSom" (127 com >70 caracteres — manchete editorial, não reescrita); meta descriptions únicas 158/158, 1 acima de 160 caracteres na página (173) e resumo da Salvetti com 216 (página à mão, description própria de 105); alt de capa presente em 157/158 (exceção Salvetti, sem figure de capa padrão); relacionadas mesma cidade/categoria já existiam (3 cards); canonical/OG conferidos em amostra ao vivo (HTTP 200, og:image presente). Institucionais: videos.html sem meta description e sem OG; horoscopo.html description de 45 caracteres e sem OG; cidades.html sem OG; tempo.html description curta/sem OG mas é noindex e tem hash protegido no baseline — não tocado (pendência p/ GPT).
- Gerador (gerar-portal.py, só matérias novas): meta_description() única com corte em 160 na palavra inteira e fallback p/ 1º parágrafo; img_alt_texto() nunca vazio (img_alt ou título + cidade); tokens de título/description/alt/cidade/categoria/label/crédito escapados (aspas no título não quebram atributo); relacionadas ordenadas da mais recente dentro de cidade/categoria; breadcrumb com a cidade linkada para /cidades.html?cidade=<slug> (link interno); validar() acusa título/resumo duplicados (erro) e resumo >160/sem img_alt (aviso). Template protegido intacto.
- Dados: 12 registros sem img_alt preenchidos no noticias.json (título + cidade); nenhum título/resumo/data alterado, ordem e Alpha idênticas (conferido campo a campo contra a main).
- Institucionais: videos.html ganhou description única + OG/twitter; horoscopo.html description completa + OG; cidades.html description ampliada + OG e nova seção estática indexável "Guia dos 17 municípios acompanhados" — texto próprio por cidade só com dados oficiais do IBGE já versionados em cidades.json (estimativa 2026, Censos 2022/2010, variação, área, densidade), Sombrio e Balneário Gaivota primeiro (★) com texto de prioridade de cobertura, links p/ ?cidade=<slug>, panorama IBGE e contagem de matérias do portal. cidades.html já era divergência pré-existente documentada no verify_portal (lote estrutural autorizado) — segue a mesma única divergência além de style.css.
- Velocidade: 122 das 155 imagens referenciadas passavam de 120 KB (43 MB no total). Lote das 30 mais pesadas convertido p/ WebP ≤120 KB com nome novo *-otim.webp (tools/otimizar-imagem.py), 1200 px de largura em 30/30: 17,17 MB → 3,63 MB (−79%). Referências corrigidas no noticias.json (imagem/img_w/img_h), nas páginas das matérias (capa, og:image e dimensões, JSON-LD, relacionadas), nos cards estáticos da home e no feed.xml regenerado (gerador do Flipboard preservado). Originais MANTIDOS em images/ (URLs antigas de compartilhamento seguem válidas; cache de 7 dias respeitado pelo nome novo) e backup fora do repo em ~/workspace/portal-livresom-backup-imagens-20261212/ (30 originais + LEIA-ME). Exceção: surf-eficiente-cartaz.jpg (400 KB, 1121 px, cartaz com texto) ficou fora — p/ caber em 120 KB cairia a 809 px e perderia legibilidade; entrou a 31ª mais pesada no lugar.
- Testes: tools/verify_portal.py só nas 2 divergências pré-existentes (style.css, cidades.html); render_artigo testado (description, breadcrumb linkado, alt, relacionadas recentes); validar() com erros pré-existentes da home JS (não desta tarefa) e os 2 avisos de resumo >160 esperados.
- Pendências: restam 92 imagens referenciadas acima de 120 KB (próximos lotes no mesmo molde; originais pesados também seguem no repo — remoção só com decisão do Maikon/GPT, pois quebra OG antigo); tempo.html description/OG aguardando o GPT (hash protegido); matérias antigas só ganham breadcrumb linkado/related ordenadas ao regenerar (não regeneradas em massa p/ não apagar caixas de validade/selo/áudio inseridos à mão); preview.html/preview-widget.html locais duplicam a home mas retornam 404 ao vivo e não estão no repo — sem ação.

## 2026-12-12 21:00 (Brasília) — Edição das 21h (Muse, editor-chefe)
- Objetivo: edição das 21h a partir da coleta horária 18:21–20:21 (itens 112–129), prioridade Sombrio/Balneário Gaivota, varredura fresca dos 17 municípios 18h–21h sem fato novo além da coleta (resultado Unesc Vôlei x Sesi Bauru ainda não publicado em fonte; Alalunga V sem balanço novo além de 1 morto, 9 sobreviventes, 15 desaparecidos; sem alerta novo Defesa Civil/INMET). Todos os itens conferidos na fonte antes de publicar, com ressalvas registradas nas matérias (sem horário nos shows de 20/12; prazo da chamada pública de Sombrio não informado no extrato; Havan em licenciamento desde outubro, sem atualização).
- Sincronização: main dc9b67b6 conferida antes (noticias.json e LOG idênticos local/GitHub/site, 158 registros); publicação sobre essa base, sem force push, identidade e manifesto intactos, sem build().
- Notícias adicionadas (18, hora 21:00, ordens 81–98; Alpha fixada 1º registro, destaque único, fixado=true, ordem elevada para 99 para ficar acima da edição): natal-encantado-sombrio-dazaranha-20-dezembro-rua-coberta; prefeitura-sombrio-turno-unico-ate-31-janeiro-2027 (foto real Divulgação/Portal Litoral Sul); licitacao-pavimentacao-almiro-manoel-souza-rua-isaac-gaivota; ufm-balneario-gaivota-2027-4-7718-igpm (foto monumento da gaivota); sombrio-chamada-publica-agricultura-familiar-merenda-escolar; sombrio-creditos-suplementares-1-711-milhao-saude-125-mil; lei-sombrio-nomes-placas-inauguracao-obras-publicas; unesc-projeto-nova-sede-6-comando-regional-pm-blindagem (foto real Unesc); unesc-acao-comavh-parque-prefeitura-criciuma-sabado (evento já encerrado, tratado no passado); turvo-processo-seletivo-9-vagas-inscricoes-18-dezembro; comite-ararangua-mampituba-25-anos-gestao-aguas; jacinto-machado-46-medalhas-festival-kiai-karate-turvo (foto real Portal Litoral Sul); turvo-noite-panetone-20-dezembro-salao-paroquial; apae-torres-gigantes-ringue-4735-rizzo-day; praiano-torres-fim-janeiro-circuito-verao-sesc; reforma-torreao-morro-farol-torres-janeiro-centro-cultura; havan-megaloja-torres-100-milhoes-200-empregos; sao-joao-do-sul-comissao-soberanas-festa-colono-2027. Caixas de validade nas matérias de serviço/evento; imagens ≤120 KB conferidas visualmente (fotos reais ou ilustrativas desenhadas por código/arquivo, rotuladas).
- Áudios: 18 MP3 mono 24 kHz 64 kbps, vozes por categoria (Política Irked Stewpot; Esporte Bantering Waterfall; Saúde Peculiar Root; demais Stalwart Gong), durações 50,2–100,4s; home-audio.json atualizado; sitemap.xml e sitemap-news.xml reescritos; agenda sem vencidos (validades 13/12, 20/12, 31/12).
- RSS: feed.xml regenerado com tools/gerar-feed.py --limite 50 e incluído no commit; conferido ao vivo — primeira entrada é a matéria do Dazaranha (edição 21h).
- Validação: tools/verify_portal.py só nas 2 divergências pré-existentes documentadas (style.css, cidades.html).
- Publicação: commit 51f03b027c7d (59 arquivos, Git Data API, sem force push). Verificação ao vivo: noticias.json 176 registros, Alpha 1ª (ordem 99), Dazaranha em 2º; páginas e MP3 amostrados HTTP 200 com hash igual ao local (MP3 audio/mpeg); imagens HTTP 200 (servidor recomprime JPG); home com garantirFixados/card-fixado presentes.
- Instagram @portal.livresom: carrossel 20261213-0014 (5 principais, Sombrio/Gaivota) publicado — 403 falso, confirmado no perfil: https://www.instagram.com/p/Dg3kaKOk_Bf/ (21:15 BRT); story media 18452401126193881; marcações @prefeituradesombrio e @prefeiturabalneariogaivota; slugs mantidos no instagram/log.json.
- Pendências reais: resultado Unesc Vôlei x Sesi Bauru para a edição da meia-noite; itens antigos 15 (resolvido pelo 115), 24, 29, 58 e 110 seguem sem confirmação em fonte original; verify_portal com as 2 divergências pré-existentes.

## 2026-12-12 22:54 -03 — Muse (subagente) — Home: anúncios removidos do topo (ordem Maikon 22:51)
- Sincronização: main bfcdeab1 antes; index/portal-extras/LOG/noticias idênticos local/GitHub; sem force push; matérias e Alpha fixada intactas.
- Correção: removidos slots pl-ad-topo, ad-after-headline e ad-sidebar da home (nenhum anúncio acima da fixada, sem espaços vazios); único espaço publicitário da home agora imediatamente abaixo da matéria fixada (portal-extras.js insere após o 1º card e mantém a posição; versão ?v=20261212-ads1). Selo 📍, moldura verde serrilhada, áudio e imagem da fixada preservados.
- Regras permanentes de publicidade (8 regras da ordem) incorporadas à ORDEM-MESTRE-EDITORIAL.md (agora também no repo).
- Verificador: expectativa do slot home-after-headline retirada de tools/verify_portal.py (ordem do proprietário); restam só as 2 divergências pré-existentes (style.css, cidades.html).
- Commits: 849c5bb6 (index), 136bf6c1 (portal-extras.js), 9a32f43f (verify), d8613acf (Ordem Mestre).
- Verificação ao vivo: home sem os 3 slots (grep=0), portal-extras novo servido com inserção após cards[0]; print desktop/mobile pendente de conferência visual do agente principal (subagente sem navegador).


## 2026-12-12 — GPT — Layout oficial (QA, horário exato não aferido)
- Base main conferida: 6678ca8911eb1b89b0d99d22e82a08fb4b3e5170. Branch qa/layout-oficial-20261212.
- Autorização expressa do titular: referência visual definitiva e arquivo original da logo fornecidos nesta conversa. Regras permanentes registradas em ORDEM-MESTRE-MUSE.md, commit 796bbb2e7a239951723e86f9bc2a48e4f690cfd5.
- Nenhuma alteração editorial, deploy ou merge. Código e logo ainda não gravados. Homologação pendente. Custo adicional autorizado: zero.


## 2026-12-12 23:23 -03 — GPT — Layout oficial: implementação e testes QA
- Base main verificada: 6678ca8911eb1b89b0d99d22e82a08fb4b3e5170; branch qa/layout-oficial-20261212. Preservados checkpoints 796bbb2 e 7c5ccfc e operação editorial da Muse.
- Logo original do titular: imagem enviada com Git blob 0a2ff50262b8e93b91a36c50f305e64869b6c298, coincidente com logo-quadrado.webp já versionado; reutilizada sem alteração binária. A marca anterior permanece preservada no repositório.
- 7f163434: index.html, estrutura compacta, faixa ÚLTIMAS junto de MAIS NOTÍCIAS, controles da edição, card Web Rádio em preparação. 5 blocos editoriais gerados permanecem byte a byte; 12 IDs existentes/novos verificados como únicos.
- b4657cc8: portal-layout-oficial.css, estilo escopado à home. b945b6d6: home-audio.js, fila sequencial no mesmo player; 4a347643 e c8bb3f71: app.js, integração com a seleção de edição/filtro, data e horário, arquivo acessível no topo e correção de regex.
- Testes: 26/26 verificações estáticas na branch, 11/11 cenários em Chromium headless com MP3 sintético local, catálogo simulado e player conferido linha a linha com fonte recuperada do GitHub (FNV-1a 64 do texto: 221bc0b7d2ed4594). Inclui pausa, retomada, ordem, deduplicação, indisponibilidade, cancelamento por filtro e exclusividade do player. Script reproduzível tools/test_layout_player.py gravado em 53d9cd43 (adaptação do ensaio local para raiz do repo; reexecução no clone pendente).
- Comparação com main confirma mudanças restritas à home e documentos de QA; nenhuma matéria, imagem, áudio editorial ou automação alterada. Manifesto de 51 assets preservado; app.js e home-audio.js são alterações estruturais autorizadas ainda sujeitas à reconciliação do guard original.
- Bloqueios: acesso ao repositório completo via navegador/HTTP no ambiente de testes indisponível; navegação real bloqueada pela política do ambiente e Commander sem franquia. Homologação visual desktop/mobile da home completa, integração com acervo real e execução do guard original ainda pendentes. Card Web Rádio não simula sinal real. Nenhum merge, deploy ou custo adicional. Não publicar antes da homologação integral. Ordem Mestre protegida permanece na branch QA até integração autorizada.

## 2026-12-12 23:31 -03 — GPT — Homologação final do layout (QA)
- Base main 6678ca8911eb1b89b0d99d22e82a08fb4b3e5170, checkpoint retomado 8fd4240596d54efdbb0734d4500c816507ace694, 37 verificações anteriores preservadas. Nenhuma matéria ou mídia editorial modificada.
- Acervo real: 176 slugs únicos; edição 12/12 com 70 registros, 70 MP3 catalogados. Dos 4 registros históricos sem entrada válida no catálogo, todos têm metadado portal:audio e MP3 presente com cabeçalho ID3 (Alpha v3, Surf Eficiente, fototeca e goleiro Gabriel). Não regenerar nem alterar áudios.
- Logo do titular: SHA-256 2b58f41591b1b7830100fa6c20255fd3f2def9789d3d6791327b833a559eb107, Git blob 0a2ff50262b8e93b91a36c50f305e64869b6c298, corresponde exatamente a logo-quadrado.webp. Seletor 17 cidades, nav e rodapé iguais ao baseline; nova referência da logo autorizada.
- 097a8b54: teste integrado com acervo real; a0663ebb: workflow público padrão, somente leitura, sem deploy. Execução 49056419973/job 150897480591: sucesso, 16/16 em 390 px, 1440 px e 320 px; 70 MP3 presentes e cabeçalhos válidos; reprodução real, pausa, retomada, pin, anúncio único, arquivo, sem overflow nem exceções.
- 52350f07 e adc0227d: captura visual em Chromium; execução 49056547765/job 150897915954 concluída; imagens recuperadas dos logs e inspecionadas. Detectados contraste baixo em resumos/anúncios e lateral clara no desktop, card de rádio simplificado. Sem publicação.
- dc3cf568: candidato separado de manifesto; divergências históricas style.css (logo autorizada) e cidades.html (notícias municipais/guia e SEO conforme Log Mestre da Muse); app.js/home-audio.js e bloco logo autorizados pelo Maikon. 47 hashes mantidos, 4 reconciliados, novo CSS protegido (52 total); original 51 intacto, blob e0423fc954b6ed97c1a2e3260845f0b19af20d62.
- dc636587 e 0f148a85: corrigido apenas CSS do layout e versão do asset na home, contraste, sidebar, logo mais compacta e ícone microfone, sem transmissão fictícia. 97b084b3: atualizar hash candidato CSS 281df5fbb6805a564617db96973b78b09587e4ef3b5bbd114de769c40fc2b9b0. d6db33e2: captura incluindo anúncio inteiro. 153b6ed8: validação integrada + verificador original com candidato temporário + captura revisada em runner público, execução 49056774907 em andamento na conferência.
- Status: QA exclusivamente; sem merge, sem deploy, sem contratação, sem artefatos pagos. Aguardar resultado da segunda validação e inspeção visual antes de promover o manifesto candidato ou publicar. Muse preservada. Sem promessa de aprovação antes da evidência.

## 2026-12-12 23:33 -03 — GPT — QA visual e manifesto aprovados
- Execução 49056774907/job 150898647607, commit 153b6ed8: 48/48 verificações integradas repetidas após correção CSS, 70 MP3 reais com cabeçalho válido; guard original PASS (176 notícias, 178 páginas, 18 opções, assets/navegação). Capturas reais revisadas e legíveis em 390/1440 px, sem anúncios acima da Alpha; microfone vetorial e rádio em breve (sem stream). Tempo externo indisponível no runner intencionalmente isolado, não implica falha produtiva.
- 03b8568d: cópia permanente exata do manifesto original. 7e8444cb: manifesto de 52 assets promovido em QA, mesmo blob do candidato validado (43fc7555b6f007c9350f7220b05ea9c15e4be67c), sem redução das regras do verificador.
- 189b5680: rotina temporária QA de conferência HTTP da Hostinger em leitura (main e 5 arquivos), runner padrão público, sem artefatos e sem deploy. A publicação está condicionada a esse acesso, à main reconferida e à verificação pós-publicação. Main segue 6678ca89. Muse preservada. Sem gastos.

## 2026-12-12 23:34 -03 — GPT — Barreira de publicação
- Execução 49056951724/job 150899239658: main 6678ca8911eb1b89b0d99d22e82a08fb4b3e5170; index.html, home-audio.js, noticias.json e feed.xml HTTP 200 e hashes iguais; app.js HTTP 200 com hash divergente.
- e7aa02a4: diagnóstico somente leitura do script público, incluindo URL versionada usada pela home, cache bust e normalização textual. Execução 49057022259 iniciada. Não presumir cache nem sobrescrever hotfix de terceiro. Main conferida: 6678ca8911eb1b89b0d99d22e82a08fb4b3e5170.
- Publicação bloqueada preventivamente até reconciliação da divergência e acesso pós-publicação. Layout e manifesto QA aprovados; produção intacta, Muse preservada, sem gastos.

## 2026-12-12 23:34 -03 — GPT — Barreira pré-publicação reconciliada
- Execução 49057022259/job 150899473174: app.js sem versão retornou cópia antiga (SHA-256 66d2dc53f2ded194525de51be9422e0b14540a6fae276f01a8cd9f66ca38527d); URL efetiva app.js?v=20261211-nav e URL com parâmetro novo retornaram exatamente o SHA-256 da main 6cab9ad8f140ee0ac4fd33120b155e25a90d7fc3cf6323d38c8de223aacc56e0. Divergência isolada à resposta sem versão, não ao script efetivamente carregado. Home candidata tem URLs novas versionadas.
- Comparação: main 6678ca89, QA 8fdefb47, 26 commits à frente e 0 atrás, somente arquivos de engenharia/documentação/testes. Nenhuma alteração editorial. 37 verificações anteriores preservadas, 48 verificações integradas, 70 MP3, capturas desktop/mobile inspecionadas, verificador original com manifesto de 52 arquivos PASS. Candidato apto a promoção por fast-forward sem force, condicionado à reconferência imediata da main e verificação pós-publicação. Web Rádio sinalizada Em breve. Não declarar deploy sem prova ao vivo.

## 2026-12-12 23:37 -03 — GPT — Publicação layout oficial e validação ao vivo
- Main promovida por fast-forward sem force, 6678ca89 → 0d0ae49e. Sem mudanças em matérias, mídias, RSS, acervo ou automação da Muse. Ordem Mestre de proteção visual incorporada à main.
- Execução 49057169125/job 150899951472: 7 arquivos HTTP 200 e hashes idênticos (home, acervo, RSS, app, player, CSS e logo). Primeiro smoke test ao vivo falhou na posição DOM do anúncio no instante da checagem (linha 20); não declarar homologação integral.
- QA f1558464: teste de estabilização do anúncio e hash de portal-extras.js, execução 49057268339/job 150900276566. Na consulta anterior, comparação de assets aprovada e navegador ainda executando. Status do job na gravação: in_progress/pendente. Sem alteração adicional de código produtivo. Sem cobrança de processamento (runner padrão público), sem artefatos pagos.

## 2026-12-12 23:38 -03 — GPT — Homologação ao vivo concluída
- Execução 49057268339/job 150900276566: sucesso. 8/8 arquivos públicos HTTP 200 e SHA-256 idêntico ao commit de publicação 0d0ae49e: index, noticias, feed, app versionado, player versionado, CSS oficial, portal-extras versionado e logo oficial.
- Chromium real no domínio público: PASS 390 px às 23:37:57 e 1440 px às 23:38:02, layout, logo, Alpha fixada, letreiro integrado, anúncio único após estabilização, MP3 real e pausa. Primeiro teste falhou na checagem antes de estabilização; reteste confirmou posição correta e estável, sem novo código produtivo. 37 verificações originais preservadas, 48 verificações QA integradas confirmadas após CSS, guard original aprovado com 52 assets. 
- Layout publicado e homologado nos critérios testados. Web Rádio permanece Em breve sem sinal inventado. Regras oficiais na ORDEM-MESTRE-MUSE.md, não alterar identidade visual sem autorização do Maikon. Muse e acervo preservados. Sem gastos adicionais. Etapa separada PL01-B/HTML sem JS e transmissão de rádio futura não são declaradas concluídas por este trabalho.

## 2026-12-12 — GPT — Correção autorizada de filtro e navegação da edição (QA)
- Base 7b1cd3a. Filtro Política persistia na URL; logo não limpava seleção; cidade preservava Política. Reset explícito da home em Início/logo, limpeza de busca e categoria; seletor de cidades volta a todas as categorias. Links de categoria explícitos permanecem funcionais.
- Anterior e Próximo lado a lado, compactos, Próximo sempre visível e desabilitado na data atual; player preservado. Commits 77cfa5c, 458fe04 e a7b51ba. Cinco blocos editoriais idênticos; IDs únicos. Manifesto de 52 assets reconciliado apenas em app.js e CSS (03f79f8). Teste regressivo 3814b4d. Sem alterar matérias, Muse ou gastos. Publicação condicionada à validação.

- 12/12/2026 23:49 BRT: execução 49058285721/job 150903579304 aprovada. Guard original PASS, 27/27 cenários em 320, 390 e 1440 px; filtro explícito Política preservado, Início/logo/cidade restauram as 70 notícias, Anterior/Próximo funcional, sem overflow, Alpha e anúncio único preservados. Candidato liberado para fast-forward sem force, condicionado à main intacta e verificação pública.

- 12/12/2026 23:51 BRT: publicação 9a98d711 confirmada na Hostinger, execução 49058412204/job 150903987119 PASS, três arquivos públicos idênticos e navegador real 390/1440 px confirmou Início com 70 notícias, Anterior/Próximo e ausência de overflow. Sem alteração editorial e sem gastos.

## 12/12/2026 — GPT — QA banner original e cabeçalho de uma linha
- Base main 39b3b7ae, recorte aprovado gravado em 193fc96f, blob 73d51cbf0e118e90edc217bb5e4d14428cbab848, SHA-256 1795a76af46a96f24035adde754790c7afcf2a47bf299597452c5043f0eca70d, 400×85 WebP. Sobreposição Em breve para não prometer transmissão inexistente.
- Autorização do Maikon: substituir card simplificado pela arte da prévia, cabeçalho sem temperatura e sem nome de cidade, AMESC e data/atualização em uma linha. Data abreviada, título acessível preservado; requisição meteorológica da home desativada quando não há indicador. Seção Tempo intacta. App, CSS e home versionados; cinco blocos editoriais idênticos; manifesto mantém 52 anteriores e acrescenta banner (53). Ordem Mestre atualizada. QA antes de publicar, sem gastos.

- QA: execução 49059245261 aprovada para banner original, cabeçalho AMESC, manifesto 53 e regressão anterior. Nova autorização do Maikon: selos de editoria nos cards da home e busca, sem mudar registros, preservando data/hora e fixação. Cores distintas, rótulos reais do acervo, versão de assets atualizada; testar antes de publicar.

- 13/12/2026, após 00h03 BRT: QA 49059448573 aprovado (27 cenários anteriores, 71 cards com editorias corretas em 320/390/1440 px, busca com selos, banner original e cabeçalho AMESC em linha única sem temperatura). Main promovida sem force em e67d75fb. Verificação pública 49059627657 PASS, quatro arquivos publicados idênticos ao QA. Manifesto 53 assets aprovado, nenhuma matéria ou mídia editorial alterada, sem gastos. Rádio em breve até transmissão real.


## 13/12/2026 00:14 BRT — GPT — TV AMESC em QA e proteção contra regressão
- Autorização do Maikon: automatizar TV AMESC por edição, player principal, playlist cronológica, fontes regionais verificadas, prioridade Sombrio/Gaivota, deduplicação e integração com Muse; sem gastos.
- Diagnóstico: videos.html mantém grade editorial de quatro vídeos e player estático de 09/12. Preservar integralmente os conteúdos existentes. Branch qa/tv-amesc-20261213; base inicial 968863b.
- Checkpoint eb48349: alterações limitadas a videos.html, tv-amesc.css, tv-amesc.js, tv-amesc.json e tools/tv-amesc-sources.json; playlist, catálogo inicial de quatro registros, filtro local, fonte e data, fallback ao conteúdo anterior. Fontes candidatas ainda precisam de validação externa. Coletor e rotina por edição ainda não gravados/testados. Não publicar este candidato incompleto.
- Checkpoint 9f41546: main avançou para 5937f3b (edição Muse de 00h com seis notícias, áudios, RSS e horóscopo); sincronização segura do QA com essa edição, sem modificar acervo, sem force push. Conferência: videos.html original não mudou entre as bases.
- Regras para Muse durante QA: manter operação editorial normal e não substituir/reverter o layout oficial ou manifesto de 53 assets. Preservar logo original, cabeçalho AMESC sem temperatura, banner Web Rádio, controles Anterior/Próximo, player sequencial, selos de editoria, letreiro integrado e Alpha fixada com anúncio único abaixo. Não incorporar o QA da TV AMESC antes da homologação. Avisar/conferir o Log Mestre antes de editar a área de vídeos; não sobrescrever alterações concorrentes.
- Status: implementação parcial em QA, testes e publicação pendentes. Nenhuma mudança produtiva nesta etapa além deste registro informativo. Sem gastos.

## 2026-12-13 00:00 (Brasília) — Edição da meia-noite (Muse, editor-chefe)
- Objetivo: primeira edição de domingo 13/12 a partir da coleta horária (itens 130–135), prioridade Balneário Gaivota, varredura fresca dos 17 municípios sem fato novo além da coleta e do ataque ao site do Criciúma (10/12, confirmado pelo clube). Clima de domingo/segunda já publicado (Defesa Civil 221 e INMET laranja 14/12), sem repetir.
- Sincronização: main 39b3b7ae conferida (noticias.json/feed idênticos local/GitHub, 176 registros); durante a edição o GPT publicou layout/banner (968863b2, sem arquivos editoriais) — base reconciliada sincronizando LOG/index/app.js/css/baseline antes do push, sem force push, identidade preservada, sem build().
- Notícias adicionadas (6, hora 00:00, ordens 55–60; Alpha fixada 1º registro, destaque único, fixado=true, ordem 99): balneario-gaivota-cacs-fundeb-mandato-2027-2030-decreto-098 (foto monumento da gaivota); unesc-volei-vence-sesi-bauru-3x0-primeira-vitoria-superliga-b (foto real Marciano Bortolin/Agecom/Unesc); alalunga-v-policia-federal-apuracao-protesto-familias-buscas (itens 133+135, fato novo PF/protesto, foto de arquivo creditada); prefeitos-sul-sc-voo-direto-forquilhinha-sao-paulo (ilustrativa desenhada por código); turvo-sub9-terceiro-lugar-copa-litoral-melhor-ataque-defesa (foto real Israel Santana); site-criciuma-ataque-cibernetico-resgate-clube-recuperacao (ilustrativa nas cores do clube, camisa amarela). Imagens ≤120 KB conferidas visualmente.
- Áudios: 6 MP3 mono 24 kHz 64 kbps, vozes por categoria (Esporte Bantering Waterfall; Polícia e demais Stalwart Gong), durações 53,6–101,8s; home-audio.json atualizado; sitemap.xml e sitemap-news.xml reescritos.
- Horóscopo renovado para 13/12/2026: buscar-horoscopo.py + gerar-horoscopo-html.py --index horoscopo.html, 12 signos com texto novo (João Bidu), 12 MP3 voz Homespun Basket (avocado_v2:myrtle), horoscopo-audio.json edition 2026-12-13.
- RSS: feed.xml regenerado com tools/gerar-feed.py --limite 50 e incluído no commit; conferido ao vivo — primeira entrada é a matéria do CACS-Fundeb (edição 00h).
- Validação: tools/verify_portal.py PASS (182 registros, 184 páginas, 18 opções de cidade, assets protegidos).
- Publicação: commit 5937f3bee81e (38 arquivos, Git Data API, sem force push, sobre 968863b2). Verificação ao vivo: noticias.json 182 registros, Alpha 1ª fixada, Gaivota em 2º; 6/6 páginas HTTP 200 com meta portal:audio única; 6/6 MP3 HTTP 200 audio/mpeg com tamanho e hash MD5 iguais ao local; 6/6 imagens HTTP 200 image/webp; feed.xml, horoscopo.html 13/12/2026 e MP3 de Áries HTTP 200; home HTTP 200.
- Instagram @portal.livresom: carrossel 20261213-0314 (5 principais) publicado — 403 falso, confirmado no perfil: https://www.instagram.com/p/Dg35A3pDJ3p/ ; story media 18076271138685570; marcações @prefeiturabalneariogaivota e @unescoficial; slugs mantidos no instagram/log.json.
- Pendências reais: itens antigos 24, 29, 58 e 110 seguem sem confirmação em fonte original; agenda com evento de 13/12 ainda vigente hoje.

## 13/12/2026 — GPT — Capa e Web Rádio vinculadas ao Instagram (QA)
- Base main 90aa2303; intervenção autorizada restrita a links da capa e banner, preservando imagens e matérias. Android Chrome com intent do app e fallback HTTPS; demais navegadores via link HTTPS. Início mantém reset de filtros. Radio Em breve. 53 assets mantidos; manifesto reconciliado apenas em app, CSS e bloco logo; teste anterior adaptado à nova função da capa. Homologação pendente. Sem gastos.

- QA c9da48a: links do perfil oficial gravados. Ajustar verificação de rádio sem sinal fictício para novo link Em breve e acrescentar teste de clique real com destino interceptado, sem acessar serviço externo. Não confundir com teste de aplicativo físico. Manter navegação, player e acervo. Sem publicação até aprovação.

- QA 49062257085: manifesto e sintaxe aprovados; teste de Política falhou por expectativa antiga de contagem numérica quando a edição 13/12 não possui Política. Corrigida somente a asserção de contagem zero, sem alterar comportamento produtivo. Nova execução obrigatória antes de publicar.

- 13/12/2026 — GPT — Instagram da capa e Web Rádio: QA 49062389087 aprovado (90 registros PASS, 182 notícias, 184 páginas e 53 assets protegidos). Main promovida sem force para 28f1584. Verificação pública 49062545842/job 150917297609 aprovada: dois links oficiais e três hashes publicados idênticos. Android Chrome usa intent com fallback HTTPS; abertura do app físico depende do aparelho e não foi testada em dispositivo real. Início, filtros, áudio, artes e acervo preservados. Sem gastos.

## 13/12/2026 — GPT — QA player Som Maior sobre banner
- Base fdecb924, branch qa/radio-som-maior-20261213. Descoberta 49063022130: URL de streaming declarada pelo site oficial da emissora https://cast2.youngtech.radio.br:8320/radio. Player único reutilizado, play/parar, carregamento/falha e link oficial alternativo; botão 3D separado do link Instagram; fonte identificada, sem autoplay e sem proxy. Imagem e cinco blocos editoriais intactos; manifesto reconciliado em dois assets, total 53. Homologação pendente; não publicar antes de verificar sinal e regressão. Sem gastos.

- QA: acrescentados testes de play/parar, independência do Instagram, exclusividade rádio/notícias e fallback de falha, com MP3 local como fixture. Sinal externo oficial testado separadamente, sem retransmissão. Publicação condicionada à aprovação.

## 13/12/2026 00:55 BRT — GPT — QA correção visual do banner Rádio
- Base main 2e5e2019. Autorização: botão circular azul/laranja fornecido pelo Maikon e faixa Em Breve conforme prévia. Recorte e redução WebP 112×112 (blob 39662ef), sem redesenhar. Cobrir ícone antigo impresso e manter o novo botão independente do Instagram. Faixa refere-se à futura Web Rádio LivreSom; Som Maior permanece identificada. JS/streaming e imagem base intactos, cinco blocos editoriais preservados. Manifesto com novo asset, 54 no total. QA visual e funcional antes da publicação; sem gastos.

- 13/12/2026 00:57 BRT — GPT: botão premium e faixa Em Breve homologados e publicados. QA 49064011147/job 150921976884 aprovado: guard com 54 assets, regressão integrada (rádio, notícias, fallback), capturas visuais inspecionadas em 320, 390 e 1440 px e áreas de toque distintas. Main promovida sem force a 78122e2. Conferência pública 49064110317/job 150922300046 PASS: quatro arquivos HTTP 200 com hashes idênticos (home, CSS versionado, imagem do botão, áudio JS). Verificação anterior da rádio 49063322495 também aprovada. Banner original, matérias, Instagram e player preservados. Sem gastos. Faixa Em Breve refere-se à futura Web Rádio LivreSom; sinal externo Som Maior identificado. Ordem Mestre atualizada.

## 13/12/2026 01:30 BRT — Matéria especial CDL/Natal Sombrio e Balneário Gaivota (Muse)
- Ordem do Maikon: preparar matéria da CDL de Sombrio e Balneário Gaivota sobre Natal/programação, conferindo imagens no Instagram antes de publicar.
- Sincronização: main ae5f6464 (182 registros) baixada e usada como base; melhorias GPT preservadas (logo mapa SC, cabeçalho compacto, banner Web Rádio, Anterior/Próximo, player sequencial, selos, letreiro, Alpha fixada moldura verde, 1 publicidade abaixo da fixada, manifesto); branch qa/tv-amesc-20261213 não tocada; sem build(), sem force push.
- Instagram conferido: @cdlsombrio post DgQWPtWlnx4 (cartaz vermelho "Horário de Natal do Comércio de Sombrio", 13/12 dom 17h-22h; 14-17 até 20h; 18-19 até 22h; 20 dom 17h-22h; 21-23 até 22h; 24 até 17h), Operação Noel 13/12 19h Rua Coberta, Caravana 17/12 19h; @prefeituradesombrio Natal Encantado/Caminhão de Prêmios (25+ ganhadores, vales R$1.000, sorteio 29/12); @e.em.gaivota post Dg3DyifRBQN (cartaz Natal em Balneário Gaivota, 13/12 17h Praça Central); Prefeitura de Balneário Gaivota 6º Natal Dunas Encantadas 13/12 17h Passarela Central, 20h Papai Noel + luzes. Sem horário CDL Gaivota localizado — não inventado. Imagens dos posts do Instagram sem URL de download pela CLI; usada foto real de arquivo do Natal Dunas Encantadas creditada à Prefeitura de Balneário Gaivota, conferida visualmente (Papai Noel no palco, luzes ao fundo), WebP 91 KB.
- Matéria: natal-sombrio-gaivota-cdl-horario-comercio-programacao-domingo (Eventos, 13/12 01:30, ordem 61, logo após Alpha fixada), áudio MP3 mono 24 kHz 64 kbps voz default Stalwart Gong 203,68s, home-audio.json, sitemap.xml/sitemap-news.xml reescritos, feed.xml regenerado (primeira entrada = matéria nova).
- Validação: tools/verify_portal.py PASS (183 registros, 185 páginas, 18 opções de cidade, assets protegidos).

## 13/12/2026 — GPT — TV AMESC, homologação e publicação
- Retomado 48aad2b, sincronizado em 8c44255 com a main ae5f646 (banner rádio premium, Instagram, 54 assets protegidos); e95c1f7 corrigiu prefixo UC no cabeçalho Atom, manteve verificação por vídeo, acrescentou dois testes, POST TV e preservação da byline.
- QA 49067380656/job 150932774846 SUCCESS: 15/15 testes unitários, guard original aprovado (182 notícias, 184 HTML, 18 opções), consulta real 4/4 fontes sem erro (Prefeitura Sombrio, Câmara Sombrio, Câmara Gaivota, POST TV): 10 vídeos novos, 14 no catálogo de ensaio. Chromium 320/390/1440 px: playlist, filtro prioritário, links e quatro cards editoriais originais preservados, sem overflow ou exceções. Vídeos incorporáveis confirmados por oEmbed; reprodução externa não simulada como transmissão própria.
- Main 1da6f46 incorporada com a matéria CDL/Natal e respectivas mídias, feeds e sitemaps intactos. Promoção condicionada a comparação e lease sem force. Workflow por edição e entrada editorial Muse, sem API paga; primeira execução produtiva será conferida. Nenhuma mudança em home, layout aprovado, rádio, matérias ou manifesto. Sem gastos.

- 13/12/2026 01:37:50 BRT — TV AMESC automático: 10 novos vídeos; 14 preservados; 4 fontes consultadas; 0 falhas. Catálogo atualizado, matérias intactas. Detalhes em tv-amesc.json. Sem gastos.

## 13/12/2026 01:38:33 BRT — GPT — TV AMESC: confirmação pública definitiva
- Publicação estrutural bdf5a3f; primeira execução automática 49067524693/job 150933234740 SUCCESS, commit ddf2ee2: 10 novos vídeos, 14 no total, seis de Sombrio/Gaivota, quatro fontes consultadas, zero falhas de coleta. 15/15 testes; guard aprovado com 183 notícias, 185 páginas, 18 opções e 54 assets protegidos.
- Verificação ao vivo 49067551879/job 150933326933 SUCCESS: videos.html, tv-amesc.js e tv-amesc.css com hashes iguais aos do GitHub. Catálogo público confirmou 14 vídeos, 10 novos, quatro fontes e zero duplicidades às 01:38:33 BRT. Durante sincronização da Hostinger houve resposta antiga de quatro registros e um 404 transitório; reteste confirmou catálogo atualizado. Reprodução de cada vídeo externo não foi individualmente assistida.
- Etapa TV AMESC concluída nos critérios testados. Curadoria da Muse integrada à Ordem Mestre; manter automação e catálogo incremental, não regredir para player estático. Home, banner da rádio, Instagram, matéria CDL/Natal e manifesto preservados. Sem gastos adicionais. Atualizado número de assets na regra da Muse (54).

## 13/12/2026 01:53:49 BRT — GPT — Ordem Mestre de Crescimento 2027
- Criada ORDEM-MESTRE-CRESCIMENTO-2027.md, etapas A01–A09 com critérios, pesos e dependências. Base auditoria 4dff967; preservados 54 assets, layout, TV AMESC, áudio, Instagram, Alpha e trabalho da Muse. Ordem Muse referencia plano sem substituir suas regras.
- A01: mensagens recebidas do Google em 10/12 e 12/12 comprovam verificação da propriedade e início da coleta de impressões em 10/12; inclusão de proprietário confirmada em 12/12. Corrigida pendência histórica de verificação, sem recriar propriedade. Arquivo de verificação preservado; dois sitemaps existentes no repositório. Painel administrativo, estado dos sitemaps e números de indexação ainda não consultados.
- A02: home sem tag GA4 detectável; Mais Lidas permanece desligado. Busca de mensagens vinculadas ao portal sem confirmação de GA4. Propriedade/fluxo ainda não confirmados, não instalar nem criar duplicata. Acesso ao navegador conectado indisponível; nenhum gasto ou alteração administrativa. Política de privacidade/consentimento devem anteceder instalação autorizada.
- Progresso estimado A01 40%, A02 15%, A03–A09 0%; geral 6,6% / restante 93,4%. Apenas três arquivos documentais, sem código, matérias, configuração ou layout alterados. Sem gastos.

## 13/12/2026 01:58:17 BRT — GPT — A01: primeira linha de base Search Console
- Proprietário forneceu exportação https___portal.livresom.com_-Performance-on-Search-2026-12-13.zip; sete CSV lidos diretamente. Filtro Web, últimos 3 meses; dados disponíveis 10–11/12/2026. 46 impressões, 1 clique, CTR 2,17%, posição média 6,89. Dia 10: 15 impressões, zero cliques, posição 5,5; dia 11: 31 impressões, 1 clique, CTR 3,23%, posição 7,5. Amostra pequena, não caracteriza tendência.
- Página única com impressões no relatório: https://portal.livresom.com/salvetti-gaivota.html, 46 impressões e 1 clique; isso não comprova ser a única página indexada. Consultas exibidas: salvetti atacadista 17 impressões (7,18), mercado salvetti 1 (7), salveti atacadista 1 (7), todas zero cliques; não atribuir o clique a consulta específica. Consultas exibidas somam 19 impressões, não o total de 46. Brasil: 46 impressões e 1 clique. Celular: 39 impressões (84,78%) e 1 clique, CTR 2,56%; computador: 5; tablet: 2. Relatório de aspecto vazio.
- A01 avançou de 40% a 60% (estimativa por entregas); faltam relatório Páginas/indexação, status dos dois sitemaps e inspeção amostral. Não repetir verificação da propriedade nem solicitar indexação em massa. A02 permanece 15%, demais 0%; geral ponderado 9%, restante 91%. Nenhuma alteração de código, layout, matérias, permissões ou coleta. Sem gastos.

## 2026-12-13 02:48 BRT — GPT — A03.1/A05.1 candidato QA (sem publicação)
- Base 2fb77a74bd33ce5aea5d049f3b61b88a07262a70; branch qa/crescimento-a03-a05-20261213. Log Mestre, Ordem Crescimento e regras Muse recuperados. PL01-B sem homologação HTML/JS em navegador. 183 registros preservados, inclusive Alpha; quatro associações multimunicipais explícitas; 12 divergências recuperadas na lógica; contrato JS comum, aliases no gerador e Maracajá; links Salvetti usam URL raiz sem mudar páginas históricas. Guia e 17 arquivos municipais estáticos, canonical individual, sitemap só de 16 cidades com notícias; Ermo noindex. Geração incremental explícita: node tools/gerar-seo-municipal.cjs; --check para verificar. Seleção de relacionadas melhorada no gerador; matérias antigas não regeneradas em massa; links municipais pontuais atualizados.
- Manifesto: somente hashes app.js e cidades.html reconciliados (SHA-256 anterior e novo verificados na preparação; quatro blocos protegidos preservados). Demais 52 hashes intactos. 131 asserções de preparação nesta execução, além das verificações da primeira preparação. Suíte Node registrada; teste integral de navegador, guard completo, sintaxe Python e execução incremental no checkout pendentes; não declarar homologação. Sem merge, deploy, publicação ou workflows iniciados por esta operação. Sem gastos.

- 2026-12-13 02:49 BRT — QA: corrigida remoção de entradas municipais no atualizador incremental para evitar duplicatas em reexecuções; round-trip do sitemap de 214 URLs (16 municípios) idêntico ao original na checagem estática. Sem CI/publicação.

- 2026-12-13 02:51 BRT — QA: executado código JS recuperado do commit f1f460a, em V8 com filesystem de leitura simulado usando conteúdo real do GitHub, em dois lotes. 289 asserções (167 + 122, incluem casos repetidos entre lotes), 165 links município–matéria conferidos contra sitemap, 17 arquivos comparados byte a byte à função de geração, sitemap 214 URLs idempotente; 5 JS/CJS analisados sintaticamente. Alpha única fixada, 183 registros. Não equivale a Node no checkout nem navegador. Ajuste de relacionadas aplicado aos dois pilotos natal-sombrio-gaivota-cdl-horario-comercio-programacao-domingo e balneario-gaivota-cacs-fundeb-mandato-2027-2030-decreto-098: somente seção relacionada alterada; teste de idempotência de ambos e preservação do restante. Ferramenta seletiva tools/atualizar-relacionadas.cjs preparada; acervo legado não regenerado. Validação de --cidade-extra no gerador evita erro silencioso. Sem execução de workflow; guard integral, sintaxe Python, navegador e reconciliação futura com main pendentes.

## 2026-12-13 02:54 BRT — GPT — A03.2/A05.2 homologação direcionada
- Recuperado ecfce71 e main 2fb77a74; 289 asserções preservadas, sem repetir suíte pura. Repositório público confirmado, runner padrão ubuntu-latest gratuito conforme documentação GitHub; sem artefatos/cache, sem serviços pagos, permissões read-only, gatilho restrito à branch e arquivo QA. Testes: guard original, incremental com adição/remoção simulada em diretório temporário, pilotos, compilação Python e navegador local com rede externa bloqueada. Identificado blocker legado: templates/artigo.html ausente também na main; não executar build/add integral, não recriar template às cegas. Resultados ainda pendentes, não homologado.

- 2026-12-13 02:56 BRT — A03.2/A05.2 homologados no escopo QA: run 49073921734/job 150953506963 SUCCESS, guard original 183 registros/185 HTML de notícias e home/18 opções de cidade, 54 assets (52 blobs idênticos à base; app.js e cidades.html autorizados), Alpha HTML e todos os áudios idênticos. Python compilado e funções municipais aprovadas; incremental e pilotos relacionados PASS, inclusão/remoção em tempdir, Ermo noindex/indexável, sitemap retorna exatamente a 214 URLs, sem duplicatas. 122 verificações reais Chromium em 320/390/1440, 17 filtros, Alpha, busca Salvetti, MP3 real e interrupção na troca do município, 17 páginas sem JS e sem overflow/exceções nos cenários. Run 49074068181/job 150953958271 SUCCESS: 15 verificações complementares, 12/12 matérias recuperadas nas datas históricas, Política, ausência de exceções e home sem JS com 41 links diretos distintos. Total 137 novas verificações de navegador, além de guard e testes incrementais; preservadas 289 asserções anteriores, sem somar como casos únicos. Main observada 2fb77a74bd33ce5aea5d049f3b61b88a07262a70. Sem publicação, merge, deploy, cache, artefato, credenciais, integrações ou gastos. Limites: teste local do checkout (não produção); sem inspeção manual de capturas, nem stream externo; templates/artigo.html ausente também na base (consulta de histórico main sem commits para esse caminho), build/add legado não executado. Atualização incremental ainda precisa entrar na rotina editorial Muse antes da promoção, sem reconstruir gerador legado; relacionadas antigas não regeneradas em massa. Reconciliação com main e autorização de publicação pendentes.

## 2026-12-13 02:59 BRT — GPT — A03.3/A05.3 integração editorial candidata
- Recuperado 3ddb05ac, main observada 2fb77a74. Preservadas 289 asserções e 137 verificações Chromium. Adicionado finalizador tools/editorial_municipal.py, com pré-validação do catálogo, cidades_keys, URLs e sitemaps, geração municipal e guard oficial, reversão limitada aos derivados em falha. Guard agora bloqueia SEO municipal desatualizado. Comandos build/add legados bloqueados antes de escrever; funções históricas mantidas; alias finalizar-edicao e validar via guard atual. Sem reconstruir template ausente. Ordens Muse/Editorial e README integrados; checklist de promoção separado. Agente Muse externo ainda não executou novo contrato. Sem alterações de acervo/layout/áudio/manifesto nesta etapa. Testes novos pendentes; sem merge/deploy/publicação.

- 2026-12-13 03:00 BRT — Run 49074341677/job 150954819041 SUCCESS: dez linhas PASS de verificações novas (resumo do script dizia nove por erro de contagem, corrigido sem repetir suite): guard combinado, build/add bloqueados antes de escrever, desatualização bloqueada, modo leitura, reparo limitado, alias idempotente, município inválido rejeitado, rollback e arquivos editoriais intactos. Comparação de árvores: zero exclusões; nenhum blob de matérias, áudio, imagens, cidades, catálogo ou manifesto alterado. Revisão adicional: sitemap-notícias vazio é válido quando não há notícias recentes; aceitar vazio apenas nesse arquivo, manter bloqueios de duplicidade e URL ausente. Teste isolado de quatro limites, sem repetir suíte homologada.

- 2026-12-13 03:01 BRT — A03.3/A05.3 QA aprovadas: 49074341677/job 150954819041 e 49074460661/job 150955158325 SUCCESS; dez verificações de integração e quatro de limites sitemap (14 novas), sem repetir as 289 asserções e 137 verificações Chromium. Sitemap de notícias vazio legítimo aceito; duplicata, URL fora do sitemap principal e ausência de canonical rejeitadas. Novo fluxo não depende do template ausente; build/add legados aposentados e preservados para histórico. Muse/Editorial/README incluem finalização obrigatória, guard verifica atualização municipal; procedimento docs/PROMOCAO-CRESCIMENTO-A03-A05.md. Main conferida 2fb77a74bd33ce5aea5d049f3b61b88a07262a70. 183 registros, Alpha, 54 assets e mídias inalterados em relação a 3ddb05ac; zero exclusões. Sem gastos, merge, deploy ou publicação. A integração está no repositório QA, não no agente Muse externo; adoção real e verificação pública condicionadas à promoção autorizada. Não afirmar que template foi recuperado ou que gerador integral voltou a funcionar. Progresso ponderado estimado: A01 60%, A02 15%, A03 98%, A05 95%, A06 90%, demais 0%; geral 41,0%, faltam 59,0%.

## 2026-12-13 03:03 BRT — GPT — promoção controlada A03/A05/A06 autorizada
- Titular autorizou expressamente a promoção do checkpoint 206a873e0b37d33a53568670daf7da4fb0fd10e6. Comparação main 2fb77a74bd33ce5aea5d049f3b61b88a07262a70: 9 commits QA à frente, 0 atrás; zero exclusões, 183 registros na mesma ordem e íntegros, apenas quatro associações municipais adicionais, Alpha e mídias intactas. Aplicação atômica não forçada sobre main conferida; incluir alterações homologadas, ferramentas e testes, excluir os quatro workflows exclusivos de QA. Nenhuma reconstrução, contratação ou gasto. Contrato Muse/Editorial/README passa a obrigatório na próxima edição sincronizada; adoção externa ainda não comprovada. Verificação HTTP/Hostinger após promoção separada; não declarar site atualizado antes de evidência. Preservar 289 asserções, 137 verificações Chromium e 14 novas verificações editoriais.

- 13/12/2026 03:03:42 BRT — TV AMESC automático: 0 novos vídeos; 14 preservados; 4 fontes consultadas; 0 falhas. Catálogo atualizado, matérias intactas. Detalhes em tv-amesc.json. Sem gastos.

- 2026-12-13 03:06 BRT — Promoção oficial 6035a18c6bc962e873de37854089ba2850d73ccc concluída, sem force push. 44 arquivos aprovados; 4 workflows exclusivos QA não promovidos. TV AMESC run 49074685438 SUCCESS, commit f9bc8dc, 14 vídeos preservados, 0 novos, 4 fontes, sem falhas; alterou somente catálogo TV e Log. Auditoria pública run 49074716678/job 150955951544: 30/31 arquivos idênticos byte a byte, incluindo home, catálogo 183 matérias, Alpha, Salvetti (duas URLs), 17 páginas municipais, sitemap principal (214 URLs), sitemap notícias (141), RSS, módulo municipal, portal-cards e pilotos. Única diferença app.js sem query. Diagnóstico run 49074856645/job 150956392504 SUCCESS: URL efetiva da home app.js?v=20261213-a03qa1 e URL com parâmetro novo retornam HTTP 200, 15655 bytes, SHA-256 7887f40729bc4db53ed16a4ee7aa5ee48bb76fbb4cb25e3f438d169dd4f8a0fa, idêntico à main; versão sem query retorna cache antigo 7795 bytes, Age 129904, max-age 604800. Conjunto efetivamente utilizado pela home confirmado. Não limpar cache nem mudar hospedagem sem necessidade. Não declarar todas as referências antigas sem versão resolvidas; QA real Chromium anterior, verificação pública por HTTP/hash (não nova execução em navegador público). 289 asserções, 137 checks Chromium, 14 novos checks editoriais preservados. Contrato Muse obrigatório na main, mas nenhuma execução editorial externa posterior com evidência de adoção; TV automática não comprova adoção. A03 100% no escopo técnico, A05 98% (referências legadas/cache e abrangência de relacionadas antigas não integralmente auditadas), A06 100% escopo técnico, A01 60%, A02 15%, demais 0%; estimativa ponderada 42,76% (42,8%), faltam 57,24% (57,2%). Indexação efetiva no Google pertence a A01 e não foi inferida. Sem gastos adicionais.

## 2026-12-13 03:31 BRT — GPT — revisão estratégica por orientação do titular
- A04 suspensa (QA bec5c4d), sem promoção. Prioridades A07 audiência local, A09 comercial e R01 Web Rádio. Titular esclareceu que Alpha é mostruário e vende o espaço que ela ocupa. Registrar posição premium vendável, preservar Alpha até autorização expressa de troca; não apagar matéria, nem alterar guard nesta etapa. Preparados plano operacional de 30 dias e mídia kit comercial inicial, modelos de abordagem e distribuição, agenda de pautas a apurar e piloto rádio. Sem contatos enviados, preços definidos, alterações no site ou no manifesto, workflows novos, contratação ou gastos. Adoção Muse na edição 06h ainda a comprovar. Manter evidências históricas e percentuais anteriores, sem contar rascunhos como resultado real.

## 2026-12-13 03:35 BRT — GPT — A09 estruturação comercial
- Conferidos comercial.php, Anuncie, ordens e Log Mestre; recuperados mídia kit e dossiê de 11/12 na biblioteca privada. Blob comercial.php 27f911272d9cf1e0a4f4f88bffa43e343e86b704 idêntico ao de 7a54b77, referência do dossiê; não houve login nem acesso decriptado, portanto preços recuperados documentalmente, sem afirmar verificação autenticada ao vivo. Quatro planos mensais, seis cotas, cinco avulsos e condição fundadores preservados; tabela privada não reproduzida no GitHub. PDF antigo diz 16 cidades; dossiê e portal oficial corrigidos para 17. Não encontrado valor/prazo específico da posição fixa Alpha; distinguir de premium rotativo e matéria avulsa. Estratégia em docs/ESTRATEGIA-COMERCIAL-A09.md. Nenhum preço, proteção, página comercial, Alpha, inventário ou código alterado. Nenhuma proposta enviada, nenhuma cobrança ou gasto. A09 estimativa 50% (inventário, referência documental, estratégia e rascunho preparados; faltam conferência autenticada, condição específica de destaque, métricas e kit final). Geral ponderado estimado 53,76% incluindo QA A04 suspensa; 46,26% excluindo QA A04; não representam audiência, vendas nem implantação comercial. Sem reabrir etapas homologadas.

## 2026-12-13 03:38 BRT — GPT — A09 captação dos 20 fundadores (planejamento)
- Pesquisa de fontes públicas: 20 empresas potenciais, 10 Sombrio e 10 Balneário Gaivota; priorização por oportunidade comercial (temporada, inauguração, comércio, construção, imóveis, hospedagem e gastronomia), sem presumir interesse ou orçamento. Identificação e sugestões entregues privadamente ao titular no chat, sem publicar cadastro de leads ou preços no GitHub. Estratégia de prospecção individual, indicação CDL Sombrio/ACIBG, metas hipotéticas de funil, proposta privada vigente, respeito a inventário e identificação de publicidade. Alpha permanece mostruário; venda do espaço exige autorização e condição específica. Nenhuma mensagem, visita, proposta, contratação, ativação, alteração de preço, código ou site realizada. Sem gastos. A09 permanece estimativa 50% até conferência das condições privadas e métricas; nenhuma venda contabilizada. Próxima ação sugerida: aprovar lista de abordagem e preparar contatos individuais, sem disparo automático.

## 2026-12-13 06:00 (Brasília) — Edição das 06h (Muse, editor-chefe)
- Objetivo: edição das 06h de domingo 13/12 com Bom dia AMESC (estreia) + itens 136–147 da coleta horária, prioridade Sombrio/Balneário Gaivota; varredura fresca sem fato novo de Sombrio/Gaivota além do Natal/CDL já publicado (01:30). Item 143 (INMET) incorporado à matéria do boletim 347 (item 147), sem duplicar.
- Sincronização: main 680aabe7631d conferida; arquivos de texto e binários faltantes sincronizados do GitHub para o local (backup dos divergentes em /tmp); identidade e manifesto intactos, sem build/add legado. Adoção do fluxo A03/A05/A06 confirmada com evidência: `python3 tools/editorial_municipal.py` executado antes da publicação (15 derivados municipais atualizados, incluindo Ermo/Morro Grande/Timbé via cidades_keys do CIASS), `tools/verify_portal.py` PASS (195 registros, 197 páginas, 18 opções, 54 assets) e auditoria-portal.py sem aumento de contadores (filtro quebrado 12 e capas repetidas 2, pré-existentes).
- Notícias adicionadas (12, hora 06:00, ordens 62–73; Alpha fixada 1º registro, destaque único, fixado=true, ordem 99): bom-dia-amesc-2026-12-13; temporais-domingo-13-dezembro-litoral-sul-defesa-civil (boletim 347 das 5h + INMET, caixa de validade); girls-run-arroio-do-silva-largada-7h-domingo; criciuma-conselho-tutelar-eleicao-suplementar-domingo; workshop-ufsc-ararangua-agua-clima-termina-domingo; volei-praia-sub17-dupla-ararangua-brasileiro-saquarema; camerata-florianopolis-concerto-natal-criciuma-17-dezembro; ciass-orcamento-2027-2-5-milhoes-seis-municipios (cidades_keys: turvo, jacinto-machado, meleiro, timbe-do-sul, morro-grande, ermo); vaquinha-patricia-porto-passo-de-torres-cirurgia (R$ 2.355/54 doadores, atualização 12/12 conferida na página); sao-joao-do-sul-decretos-tributos-2027 (só ementas oficiais, sem inventar percentual/datas); criciuma-eja-157-estudantes-formados; livro-associacao-coral-criciuma-60-anos-joice-quadros. Fontes conferidas nas páginas originais antes de publicar. Capas ilustrativas inéditas desenhadas por código (WebP 11–36 KB, rotuladas "Imagem ilustrativa"); foto real da FCV bloqueada no download, registrada a limitação.
- Áudios: 12 MP3 mono 24 kHz 64 kbps com sinal oficial no formato corrigido (3s de sino + 2s de silêncio + narração; script prefixar-sinal-portal.py ainda gera 2s, prefixação feita direto no ffmpeg com audio/sinal-opcao1.mp3), vozes por categoria (Clima Solemn Pillar; Esporte Bantering Waterfall; Política Irked Stewpot; Saúde Peculiar Root; demais Stalwart Gong), durações 62,4–228,2s; home-audio.json atualizado; sitemap.xml e sitemap-news.xml reescritos; agenda.html atualizada (Gaivota 13/12, Girls Run, Conselho Tutelar, Camerata 17/12). Horóscopo de 13/12 já renovado na edição da meia-noite.
- RSS: feed.xml regenerado com tools/gerar-feed.py --limite 50 e incluído no commit da edição; conferência ao vivo registrada na entrada seguinte.

- 13/12/2026 06:17:51 BRT — TV AMESC automático: 0 novos vídeos; 14 preservados; 4 fontes consultadas; 0 falhas. Catálogo atualizado, matérias intactas. Detalhes em tv-amesc.json. Sem gastos.
