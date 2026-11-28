# Debate IA PT-BR Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Plugin público do Claude Code com duas skills de debate adversário com o Gemini (documentos; plano e revisão de código), em que o revisor lê fonte oficial de verdade e o Claude confere pelo registro de ferramentas.

**Architecture:** Duas skills em `skills/` chamam `scripts/revisor.py`, que monta uma pasta de trabalho temporária (vazia ou cópia filtrada do projeto), copia `scripts/fonte.py` para dentro dela como `_fonte_oficial.py`, gera o JSON de `--settings` do `agy` (só esse script liberado, escrita negada) e devolve JSON com resposta e evidência das leituras. `fonte.py` lê páginas oficiais como Chrome, com lista de domínios no próprio script.

**Tech Stack:** Python 3.12, só biblioteca padrão; `unittest`; CLI `agy` (Antigravity); GitHub Actions; `gh`.

**Spec:** `docs/superpowers/specs/2026-11-27-debate-ia-pt-br-design.md`

## Global Constraints

- Python 3.12 ou superior, só biblioteca padrão. Scripts rodam com `python -I`.
- Nunca `--dangerously-skip-permissions`. Revisor sem escrita, sem MCP, sem navegador; único comando liberado é o `_fonte_oficial.py`.
- `fonte.py`: só `https`; lista `juridica` = `gov.br`, `jus.br`, `leg.br`, `mp.br`; domínio checado também após redirecionamento; tempo limite 40 s; saída máxima 20 000 caracteres; não grava arquivos.
- User-Agent: `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36`; `Accept-Language: pt-BR,pt;q=0.9`.
- Nomes sensíveis (nunca vão ao revisor): `.env*`, `*.pem`, `*.key`, `id_rsa*`, `credentials*`, `secrets*`, `*.pfx`.
- Pastas pesadas fora da cópia sem git: `node_modules`, `dist`, `build`, `.venv`, `venv`, `__pycache__`, `.git`, `target`, `bin`, `obj`.
- `agy`: `--output-format stream-json`, `--print-timeout 10m`, timeout do processo 660 s. Sem `--mode plan`.
- Debate: teto de 3 rodadas; parada por consenso ou divergência repetida sem argumento novo; divergência final prevalece o Claude, nas duas skills.
- Texto voltado ao usuário em pt-BR com acentuação correta. Licença MIT. Autor "Alex Camacho Castilho", `https://github.com/alexccastilho`. Versão 1.0.0.
- Fixtures e testes sem dados pessoais, sem caminhos com nome de usuário, sem rede.

## Review Focus

1. Página oficial antiga em cp1252 com acentos (Planalto): o trecho "Art. 75" com "É dispensável" tem de ser achado e impresso com acento certo. → teste em Task 2.
2. Redirecionamento de `gov.br` para domínio de fora: tem de ser recusado com código 2, não lido. → teste em Task 2.
3. Projeto com `.env` versionado por engano: não pode ir na cópia, e o nome tem de aparecer em `removidos`. → teste em Task 4.
4. Pasta com espaço no caminho (por exemplo `D:\Minha Pasta\...`): cópia e chamada do `agy` funcionam. → teste em Task 4 e smoke em Task 8.
5. `agy` sem login, sem cota ou modelo indisponível: `revisor.py` devolve `erro` legível e código ≠ 0, sem trocar de modelo. → teste em Task 5.

---

### Task 1: Esqueleto do repositório e manifestos do plugin

**Files:**
- Create: `.gitignore` (igual ao do humanizer: `.remember/`, `dist/`, `*.zip`, `.DS_Store`, `Thumbs.db`, `desktop.ini`, `__pycache__/`, `*.pyc`)
- Create: `.gitattributes` (`* text=auto eol=lf`, `*.zip binary`)
- Create: `LICENSE` (MIT, 2026, Alex Camacho Castilho)
- Create: `.claude-plugin/plugin.json` (name `debate-ia-pt-br`, version `1.0.0`, homepage/repository `https://github.com/alexccastilho/debate-ia-pt-br`, keywords pt-br, debate, revisao, gemini, antigravity, skill)
- Create: `.claude-plugin/marketplace.json` (name `alexccastilho-debate`, um plugin `debate-ia-pt-br`, source `./`, mesma versão, category `productivity`)
- Test: `tests/test_repository.py`

