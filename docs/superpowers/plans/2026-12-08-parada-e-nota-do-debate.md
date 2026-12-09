# Parada por pendências e nota real do debate: plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** As duas skills passam a debater até 5 rodadas, param pela lista de pendências e medem a nota inicial e a final sem a memória do debate.

**Architecture:** Nada muda nos scripts. As regras vivem no texto de `skills/*/SKILL.md`; `tests/test_repository.py` garante que os termos obrigatórios estão lá e que as regras antigas saíram. Cada tarefa começa pelo teste que falha e termina com a suíte inteira passando.

**Tech Stack:** Markdown (skills), Python 3.12+ com `unittest` (só biblioteca padrão).

**Spec:** `docs/superpowers/specs/2026-12-08-parada-e-nota-do-debate-design.md`

## Global Constraints

- Texto das skills em pt-BR, no estilo curto que já têm: frases diretas, sem travessão de aparte, sem enchimento.
- `description` de cada skill continua com no máximo 1024 caracteres e não muda de sentido.
- `scripts/` não muda.
- Teto: `5 rodadas` (na skill de código, `5 rodadas por etapa`). A expressão `3 rodadas` não pode sobrar nas skills nem no `README.md`. No `CHANGELOG.md` ela fica só na seção 1.0.0, que é histórico.
- Régua: cinco critérios de 0 a 2; alta = 0, média = 1, só baixa ou nenhum = 2; com item de gravidade alta a nota `não passa de 6`.
- A régua de cada tipo de trabalho é escrita uma única vez na skill, num bloco próprio, e os prompts mandam copiar esse bloco. Assim ela fica igual na rodada 1, nas réplicas e na avaliação final.
- Nenhum arquivo versionado pode conter caminho de pasta de usuário nem e-mail (`test_sem_dados_pessoais`).
- Rodar testes com `python -m unittest discover -s tests`. Linha de base: 81 testes, OK.
- Commits no branch `parada-e-nota-do-debate`. Sem push, tag ou release.

## Review Focus

1. **Regra antiga sobrando ao lado da nova.** Quem lê a skill é um modelo: duas regras de parada no mesmo texto viram comportamento imprevisível. Coberto por `assertNotIn` nas tarefas 1 e 2.
2. **Régua diferente entre a rodada 1 e a avaliação final.** As notas deixam de ser comparáveis. Coberto pelo teste de que cada critério aparece uma única vez (tarefas 1 e 2).
3. **Uso no claude.ai, sem `agy`.** A avaliação final tem de funcionar pelas rotas MCP e navegador. Coberto pelo teste de `chat temporário` na tarefa 1.
4. **Avaliação final depois de restaurar os nomes reais.** Mandaria dados de terceiros ao Google. Coberto pelo teste de ordem na tarefa 1.
5. **Versão desencontrada entre manifestos, CHANGELOG e ZIP.** O plugin instala uma versão e o ZIP do claude.ai leva outra. Coberto na tarefa 3.

---

### Task 1: Skill de documentos

**Files:**
- Modify: `skills/debate-ia-pt-br/SKILL.md` (passos 2c, 4, 5, 6, 7 e 8)
- Test: `tests/test_repository.py` (`test_skill_documentos`)

**Interfaces:**
- Produces: os termos exatos abaixo, que a tarefa 2 repete na skill de código: `5 rodadas`, `pendência`, `Sem progresso`, `não passa de 6`, `Avaliação final`, `sem \`--conversa\``, `--modelo`, `Nunca invente nota`, `sem resposta`.

- [ ] **Step 1: Escrever os testes que falham**

Em `test_skill_documentos`, trocar `"3 rodadas"` por `"5 rodadas"` na lista de termos e acrescentar ao fim do método:

```python
        for termo in ("GRAVIDADE", "pendência", "Sem progresso", "não passa de 6",
                      "Avaliação final", "sem `--conversa`", "--modelo",
                      "Nunca invente nota", "sem resposta", "chat temporário",
                      "retratação"):
            self.assertIn(termo, corpo, termo)
        for proibido in ("3 rodadas", "nenhuma mudança material"):
            self.assertNotIn(proibido, corpo)
        for criterio in ("exatidão de normas, precedentes e dados", "lógica da argumentação",
                         "completude", "resposta às objeções previsíveis",
                         "clareza e adequação ao objetivo"):
            self.assertEqual(corpo.count(criterio), 1, criterio)
        self.assertLess(corpo.index("Avaliação final"), corpo.index("Restaure os nomes reais"))
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m unittest tests.test_repository.RepositoryTest.test_skill_documentos`
Expected: FAIL em `"5 rodadas"`.

