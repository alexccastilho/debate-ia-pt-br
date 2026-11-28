# Changelog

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
