# Portal LivreSom — referência oficial de trabalho

A base única da capa e do feed está na `main` oficial recém-sincronizada. Compare com [portal.livresom.com](https://portal.livresom.com/) e siga a [Regra 02](../LOG-REGRAS-PORTAL.md#regra-02--feed-congelado-edições-continuam). Não use este documento como um retrato para reconstruir o site.

## 1. Ambiente oficial e regras
- Portal: https://portal.livresom.com/
- Repositório: https://github.com/pixmcp-cloud/portal-livresom — branch main.
- Hostinger sincronizada pelo fluxo existente; não criar outro site ou repositório.
- Agentes: ChatGPT/Commander para infraestrutura; Muse (Miss Minutes) para produção editorial e narrações, nos limites da Ordem Mestre.
- Consultar primeiro [Ordem Mestre](../ORDEM-MESTRE-MUSE.md), [Log Mestre](../LOG-MESTRE-PORTAL.md), [contrato de áudio](MUSE-AUDIO.md) e [README](../README.md).
- Sincronizar main antes de editar; preservar mudanças concorrentes. Não usar force push, não reconstruir o portal, não remover conteúdo publicado, não contratar serviços sem autorização.
- Trabalhar em cópia isolada; validar diff, rodar python tools/verify_portal.py; para mudanças estruturais autorizadas, python tools/test_guard.py e testes direcionados. Atualizar manifesto de proteção apenas por mudança autorizada. Publicar seletivamente e verificar a versão pública; registrar evidência e limitações no Log Mestre, com data/hora de Brasília.

## 2. Inventário atual
Consulte os catálogos e execute os verificadores na `main`; contagens não ficam fixadas neste documento.

## 3. Identidade, menu e home
A estrutura de referência é [index.html na main](https://github.com/pixmcp-cloud/portal-livresom/blob/main/index.html) com os CSS e JS que ela usa. Não use prévias, listas de menu, cópias de arquivos ou checkpoints anteriores como modelo.

## 4. Publicação jornalística e áudio
- Cada notícia: registro em noticias.json, página individual noticias/<slug>.html, metadados SEO e Open Graph, fonte, créditos, imagem autorizada, WhatsApp para URL individual, sitemaps coerentes. Não inventar dados, fontes ou imagens documentais.
- Para o player individual, siga o [padrão oficial do Log de Regras](../LOG-REGRAS-PORTAL.md#padrão-oficial--player-nas-páginas-das-notícias), sem migração de acervo ou alteração dos botões da capa.
- Muse produz os MP3 profissionais; não utilizar Kokoro/Qwen para o portal (testes abortados por decisão do titular). Não gerar voz nova por iniciativa da infraestrutura. Sem MP3 válido, manter leitor nativo; depende do dispositivo.
- Meta portal:audio com caminho local /audios/<slug>.mp3; para revisão, preferir caminho versionado conforme contrato. MP3 até 20 MiB, conferir decodificação e duração real, recomendação mono 24/44,1 kHz e 48–96 kbps.
- Atualizar home-audio.json a cada inclusão **ou substituição de MP3**, usando python tools/build_home_audio.py com ffprobe ou medição equivalente. Nunca copiar duração de outro áudio. Publicar texto, arquivo e metadados coerentes. Nenhuma reprodução automática.
- Locutores por editoria: respeitar as atribuições do titular. Registros explícitos no Log Mestre: Horóscopo = Homespun Basket; Trânsito = Dynamic Sparkler. Para outras editorias, consultar mapa editorial autorizado do Muse; não inventar nomes ou substituir vozes. O Log registra mapa de vozes mantido localmente pelo Muse, não se presume que esteja versionado no repositório.

### Conferência de duração (somente leitura)
Conferência somente leitura: 63 entradas medidas/tentadas, 45 divergências acima de 0,5 s ou falhas de medição. A reprodução usa a duração real depois do carregamento; antes disso o cartão pode exibir duração antiga. Muse deve atualizar o catálogo a cada renarração. Não corrigido nesta ordem exclusivamente documental.
- agricultura-sombrio-5-mil-horas: catálogo 49.944 s; arquivo 51.624 s.
- arroio-silva-reveillon-jonas-thiago: catálogo 27.456 s; arquivo 26.184 s.
- arvore-croche-passo-torres: catálogo 24.984 s; arquivo 22.608 s.
- bom-pastor-ararangua-reabre: catálogo 34.008 s; arquivo 33.024 s.
- br-101-interdicao-parcial-criciuma-11-a-13-dezembro: catálogo 88.248 s; arquivo 86.784 s.
- camara-ararangua-aprova-contas-2025-refis-social-2027: catálogo 101.568 s; arquivo 106.104 s.
- camara-criciuma-sessao-solene-titulos-honorificos: catálogo 106.056 s; arquivo 110.544 s.
- camara-sombrio-donisete-lanca-candidatura-presidencia-joelmo: catálogo 75.864 s; arquivo 78.336 s.
- criciuma-campea-inedito-catarinense-feminino: catálogo 92.544 s; arquivo 97.824 s.
- criciuma-perde-acesso-serie-a: catálogo 70.584 s; arquivo 71.496 s.
- fecomercio-rs-desaceleracao-2027: catálogo 49.008 s; arquivo 49.608 s.
- festa-do-peixe-gaivota-esclarecimento: catálogo 46.536 s; arquivo 44.256 s.
- festa-familia-cras-ararangua: catálogo 44.784 s; arquivo 42.264 s.
- fiscalizacao-320-kg-alimentos-torres: catálogo 41.184 s; arquivo 38.736 s.
- furto-energia-gaivota: catálogo 24.816 s; arquivo 24.168 s.
- gaivota-31-anos-tres-dias-festa: catálogo 35.376 s; arquivo 34.104 s.
- jovem-afogado-jazida-ararangua: catálogo 44.208 s; arquivo 41.184 s.
- jovem-detido-criciuma: catálogo 36.648 s; arquivo 35.856 s.
- licitacao-rodovia-acesso-ii-sombrio-gaivota: catálogo 54.936 s; arquivo 53.568 s.
- mapeamento-riscos-sul: catálogo 39.048 s; arquivo 37.944 s.
- meleiro-recebe-nova-ambulancia-saude: catálogo 101.784 s; arquivo 99.864 s.
- mpf-pedagio-br101-transparencia: catálogo 57.168 s; arquivo 58.128 s.
- natal-da-gente-criciuma: catálogo 32.016 s; arquivo 31.368 s.
- novos-caminhos-60-jovens: catálogo 35.304 s; arquivo 34.416 s.
- operacao-verao-br101-9-milhoes: catálogo 52.944 s; arquivo 54.768 s.
- papai-noel-afastado-shopping-ararangua: catálogo 40.968 s; arquivo 39.384 s.
- papai-noel-nos-bairros-leva-musica-e-magia-natalina-a-praia-paraiso-em-torres-ne: catálogo 43.296 s; arquivo 45.096 s.
- passo-torres-reveillon-industria-nacional: catálogo 21.624 s; arquivo 20.928 s.
- policial-penal-afastado-ararangua: catálogo 31.776 s; arquivo 29.736 s.
- praca-santa-luzia-criciuma: catálogo 49.128 s; arquivo 47.256 s.
- prefeitura-de-criciuma-remove-mais-de-9-4-toneladas-de-cabos-inativos-das-ruas: catálogo 59.016 s; arquivo 57.696 s.
- prf-apreende-80-kg-maconha-torres: catálogo 30.144 s; arquivo 28.248 s.
- proerd-certifica-228-estudantes-arroio-do-silva: catálogo 62.208 s; arquivo 57.408 s.
- proerd-passo-torres-251-alunos: catálogo 42.504 s; arquivo 38.664 s.
- reveillon-ararangua-dazaranha: catálogo 28.056 s; arquivo 30.936 s.
- reveillon-gaivota-tres-dias: catálogo 49.296 s; arquivo 47.304 s.
- rodovida-prf-sc: catálogo 55.416 s; arquivo 54.504 s.
- sabado-mais-comercio-ararangua: catálogo 45.528 s; arquivo 41.376 s.
- salvetti-gaivota: catálogo 101.088 s; arquivo 99.456 s.
- sc-maior-temperatura-primavera-37-graus-criciuma-36: catálogo 78.264 s; arquivo 74.928 s.
- temporal-sul-sc: catálogo 70.248 s; arquivo 68.856 s.
- torres-nova-pista-skate: catálogo 27.624 s; arquivo 29.664 s.
- trafico-januaria-sombrio: catálogo 21.288 s; arquivo 20.016 s.
- viva-o-natal-ararangua-sombrio-fim-de-semana: catálogo 104.256 s; arquivo 107.016 s.
- horoscopo/leao: catálogo 59 s; arquivo 59.544 s.

## 5. Horóscopo
- Página dedicada horoscopo.html, 12 signos, conteúdo de entretenimento, atualização diária. Manter data do título em DD/MM/AAAA (não usar mês/dia em inglês), marcadores HOROSCOPO-INICIO/FIM e scripts.
- horoscopo-audio.json: edition AAAA-MM-DD coerente com o título; signs com src /audios/horoscopo/AAAA-MM-DD/<signo>.mp3 e seconds real. Não usar gravações antigas na nova edição. Player por signo, pausa/retomada, somente um ativo; fallback nativo.
- Voz Homespun Basket, conforme registro do Muse. Correção da data em 2ec9372 para evitar cair indevidamente no fallback. Preservar os 12 MP3 da edição.

## 6. Tempo e monitoramento
- Central Tempo mobile-first: seletor municipal, previsão real MET Norway (modelo, não observação), métricas, 24 horas e sete dias, abas Radar/Satélite/Avisos. Demonstração separada do modo real.
- Fonte MET autorizada pelo titular; cache e limite de consultas conforme README. Não alterar API ou ativar serviços pagos.
- 12 clipes climáticos MP4 originais ilustrativos, com pausa e respeito à redução de movimento; não apresentar como observações.
- WeatherScope: cartão Radar ao vivo em tema claro, botão Expandir mapa e Fechar mapa, mesmo iframe durante ampliação; controles, camadas, timeline e identificação da fonte preservados. radar-expand.js/css v1, radar.js v4, tempo.html. Link externo para fonte mantido. Não atribuir previsão ou radar global ao radar local.
- Radar oficial INPE/Defesa Civil SC em seção expansível; CAPPI a 3 km, horários e alertas de desatualização, sem simular movimento quando quadros idênticos. Não confundir ausência de ecos com ausência de risco.
- Satélite GOES-19 NOAA/CIRA e avisos oficiais da Defesa Civil preservados. RSS não garante vigência de alertas. Dados externos dependem da disponibilidade do fornecedor.
- Cidades: cidades.html/cidades.json com 16 municípios, censos IBGE 2010/2022, estimativa 2026, indicadores e comparações. Atualizar somente com fontes oficiais e QA; não confundir estimativas com censo.

## 7. Comercial e privacidade
- Área Comercial privada, sem atalhos públicos, apresentação cifrada e acesso controlado conforme implementação homologada. Simulador de receita exclusivamente interno, separado da apresentação destinada a patrocinadores. Não registrar nem compartilhar links de acesso, tokens, chaves, senhas ou arquivos privados neste repositório público.
- Espaços publicitários preparados e ocultos; nenhuma ativação sem autorização. Não inventar métricas de audiência, nem confundir proposta comercial com venda realizada.
- Preservar o site principal livresom.com e a estrutura existente da hospedagem.

## 8. Validação e continuidade
O [Log Mestre](../LOG-MESTRE-PORTAL.md) conserva a história; não fornece versões alternativas de trabalho. Confira a edição, o layout e os controles ativos na `main` e no domínio oficial, sem habilitar novos recursos ou custos.

## Ampliação de cobertura — Maracajá (11/12/2026)
Maracajá integra os 15 municípios da AMESC; cobertura total: 17 municípios (AMESC + Criciúma e Torres), 18 opções no filtro contando Todas. Slug maracaja, código IBGE 4210407. Muse deve incluir a prefeitura, Câmara, comunidade e fontes locais na pesquisa diária, classificar cidade_key/data_city como maracaja quando pertinente, sem inventar matérias ou alterar as antigas. Cobertura comercial municipal disponível nas mesmas condições existentes, sem mudança de preços. Indicadores SIDRA oficiais de 2010, 2022 e estimativa 2026; radar e MET usam ponto municipal aproximado -28.8475, -49.4539. Não atribuir previsão a estação local. Preservar os demais municípios.