- [ ] **Step 3: Reescrever a skill**

Mudanças, na ordem do arquivo:

- **Passo 2c (navegador):** a avaliação final abre conversa nova, em chat temporário quando houver; as duas abas são fechadas no fim.
- **Passo 4 (rodada 1):** a resposta do revisor passa a ser uma lista única de itens numerados, cada um com GRAVIDADE e a URL lida, cobrindo erros, citações INCORRETA e NÃO LOCALIZADA, lacunas e o contra-argumento mais forte. As citações CONFIRMADA continuam listadas com a URL. No fim, a nota pela régua. Logo antes do prompt, dois blocos novos, escritos uma só vez:

```
GRAVIDADE de cada item:
- alta: torna a conclusão errada. Norma inexistente, revogada, mal citada ou NÃO LOCALIZADA de que a conclusão depende.
- média: enfraquece sem invalidar. Lacuna relevante, citação secundária incorreta ou NÃO LOCALIZADA.
- baixa: forma, clareza, estilo, melhoria opcional.

RÉGUA DA NOTA: cinco critérios, cada um de 0 a 2; a nota é a soma.
1. exatidão de normas, precedentes e dados
2. lógica da argumentação
3. completude
4. resposta às objeções previsíveis
5. clareza e adequação ao objetivo
Em cada critério vale o pior item em aberto: alta = 0, média = 1, só baixa ou nenhum = 2. Com qualquer item de gravidade alta a nota não passa de 6. Informe a pontuação de cada critério e o número do item que justifica cada ponto perdido.
```

  O prompt da rodada 1 e o de réplica dizem "GRAVIDADE e RÉGUA DA NOTA: <copie os dois blocos acima>".
- **Passo 5 (arbitragem):** acrescentar que a nota é medida, nunca meta, e que soma ou teto que não batam com a régua vão ao relatório como vieram, com a ressalva.
- **Passo 6 (réplica):** tirar a frase "Se a rodada 1 não levou a nenhuma mudança material...". Itens novos numerados em sequência, sem repetir número. Substituir a linha de parada pelo bloco:

```
Pendência é: item de gravidade alta ou média ainda não arbitrado, ou aceito e ainda não visto corrigido pelo revisor; REJEITO de gravidade alta ou média sem resposta (CONCEDO ou MANTENHO).
Depois de arbitrar cada rodada, encerre no primeiro caso que valer:
1. Sem pendência. Item de gravidade baixa não segura: aceite e corrija, ou rejeite, e registre sem abrir rodada.
2. Sem progresso. Só da rodada 2 em diante: a resposta não resolveu pendência nem trouxe item de gravidade alta ou média ou argumento novo. Não vale enquanto houver REJEITO ignorado ainda por cobrar.
3. Teto: 5 rodadas.
MANTENHO sem argumento novo vira divergência final já na primeira vez: deixa de ser pendência, prevalece o Claude, com as duas posições registradas na entrega.
REJEITO ignorado: cobre uma vez na rodada seguinte. Ignorado de novo, ou no teto, vai ao relatório como "sem resposta".
O usuário pode pedir teto menor ou dispensar a avaliação final.
```

- **Passo novo "Avaliação final"**, entre a réplica e o fecho (renumerar fecho e entrega):
  - chamada nova, sem `--conversa`, com `--modelo <modelo da rodada 1>` e o mesmo prompt da rodada 1, trocando a V1 pelo texto final, ainda com os rótulos de sigilo;
  - nota inicial = rodada 1; nota final = esta chamada;
  - conferir as deduções das duas notas como qualquer crítica; o relatório mostra a nota como veio e, ao lado, as deduções não confirmadas com a prova; o Claude não recalcula;
  - não conta como rodada nem reabre o debate; erro de gravidade alta confirmado aqui é corrigido e registrado como "ajuste depois da avaliação final", com o aviso de que a nota é anterior a ele;
  - dispensada quando o debate não mudou nada ou só mudou por itens de gravidade baixa: vale a nota da última rodada; nota que subiu sem edição por item de gravidade alta ou média é retratação do revisor, não melhora do texto;
  - `violacoes`: descarte e avise; rodada perdida, cota ou rota fora do ar: registre "sem avaliação final" e mostre as notas da própria conversa, identificadas como tais. Nunca invente nota;
  - rotas (b) e (c): chamada MCP nova, ou conversa nova no navegador.
