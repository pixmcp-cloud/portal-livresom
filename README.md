# Portal LivreSom — base oficial reconciliada

O GitHub é a origem oficial de publicação. A versão homologada na Hostinger foi incorporada em 10/12/2026, preservando os 40 registros anteriores e recuperando Salvetti (41 registros, 43 elementos na home, 17 filtros por cidade).

## Regra permanente para Muse e demais agentes

Antes de editar, sincronizar com a branch main atual e conferir a versão publicada. Não reconstruir o portal a partir de uma base antiga. Preservar identidade, cabeçalho, rodapé, menu, CSS, logotipos, favicon, filtros, páginas e mídias existentes. Alterar somente notícias e metadados editoriais. Não apagar URLs antigas. A reportagem Salvetti tem fotos, vídeo e crédito ao jornalista Jorge Pimentel; manter os dois endereços.

Antes de publicar, executar `python tools/verify_portal.py` na raiz. Se falhar, bloquear publicação. Não alterar o manifesto para contornar a validação. Comparar o diff e testar desktop, celular e compartilhamento. Publicar apenas os arquivos necessários; preservar histórico e backups. Após publicação, validar o site e registrar o commit. O manifesto é referência mínima: notícias adicionadas posteriormente também devem permanecer preservadas.

Se houver um gerador ou automação fora deste repositório, incorporar esta versão a seus templates e executar o verificador sobre a saída antes de publicar. O script não intercepta publicações externas por si só.

## Checkpoint

Base anterior: ab578a8. Correções provenientes da restauração homologada V2, em 10/12/2026. Mantidos os registros anteriores sem alteração e as imagens já versionadas; adicionados arquivos oficiais e a reportagem recuperada. Sitemaps incluem a URL canônica Salvetti. Nenhum novo repositório ou reescrita de histórico.

## Aba Tempo — teste autorizado
Tempo abre /tempo.html. Preserve os quatro arquivos tempo.html, tempo.css, tempo.js e tempo-api.php; a verificacao protege seus hashes. Modo demonstracao sinalizado, 16 cidades, 10 animacoes, 24 horas e 7 dias simulados. A fonte real MET Norway esta preparada, mas desativada ate o titular ler e aceitar os termos em https://docs.api.met.no/doc/TermsOfService . A ativacao requer PORTAL_MET_ENABLED=1 no ambiente PHP e homologacao da consulta e cache. Nao habilite por iniciativa editorial. A pagina de teste tem noindex. O menu e as noticias existentes permanecem intactos.

## Log Mestre obrigatório
ChatGPT, Muse e demais agentes devem ler e atualizar [LOG-MESTRE-PORTAL.md](LOG-MESTRE-PORTAL.md) a cada ação, conforme seu procedimento permanente. Não apagar entradas anteriores. Incluir registro no mesmo PR/commit da mudança e acrescentar validação pública depois. Não armazenar credenciais. A obrigação é operacional e deve ser incorporada ao gerador externo do Muse.

## Conformidade da fonte meteorológica (10/12/2026)
MET Norway Locationforecast 2.0: uso comercial gratuito com atribuição CC BY 4.0, termos revisados em 05/11/2026. Cache por cidade de no mínimo 3 horas, respeitando Expires/Retry-After, If-Modified-Since, identificação do portal, HTTPS, cache privado e apenas uma consulta externa simultânea. Coordenadas municipais: kelvins/municipios-brasileiros, revisão 503e2f70. Modelo regional ECMWF (~9 km), não radar local. Testes: node tools/test_tempo_model.cjs; php tools/test_tempo_cache.php; python tools/test_guard.py. Não habilitar PORTAL_MET_ENABLED antes de o titular ler, compreender e aceitar os termos em https://docs.api.met.no/doc/TermsOfService.html . Depois do aceite, testar a fonte real, comparar com observações e validar cache; não prometer precisão pontual. Dados fictícios ficam somente em demonstração identificada.

