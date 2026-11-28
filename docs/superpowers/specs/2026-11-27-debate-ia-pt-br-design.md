# Debate IA PT-BR: design

Data: 2026-11-27. Autor do pedido: Alex Camacho Castilho. Status: aguardando aprovação.

## 1. Intenção

Transformar a skill `debate-ia-pt-br` (hoje só no claude.ai, sincronizada em `~/.claude/skills/synced/.../debate-ia-pt-br/SKILL.md`) num projeto próprio, com repositório público no GitHub, e resolver dois problemas:

1. **Revisor respondendo de memória.** O Gemini declarou "sem pesquisa na web" e marcou normas como NÃO LOCALIZADA. O usuário quer que ele confira em fonte oficial sempre que possível.
2. **Debate só de texto.** O usuário quer também debate entre Claude Code e Antigravity (Gemini via `agy`) para código: primeiro o plano, antes de desenvolver, refatorar, corrigir ou aprimorar; depois a revisão do código, antes de publicar.

Regra de decisão dada pelo usuário: o Gemini critica e sugere; o Claude avalia se está correto e se vale a pena; debatem até um consenso melhor que o original. Sem consenso, debatem até a mesma divergência se repetir; aí prevalece o Claude Code.

## 2. Causa do problema 1 (verificada em 27/11 com `agy` instalado)

- Em `--mode plan` o Gemini só tem `search_web`, que devolve trechos de resultado. Não há ferramenta para abrir a página.
- Ler página exige `read_url`, que é "Ask" por padrão (`toolPermission=request-review`). Em `-p` (sem ninguém para aprovar) é negado.
- O Planalto derruba conexão sem cabeçalho de navegador (`curl` sem User-Agent: erro 56; com User-Agent do Chrome: HTTP 200, 650 KB).
- O prompt atual oferece a saída "Se estiver sem pesquisa na web, diga isso na primeira linha".
- No Windows, o isolamento de terminal do `agy` deixou `curl https://example.com` passar mesmo sem regra para esse domínio. Logo, a restrição de domínio não pode depender do `agy`.

Protótipo que funcionou: script `fonte.py` (lê como Chrome, só domínios oficiais, imprime o trecho procurado), liberado ao Gemini via `--settings` com `allow: command(regex:python -I \S*fonte\.py https://\S+( .*)?)` e `deny: write_file(*), execute_url(*), mcp(*)`. O Gemini leu o caput e o inciso I do art. 75 da Lei 14.133/2021 direto do Planalto.

## 3. Objetivos

- O revisor consulta fonte oficial por meio de `fonte.py` em toda citação verificável, e o Claude confere pelo registro de ferramentas (`stream-json`) que a leitura aconteceu. "CONFIRMADA" sem leitura registrada vale como não conferida.
- O Claude usa o mesmo `fonte.py` na arbitragem (WebFetch também pode ser bloqueado pelo Planalto).
- Debate de código em duas etapas (plano e revisão), com o protocolo de consenso do usuário.
- Repositório público, instalável como plugin do Claude Code, com testes e CI, no padrão do `humanizer-pt-br`.

## 4. Não objetivos

- Disparo automático por hook a cada plano ou commit.
- O revisor editar arquivos, rodar testes ou comandos além de `fonte.py`.
- Outros revisores além do Gemini nesta versão.
- Benchmark comparativo com e sem debate (pode vir depois).

## 5. Antiobjetivos (fracasso mesmo funcionando)

- Segredo do usuário ou de terceiro sair para o Google (`.env`, chaves, credenciais, dados de pacientes ou processos).
- Debate sem fim ou Claude mudando ponto correto para agradar o revisor.
- Relatório dizendo "conferido em fonte oficial" sem leitura registrada.
- Uso de `--dangerously-skip-permissions`.

## 6. Abordagens consideradas

Empacotamento:

- **A) Um plugin com duas skills e scripts compartilhados. ESCOLHIDA pelo usuário.** Cada skill carrega só quando pedida; scripts num lugar só.
- B) Uma skill com modos: grande, mistura gatilhos de documento e de código.
- C) Disparo automático por hook: gasta cota em mudança trivial e tira do usuário a escolha.

Acesso do revisor ao código:

- **A) `agy` rodando dentro da pasta do projeto, só leitura. ESCOLHIDA pelo usuário.** Vê o contexto em volta do diff; escrita e comandos bloqueados; arquivos sensíveis negados.
- B) Só recebe plano ou diff num arquivo: mais fechado, revisão pior.

## 7. Estrutura do repositório

Repositório: `alexccastilho/debate-ia-pt-br`, público, MIT.

```
.claude-plugin/plugin.json, marketplace.json   (marketplace "alexccastilho-debate", plugin "debate-ia-pt-br")
skills/debate-ia-pt-br/SKILL.md                (documentos; evolução da skill atual)
skills/debate-codigo-pt-br/SKILL.md            (plano + revisão de código)
scripts/fonte.py                               (leitura de fonte oficial)
scripts/revisor.py                             (chama o agy com permissões travadas e extrai a evidência)
tests/                                         (unittest, sem rede: fixtures de HTML e de stream-json)
.github/workflows/tests.yml                    (Windows e Ubuntu, Python 3.12)
docs/superpowers/specs/                        (este documento)
README.md, CHANGELOG.md, LICENSE, .gitignore, .gitattributes
dist/                                          (ZIP para o claude.ai, só a skill de documentos)
```

Só biblioteca padrão do Python 3.12. Nada de dependência externa.

## 8. `scripts/fonte.py`

- Uso: `python -I fonte.py <URL> ["trecho a procurar"] [--lista juridica|tecnica]`.
- Cabeçalhos de Chrome (User-Agent, Accept, Accept-Language pt-BR), segue redirecionamento, tempo limite de 40 s.
- Só `https`. Domínio verificado no próprio script, inclusive após redirecionamento.
  - Lista `juridica` (padrão): `gov.br`, `jus.br`, `leg.br`, `mp.br`.
  - Lista `tecnica` (debate de código): documentação oficial e bases de vulnerabilidade. Conjunto inicial é decisão do construtor, com no mínimo `docs.python.org`, `developer.mozilla.org`, `nvd.nist.gov`, `github.com/advisories`, `pypi.org`, `npmjs.com`, `learn.microsoft.com`.
- Decodifica UTF-8 e cp1252 (páginas antigas do Planalto), remove script e estilo, devolve texto. Com trecho: devolve a janela em volta da primeira ocorrência; sem achar, diz `TRECHO NÃO ENCONTRADO`. Limite de saída de 20 mil caracteres.
- Mensagens de erro claras e código de saída diferente de zero para domínio recusado, HTTP de erro e tempo esgotado.
- Não grava arquivos.

## 9. `scripts/revisor.py`

Responsável por toda chamada ao `agy`, para que as skills não repitam a linha de comando.

- Entrada: pasta de trabalho (vazia em modo documento; raiz do repositório em modo código), arquivo de prompt, lista de fontes (`juridica` ou `tecnica`), `--conversa <id>` opcional.
- Modelo: lê `agy models` e escolhe o Gemini de maior nível disponível (hoje `gemini-4-neon-xhigh`); passa `--effort` no máximo aceito. Se o modelo escolhido falhar por cota, para e informa; não troca por inferior sem o Claude avisar o usuário.
- Gera o JSON de `--settings` em pasta temporária fora da pasta de trabalho:
  - `allow`: só o comando `python -I <caminho absoluto do fonte.py> https://...` (regex ancorada no caminho absoluto do script do plugin, não em qualquer `fonte.py`).
  - `deny`: `write_file(*)`, `execute_url(*)`, `mcp(*)`, e leitura de arquivos sensíveis (`.env*`, `*.pem`, `*.key`, `id_rsa*`, `credentials*`, `secrets*`, `*.pfx`) como segunda camada. O construtor confirma em teste real a sintaxe de `read_file` com padrão.
