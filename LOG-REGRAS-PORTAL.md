# Log de Regras — Portal LivreSom

**Regra 01 · Antes de agir, consultar este arquivo na versão atual da `main`.**
Vale para equipe editorial, equipe técnica e automações. A consulta inclui abrir
as regras específicas da tarefa indicadas abaixo e conferir o estado atual antes
de executar. Se a regra estiver em conflito com uma orientação do titular ou não
for possível confirmar a regra vigente, não presumir autorização para alterar
ou publicar; resolver primeiro a divergência. Uma anotação histórica não vira
regra por si só.

- **Regras vigentes:** este arquivo e os documentos de referência. Anotar
  alterações de regra com data e origem da decisão.
- **Registros de execução:** [Log Mestre do Portal](LOG-MESTRE-PORTAL.md). Registrar ações,
  resultados, decisões e bloqueios ali; não mover ou apagar o histórico.
- **Editorial:** [Ordem Mestre Editorial](ORDEM-MESTRE-EDITORIAL.md) e [instruções de áudio](docs/MUSE-AUDIO.md).
  As regras específicas desses documentos continuam vigentes.
- **Escopo técnico:** usar a base oficial mais recente, preservar publicações
  simultâneas da Muse e restringir cada alteração ao escopo autorizado.

## Ordem permanente de registro e publicação

- Antes de atuar, sincronizar com a main, consultar as regras, ler o histórico pertinente e verificar a versão publicada. Não repetir etapas homologadas.
- Registrar toda ação relevante: pesquisa editorial, inclusão ou correção de notícia, alteração técnica, testes, backups, publicação, falhas, bloqueios, reversões e reconciliações. Registrar também ações que não geraram alterações.
- Identificar data e hora com fuso, agente, objetivo/autorização, base inicial, ações realizadas, arquivos/URLs afetados, fontes (nas notícias), testes e resultados, status de publicação, checkpoint/commit ou PR, pendências e próximo passo.
- Acrescentar registros em ordem cronológica. Não apagar, reescrever nem esconder registros anteriores; corrigir informações por meio de uma nova entrada.
- Toda alteração de código ou conteúdo deve incluir o registro correspondente no mesmo PR/commit sempre que possível. Após publicação, acrescentar o resultado da validação pública. Ações sem mudança de código podem gerar commit exclusivamente documental.
- Se outro agente atualizar a main durante o trabalho, reconciliar os registros e preservar os dois históricos; nunca sobrescrever o log.
- Não registrar senhas, tokens, chaves, dados pessoais desnecessários, detalhes privados de infraestrutura ou conteúdo confidencial. Este arquivo pode ser acessível publicamente.
- O Muse tem autorização editorial, não autorização para alterar componentes protegidos. Executar python tools/verify_portal.py antes de publicar.
- O Log Mestre é a referência compartilhada de execução, não um mecanismo automático de captura de ações externas. Cada agente deve cumprir o procedimento em toda atuação.

## Origem desta organização

- 2026-12-16 15:22 -03:00 — Diretriz do titular: separar regras de registros; consultar o Log de Regras antes de qualquer ação.