## Ativação MET Norway — 10/12/2026
O titular aceitou expressamente os termos. Fonte habilitada por padrão; PORTAL_MET_ENABLED=0 é desligamento de emergência. Previsão real é o modo inicial; demonstração continua separada. Cache mínimo de três horas e intervalo global de dois segundos. Não alterar por iniciativa editorial. Não há cobrança pela API; resultados são previsões de modelo, não observações.

## Radar regional — INPE / Defesa Civil SC
Radar de Araranguá: coleção oficial CAPPI, licença CC BY 4.0, https://data.inpe.br/dados/radares-meteorologicos/ . A página Tempo carrega radar-api.php, radar.js e radar.css quando o radar entra na tela. O catálogo usa POST STAC com cache privado de cinco minutos, até 12 quadros das últimas duas horas e filtro fixo de fonte; as imagens são acessadas diretamente no INPE. Limites estaduais IBGE, simplificados. Não confundir ausência de eco com garantia de tempo seco; imagens antigas são sinalizadas. PORTAL_RADAR_ENABLED=0 é desligamento emergencial. Preservar arquivos e manifesto; não alterar por iniciativa editorial.

## Satélite e avisos oficiais
GOES-19 GeoColor NOAA/CIRA, setor sul da América do Sul, imagens originais com crédito e aviso de produto não operacional. Até 12 imagens, cache 10 min. Defesa Civil SC RSS público: apenas títulos, datas e links oficiais, cache 3 min; não classificar vigência sem dados oficiais. Não confundir falha com ausência de risco. central-api.php, central.js e central.css protegidos. PORTAL_CENTRAL_ENABLED=0 desliga fontes.

### Ajuste de produção
Consulta do catálogo NOAA pela Hostinger retornou 503; substituída pelo MP4 oficial rolante de 900×540, diretamente no navegador, controles nativos e carregamento sob demanda. Consulta HEAD verifica atualização do arquivo (não horário de observação); RSS independente permanece funcional. Não usar o endpoint sat legado, que retorna 410.

## Cidades — dados IBGE
Aba /cidades.html com 17 municípios, tabelas oficiais SIDRA 4714 (Censo, área e densidade 2022), 202 (Censo 2010), 6579 (última estimativa anual, 2026). Snapshot cidades.json versionado. Atualizar apenas em QA com python tools/fetch_cidades.py, validar fonte, ano, 17 IDs e diff, atualizar manifesto autorizado e Log Mestre. Não confundir estimativa com Censo nem atribuir área/densidade de 2022 a ano posterior.

## Edições diárias e diagramação editorial
A home abre na data corrente de America/Sao_Paulo, filtra manchete, cards, lateral e breaking pelo campo data de noticias.json (data editorial). À meia-noite troca automaticamente somente se o leitor estiver na edição atual; arquivo por data mantém todas as URLs. Muse: preservar app.js, editorial.css, controles ed-* e o manifesto. Não recolocar horóscopo ou previsão completa na home. Atualizar horoscopo.html somente dentro dos marcadores HOROSCOPO-INICIO/FIM, manter 12 signos e data real, não regenerar o layout. Atualizar noticias.json e páginas individuais juntas; não excluir registros nem inventar datas.

Vídeos e TV AMESC agora residem em /videos.html; preservar as duas seções e seus links. O LED permanece apenas na edição corrente se a data de atualização corresponder ao dia atual.

## Mapa de chuva complementar (WeatherScope)
Incorporação oficial https://weatherscope.com/embed autorizada gratuitamente para sites editoriais/comerciais, com badge visível. O mapa pode mostrar radar global e previsão; não atribuir os dados ao radar de Araranguá. Radar INPE original preservado em seção expansível, carregado sob demanda. Seletor municipal sincronizado pela interface postMessage documentada, sem chave nem localização pessoal. Não ocultar a marca do fornecedor.

## Vídeos ilustrativos das condições meteorológicas
12 clipes MP4 originais, gerados proceduralmente por tools/generate_weather_clips.py (Pillow, NumPy, ffmpeg), sem áudio. weather-clips.js alterna somente o clipe correspondente ao estado real do modelo ou demonstração. Não representam observações, radar ou gravação real; rótulo visível e fallback SVG. Carregamento sob demanda, pausa manual, respeito à redução de movimento. Preservar arquivos e hashes. Vídeo NOAA mantém proporção nativa.