- **Entrega, item "Registro":** rodadas usadas e motivo da parada (sem pendência, sem progresso ou teto); nota de cada rodada; nota inicial e final por critério, com as deduções não confirmadas; rejeições sem resposta; aviso de que a nota é anterior à humanização.

- [ ] **Step 4: Rodar a suíte**

Run: `python -m unittest discover -s tests`
Expected: 81 testes, OK. (`test_zip` compara o ZIP com a skill e continua passando.)

- [ ] **Step 5: Commit**

```bash
git add skills/debate-ia-pt-br/SKILL.md tests/test_repository.py
git commit -m "feat: parada por pendências e avaliação final na skill de documentos"
```

### Task 2: Skill de código

**Files:**
- Modify: `skills/debate-codigo-pt-br/SKILL.md` (seções 2, 3, 4 e 5)
- Test: `tests/test_repository.py` (`test_skill_codigo`)

**Interfaces:**
- Consumes: os termos da tarefa 1 e os blocos de parada e de avaliação final de lá, adaptados.

- [ ] **Step 1: Escrever o teste que falha**

Em `test_skill_codigo`, trocar `"3 rodadas"` por `"5 rodadas por etapa"` e acrescentar ao fim:

```python
        for termo in ("GRAVIDADE", "pendência", "Sem progresso", "não passa de 6",
                      "Avaliação final", "sem `--conversa`", "--modelo",
                      "Nunca invente nota", "sem resposta", "retratação",
                      "RÉGUA DO PLANO", "RÉGUA DO CÓDIGO", "12 chamadas"):
            self.assertIn(termo, corpo, termo)
        self.assertNotIn("3 rodadas", corpo)
        for criterio in ("premissas sobre o código existente", "riscos e efeitos colaterais",
                         "completude e ordem dos passos", "correção e casos de borda",
                         "aderência ao plano aprovado", "simplicidade e custo de manutenção"):
            self.assertEqual(corpo.count(criterio), 1, criterio)
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m unittest tests.test_repository.RepositoryTest.test_skill_codigo`
Expected: FAIL em `"5 rodadas por etapa"`.

- [ ] **Step 3: Reescrever a skill**

- **Bloco de gravidade**, uma vez, antes da etapa 1: alta = bug que dá resultado errado ou perde dado, falha de segurança explorável, passo do plano que quebra o que existe; média = caso de borda sem tratamento, teste faltando para comportamento alterado, risco sem mitigação; baixa = forma, clareza, estilo, melhoria opcional.
- **Etapa 1:** no lugar de "NOTA de 0 a 10", o bloco `RÉGUA DO PLANO` com os critérios, nesta ordem: premissas sobre o código existente; riscos e efeitos colaterais; simplicidade; completude e ordem dos passos; testes e segurança. Mesma regra de pontuação e de teto da tarefa 1. A lista "Cubra: A) a F)" do prompt atual, que repete esses nomes, é trocada por "Cubra os cinco critérios da régua".
- **Etapa 2:** bloco `RÉGUA DO CÓDIGO`: correção e casos de borda; segurança; testes; aderência ao plano aprovado; simplicidade e custo de manutenção. A lista "Cubra: A) a E)" é trocada do mesmo modo.
- **Seção 4 (réplica e parada):** itens novos numerados em sequência, com gravidade e régua copiada. Bloco de parada da tarefa 1, com `5 rodadas por etapa` e uma terceira pendência: PEDIDO DE ARQUIVO ou DE TESTE que o Claude decidiu atender e ainda não enviou. Em "Sem progresso", a resposta também não pode ter trazido pedido novo a atender. Acrescentar: no pior caso são 12 chamadas (duas etapas de 5 rodadas mais a avaliação de cada uma); o usuário pode pedir teto menor ou dispensar a avaliação final.
- **Seção nova "Avaliação final"**, depois da parada: mesmas regras da tarefa 1, com o pacote de cada etapa. Etapa 1: cabeçalho, arquivos de contexto, arquivos pedidos e atendidos no debate, plano final. Etapa 2: cabeçalho, arquivos como estão agora, pedidos atendidos, plano aprovado, saída dos testes rodados de novo, diff final. Ajuste de código depois da avaliação: rodar a suíte de novo.
- **Seção 5 (relatório), item "Registro":** como na tarefa 1, sem a linha da humanização.