- **Sigilo no modo código (decisão do Claude):** o revisor nunca roda na pasta real. `revisor.py` monta uma cópia temporária só com `git ls-files -co --exclude-standard` (versionados e novos não ignorados), retira dela os nomes sensíveis acima mesmo que estejam versionados (e avisa o Claude, que avisa o usuário), grava o diff e o plano nessa cópia e apaga a cópia no fim. A cópia vem do disco (estado atual, com alterações locais não commitadas e arquivos novos), não do histórico do git; o git só filtra o que está no `.gitignore`. `.env` e similares no `.gitignore` nunca chegam ao revisor. Pasta sem git: copiar tudo, exceto os nomes sensíveis e pastas pesadas (`node_modules`, `dist`, `build`, `.venv`, `venv`, `__pycache__`, `.git`, `target`, `bin`, `obj`), com limite de tamanho por arquivo definido pelo construtor.
- **Testes (decisão do usuário, 27/11):** o revisor não roda comandos. O Claude roda os testes e inclui a saída no prompt da revisão. Se o revisor pedir um teste específico, o Claude roda e manda o resultado na rodada seguinte; esses pedidos contam no relatório.
  - Sem `--dangerously-skip-permissions`. Modo padrão do `agy` (não `plan`, que tira o terminal).
- Roda com `--output-format stream-json` e `--print-timeout` de 10 min, com tempo limite do processo maior que esse.
- Saída (JSON no stdout): `conversation_id`, `resposta`, `fontes_lidas` (cada chamada a `fonte.py` com URL, trecho e se teve sucesso), `negadas` (chamadas bloqueadas), `modelo`.
- Trata "authentication required" pedindo ao usuário para abrir `agy` e entrar uma vez.

## 10. Skill `debate-ia-pt-br` (documentos)

Mantém a estrutura atual (sigilo, V1, rodada, arbitragem, réplica, fecho, entrega) com estas mudanças:

- Rota (a) passa a usar `revisor.py`. Rotas (b) MCP e (c) navegador continuam como alternativa.
- Prompt da rodada 1: remove a saída "se estiver sem pesquisa". Passa a exigir: "Para cada norma, precedente, dado ou data, leia a fonte oficial com `python -I <fonte.py> <URL> "<trecho>"`. Informe a URL lida. Só marque CONFIRMADA o que leu. Se a fonte recusar ou não existir em domínio oficial, marque NÃO LOCALIZADA e diga a URL tentada."
- Arbitragem: CONFIRMADA só vale se em `fontes_lidas` houver chamada bem-sucedida a domínio oficial em que o trecho procurado foi encontrado (não `TRECHO NÃO ENCONTRADO`). Página diferente do mesmo órgão vale (anexo, texto compilado). Leitura sem o trecho, ou nenhuma leitura, é não conferida. `revisor.py` entrega os dados; o casamento citação ↔ leitura é feito pelo Claude, com regra escrita na skill. O Claude reconfere as normas centrais com `fonte.py`.
- Divergência final (decisão do usuário, 27/11): prevalece o Claude, como no código. Parada quando a mesma divergência se repete sem argumento novo, teto de 3 rodadas. A entrega lista as duas posições e a decisão tomada.
- Detecção de ambiente (decisão do Claude): a skill procura `revisor.py` e `fonte.py` em `${CLAUDE_PLUGIN_ROOT}/scripts`. Sem eles (cópia sincronizada do claude.ai), segue pelas rotas MCP ou navegador e diz no registro que não houve leitura registrada de fonte. O README orienta a desativar a cópia sincronizada no Claude Code quando o plugin estiver instalado.
- Rota (c) navegador (claude.ai): o Gemini web pesquisa sozinho; exigir URL de cada fonte e o Claude confere por conta própria.
- Fecho: aponta para a skill `humanizer-pt-br` (nome real instalado), com o fallback atual.
- Registro final inclui quantas fontes o revisor de fato leu.
- Descrição: deixa de dizer "Não use para código" e aponta para a skill de código.

## 11. Skill `debate-codigo-pt-br` (código e planejamento)

Gatilhos: usuário pede "com debate", "debate o plano", "revisão cruzada", "passa pelo Antigravity/Gemini" em contexto de código, plano, refatoração, correção ou melhoria. Só Claude Code (precisa do `agy` local).

Antes do primeiro envio num repositório: avisar em uma linha que o plano e o código lidos vão para o Google, e confirmar uma vez por repositório na conversa. Checar se há segredo no que vai ser enviado.

**Etapa 1. Debate do plano** (depois que o plano existe, antes de executar):