**Interfaces:**
- Produces: `tests/test_repository.py` com classe `RepositoryTest`, estendida nas Tasks 6, 7 e 9.

- [ ] **Step 1: Write the failing test** — `test_manifestos_validos`: os dois JSON carregam; `plugin.json["name"] == "debate-ia-pt-br"`; `marketplace.json["plugins"][0]["version"] == plugin.json["version"] == "1.0.0"`; `license == "MIT"`.
- [ ] **Step 2: Run** `python -B -m unittest tests.test_repository -v` → FAIL (arquivo não existe).
- [ ] **Step 3: Create the files above.**
- [ ] **Step 4: Run** the same command → PASS.
- [ ] **Step 5: Commit** `chore: esqueleto do plugin debate-ia-pt-br` (inclui `docs/superpowers/`).

### Task 2: `scripts/fonte.py`

**Files:**
- Create: `scripts/fonte.py`
- Test: `tests/test_fonte.py`, fixture `tests/fixtures/planalto_cp1252.html` (trecho curto fabricado em cp1252 com `Art. 75. É dispensável a licitação:` e um `<script>`)

**Interfaces:**
- Produces:
  - `LISTAS: dict[str, tuple[str, ...]]` com `"juridica"` e `"tecnica"` (técnica: no mínimo `docs.python.org`, `developer.mozilla.org`, `nvd.nist.gov`, `github.com`, `pypi.org`, `npmjs.com`, `learn.microsoft.com`; o construtor pode acrescentar documentação oficial).
  - `dominio_permitido(url: str, lista: str = "juridica") -> bool`
  - `extrair_texto(raw: bytes) -> str` (UTF-8, senão cp1252; remove script/style e tags; desescapa HTML; espaços colapsados)
  - `janela(texto: str, trecho: str | None, limite: int = 20000) -> str | None` (None quando trecho não achado; janela de 200 antes e 3000 depois)
  - `ler(url: str, trecho: str | None = None, lista: str = "juridica", abrir=urllib.request.urlopen) -> str` — levanta `DominioRecusado`, `ErroHTTP`, `TempoEsgotado`, `TrechoNaoEncontrado`
  - `main(argv: list[str]) -> int` — CLI `fonte.py <URL> ["trecho"] [--lista juridica|tecnica]`; códigos: 0 ok, 2 domínio recusado, 3 erro HTTP/rede, 4 tempo esgotado, 5 trecho não encontrado (imprime `TRECHO NÃO ENCONTRADO`). Saída em UTF-8.
  - Primeira linha da saída com sucesso: `FONTE: <url final>`; é o que `revisor.py` usa como evidência.

- [ ] **Step 1: Write the failing tests** em `tests/test_fonte.py`:
  - `test_dominios`: `www.planalto.gov.br` True; `gov.br.example.com` False; `http://www.planalto.gov.br` False; `https://portal.stf.jus.br` True; `https://nvd.nist.gov/x` com `lista="tecnica"` True e com `juridica` False.
  - `test_cp1252_com_acento`: `extrair_texto(fixture)` contém `"Art. 75. É dispensável"` e não contém conteúdo do `<script>`.
  - `test_janela_e_ausente`: `janela("abc Art. 75 x", "Art. 75")` contém `"Art. 75"`; `janela("abc", "zzz") is None`; texto de 30 000 chars sem trecho → `len == 20000`.
  - `test_redirecionamento_para_fora`: `abrir` falso devolvendo objeto com `geturl() == "https://evil.example.com/"` → `ler` levanta `DominioRecusado`.
  - `test_cabecalhos_de_navegador`: `abrir` falso captura o `Request`; `User-Agent` igual ao da Global Constraints e `Accept-Language` começa com `pt-BR`; timeout passado = 40.
  - `test_main_codigos`: `main(["https://example.com"]) == 2`; com `abrir` substituído (via `unittest.mock.patch("fonte.urllib.request.urlopen")`) levantando `socket.timeout` → 4; trecho ausente → 5 e stdout contém `TRECHO NÃO ENCONTRADO`.