- [ ] **Step 4: Rodar a suíte**

Run: `python -m unittest discover -s tests`
Expected: 81 testes, OK.

- [ ] **Step 5: Commit**

```bash
git add skills/debate-codigo-pt-br/SKILL.md tests/test_repository.py
git commit -m "feat: parada por pendências e avaliação final na skill de código"
```

### Task 3: Versão 1.1.0 e documentação

**Files:**
- Modify: `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `README.md`, `CHANGELOG.md`
- Test: `tests/test_repository.py` (`test_manifestos_validos`, `test_zip` e um teste novo)

- [ ] **Step 1: Escrever os testes que falham**

Em `test_manifestos_validos`: `self.assertEqual(plugin["version"], "1.1.0")`.

Em `test_zip`, derivar o nome da versão:

```python
            versao = load_json(".claude-plugin/plugin.json")["version"]
            self.assertEqual(Path(caminho).name, f"debate-ia-pt-br-{versao}.zip")
```

Teste novo:

```python
    def test_readme_fala_do_teto_novo(self):
        texto = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("5 rodadas", texto)
        self.assertNotIn("3 rodadas", texto)
        self.assertIn("avaliação final", texto)
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m unittest tests.test_repository`
Expected: FAIL em `test_manifestos_validos` e em `test_readme_fala_do_teto_novo`.

- [ ] **Step 3: Atualizar os arquivos**

- `"version": "1.1.0"` nos dois manifestos.
- `README.md`, parágrafo "Nas duas skills o debate vai até...": o debate vai até não sobrar pendência de gravidade alta ou média, até deixar de render ou até 5 rodadas; na divergência final prevalece o Claude; ao fim, uma avaliação final sem a memória do debate dá a nota da versão final, comparada à nota da rodada 1. Em "Limitações", uma linha: a avaliação final custa uma chamada a mais por debate e pode ser dispensada.
- `CHANGELOG.md`, seção nova no topo `## 1.1.0 (2026-12-08)` com: teto de 5 rodadas; parada pela lista de pendências; régua de cinco critérios com gravidade definida e teto 6; avaliação final sem memória do debate; relatório com o motivo da parada. A seção 1.0.0 fica como está.

- [ ] **Step 4: Rodar a suíte e gerar o ZIP**

Run: `python -m unittest discover -s tests`
Expected: 82 testes, OK.

Run: `python scripts/build_zip.py`
Expected: imprime o caminho de `dist/debate-ia-pt-br-1.1.0.zip` (a pasta `dist/` não é versionada).

- [ ] **Step 5: Commit**

```bash
git add .claude-plugin README.md CHANGELOG.md tests/test_repository.py
git commit -m "chore: versão 1.1.0, README e CHANGELOG"
```

### Task 4: Conferência final

- [ ] **Step 1: Ler as duas skills inteiras, de ponta a ponta,** procurando regra contraditória, passo com número errado depois da renumeração e referência a "passo N" que ficou apontando para o lugar errado.
- [ ] **Step 2: Conferir o desenho item por item** contra o texto das skills (Objetivos, Gravidade, Régua, Regra de parada, Avaliação final, Relatório).
- [ ] **Step 3: Rodar** `python -m unittest discover -s tests` e `git status --short` (esperado: árvore limpa).
- [ ] **Step 4: Revisão do código pronto** com `/code-review` e, se o usuário quiser, com a etapa 2 da skill `debate-codigo-pt-br` instalada (ainda a 1.0.0).

Publicação (push, tag `v1.1.0`, release com o ZIP) fica para decisão do usuário.