## Diagramação Tempo (mobile-first)
Previsão, métricas, link Defesa Civil, 24 horas e sete dias antes do monitoramento. Radar, GOES-19 e avisos em abas acessíveis com links diretos; demonstrações recolhidas (12 estados), retorno explícito ao modo real. Não alterar identidade, fontes, avisos nem os clipes.

## Leitura acessível
Cada nova página jornalística deve manter /leitor-noticias.css e /leitor-noticias.js. O leitor usa Web Speech API do navegador, prioriza voz pt-BR, sem API comercial. O texto do título e corpo é narrado em trechos, sem anúncios ou matérias relacionadas. Pausa repete o trecho ao continuar. Disponibilidade da voz depende do dispositivo; não alterar os textos ou links de compartilhamento.

## Home editorial compacta
Preservar home-desk.css, identidade e marcadores GERADOR. Resumos compactados apenas na apresentação, links Ler/Ouvir para páginas completas. Arquivo com rótulo de data e aviso em manchete histórica; sem notícias antigas inseridas automaticamente. Espaços data-ad-slot permanecem ocultos até contratação e implantação do sistema comercial. Não ativar anúncios sem autorização.

## Narração editorial do Muse
Siga [o contrato de publicação de áudio](docs/MUSE-AUDIO.md). Cada matéria pode declarar um MP3 próprio por meta portal:audio; o player prioriza essa narração e mantém a voz nativa como alternativa, sem buscar arquivos quando a declaração não existe. Não remover os assets compartilhados nem gerar narrações pelo portal.


## Ordem Mestre Editorial do Muse
Antes de qualquer atualização jornalística, consulte integralmente a [Ordem Mestre Editorial do Portal LivreSom](ORDEM-MESTRE-MUSE.md). Sincronize a branch main e siga também o [Log Mestre](LOG-MESTRE-PORTAL.md) e o [contrato de publicação de áudio](docs/MUSE-AUDIO.md).

## Editoria Política
Primeira categoria jornalística após Início; cobertura estadual, federal e regional, categoria_key politica. Seguir o adendo em [ORDEM-MESTRE-MUSE.md](ORDEM-MESTRE-MUSE.md). Acesso direto: /?categoria=politica. Preservar filtro diário e municipal.

## Áudio direto nos cartões da home
Preservar home-audio.js, home-desk.css e o catálogo home-audio.json. Após publicar novas narrações, atualizar o catálogo com python tools/build_home_audio.py (ffprobe) ou durações efetivamente verificadas dos MP3, conforme docs/MUSE-AUDIO.md. Não inventar duração. Se o catálogo ainda não contiver uma matéria, o botão consulta seu metadado ao tocar; se não houver MP3 válido, abre o leitor individual. Apenas uma narração toca por vez.

## Menu e locutores por editoria
Preservar os assets /portal-nav.css?v=1 e /portal-nav.js?v=3 nas páginas com navegação superior. As 11 abas mantêm seus destinos; no celular, Início, POLÍTICA e Tempo aparecem com Mais para abrir o conjunto completo. O titular escolheu locutores distintos por editoria (Política, Esporte e demais seções). Muse deve usar a voz designada pelo titular para cada seção e conservar a identidade de cada locutor; não substituir ou inventar atribuições. Para Horóscopo, preservar os 12 cartões, os marcadores HOROSCOPO-INICIO/FIM e os scripts do player. Atualizar horoscopo-audio.json com edition igual à data DD/MM/AAAA do título convertida para AAAA-MM-DD e signs contendo as chaves aries, touro, gemeos, cancer, leao, virgem, libra, escorpiao, sagitario, capricornio, aquario, peixes. Cada entrada tem src /audios/horoscopo/AAAA-MM-DD/signo.mp3 e seconds da duração medida; incluir somente MP3 reais do signo e data corretos. Sem entrada válida, leitura nativa do aparelho; nunca tocar gravação de edição anterior. Publicar texto, manifesto e áudios coerentes, sem alterar scripts protegidos. Sem gastos.