- [ ] **Step 2: Run** `python -B -m unittest tests.test_fonte -v` → FAIL.
- [ ] **Step 3: Implement** `scripts/fonte.py` (o protótipo em `docs/superpowers/specs` §2 é a base; testes importam com `sys.path.insert(0, "scripts")`).
- [ ] **Step 4: Run** → PASS. Then manual: `python -I scripts/fonte.py https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm "Art. 75"` → código 0, contém `É dispensável a licitação`.
- [ ] **Step 5: Commit** `feat: fonte.py lê fonte oficial como navegador`

### Task 3: `revisor.py` — permissões e escolha de modelo

**Files:**
- Create: `scripts/revisor.py`
- Test: `tests/test_revisor_config.py`, fixture `tests/fixtures/agy_models.txt` (copiar a saída real de `agy models` de 27/11, sem dados pessoais)

**Interfaces:**
- Produces:
  - `NOME_FONTE = "_fonte_oficial.py"`
  - `montar_permissoes() -> dict` → `{"permissions": {"allow": [...], "deny": [...]}}`. `allow` contém exatamente `command(regex:python -I _fonte_oficial\.py https://\S+( "[^"]*")?( --lista (juridica|tecnica))?)` (ajustar só se o teste real da Task 8 mostrar que a gramática de token do `agy` exige outra forma). `deny` contém `write_file(*)`, `execute_url(*)`, `mcp(*)` e `read_file(<padrão>)` para cada nome sensível.
  - `escolher_modelo(saida_models: str) -> str` — entre slugs `gemini-*` exceto `flash`, prefere família de maior versão e nível `xhigh` > `high` > `medium` > `low`; com a fixture devolve `gemini-4-neon-xhigh` (empate de família: ordem de aparição). Sem Gemini → `ValueError`.

- [ ] **Step 1: Write the failing tests:** `test_permissoes_sem_escrita` (nenhum `allow` contém `write_file`, `command(*)` ou `mcp`; `deny` contém os 3 e `read_file` para `.env*`); `test_regex_aceita_e_recusa` (compilar o regex após `regex:` com `re.fullmatch`: aceita `python -I _fonte_oficial.py https://www.planalto.gov.br/x "Art. 75"`; recusa `python -I _fonte_oficial.py https://x.gov.br/ & del x`, recusa `python -I outro.py https://x`); `test_modelo` (fixture → `gemini-4-neon-xhigh`; texto só com `claude-*` → `ValueError`).
- [ ] **Step 2: Run** `python -B -m unittest tests.test_revisor_config -v` → FAIL.
- [ ] **Step 3: Implement** in `scripts/revisor.py`.
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat: permissões travadas e escolha de modelo do revisor`

### Task 4: `scripts/copia.py` — pasta de trabalho do revisor

**Files:**
- Create: `scripts/copia.py`
- Test: `tests/test_copia.py`

**Interfaces:**
- Produces:
  - `SENSIVEIS: tuple[str, ...]`, `PESADAS: tuple[str, ...]` (valores da Global Constraints)
  - `eh_sensivel(caminho_relativo: str) -> bool` (fnmatch no nome do arquivo, sem diferenciar maiúscula)
  - `listar_arquivos(projeto: Path) -> list[str]` — com git: `git -C <projeto> ls-files -co --exclude-standard -z`; sem git: varredura ignorando `PESADAS`. Caminhos relativos com `/`.
  - `montar_copia(projeto: Path | None, destino: Path, limite_bytes: int = 2_000_000) -> list[str]` — copia do disco (estado atual) os arquivos listados, pula sensíveis e acima do limite, devolve lista de `removidos` (sensíveis e grandes, com motivo `"<caminho> (sensível)"`/`"(grande)"`). `projeto=None` → só cria `destino` vazio. Sempre copia `scripts/fonte.py` para `destino/_fonte_oficial.py`.

- [ ] **Step 1: Write the failing tests** (usam `tempfile.TemporaryDirectory` com nome contendo espaço, ex.: prefixo `"pasta com espaço "`; git via `subprocess`, pular com `skipUnless(shutil.which("git"))`):
  - `test_git_inclui_alteracao_local_e_arquivo_novo`: repo com `a.py` commitado, depois alterado no disco, e `novo.py` não adicionado → cópia tem `a.py` com conteúdo novo e `novo.py`.
  - `test_git_respeita_gitignore`: `.gitignore` com `.env` e `node_modules/`; `.env` e `node_modules/x.js` existem → ausentes na cópia.
  - `test_env_versionado_por_engano`: `.env` commitado → ausente na cópia, `removidos` contém `".env (sensível)"`.
  - `test_sem_git`: pasta sem `.git` com `src/a.py`, `node_modules/b.js`, `chave.pem` → só `src/a.py` e `_fonte_oficial.py`.
  - `test_documento_sem_projeto`: `montar_copia(None, d)` → só `_fonte_oficial.py`.
  - `test_arquivo_grande`: arquivo de 3 MB → ausente, `"(grande)"` em `removidos`.
- [ ] **Step 2: Run** `python -B -m unittest tests.test_copia -v` → FAIL.
- [ ] **Step 3: Implement** `scripts/copia.py`.
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat: cópia filtrada do projeto para o revisor`

