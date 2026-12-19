# Debate IA PT-BR

[Português](README.md) | **English** | [Español](README.es.md)

A Claude Code plugin in which Gemini (through Antigravity) reviews Claude's work as an adversary. Claude writes and decides. Gemini only criticizes.

The plugin was made for Brazilian Portuguese: the skills, the review prompts and the reports are in that language, and legal sources are Brazilian official sites. This page explains it in English.

There are two skills:

- **`debate-ia-pt-br`**: documents, legal opinions and legal reasoning. Gemini checks each statute, precedent and figure by reading the official source (Planalto, courts, Chamber of Deputies, Senate, Public Prosecutor's Office). Claude accepts a "CONFIRMADA" (confirmed) only when there is a record that the page was actually read.
- **`debate-codigo-pt-br`**: code and planning. In stage 1, Gemini criticizes the plan before you build, refactor, fix or improve. In stage 2, it reviews the finished code before you publish. Claude checks each criticism against the code, accepts it or rejects it with proof, and debates what is left.

In both skills the debate runs until no high or medium severity item is pending, until it stops making progress, or for at most 5 rounds. If the disagreement remains, Claude's decision stands and the report shows both positions.

The score follows a fixed scale of five criteria and does not decide when to stop. At the end, a final evaluation with no memory of the debate scores the final version, and the report compares it with the round 1 score.

## Requirements

- Claude Code.
- [Antigravity CLI](https://antigravity.google/docs/cli) (`agy`) installed, on the PATH and signed in. To sign in, open `agy` once in the terminal.
- Python 3.12 or newer (standard library only).

## Installation

In Claude Code:

```
/plugin marketplace add alexccastilho/debate-ia-pt-br
/plugin install debate-ia-pt-br@alexccastilho-debate
```

If you also use the `debate-ia-pt-br` skill on claude.ai, turn off the synced copy in Claude Code so you don't have two versions with the same name. To use it on claude.ai, download the ZIP from the [latest release](https://github.com/alexccastilho/debate-ia-pt-br/releases) and upload it in the Skills area of the claude.ai settings. claude.ai has no `agy`: the skill uses a Gemini MCP tool or the browser, and Claude has to check the sources itself.

To update later, run this in the terminal and restart Claude Code:

```
claude plugin marketplace update alexccastilho-debate
claude plugin update debate-ia-pt-br@alexccastilho-debate
```

## How to use

Ask in plain language, inside Claude Code. The skills are described in Portuguese, so the Portuguese expressions in bold are the safest way to trigger them:

- "Escreva o parecer sobre X **com debate**." (Write the opinion on X with a debate.)
- "**Tira a prova com o Gemini** neste texto." (Double-check this text with Gemini.)
- "**Debate o plano** com o Antigravity antes de começar." (Debate the plan with Antigravity before starting.)
- "Antes de publicar, faz uma **revisão cruzada** do código com o Gemini." (Before publishing, cross-review the code with Gemini.)

The step-by-step instructions, with examples, how to read the report and troubleshooting, are in the [usage guide](docs/usage.en.md).

## Confidentiality

What goes to Gemini leaves your computer and goes to Google.

- **Documents:** names, CPF numbers (Brazilian taxpayer IDs), case numbers and health data of third parties are replaced with labels before sending and restored only at the end, on your computer.
- **Code:** Claude warns you once per repository and chooses what to send (the plan, the diff and related files). Before sending a file, it checks the name with `scripts/sigilo.py` (`.env`, keys, certificates and credentials are never sent). Passwords and tokens found in the content are replaced with `<REMOVIDO>` (removed).
- **Gemini does not read your disk.** `agy` reads folders marked as trusted without asking and offers no rule to block a specific folder. For that reason `revisor.py` denies every file read, and the reviewer sees only what is in the prompt. The only thing it can run is the official source reader. Details in [`docs/smoke-test.md`](docs/smoke-test.md) (in Portuguese).

## Limitations

- Planalto and other agencies may change how they block automated access at any time. When a page refuses, the item is marked "NÃO LOCALIZADA" (not found) and goes to the unchecked list.
- The list of accepted domains is in `scripts/fonte.py`. Sites where anyone can publish (repositories, package pages, mailing lists) are left out.
- The final evaluation costs one extra call per debate. For code, the worst case is 12 calls. You can ask for a lower round limit or skip the final evaluation.
- The debate reduces errors, but it does not replace reading the official text of the key statutes before filing a document.

## License

MIT. See [LICENSE](LICENSE).
