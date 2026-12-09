# Parada do debate e nota real (versão 1.1.0)

## Por quê

Três rodadas podem não bastar para chegar ao melhor resultado em textos, pareceres, planos e código. O teto sobe para cinco. Só que mais rodadas custam tempo (até uns 10 minutos cada) e cota, então o debate tem de parar assim que não houver mais nada a ganhar. E a nota precisa dizer a verdade sobre o quanto o trabalho melhorou entre a versão inicial do Claude e a versão final debatida.

## Objetivos

- Teto de 5 rodadas (por etapa, no debate de código).
- Parar cedo quando não há mais pendência ou quando o debate deixou de render.
- Não encerrar com rejeição do Claude sem resposta do revisor. Exceções, sempre marcadas no relatório como "sem resposta": o teto, e a rejeição que o revisor ignorou mesmo depois de cobrada.
- Nota inicial e nota final comparáveis, as duas dadas sem a memória do debate.

## Fora do escopo

- As outras limitações (PDF, busca literal de trecho, sigilo só por nome de arquivo, domínios fixos). Ficam para um segundo trabalho.
- Mudança nos scripts. Conferido: `revisor.py` já abre conversa nova quando não recebe `--conversa`, e `build_zip.py` lê a versão de `.claude-plugin/plugin.json`. A avaliação final tem o mesmo tamanho de uma rodada 1.
- Publicação (tag, release, push). Decide-se depois da implementação.

## O que não pode acontecer

- A nota virar meta: o Claude ceder num ponto correto para subir a nota.
- O debate ir sempre até a quinta rodada porque o revisor segura a nota por um ponto já rejeitado com prova.
- O revisor simulado, ou a nota final inventada quando a avaliação não rodou.

## Caminhos considerados

- **A. Nota na mesma conversa.** Inicial na rodada 1, final na última. Sem custo extra, mas o revisor avalia um texto que ajudou a moldar e a nota sobe por inércia.
- **B. A, mais avaliação final sem memória do debate.** Escolhido pelo usuário. A primeira forma (versão inicial e final lado a lado, em ordem sorteada) caiu no debate com o revisor: lado a lado o modelo reconhece a versão mais acabada, e no código os arquivos de contexto denunciam qual diff é o final. Ficou a forma abaixo: uma chamada nova só com a versão final.
- **C. Nota por fórmula** calculada pelo Claude. Descartado: quem classifica as críticas estaria dando a própria nota.

## Desenho

### Gravidade

Todo item de crítica, nas duas skills e em todas as rodadas, traz número próprio (sem repetir número de rodada anterior) e gravidade:

- **alta:** torna a conclusão ou o resultado errado ou inseguro. Norma inexistente, revogada, mal citada ou NÃO LOCALIZADA de que a conclusão depende; bug que dá resultado errado ou perde dado; falha de segurança explorável; passo do plano que quebra o que existe.
- **média:** enfraquece sem invalidar. Lacuna relevante, citação secundária incorreta ou NÃO LOCALIZADA, caso de borda sem tratamento, teste faltando para comportamento alterado.
- **baixa:** forma, clareza, estilo, melhoria opcional.

Na skill de documentos, as citações INCORRETA e NÃO LOCALIZADA e o contra-argumento passam a gerar itens numerados com gravidade, como os erros e as lacunas.

### Régua da nota

Cinco critérios, cada um de 0 a 2; a nota é a soma. Em cada critério vale o pior item em aberto: alta = 0, média = 1, só baixa ou nenhum = 2. Havendo qualquer item de gravidade alta, a nota não passa de 6. O revisor informa a pontuação por critério e o número do item que justifica cada ponto perdido. Se a soma ou o teto da resposta não baterem com a régua, o relatório mostra a nota como veio, com a ressalva.

- **Documentos:** exatidão de normas, precedentes e dados; lógica da argumentação; completude; resposta às objeções previsíveis (o contra-argumento da parte contrária, quando houver uma); clareza e adequação ao objetivo.
- **Plano (etapa 1):** premissas sobre o código existente; riscos e efeitos colaterais; simplicidade; completude e ordem dos passos; testes e segurança.
- **Código (etapa 2):** correção e casos de borda; segurança; testes; aderência ao plano aprovado; simplicidade e custo de manutenção.

A régua vai escrita, sempre igual, no prompt da rodada 1, das réplicas e da avaliação final.

### Regra de parada

A nota não decide a parada. Ela mede; quem decide é a lista de pendências. Com a régua acima, trabalho sem item de gravidade alta ou média em aberto dá nota 10 por construção; a nota só fica abaixo disso pelos pontos em que o revisor mantém uma divergência final.

Pendência é qualquer uma destas:

- item de gravidade alta ou média ainda não arbitrado, ou aceito e ainda não visto corrigido pelo revisor;
- REJEITO de gravidade alta ou média sem resposta do revisor (CONCEDO ou MANTENHO);
- PEDIDO DE ARQUIVO ou DE TESTE que o Claude decidiu atender e ainda não enviou.

Depois de arbitrar cada rodada, o Claude encerra no primeiro caso que valer:

