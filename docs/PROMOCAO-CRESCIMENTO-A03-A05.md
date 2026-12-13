# Preparação de promoção — A03.3/A05.3

Base homologada de QA: 3ddb05ac889c052f4efca92bab8865c32814369f. Main observada: 2fb77a74bd33ce5aea5d049f3b61b88a07262a70. Branch qa/crescimento-a03-a05-20261213. Nenhuma promoção autorizada nesta etapa.

Antes de futura autorização: ler Log Mestre, recuperar a main atual e comparar com a base de QA. Se a Muse acrescentou notícias ou mídias, preservar todas, reconciliar somente as mudanças autorizadas, executar finalização incremental no checkout candidato e verificar diferenças. Não usar force push nem restaurar snapshot antigo. Confirmar 54 assets protegidos (somente app.js/cidades.html já homologados), quatro blocos da home, Alpha, acervo e áudios, sitemap sem duplicatas e guard verde. Não repetir suítes 289/137 sem alteração que as invalide. Verificar que o fluxo externo da Muse leu as novas instruções e dispõe de Python e Node; o repositório não controla agentes externos automaticamente.

Só após autorização específica, comparar HEAD main novamente e aplicar promoção sem force, com validação pública posterior de home, filtros, 17 arquivos municipais e sitemaps. Registrar commit, evidências e eventuais diferenças de cache/Hostinger no Log Mestre. Se falhar, não promover e não sobrescrever conteúdo concorrente. Sem gastos, sem integração nova.