1. O Claude grava o plano e o objetivo num arquivo de prompt e chama `revisor.py` na raiz do repositório.
2. Prompt pede ao revisor, lendo o código real que precisar: premissas erradas sobre o código existente; riscos e efeitos colaterais; alternativa mais simples; passos faltando; testes faltando; segurança; ordem dos passos. Formato com itens numerados, cada um com arquivo e linha quando houver, gravidade e sugestão. Sem reescrever o plano. Nota de 0 a 10.
3. O Claude confere cada item no código (abre o arquivo, roda o comando que comprova). Classifica ACEITO ou REJEITO com motivo. Só o Claude altera o plano.
4. Réplica no mesmo formato da skill de documentos (CONCEDO/MANTENHO para cada rejeição; novos problemas no plano revisado).
5. Parada: consenso, ou a mesma divergência repetida sem argumento novo, ou 3 rodadas. Divergência final: prevalece o Claude, com as duas posições registradas.

**Etapa 2. Revisão do código** (implementação pronta, antes de publicar: commit final, push, PR, release):

1. O Claude gera o diff contra a base e grava junto o objetivo e o plano aprovado.
2. Prompt pede: bugs, casos de borda, segurança, testes ausentes ou fracos, divergência do plano, melhorias que valham o custo. Mesmo formato com gravidade.
3. O Claude verifica cada achado de verdade (reproduzir, rodar teste, ler o código). Aplica os aceitos. "Vale a pena" pesa custo da mudança, risco e ganho.
4. Réplica com o novo diff e as rejeições. Mesma regra de parada e prevalência.

**Relatório ao usuário** (curto, pt-BR): aceitos e o que mudou; rejeitados e por quê; divergências finais com as duas posições e a decisão do Claude; registro (modelo, rodadas, notas, fontes lidas, falhas).

Convivência com o fluxo atual: a skill entra como etapa extra. Plano continua vindo de `superpowers:writing-plans`; revisão própria continua em `/code-review`. O debate não substitui nenhum dos dois.

## 12. Testes

- `fonte.py`: domínio permitido e recusado, subdomínio, `http` recusado, redirecionamento para domínio de fora recusado, extração de trecho, decodificação cp1252, `TRECHO NÃO ENCONTRADO`. Rede simulada (servidor local ou mock de `urlopen`); nenhum teste depende do Planalto.
- `revisor.py`: geração do JSON de permissões (sem escrita, sem comando genérico, caminho absoluto do script), escolha de modelo a partir de saída fixa de `agy models`, leitura de `stream-json` gravado de execução real (sucesso, comando negado, cota).
- Um teste manual documentado no README (rodar com `agy` real lendo o art. 75 da Lei 14.133).
- CI no GitHub Actions em Windows e Ubuntu.

## 13. Publicação

- Versão 1.0.0, CHANGELOG, README em pt-BR com instalação (`/plugin marketplace add alexccastilho/debate-ia-pt-br`), requisitos (`agy` instalado e logado, Python 3.12) e aviso de sigilo.
- Repositório criado com `gh repo create --public` só depois de os testes passarem e de uma checagem de segredos no conteúdo (nenhum dado pessoal, nenhum caminho com nome de usuário nas fixtures).
- Release com ZIP da skill de documentos para o claude.ai.
- Passos manuais do usuário: trocar a skill no claude.ai pelo ZIP; instalar o plugin no Claude Code.

## 14. Decisões do Claude (para o usuário conferir)

- Revisor lê cópia temporária com arquivos versionados, não a pasta real (seção 9).
- Regra de "conferido": leitura oficial registrada com o trecho encontrado (seção 10).
- Skill detecta ausência dos scripts e cai nas rotas antigas (seção 10).
- Regex de permissão aceita só o caminho absoluto do `fonte.py` do plugin, uma URL e no máximo um trecho entre aspas.
- Nomes: pasta `Debate IA PT-BR`, repositório `debate-ia-pt-br`, segunda skill `debate-codigo-pt-br`.

## 15. Deixado ao construtor

- Conjunto exato da lista `tecnica`.
- Sintaxe final das regras `read_file` de negação (confirmar em teste real).
- Texto exato dos prompts, mantendo os pontos acima.
