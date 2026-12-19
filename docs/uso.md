# Guia de uso

**Português** | [English](usage.en.md) | [Español](uso.es.md)

Para instalar, veja o [README](../README.md).

## 1. Antes do primeiro debate

Confira no terminal:

```
python --version
agy models
```

O Python precisa ser 3.12 ou mais novo. O segundo comando deve listar os modelos. Se ele pedir login, abra `agy` uma vez e entre na sua conta.

## 2. Qual skill usar

| Você quer | Skill | Exemplo de pedido |
|---|---|---|
| Redigir ou conferir parecer, petição ou documento com normas | `debate-ia-pt-br` | "Escreva o parecer sobre X com debate." |
| Criticar um plano antes de programar | `debate-codigo-pt-br`, etapa 1 | "Debate o plano com o Antigravity antes de começar." |
| Revisar código pronto antes de publicar | `debate-codigo-pt-br`, etapa 2 | "Faz uma revisão cruzada do código com o Gemini." |

O Claude escolhe a skill pelo pedido. Para chamar direto, digite `/debate-ia-pt-br:debate-ia-pt-br` ou `/debate-ia-pt-br:debate-codigo-pt-br`. Para textos curtos e posts, o debate não compensa.

## 3. Debate de documento

1. Diga o objetivo, quem a peça defende e os fatos. Exemplo: "Escreva com debate um parecer sobre o prazo de guarda de prontuário. Os fatos são estes: ...".
2. O Claude pesquisa, redige e troca os dados de terceiros por rótulos.
3. O Gemini critica e confere as citações na fonte oficial.
4. O Claude confere cada crítica, corrige ou rejeita com a fonte, e o debate segue até a parada.
5. Você recebe o documento limpo, com os nomes reais restaurados, e um resumo no chat.

Leia sempre a lista de **não conferidos**: é o que ficou fora do texto por falta de fonte.

## 4. Debate de código

1. **Plano:** com o plano pronto e nada implementado, peça o debate do plano. Na primeira vez em cada repositório, o Claude avisa que trechos irão para o Google e espera o seu sim.
2. **Implementação:** siga com o plano revisado.
3. **Código:** antes do commit final, push ou release, peça a revisão cruzada. O Claude roda os testes, envia o diff e os arquivos relacionados, e reproduz cada achado antes de aceitar.

As duas etapas são independentes: você pode pedir só uma. O debate é um passo extra e não substitui os testes nem a sua revisão.

## 5. Ajustes que você pode pedir

- "Com debate, no máximo 2 rodadas."
- "Com debate, sem a avaliação final."
- "Não envie o arquivo X."

## 6. Como ler o relatório

- **Aceitos e rejeitados:** no debate de código, o que mudou e o que foi recusado, com o motivo.
- **Divergências finais:** as duas posições. Vale a decisão do Claude, e você pode mudá-la.
- **Motivo da parada:** sem pendência, sem progresso ou teto de 5 rodadas.
- **Notas:** cinco critérios de 0 a 2. Com item de gravidade alta em aberto, a nota não passa de 6. Compare a nota inicial com a da avaliação final.
- **Fontes lidas:** quantas páginas oficiais o revisor abriu de fato.

## 7. Problemas comuns

| Mensagem ou sinal | O que fazer |
|---|---|
| "[WinError 2]" ou "No such file or directory: 'agy'" | O `agy` não está instalado ou não está no PATH. Instale o Antigravity CLI e abra um terminal novo. |
| "Abra o agy uma vez no terminal e entre na conta." | Abra `agy`, faça login e peça de novo. |
| "Cota do modelo esgotada." | Espere a cota voltar. O plugin não troca de modelo sozinho. |
| "O comando python não está no PATH" | Reinstale o Python 3.12+ com a opção de PATH marcada. |
| "rodada perdida" | O revisor tentou um comando proibido. O script já tentou de novo uma vez, e o Claude segue com o que tem. |
| "Tempo esgotado esperando o revisor (11 min)." | Peça de novo com menos arquivos ou com um texto menor. |
| "Comando fora da regra foi executado" | O Claude descarta a rodada e avisa você. Não repita sem entender o motivo. |
| Citação "NÃO LOCALIZADA" | A página recusou o acesso ou não tem o trecho. Abra o site oficial e confira você mesmo. |

## 8. Uso dos scripts no terminal

Na pasta do repositório, os scripts também funcionam sozinhos:

```
# Ler uma fonte oficial e achar um trecho
python -I scripts/fonte.py https://www.planalto.gov.br/ccivil_03/leis/l8078.htm direitos básicos do consumidor

# O mesmo para documentação técnica
python -I scripts/fonte.py https://docs.python.org/3/library/json.html json.dumps --lista tecnica

# Conferir se um arquivo tem nome sensível (código de saída 1 = não envie)
python -I scripts/sigilo.py --checar .env src/app.py

# Enviar um prompt ao revisor (o conteúdo vai para o Google)
python -I scripts/revisor.py --modo codigo --prompt prompt.txt
```

`sigilo.py` confere só o nome do arquivo. Antes de rodar o `revisor.py` por conta própria, confira o conteúdo e tire senhas e dados pessoais.