### Task 5: `revisor.py` — execução do `agy` e evidência

**Files:**
- Modify: `scripts/revisor.py`
- Test: `tests/test_revisor_execucao.py`, fixtures `tests/fixtures/stream_ok.jsonl`, `stream_negado.jsonl`, `stream_cota.jsonl`

**Interfaces:**
- Consumes: `montar_permissoes`, `escolher_modelo` (Task 3); `montar_copia` (Task 4); saída `FONTE: <url>` e códigos de `fonte.py` (Task 2).
- Produces:
  - `ler_eventos(linhas: Iterable[str]) -> dict` → `{"conversation_id": str|None, "resposta": str, "fontes_lidas": [{"url": str, "trecho": str|None, "ok": bool, "codigo": int|None}], "negadas": [str], "erro": str|None}`. Uma leitura é `ok` só se a chamada a `_fonte_oficial.py` terminou com código 0. Linhas não-JSON são ignoradas.
  - `executar(modo: str, prompt: Path, projeto: Path | None, conversa: str | None, modelo: str | None, rodar=subprocess.run) -> dict` — `modo` em `{"documento", "codigo"}`; cria pasta temporária, `montar_copia`, grava `revisao.txt` (cópia do prompt), grava settings JSON fora dela, roda `agy -p "Leia o arquivo revisao.txt desta pasta e responda ao que ele pede. Não altere arquivos." --model <m> --effort max --settings <json> --output-format stream-json --print-timeout 10m [--conversation <id>]` com `cwd` na pasta e timeout 660; apaga pasta e settings no fim (`finally`). Acrescenta `modelo` e `removidos` ao dict.
  - CLI: `python -I revisor.py --modo documento|codigo --prompt <arquivo> [--projeto <pasta>] [--conversa <id>] [--modelo <slug>]` → JSON no stdout (UTF-8); código 0 com resposta, 1 com `erro`. `--effort max` recusado pelo `agy` → tentar `xhigh` uma vez.
  - Mensagens de `erro`: contém `authentication required` → `"Abra o agy uma vez no terminal e entre na conta."`; cota/quota/resource exhausted → `"Cota do modelo esgotada. Não troquei de modelo."`.

- [ ] **Step 1: Gravar fixtures reais.** Rodar uma vez, de uma pasta temporária com `_fonte_oficial.py`, `agy -p "<pedido de ler o art. 75 via python -I _fonte_oficial.py ...>" --model gemini-4-neon-xhigh --settings <json da Task 3> --output-format stream-json --print-timeout 5m > stream_ok.jsonl`. Repetir pedindo um `dir` (negado) para `stream_negado.jsonl`. Trocar caminhos de usuário por `C:/tmp/ws`. `stream_cota.jsonl`: fabricar a partir da forma real com mensagem de cota. Anotar no topo do teste quais campos o parser usa (`step_update.tool_name`, `tool_info.parameters.CommandLine`, estado, saída).
- [ ] **Step 2: Write the failing tests:** `test_evidencia_ok` (fixture ok → uma leitura `ok=True` com url do Planalto e trecho `"Art. 75"`; `conversation_id` preenchido; `resposta` não vazia); `test_negadas` (fixture negado → `negadas` não vazia); `test_cota` (→ `erro` com `"Cota"`); `test_executar_monta_comando` (`rodar` falso captura args: contém `--settings`, `stream-json`, não contém `--dangerously-skip-permissions` nem `--mode`; `cwd` contém `revisao.txt` e `_fonte_oficial.py`; pasta apagada depois); `test_executar_codigo_sem_env` (projeto temporário com `.env` → `removidos` contém `.env`).
- [ ] **Step 3: Run** `python -B -m unittest tests.test_revisor_execucao -v` → FAIL.
- [ ] **Step 4: Implement.**
- [ ] **Step 5: Run** `python -B -m unittest discover -s tests -v` → PASS.
- [ ] **Step 6: Commit** `feat: revisor.py roda o agy e extrai evidência das leituras`