## Referência consolidada — 11/12/2026
Consultar [Estado oficial do Portal LivreSom](docs/ESTADO-OFICIAL-PORTAL.md) antes de intervir. Preservar o menu com nuvem e raio, radar ampliável, player aprovado e locutores por editoria. O catálogo de áudio deve acompanhar toda renarração, inclusive substituição do mesmo MP3. A data do horóscopo deve ser DD/MM/AAAA. Não alterar funcionalidades sem autorização.

## Ampliação de cobertura — Maracajá (11/12/2026)
Maracajá integra os 15 municípios da AMESC; cobertura total: 17 municípios (AMESC + Criciúma e Torres), 18 opções no filtro contando Todas. Slug maracaja, código IBGE 4210407. Muse deve incluir a prefeitura, Câmara, comunidade e fontes locais na pesquisa diária, classificar cidade_key/data_city como maracaja quando pertinente, sem inventar matérias ou alterar as antigas. Cobertura comercial municipal disponível nas mesmas condições existentes, sem mudança de preços. Indicadores SIDRA oficiais de 2010, 2022 e estimativa 2026; radar e MET usam ponto municipal aproximado -28.8475, -49.4539. Não atribuir previsão a estação local. Preservar os demais municípios.


## Fluxo editorial incremental — oficial

### Finalização municipal obrigatória (A03.3/A05.3)

Depois de criar as páginas individuais, atualizar noticias.json, metadados, RSS/áudio conforme contratos existentes e os dois sitemaps editoriais, antes de conferir o diff:

```bash
python3 tools/editorial_municipal.py
```

Este comando atualiza somente os 17 arquivos de `cidades/` e as entradas municipais de `sitemap.xml`, executa o guard oficial e restaura esses derivados se a validação falhar. `python3 tools/editorial_municipal.py --check` é somente leitura; o guard `python3 tools/verify_portal.py` também bloqueia arquivos municipais desatualizados. Usar Python 3 e Node.js já disponíveis no ambiente; se faltarem, interromper e registrar, sem contratar serviços. Não executar `gerar-portal.py build` ou `add`: comandos legados bloqueados antes de qualquer escrita, pois o template não existe e o build integral ameaçaria o layout. Alias local: `python3 gerar-portal.py finalizar-edicao`.

Para pauta envolvendo mais de um município, manter um único slug e URL, cidade principal e `cidades_keys` como lista de chaves oficiais distintas de cidades.json, com evidência editorial. Não deduzir município por ocorrência no texto. Notícias regionais sem relação municipal comprovada não recebem associação artificial. Nunca duplicar matérias, alterar a Alpha fixada nem regenerar páginas antigas em massa. Relacionadas podem ser atualizadas seletivamente com `node tools/atualizar-relacionadas.cjs SLUG` e `--check`, somente quando pertinente. O gerador municipal não toca RSS, imagens, áudio, home ou artigos. Se houver mudanças de main durante a edição, sincronizar e repetir apenas a finalização sobre a base atual; incluir derivados e Log Mestre no mesmo conjunto editorial autorizado. Contrato editorial promovido por autorização do titular em 13/12/2026; obrigatório na próxima edição sincronizada com a main. A adoção efetiva pelo agente externo deve ser registrada no Log Mestre; este procedimento não aciona o agente nem publica por si só.


### A04 — catálogo leve de apresentação (QA)
O finalizador editorial existente também atualiza `noticias-feed.json`, derivado de `noticias.json` com todos os campos preservados exceto `corpo` (texto integral continua no acervo e nas páginas individuais). Não editar o derivado manualmente. O guard bloqueia divergência. Incluir esse arquivo no mesmo conjunto de publicação editorial após a futura promoção autorizada. A home, busca, selos e guia municipal compartilham a consulta por até 60 segundos; a atualização editorial normal continua, com fallback para o catálogo completo em caso de erro. Não modificar arquivos originais nem reescrever imagens ou matérias. Esta regra só entra em produção após autorização.
