# QA de publicação direta das colunas · 16/12/2026

**Decisão do titular:** “Publicar na coluna” coloca o texto no ar sem revisão
nem exportação manual. O áudio provisório usa o player existente; só a locução
definitiva passa pela Muse. O texto não espera o áudio.

**Verificado nesta branch:** o primeiro artigo de Franco não aparecia no perfil,
porque o gerador procurava apenas uma seção `fr-feed` inexistente no perfil inicial.
O fluxo agora trata a seção de estreia e valida perfil/cartão antes de escrever.
Quatro testes com perfis copiados e conteúdo sintético temporário: primeira coluna de
Franco e Maikon, nova coluna de Pimentel sem perder a anterior, ausência de escrita
quando o cartão de catálogo é inválido.

**Não ativado:** integração do clique autenticado com a geração e o deploy,
confirmação do artigo público, edição/exclusão e respectivos prazos/logs.
Não houve alteração em produção, publicação de teste real ou alteração em rascunhos.

**Retomada:** reutilizar o gerador e o deploy existentes. Projetar/validar em QA o
transporte privado de um pacote pelo servidor autenticado, sem credencial no
navegador, com autorização por autoria e idempotência. Não exibir sucesso de
publicação até confirmar a URL final. Preservar main editorial e registrar o evento.