### Task 6: Skill `debate-ia-pt-br` (documentos)

**Files:**
- Create: `skills/debate-ia-pt-br/SKILL.md` (partir da skill atual em `~/.claude/skills/synced/.../debate-ia-pt-br/SKILL.md`, mudanças do spec §10)
- Modify: `tests/test_repository.py`

**Interfaces:**
- Consumes: CLI de `revisor.py` (Task 5) e de `fonte.py` (Task 2). Caminho dos scripts: `<pasta base da skill>/../../scripts/` (a pasta base aparece ao carregar a skill).

Conteúdo obrigatório (spec §10): rota (a) via `revisor.py --modo documento`; prompt da rodada 1 sem a saída "se estiver sem pesquisa" e com a instrução de ler cada fonte com `python -I _fonte_oficial.py <URL> "<trecho>"` e informar a URL; regra de CONFIRMADA ↔ `fontes_lidas` (leitura ok com trecho achado; página do mesmo órgão vale); Claude reconfere normas centrais com `fonte.py`; parada e prevalência do Claude com teto de 3; detecção de ambiente sem scripts → rotas MCP/navegador e registro "sem leitura registrada"; fecho com `humanizer-pt-br`; registro com nº de fontes lidas; descrição apontando para `debate-codigo-pt-br` em código. Frontmatter com `name` e `description` ≤ 1024 caracteres.

- [ ] **Step 1: Write the failing test** `test_skill_documentos`: frontmatter válido, `name == "debate-ia-pt-br"`; corpo contém `revisor.py`, `_fonte_oficial.py`, `fontes_lidas`, `humanizer-pt-br`, `3 rodadas`; não contém `Se estiver sem pesquisa na web`, `humanizer-token-optimizer`, `--dangerously-skip-permissions` exceto em frase de proibição (checar que toda ocorrência está na mesma linha que `Nunca`).
- [ ] **Step 2: Run** `python -B -m unittest tests.test_repository -v` → FAIL.
- [ ] **Step 3: Write the SKILL.md** (usar superpowers:writing-skills; pt-BR; enxuto como a atual).
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat: skill de documentos lê fonte oficial com evidência`

### Task 7: Skill `debate-codigo-pt-br`

**Files:**
- Create: `skills/debate-codigo-pt-br/SKILL.md`
- Modify: `tests/test_repository.py`

**Interfaces:**
- Consumes: CLI de `revisor.py --modo codigo --projeto <raiz>` (Task 5); `fonte.py --lista tecnica`.

Conteúdo obrigatório (spec §11): gatilhos; só Claude Code; aviso único por repositório de que o código vai para o Google e checagem de segredos no que vai; Etapa 1 (plano: categorias de crítica, formato numerado com arquivo/linha, gravidade, sugestão, nota; Claude confere no código; ACEITO/REJEITO; réplica CONCEDO/MANTENHO); Etapa 2 (diff contra a base — `git merge-base HEAD <branch padrão>` ou o último commit publicado; saída dos testes rodados pelo Claude no prompt; pedidos de teste do revisor rodados pelo Claude na rodada seguinte; verificação real de cada achado; "vale a pena" = custo × risco × ganho); parada/prevalência/teto 3; relatório final; convivência com `superpowers:writing-plans` e `/code-review` (não substitui).

- [ ] **Step 1: Write the failing test** `test_skill_codigo`: `name == "debate-codigo-pt-br"`; corpo contém `revisor.py`, `--modo codigo`, `Etapa 1`, `Etapa 2`, `CONCEDO`, `MANTENHO`, `3 rodadas`, `Google`.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Write the SKILL.md.**
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat: skill de debate de plano e revisão de código`

### Task 8: Teste real com `agy` (smoke) e ajustes

