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

## Continuação, 16/12 às 14h36 BRT

O pedido privado do PHP já chega ao gerador Python e sai em pacote isolado com
somente cinco arquivos: página da coluna, foto, perfil, cartão geral e catálogo.
Manifesto inclui os hashes da base e do resultado. O commit só é preparado em
checkout descartável, com HEAD destacado e sem alterações, e não publica sozinho.
Nove testes passaram: artigo e três listagens em HTTP local, validações, commit em
remoto local e rejeição de envio normal quando uma edição concorrente chega primeiro.
Notícias e RSS não fazem parte do lote; nada foi publicado no domínio oficial.

Fronteira seguinte: validar a ponte entre a fila privada na Hostinger e um processo no
servidor que use a publicação oficial, ligar a ação autenticada/CSRF, observar a
URL real antes de marcar sucesso e adicionar as ações de edição/exclusão. O Codex
no PC foi encontrado com o conector Hostinger configurado/ativado; isso não valida
uma sessão nem prova que exista um publicador automático em produção.


## Continuação, 16/12 às 15h09 BRT

A ação `Publicar na coluna` do formulário foi ligada em QA: a sessão verificada,
o CSRF e o formulário de uso controlado precedem a validação de foto, legenda,
crédito, tema, autoria e revisão. O clique salva os dados atuais e registra um
pedido privado, sem aprovação nem exportação. Uma repetição da mesma submissão
na mesma sessão não cria outro pedido. A prévia segue privada e não gera pedido;
um rascunho que aguarda a fila não aceita outra gravação. A interface confirma
somente que houve enfileiramento no teste. Nenhum post de produção foi enviado.

O botão novo exige `LS_COLUMN_DIRECT_QA=1` **e** marcador
`column-direct-qa.enabled` em base privada isolada. Não ativar esses controles na
Hostinger oficial: ainda são QA. Três lints PHP e teste HTTP com multipart, em
loopback e sessões sintéticas, passaram; executar com
`python tools/test-editorial-http.py --php /caminho/para/php`. Cobertura:
flag fechada, leitor sem editor, click, CSRF, foto, idempotência, prévia privada,
isolamento, concorrência de revisão e bloqueio de edição enquanto enfileirado.

Ainda falta um consumidor autorizado e persistente da fila na infraestrutura
real, com deploy preservando a versão editorial corrente e confirmação do
artigo e perfis pelo portal público, antes de informar "Publicado". Gravação de
rascunho e fila são etapas sucessivas, não transação única: se a fila falhar
após salvar, ainda existe rascunho; se outra sessão editar no intervalo, a
revisão impede que um instantâneo errado seja publicado. Antes da ativação,
validar a recuperação de falhas e incluir edição 24h, exclusão 48h e auditoria.
Nenhuma mudança da branch de publicação direta entrou na main.

## Continuação · 16/12/2026 depois das 15h13 BRT

O publicador de QA já consome um pedido privado, publica os cinco arquivos
em remoto Git local sem forçar push, e só registra recibo após verificar em HTTP
a página, a foto e os três pontos de listagem. O teste de integração mostrou:
Git avançou mas, com a página ausente ou publicação parcial, ficou aguardando;
após a sincronização de todos os arquivos o recibo foi criado; retentativas não
duplicaram o commit e o pedido original ficou intacto. Roda com
`python tools/test-publicar-fila-coluna-qa.py`. O código está restrito a Git bare
local e HTTP loopback; ainda não há integração ativa com Hostinger/GitHub.

Conferido pelo Commander no Codex do PC: conector Hostinger configurado,
transporte streamable HTTP e status literal `Not logged in`. O checkpoint
histórico de login bem-sucedido não comprova a sessão atual. Uma leitura no Codex
não confirmou cron/publicador nem permissões de deploy. Próxima ação real é
reautorizar a conexão já existente e verificar os recursos do plano e os dados
do deploy oficial. Não foi habilitado botão direto, publicado rascunho, alterada
main ou mexido no trabalho da Muse.

## 16/12, após reautorização da Hostinger

O conector autenticou: encontrou o domínio exato ativo. A consulta do
subdomínio retornou `gitAutoDeployment:null`; a listagem de cron da conta veio
vazia. Não deduzir inexistência do deploy oficial: o Log Mestre já registrou
implantações do hPanel e conteúdo vindo da main. Verificar a divergência sem
reconfigurar domínio pai, site ou caminho de produção.

Candidato oficial `2819718`: entrada de cron privada, repo e origem fixados,
checkout descartável de só cinco arquivos, push normal e recibo privado apenas
após validar a publicação por HTTP. Sem marcador privado, a entrada oficial não
processa pedidos e o editor mantém o comportamento atual. Não criar marcador
antes de validar cron, autenticação de escrita restrita ao repo e deploy.
O PHP só mostra o link oficial quando o recibo corresponde à autoria, revisão,
URL e SHA esperados. Testes PHP lint + HTTP e dois testes do publicador passaram;
o caminho de checkout reduzido e recibo oficial foi testado com substitutos
locais, não na Hostinger. Sem chave nova, deploy, cron oficial ou post público.

Atenção: antes de ativar para colunistas, tratar sugestões antigas em revisão,
auditar o fluxo, preservar edição/exclusão nos prazos autorizados e verificar
um primeiro uso real do portal sem publicar conteúdo sintético.
