# ORDEM MESTRE DE CRESCIMENTO — PORTAL LIVRESOM 2027
Instituída em 13/12/2026 01:53:49 BRT. Início imediato; horizonte inicial de 30 dias e continuidade em 2027.
Base documental: auditoria estrutural do checkpoint 4dff967; main conferida 4dff967b48f2b23331d70a934f095fa103698978. Portal https://portal.livresom.com/. Orçamento adicional R$ 0. Esta ordem complementa, não substitui, ORDEM-MESTRE-MUSE.md.

## Regras invioláveis
- GitHub main é fonte oficial. Ler Log Mestre, Ordem Muse e esta ordem antes de agir; sincronizar novamente antes de publicar. Isolar código em QA; não fazer force push, reverter commits da Muse, reconstruir etapas homologadas ou atualizar manifesto para ocultar falhas.
- Preservar identidade, logo, cabeçalho, tipografia, paleta, cards, responsividade, navegação, matéria Alpha fixada, banner Web Rádio premium/Instagram, rádio e áudio mutuamente exclusivos, TV AMESC, área comercial privada, segurança, acervo, créditos, URLs, RSS, PWA e fluxo editorial. Os 54 assets atuais são a referência mínima; proteção acompanha manifesto vigente.
- Esta autorização abrange a documentação e a verificação inicial A01/A02; alterações estruturais subsequentes exigem autorização específica. Não ativar rastreamento sem política de privacidade adequada e revisão de consentimento/LGPD. Não contratar serviços, consumir créditos pagos, ativar publicidade ou alterar permissões sem autorização. Nunca registrar senhas, tokens, cookies, e-mails privados ou identificadores de sessões.
- Muse mantém autonomia editorial dentro de sua ordem: consultar 17 municípios, priorizar Sombrio e Balneário Gaivota; meta indicativa conjunta de 40–50% das pautas quando houver fatos relevantes, sem preencher cotas artificialmente. Separar conteúdo comercial do jornalismo e identificar vínculos de interesse com transparência. Não modificar textos, fontes, datas ou imagens já publicados sem justificativa editorial e autorização.
- Cada etapa: evidência inicial, intervenção mínima, teste de regressão, comparação de diffs, checkpoint, validação pública e registro BRT no Log Mestre. Percentuais são estimativas por critérios de entrega, não métricas de tráfego. Não repetir etapas concluídas salvo falha comprovada. Não chamar resultado de homologado sem evidência.

## Linha de base
Auditoria de 4dff967: 183 matérias, 198 URLs no sitemap, 141 no sitemap de notícias, 50 itens RSS, 54 assets protegidos; 30 matérias de Sombrio/Gaivota (16,4%), 82 de Criciúma/Torres (44,8%); 12 divergências identificadas de código municipal; 181 imagens distintas, 92 acima de 120 KiB, 38 acima de 300 KiB; catálogo notícias 420.315 bytes, 133 matérias com largura cadastrada >=1200 px. Dados de repositório não equivalem a métricas reais de navegação. Core Web Vitals, PageSpeed e painel administrativo ainda não medidos.

## Etapas, dependências e critérios de aceite
| ID | Escopo | Aceite | Estado inicial / peso |
|---|---|---|---|
| A01 | Search Console e indexação | Confirmar propriedade existente, dois sitemaps e status; exportar páginas indexadas/excluídas, cliques, impressões, CTR e posição, consultas e URLs; inspecionar home e amostras locais. Corrigir apenas problemas comprovados em QA. | 40% (4/10 do peso de 12%) |
| A02 | Analytics e medição | Inventariar propriedade e fluxo web existentes, sem duplicar; confirmar ID real, origem e ausência/presença de tag; planejar privacidade/consentimento, eventos page_view, notícia, áudio, rádio, TV, compartilhamento e canais; implementar somente após autorização; validar sem duplicidade em tempo real. | 15% (peso 12%) |
| A03 | Normalização dos filtros municipais | Mapear aliases e códigos regionais com evidência; corrigir casos confirmados e novos registros no gerador/consumidor sem reescrever matérias; testar 17 municípios, datas, busca, política, Alpha e áudio. | 0% (peso 10%) |
| A04 | Desempenho e imagens | Obter baseline mobile/desktop repetível antes de alterar; separar catálogo leve do texto integral sem perder busca; reduzir imagens pesadas com variantes responsivas, preservar originais, créditos e dimensão SEO; comparar bytes, requisições e LCP/INP/CLS, sem mudanças visuais. | 0% (peso 15%) |
| A05 | PL01-B / SEO rastreável | Recuperar evidência do PL01-B antes de atuar; melhorar links HTML para arquivo e matérias, metadados, canonical, dados estruturados, imagens e datas; sitemaps válidos e consistentes; não regenerar todo acervo cegamente. Validar HTML sem JS e com JS. | 0% (peso 12%) |
| A06 | SEO municipal | URLs estáveis e rastreáveis com canonical coerente por cidade, conteúdo local e links internos úteis; sem páginas duplicadas vazias; validar 17 municípios e prioridade Sombrio/Gaivota. | 0% (peso 12%) |
| A07 | Distribuição e audiência recorrente | Preservar Instagram da Muse; verificar canal WhatsApp, RSS, Google Notícias/Bing/Flipboard e Bom Dia AMESC; usar UTMs padronizadas e medir tráfego sem spam ou impulsionamento; estimular Repórter Cidadão verificado. | 0% (peso 12%) |
| A08 | Mais Lidas | Reusar tools/gerar-mais-lidas.py; depender de A02; dados reais, mínimo 3 matérias com visualizações, arquivo <=7 dias, atualização semanal ou rotina gratuita autorizada; ocultar se indisponível; não inventar números. | 0% (peso 8%) |
| A09 | Mídia kit | Após baseline real de audiência: relatório datado, alcance, público, canais, metodologia, formatos comerciais existentes e limites; sem preços inventados, sem mudar área privada ou enviar propostas sem autorização. | 0% (peso 7%) |

