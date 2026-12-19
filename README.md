# Debate IA PT-BR

**Português** | [English](README.en.md) | [Español](README.es.md)

Plugin do Claude Code em que o Gemini (pelo Antigravity) faz revisão adversária do trabalho do Claude, em português do Brasil. O Claude escreve e decide. O Gemini só critica.

São duas skills:

- **`debate-ia-pt-br`**: documentos, pareceres e fundamentações. O Gemini confere cada norma, precedente e dado lendo a fonte oficial (Planalto, tribunais, Câmara, Senado, Ministério Público). O Claude só aceita um "CONFIRMADA" quando há registro de que a página foi lida de fato.
- **`debate-codigo-pt-br`**: código e planejamento. Na etapa 1, o Gemini critica o plano antes de desenvolver, refatorar, corrigir ou melhorar. Na etapa 2, revisa o código pronto antes de publicar. O Claude confere cada crítica no código, aceita ou rejeita com prova e debate o que sobrar.

Nas duas skills o debate vai até não sobrar pendência de gravidade alta ou média, até deixar de render ou até no máximo 5 rodadas. Se a divergência continuar, prevalece o Claude, e as duas posições aparecem no relatório.

A nota segue uma régua fixa de cinco critérios e não decide a parada. No fim, uma avaliação final sem a memória do debate dá a nota da versão final, que o relatório compara com a nota da rodada 1.

## Requisitos

- Claude Code.
- [Antigravity CLI](https://antigravity.google/docs/cli) (`agy`) instalado, no PATH e com login feito. Para entrar, abra `agy` uma vez no terminal.
- Python 3.12 ou mais novo (só a biblioteca padrão).

## Instalação

No Claude Code:

```
/plugin marketplace add alexccastilho/debate-ia-pt-br
/plugin install debate-ia-pt-br@alexccastilho-debate
```

Se você também usa a skill `debate-ia-pt-br` no claude.ai, desative a cópia sincronizada no Claude Code para não ter duas versões com o mesmo nome. Para usar no claude.ai, baixe o ZIP da [última versão](https://github.com/alexccastilho/debate-ia-pt-br/releases) e envie na área de Skills das configurações do claude.ai. No claude.ai não há `agy`: a skill usa uma ferramenta MCP do Gemini ou o navegador, e o registro de leitura fica a cargo do Claude.

Para atualizar depois, rode no terminal e reinicie o Claude Code:

```
claude plugin marketplace update alexccastilho-debate
claude plugin update debate-ia-pt-br@alexccastilho-debate
```

## Como usar

Peça em linguagem comum, dentro do Claude Code:

- "Escreva o parecer sobre X **com debate**."
- "**Tira a prova com o Gemini** neste texto."
- "**Debate o plano** com o Antigravity antes de começar."
- "Antes de publicar, faz uma **revisão cruzada** do código com o Gemini."

O passo a passo, com exemplos, leitura do relatório e solução de problemas, está no [guia de uso](docs/uso.md).

## Sigilo

O que vai para o Gemini sai do seu computador e vai para o Google.

- **Documentos:** nomes, CPF, números de processo e dados de saúde de terceiros são trocados por rótulos antes do envio e restaurados só no fim, no seu computador.
- **Código:** o Claude avisa uma vez por repositório e escolhe o que enviar (o plano, o diff e os arquivos relacionados). Antes de enviar um arquivo, confere o nome com `scripts/sigilo.py` (`.env`, chaves, certificados e credenciais nunca vão). Senhas e tokens no conteúdo são trocados por `<REMOVIDO>`.
- **O Gemini não lê o seu disco.** O `agy` lê sem pedir licença as pastas marcadas como confiáveis e não oferece regra que bloqueie uma pasta específica. Por isso o `revisor.py` nega toda leitura de arquivo, e o revisor só vê o que está no prompt. A única coisa que ele pode rodar é o leitor de fonte oficial. Detalhes em [`docs/smoke-test.md`](docs/smoke-test.md).

## Limitações

- O Planalto e outros órgãos podem mudar o bloqueio de acesso automatizado a qualquer momento. Quando uma página recusa, o item fica como "NÃO LOCALIZADA" e vai para a lista de não conferidos.
- A lista de domínios aceitos fica em `scripts/fonte.py`. Sites onde qualquer pessoa publica (repositórios, páginas de pacotes, listas de e-mail) ficam de fora.
- A avaliação final custa uma chamada a mais por debate. No código, o pior caso é de 12 chamadas. Você pode pedir um teto menor de rodadas ou dispensar a avaliação final.
- O debate reduz erros, mas não substitui ler o texto oficial das normas centrais antes de protocolar uma peça.

## Licença

MIT. Veja [LICENSE](LICENSE).
