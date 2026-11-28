# Teste real com o agy (27/11/2026)

O que foi testado com o Antigravity CLI (`agy`) de verdade, fora dos testes automáticos, e o que mudou por causa disso.

## Isolamento do revisor

- **Pastas confiáveis vazam.** Rodando a partir de uma pasta temporária, o revisor leu um arquivo de uma pasta que o usuário marcou como confiável no `agy` (`trustedWorkspaces`). O `agy` lê essas pastas sem pedir permissão.
- **Bloqueio por caminho não funciona.** Foram testadas regras `read_file(...)` com `/pasta`, `H:/pasta`, `H:/pasta/`, `H:/pasta/**`, `H:/`, `H:/**` e `H:*`. Também foi testado anular `trustedWorkspaces` e `allowNonWorkspaceAccess` por `--settings`. Nada bloqueou. Regras por nome (`.env*`, `**/.env*`) também não impediram a leitura dentro da pasta de trabalho.
- **Só `read_file(*)` bloqueia.** Por isso o revisor não lê arquivo nenhum. O prompt vai pela entrada padrão (`--input-format stream-json`), e a pasta de trabalho contém só `_fonte_oficial.py`.
- **Resultado:** com `read_file(*)`, as ferramentas de listar, ler e procurar arquivos foram todas negadas, e um `.env` plantado não vazou.

## Comandos

- O padrão do `agy` é o modo "auto", que roda qualquer comando. O `revisor.py` usa `agentMode: ""` e `toolPermission: "request-review"`, e assim o modo sem interface nega o que não estiver liberado.
- A regra `command(regex:...)` divide o comando por espaço e testa cada pedaço. Aspas não são entendidas, então o trecho vai em palavras soltas.
- `;` e quebra de linha no meio do comando foram negados. `whoami` não rodou.
- Um comando negado encerra o turno com resposta vazia. O `revisor.py` tenta de novo uma vez, na mesma conversa, e avisa o revisor sobre o comando recusado.
- O `revisor.py` trata como violação qualquer ferramenta fora de `run_command` liberado e de busca na web, mesmo que ela nunca chegue ao estado "concluída" (veja abaixo). Ferramenta negada conta só como negada.

## Ponta a ponta

- **Documento:** o `gemini-4-neon-xhigh` corrigiu um valor errado do art. 75, I, da Lei 14.133/2021 e mostrou a leitura da página do Planalto em `fontes_lidas`.
- **Código:** o revisor criticou o `fonte.py` lendo a documentação do Python (dez leituras, seis com o trecho encontrado). Uma rodada foi perdida por um comando com caractere fora da regra e recuperada pela nova tentativa. O `git status` do projeto não mudou.
- **Críticas aceitas no `fonte.py`:** `;`, `\` e `%` no caminho; usuário, porta e controle na URL; subdomínios abertos (`pkg.go.dev`); limite real de saltos; erros de protocolo; UTF-8 cortado; `==` preservado.
- **Críticas rejeitadas:** proxy do ambiente (é configuração do próprio usuário); código de saída de redirecionamento para `file://` (já é bloqueado).

## Outras ferramentas do agy (revisão final)

O `agy` oferece ao modelo cerca de 60 ferramentas. A documentação de permissões só tem categorias para arquivos, endereços, comandos e MCP. Teste de cada uma, uma por processo:

- **Navegador** (`open_browser_url`, `read_browser_page`) e **`read_url_content`**: não ficam disponíveis no modo sem interface. Um arquivo local de teste não vazou.
- **`run_workflow`**: negado, porque o roteiro roda como comando.
- **Subagente** (`invoke_subagent`): é criado e herda as mesmas permissões. Nos testes, os subagentes tentaram listar `C:\` e foram negados.
- **Agendamento** (`schedule`): é aceito. A tarefa morre com o processo, mas a rodada fica presa até o tempo limite.
- Não existe regra de permissão para subagente nem para agendamento. Por isso o `revisor.py` trata qualquer passo dessas ferramentas como violação, em qualquer estado: a rodada é descartada e o usuário é avisado.

## Rede interna

Nomes em `gov.br` e `jus.br` podem apontar para intranets de órgãos públicos. O `fonte.py` resolve o nome, recusa endereço privado, local ou reservado e conecta no endereço conferido.
