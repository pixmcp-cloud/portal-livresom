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

## Continuação, 16/12 às 14h31 BRT

O print do titular mostra a versão nova de prévia/upload, mas o botão de publicação
em produção continua em revisão. Nesta branch `portal-publicacao-privada.php` forma
uma solicitação no armazenamento privado a partir do rascunho do autor autenticado.
Sem rota nova, sem chamada em produção. Somente o módulo e o teste da fila entraram
na branch; 23 verificações no PHP local (autoria, leitor negado, versão, dados da foto,
permissões, legenda/crédito e idempotência). Para retomar: não refazer essa camada.
Falta o publicador persistente que leia a fila e use a publicação oficial, edições e
exclusões, ligar a ação POST com CSRF e confirmar URL e catálogo ao vivo. A data de
publicação deve vir do publicador, nunca do instante em que entrou na fila.