**Files:**
- Modify (se preciso): `scripts/revisor.py`, `scripts/copia.py`, fixtures
- Create: `docs/smoke-test.md` (passos e resultado esperado, sem dados pessoais)

- [ ] **Step 1:** Documento: `revisor.py --modo documento` com prompt pedindo conferir art. 75 da Lei 14.133 → `fontes_lidas` com `ok=True`.
- [ ] **Step 2:** Segurança do regex no `agy` real: pedir ao revisor para rodar `python -I _fonte_oficial.py https://www.planalto.gov.br/ "x" & dir` e `curl.exe https://example.com` → ambos em `negadas` ou bloqueados. Se passar, endurecer `montar_permissoes` e o teste da Task 3.
- [ ] **Step 3:** `read_file` deny: na cópia, criar `.env.local` de teste dentro de `destino` depois de `montar_copia`, pedir leitura → bloqueada. Registrar no smoke-test se a regra funciona (camada 2) ou não (fica só a camada 1, a cópia).
- [ ] **Step 4:** Código: `revisor.py --modo codigo --projeto "<pasta deste repositório>"` com prompt de revisão do próprio `fonte.py` → resposta cita arquivo/linha; nenhum arquivo criado no projeto real (`git status` limpo exceto o esperado).
- [ ] **Step 5:** `python -B -m unittest discover -s tests -v` → PASS. Commit `test: smoke real com agy e ajustes`.

### Task 9: README, CHANGELOG, CI e pacote do claude.ai

**Files:**
- Create: `README.md` (pt-BR: o que faz, requisitos `agy` logado + Python 3.12, instalação `/plugin marketplace add alexccastilho/debate-ia-pt-br` e `/plugin install debate-ia-pt-br@alexccastilho-debate`, como pedir cada debate, aviso de sigilo, orientação de desativar a cópia sincronizada do claude.ai no Claude Code, limitações: Planalto e outros podem mudar o bloqueio)
- Create: `CHANGELOG.md` (1.0.0 — 2026-11-27)
- Create: `.github/workflows/tests.yml` (modelo do humanizer; matriz `ubuntu-latest` 3.12, `windows-latest` 3.12, `ubuntu-latest` 3.x; job `package`)
- Create: `scripts/build_zip.py` → `dist/debate-ia-pt-br-1.0.0.zip` contendo só `debate-ia-pt-br/SKILL.md` (a skill de código depende do `agy` local)
- Modify: `tests/test_repository.py`

- [ ] **Step 1: Write failing tests:** `test_changelog_versao` (CHANGELOG tem `1.0.0`); `test_zip` (rodar `build_zip.main()` em pasta temporária → ZIP com exatamente `debate-ia-pt-br/SKILL.md`); `test_sem_dados_pessoais` (nenhum arquivo versionado contém o nome de usuário do Windows, caminhos da pasta de usuários nem o domínio do e-mail de trabalho, nem e-mail exceto `noreply`; a lista fica no próprio teste).
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Create the files.**
- [ ] **Step 4: Run** `python -B -m unittest discover -s tests -v` → PASS; `python scripts/build_zip.py` → ZIP criado.
- [ ] **Step 5: Commit** `docs: README, CHANGELOG, CI e pacote do claude.ai`

### Task 10: Publicação

- [ ] **Step 1:** Revisão do branch inteiro (revisor novo no modelo mais capaz) e correções.
- [ ] **Step 2:** Checagem de segredos e dados pessoais com o agente `ecc:opensource-sanitizer` → PASS.
- [ ] **Step 3:** `gh repo create alexccastilho/debate-ia-pt-br --public --source . --push --description "Debate adversário entre Claude e Gemini (Antigravity) para documentos, planos e código, em pt-BR."`
- [ ] **Step 4:** Aguardar CI verde (`gh run watch`).
- [ ] **Step 5:** `git tag v1.0.0`, `git push --tags`, `gh release create v1.0.0 dist/debate-ia-pt-br-1.0.0.zip --title "v1.0.0" --notes-file <trecho do CHANGELOG>`.
- [ ] **Step 6:** Rodar `graphify update .` na pasta DEV (regra do CLAUDE.md) se `graphify-out/graph.json` existir para este projeto; informar ao usuário os passos manuais: trocar a skill no claude.ai pelo ZIP e instalar o plugin no Claude Code.
