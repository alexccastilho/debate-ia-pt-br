# Changelog

## 1.1.1 (2026-12-18)

### Corrigido

- Sem login no `agy` 1.6, o `revisor.py` dizia "nenhum modelo Gemini disponível". Agora pede para abrir o `agy` e entrar na conta.

### Documentação

- README em português, inglês e espanhol.
- Guia de uso nos três idiomas (`docs/uso.md`, `docs/usage.en.md`, `docs/uso.es.md`): exemplos de pedido, leitura do relatório, problemas comuns e uso dos scripts no terminal. O funcionamento do plugin não mudou.

## 1.1.0 (2026-12-08)

### Mudou

- Teto de 5 rodadas (por etapa, no debate de código), no lugar de 3.
- A parada passa a depender da lista de pendências: item de gravidade alta ou média em aberto, rejeição sem resposta e, no código, pedido de arquivo ou teste por atender. O debate também encerra quando uma rodada não traz progresso.
- A nota segue uma régua de cinco critérios, de 0 a 2 cada um, com gravidade (alta, média, baixa) definida. Com item de gravidade alta a nota não passa de 6. A nota mede o trabalho e não decide a parada.
- O relatório informa o motivo da parada, a nota de cada rodada e as rejeições sem resposta.

### Novo

- Avaliação final: uma chamada nova, sem a memória do debate e com o mesmo modelo, dá a nota da versão final pelo mesmo prompt da rodada 1. O relatório compara as duas notas e mostra as deduções que não se confirmaram.

## 1.0.0 (2026-11-27)

Primeira versão como plugin do Claude Code, a partir da skill `debate-ia-pt-br` do claude.ai.

### Novo

- Skill `debate-codigo-pt-br`: debate do plano antes de desenvolver, refatorar, corrigir ou melhorar, e revisão do código antes de publicar. O Gemini critica, o Claude confere cada ponto no código e decide. Teto de 3 rodadas; na divergência final prevalece o Claude.
- `scripts/fonte.py`: lê página oficial apresentando-se como navegador Chrome (o Planalto recusa robôs). Só `https`, só domínios da lista (jurídica: `gov.br`, `jus.br`, `leg.br`, `mp.br`; técnica: documentação oficial e bases de vulnerabilidades), com cada redirecionamento conferido.
- `scripts/revisor.py`: chama o Gemini pelo `agy` com permissões travadas e devolve, além da resposta, o registro de quais fontes o revisor leu de fato (`fontes_lidas`).
- `scripts/sigilo.py`: confere nomes de arquivo sensíveis antes de enviar.
- `fonte.py` recusa endereço que aponte para rede interna (intranet de órgão público com nome em `gov.br` ou `jus.br`) e conecta no endereço conferido.

### Mudou

- O revisor não responde mais de memória: cada norma marcada como CONFIRMADA precisa de leitura registrada da fonte oficial.
- O revisor não tem acesso ao disco. O texto vai pela entrada padrão e toda leitura de arquivo é negada, porque o `agy` lê sem pedir licença as pastas marcadas como confiáveis (detalhes em `docs/smoke-test.md`).
- Divergência final nos documentos: prevalece o Claude, com teto de 3 rodadas.