Metas técnicas: LCP <=2,5 s, INP <=200 ms, CLS <=0,1 (dados de campo p75 quando disponíveis; laboratório identificado separadamente). Meta de audiência não numérica até baseline: acompanhar semanalmente cliques orgânicos, impressões, sessões, retorno, engajamento, tráfego social/WhatsApp, reprodução e conversões editoriais. Não confundir impressões de busca com visitas.

## A01 — início verificado em 13/12/2026
Evidência em mensagens recebidas do Google: 10/12 confirmação de site verificado; 12/12 confirmação de impressões coletadas desde 10/12 (WNC-756200); 12/12 confirmação de inclusão de proprietário (WNC-627102). Não reproduzir e-mails privados nem links personalizados neste repositório. Evidência histórica confirma propriedade e presença em pesquisa, não número de páginas indexadas, cliques ou situação atual dos sitemaps.
Arquivo de verificação existente, preservado; robots e ambos sitemaps disponíveis no repositório. Não criar propriedade duplicada. Pendência: sessão administrativa autorizada em https://search.google.com/search-console/ e confirmação de relatório/estado dos sitemaps (sitemap.xml e sitemap-news.xml), inspeção amostral e baseline. Navegador conectado indisponível neste chat; nenhuma alteração administrativa.

## A02 — início verificado em 13/12/2026
Código da home e amostras de artigos sem tag GA4 na auditoria; política de privacidade declara ausência de analytics; Mais Lidas preparado/desligado conforme Log Mestre. Busca na caixa conectada não encontrou mensagem de GA4 vinculada ao portal; isso não prova inexistência de propriedade. A conta existente mencionada em histórico deve ser conferida em https://analytics.google.com/ antes de qualquer criação. Pendências: acesso administrativo, inventário e confirmação de fluxo web/ID; sem instalação, coleta ou criação de conta nesta etapa.
 
## A01 — linha de base real, exportação de 13/12/2026
- Proprietário forneceu exportação https___portal.livresom.com_-Performance-on-Search-2026-12-13.zip; sete CSV lidos diretamente. Filtro Web, últimos 3 meses; dados disponíveis 10–11/12/2026. 46 impressões, 1 clique, CTR 2,17%, posição média 6,89. Dia 10: 15 impressões, zero cliques, posição 5,5; dia 11: 31 impressões, 1 clique, CTR 3,23%, posição 7,5. Amostra pequena, não caracteriza tendência.
- Página única com impressões no relatório: https://portal.livresom.com/salvetti-gaivota.html, 46 impressões e 1 clique; isso não comprova ser a única página indexada. Consultas exibidas: salvetti atacadista 17 impressões (7,18), mercado salvetti 1 (7), salveti atacadista 1 (7), todas zero cliques; não atribuir o clique a consulta específica. Consultas exibidas somam 19 impressões, não o total de 46. Brasil: 46 impressões e 1 clique. Celular: 39 impressões (84,78%) e 1 clique, CTR 2,56%; computador: 5; tablet: 2. Relatório de aspecto vazio.
- A01 avançou de 40% a 60% (estimativa por entregas); faltam relatório Páginas/indexação, status dos dois sitemaps e inspeção amostral. Não repetir verificação da propriedade nem solicitar indexação em massa. A02 permanece 15%, demais 0%; geral ponderado 9%, restante 91%. Nenhuma alteração de código, layout, matérias, permissões ou coleta. Sem gastos.

## Checkpoint e continuidade
A01 60%, A02 15%, A03–A09 0%; progresso ponderado estimado 9%, restante 91%. Ordem documental concluída. Próximo passo: obter relatórios de indexação Páginas e Sitemaps, inspeção amostral de URLs e inventário GA4; aceitar exportações/capturas, sem criar nova propriedade, sem gastos. Desempenho Web inicial já registrado. Registrar novas evidências antes de recalcular.

