# Usage guide

[Português](uso.md) | **English** | [Español](uso.es.md)

To install, see the [README](../README.en.md). The skills work in Brazilian Portuguese, and so do the messages and reports. This guide gives the original text with a translation.

## 1. Before the first debate

Check in the terminal:

```
python --version
agy models
```

Python must be 3.12 or newer. The second command should list the models. If it asks you to sign in, open `agy` once and sign in to your account.

## 2. Which skill to use

| You want to | Skill | Example request |
|---|---|---|
| Write or check a legal opinion, petition or document that cites statutes | `debate-ia-pt-br` | "Escreva o parecer sobre X com debate." |
| Have a plan criticized before coding | `debate-codigo-pt-br`, stage 1 | "Debate o plano com o Antigravity antes de começar." |
| Have finished code reviewed before publishing | `debate-codigo-pt-br`, stage 2 | "Faz uma revisão cruzada do código com o Gemini." |

Claude picks the skill from your request. To call one directly, type `/debate-ia-pt-br:debate-ia-pt-br` or `/debate-ia-pt-br:debate-codigo-pt-br`. For short texts and posts, a debate is not worth it.

## 3. Debating a document

1. State the goal, whom the document defends and the facts. Example: "Escreva com debate um parecer sobre o prazo de guarda de prontuário. Os fatos são estes: ..." (Write, with a debate, an opinion on how long medical records must be kept. These are the facts: ...).
2. Claude researches, drafts and replaces third-party data with labels.
3. Gemini criticizes the text and checks the citations at the official source.
4. Claude checks each criticism, then fixes the text or rejects the point with its source, and the debate goes on until it stops.
5. You get the clean document, with the real names restored, and a summary in the chat.

Always read the **não conferidos** (unchecked) list: it shows what was left out of the text for lack of a source.

## 4. Debating code

1. **Plan:** once the plan is ready and nothing has been implemented, ask for the plan debate. The first time in each repository, Claude warns you that excerpts will go to Google and waits for your yes.
2. **Implementation:** go ahead with the revised plan.
3. **Code:** before the final commit, push or release, ask for the cross-review. Claude runs the tests, sends the diff and related files, and reproduces each finding before accepting it.

The two stages are independent: you can ask for just one. The debate is an extra step and does not replace the tests or your own review.

## 5. Adjustments you can ask for

- "Com debate, no máximo 2 rodadas." (With a debate, at most 2 rounds.)
- "Com debate, sem a avaliação final." (With a debate, without the final evaluation.)
- "Não envie o arquivo X." (Do not send file X.)

## 6. How to read the report

- **Aceitos e rejeitados (accepted and rejected):** in the code debate, what changed and what was refused, with the reason.
- **Divergências finais (final disagreements):** both positions. Claude's decision stands, and you can change it.
- **Motivo da parada (why it stopped):** nothing pending, no progress, or the limit of 5 rounds.
- **Notas (scores):** five criteria from 0 to 2. With a high severity item open, the score cannot exceed 6. Compare the initial score with the one from the final evaluation.
- **Fontes lidas (sources read):** how many official pages the reviewer actually opened.

## 7. Common problems

| Message or sign | What to do |
|---|---|
| "[WinError 2]" or "No such file or directory: 'agy'" | `agy` is not installed or not on the PATH. Install the Antigravity CLI and open a new terminal. |
| "Abra o agy uma vez no terminal e entre na conta." (Open agy once and sign in.) | Open `agy`, sign in and ask again. |
| "Cota do modelo esgotada." (Model quota used up.) | Wait for the quota to reset. The plugin does not switch models on its own. |
| "O comando python não está no PATH" (python is not on the PATH) | Reinstall Python 3.12+ with the PATH option checked. |
| "rodada perdida" (round lost) | The reviewer tried a forbidden command. The script has already retried once, and Claude goes on with what it has. |
| "Tempo esgotado esperando o revisor (11 min)." (Timed out waiting for the reviewer.) | Ask again with fewer files or a shorter text. |
| "Comando fora da regra foi executado" (A command outside the rules was run) | Claude discards the round and tells you. Do not repeat it before you understand why. |
| A citation marked "NÃO LOCALIZADA" (not found) | The page refused access or does not contain the passage. Open the official site and check it yourself. |

## 8. Using the scripts in the terminal

In the repository folder, the scripts also work on their own:

```
# Read an official source and find a passage
python -I scripts/fonte.py https://www.planalto.gov.br/ccivil_03/leis/l8078.htm direitos básicos do consumidor

# The same for technical documentation
python -I scripts/fonte.py https://docs.python.org/3/library/json.html json.dumps --lista tecnica

# Check whether a file has a sensitive name (exit code 1 = do not send it)
python -I scripts/sigilo.py --checar .env src/app.py

# Send a prompt to the reviewer (the content goes to Google)
python -I scripts/revisor.py --modo codigo --prompt prompt.txt
```

`sigilo.py` checks only the file name. Before running `revisor.py` yourself, check the content and remove passwords and personal data.