1. **Sem pendência.** Itens de gravidade baixa não seguram: o Claude aceita e corrige, ou rejeita, e registra no relatório sem abrir rodada.
2. **Sem progresso.** Só da rodada 2 em diante: a resposta não resolveu nenhuma pendência e não trouxe nada novo (item de gravidade alta ou média, argumento novo, pedido de arquivo ou teste que o Claude decida atender). Não vale enquanto houver REJEITO ignorado ainda por cobrar. O que sobrar vai ao relatório.
3. **Teto.** 5 rodadas. Rejeição sem resposta vai ao relatório como "sem resposta (teto)".

MANTENHO sem argumento novo, que só repete a crítica, vira divergência final já na primeira vez: deixa de ser pendência, prevalece o Claude e as duas posições vão ao relatório.

REJEITO que o revisor ignorou é cobrado uma vez, na rodada seguinte. Ignorado de novo, deixa de ser pendência e vai ao relatório como "sem resposta".

O usuário pode pedir teto menor ou dispensar a avaliação final. No código, o pior caso é de 12 chamadas (duas etapas de 5 rodadas mais a avaliação de cada uma).

Saem do texto as regras antigas que conflitam: "3 rodadas" e, na skill de documentos, "se a rodada 1 não levou a nenhuma mudança material e você não rejeitou nada, pule para o fecho" (o caso 1 já cobre).

### Avaliação final

Depois da parada e antes do fecho (nos documentos, antes de restaurar nomes e humanizar, com os mesmos rótulos de sigilo):

- Uma chamada nova pelo `revisor.py`, sem `--conversa`, com **o mesmo prompt da rodada 1** (cabeçalho de restrição de ferramentas, aviso sobre texto de página, objetivo, premissas, régua) e a versão final no lugar da inicial, com `--modelo` igual ao modelo da rodada 1. No plano (etapa 1): os arquivos de contexto, os arquivos pedidos e atendidos no debate e o plano final. No código (etapa 2): os arquivos como estão agora, os pedidos atendidos, o plano aprovado, a saída dos testes rodados de novo e o diff final.
- A nota inicial é a da rodada 1; a final é a desta chamada. As duas vêm do mesmo prompt, sem histórico de debate, cada uma sobre uma versão.
- O Claude confere as deduções das duas notas como confere qualquer crítica (fonte lida, bug reproduzido). O relatório mostra a nota do revisor como veio e, ao lado, as deduções que o Claude conferiu e não se confirmaram, com a prova. O Claude não recalcula a nota.
- Não conta como rodada e não reabre o debate. Erro de gravidade alta que apareça só aqui e se confirme: o Claude corrige, roda os testes de novo quando for código e registra "ajuste depois da avaliação final", avisando que a nota final é anterior a esse ajuste.
- Vale a mesma política das rodadas: `violacoes` descarta a chamada e avisa o usuário; rodada perdida, cota ou rota fora do ar ficam registradas como "sem avaliação final", e o relatório mostra as notas da própria conversa, identificadas como tais. Nunca se inventa nota.
- Dispensada quando o debate não mudou nada ou só mudou por itens de gravidade baixa: a nota final é a da última rodada, e o relatório diz que não houve avaliação separada. Se a nota subiu sem edição por item de gravidade alta ou média, o relatório diz que a diferença é retratação do revisor (CONCEDO), não melhora do trabalho.
- Rotas sem `agy` (skill de documentos): chamada MCP nova, ou conversa nova no navegador, em chat temporário quando houver; as duas abas são fechadas no fim.

### Relatório

O registro passa a trazer: rodadas usadas e motivo da parada (sem pendência, sem progresso ou teto); nota de cada rodada; nota inicial e final por critério, com as deduções não confirmadas; divergências finais; rejeições sem resposta, se houver; e, nos documentos, o aviso de que a nota é anterior à humanização.

### Arquivos que mudam

- `skills/debate-ia-pt-br/SKILL.md`: prompt da rodada 1 (itens numerados com gravidade, régua), arbitragem, prompt de réplica, parada, avaliação final, rota do navegador, relatório.
- `skills/debate-codigo-pt-br/SKILL.md`: prompts das etapas 1 e 2 (régua de cada etapa), prompt de réplica, parada, avaliação final, relatório.
- `tests/test_repository.py`: exige "5 rodadas" e proíbe "3 rodadas" nas skills e no `README.md`; exige nas duas skills os termos da régua, das pendências, da avaliação final sem `--conversa` e de "nunca invente nota"; exige as duas réguas (plano e código) na skill de código e a avaliação final antes de restaurar nomes na de documentos; proíbe "nenhuma mudança material" na de documentos; versão 1.1.0; nome do ZIP derivado da versão do `plugin.json`.
- `.claude-plugin/plugin.json` e `.claude-plugin/marketplace.json`: versão 1.1.0.
- `README.md` e `CHANGELOG.md`.

## Decisões minhas (não vieram do usuário)

- A nota (o 9 pedido pelo usuário) deixa de ser condição de parada e passa a ser consequência: sem item de gravidade alta ou média em aberto, a régua dá 10.
- Régua de cinco critérios, 0 a 2 pelo pior item, com teto 6 havendo item de gravidade alta.
- Item de gravidade baixa não abre nova rodada.
- Avaliação final com uma versão só, comparada à nota da rodada 1, e dispensada quando só houve mudança de gravidade baixa.
- Versão 1.1.0.

## Fica para quem implementa

- A redação exata dos prompts, mantendo o estilo curto das skills.