## A03.1/A05.1 — candidato QA 2026-12-13 02:48 BRT
- A03: contrato municipal comum, 12 recuperações verificadas em lógica, quatro associações explícitas; regressão em navegador/data/busca/Alpha/áudio pendente. A05: links Salvetti, 17 arquivos estáticos e sitemap coerentes; relacionadas no gerador, validação HTML/JS e geração incremental pendentes. A06: preparação das páginas sem publicação. Status: candidato QA, não homologado. Pesos originais mantidos; A01 60%, A02 15%; sem nova consulta administrativa.

- 2026-12-13 02:51 BRT — Progresso estimado pelos pesos oficiais: A01 60%, A02 15%, A03 85%, A05 75%, A06 55%, demais 0%. Geral ponderado 33,1%; restante 66,9%. A03.1/A05.1 candidato QA; 289 asserções em dois lotes JS, não são casos únicos; 17 arquivos comparados, 165 links internos, sitemap 214; relacionadas piloto e ferramenta seletiva. Homologação integral e publicação pendentes. Não repetir testes já comprovados sem motivo; executar guard e regressão real em navegador antes de autorizar promoção.

## A03.2/A05.2 — 2026-12-13 02:56 BRT
Homologação direcionada QA aprovada: 137 verificações reais Chromium em dois runs SUCCESS (49073921734, 49074068181), guard, gerador incremental e pilotos. A03 95%, A05 90%, A06 75%, A01 60%, A02 15%, demais 0%; estimativa ponderada 38,3% / restante 61,7%. Pendências: integrar atualização incremental às rotinas editoriais, resolver/aposentar com segurança gerador legado sem template, reconciliação e validação pública após autorização. Não repetir casos homologados salvo alteração relevante. Sem publicação ou gastos.

## A03.3/A05.3 — 2026-12-13 02:59 BRT
Candidato de integração editorial: finalização municipal obrigatória pelo guard; comandos legados de mutação aposentados sem recriar template; regras Muse/Editorial e checklist de promoção. Homologação nova pendente, sem publicação.

- 2026-12-13 03:01 BRT — A03.3/A05.3 homologadas no escopo QA: 14 novos checks em dois workflows SUCCESS (49074341677 e 49074460661). Finalização incremental e bloqueios integrados ao contrato editorial e guard; dependência do gerador antigo contornada por aposentadoria segura, sem reconstrução. A01 60%, A02 15%, A03 98%, A05 95%, A06 90%, demais 0%; geral 41,0% / restante 59,0% pelos pesos oficiais. Pendências: confirmar adoção do agente externo, sincronizar main, obter autorização e validar produção; nenhuma promoção nesta etapa. Preservar evidências anteriores.

- 2026-12-13 03:03 BRT — Promoção autorizada pelo titular; main base 2fb77a74bd33ce5aea5d049f3b61b88a07262a70, candidato 206a873e0b37d33a53568670daf7da4fb0fd10e6, sem concorrência. Promoção somente dos arquivos homologados, excluídos workflows exclusivos de QA. Validação pública e adoção efetiva Muse ainda pendentes; manter progresso anterior até evidência.

## Promoção e aceite técnico público — 2026-12-13 03:06 BRT
- Publicado commit 6035a18; 30/31 arquivos exatos no primeiro teste público, divergência isolada ao app.js sem versão (cache antigo); script efetivo versionado idêntico à main no diagnóstico SUCCESS. 17 páginas municipais, home, catálogo, Alpha, sitemaps e RSS comprovados. A03 100%, A05 98%, A06 100% no escopo técnico; adoção externa Muse ainda pendente de Log Mestre de uma edição real. Referências antigas sem versão e relacionadas históricas não auditadas integralmente. Não repetir suites homologadas. A01 60%, A02 15%, demais 0%; geral ponderado 42,76% / restante 57,24%. Sem gastos.

## A04 — candidato 2026-12-13 03:17 BRT
Baseline fixado em f0889b2, medição e comparação pendentes. Projeção leve sem corpo, loader comum, Map de cards, geração e guard integrados. Sem alterações de mídia ou produção; imagens responsivas permanecem próxima frente após medir. Não declarar ganho de LCP/INP/CLS antes de evidência.

- 2026-12-13 03:19 BRT — A04.1 QA: catálogo leve 420543→202923 bytes (-51,7%), acervo intacto, 137 regressões em Chromium e checks específicos aprovados. Baseline severo timeout; candidato 6 medições concluídas, mobile LCP lab mediano 1,16s, edição pronta 7,293s, 1 consulta, CLS cumulativo 0,6101 (não oficial de campo). Comparação moderada 49075919199 ainda sem conclusão confirmada. A04 50% estimado, geral 50,26% / restante 49,74%; faltam imagens responsivas, CLS e comparação válida. Sem publicação ou gastos.

- 2026-12-13 03:30 BRT — A04 suspensa por orientação do titular: 50% em QA, não promover; priorizar crescimento e retorno editorial/comercial. Preservar checkpoints e retomar apenas quando oportuno.
