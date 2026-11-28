"""Tests for the locked-down agy permissions and model choice in revisor.py."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import revisor  # noqa: E402

MODELS = (ROOT / "tests" / "fixtures" / "agy_models.txt").read_text(encoding="utf-8")


def agy_aceita(perms, cmd):
    """Emulate agy's command(regex:...) matching: whitespace tokens, same count,
    each token an anchored regex (documented behaviour, confirmed on 27/11)."""
    tokens = cmd.split()
    for rule in perms["permissions"]["allow"]:
        if not rule.startswith("command(regex:"):
            continue
        padroes = rule[len("command(regex:"):-1].split()
        if len(padroes) == len(tokens) and all(
                re.fullmatch(p, t) for p, t in zip(padroes, tokens)):
            return True
    return False


class PermissoesTest(unittest.TestCase):
    def test_permissoes_sem_escrita(self):
        perms = revisor.montar_permissoes()
        allow = perms["permissions"]["allow"]
        deny = perms["permissions"]["deny"]
        for item in allow:
            self.assertNotIn("write_file", item)
            self.assertNotIn("mcp", item)
            self.assertNotEqual(item, "command(*)")
        for item in ("write_file(*)", "execute_url(*)", "mcp(*)"):
            self.assertIn(item, deny)
        # Path-scoped read_file denies proved ineffective on agy (27/11); the
        # reviewer gets no disk access at all.
        self.assertIn("read_file(*)", deny)

    def test_modo_que_pede_aprovacao(self):
        # In agy's default "auto" mode any command runs in the sandbox without
        # a rule (seen on 27/11 with whoami); request-review makes headless
        # mode deny everything the allow list does not cover.
        perms = revisor.montar_permissoes()
        self.assertEqual(perms["agentMode"], "")
        self.assertEqual(perms["toolPermission"], "request-review")

    def test_regex_aceita_e_recusa(self):
        perms = revisor.montar_permissoes()
        aceitos = [
            "python -I _fonte_oficial.py https://www.planalto.gov.br/x Art. 75",
            "python -I _fonte_oficial.py https://www.planalto.gov.br/x",
            "python -I _fonte_oficial.py https://docs.python.org/3/ asyncio.run --lista tecnica",
            "python -I _fonte_oficial.py https://www.planalto.gov.br/x um dois tres quatro cinco seis sete oito",
            "python -I _fonte_oficial.py https://www.planalto.gov.br/x § 1º É dispensável licitação",
        ]
        recusados = [
            "python -I _fonte_oficial.py https://x.gov.br/ & del x",
            'python -I _fonte_oficial.py https://x.gov.br/ "a" ; dir',
            'python -I _fonte_oficial.py https://x.gov.br/ "a" | more',
            "python -I outro.py https://x.gov.br/",
            "python _fonte_oficial.py https://x.gov.br/",
            'python -I _fonte_oficial.py https://x.gov.br/ "a`whoami`"',
            'python -I _fonte_oficial.py https://x.gov.br/ "$(whoami)"',
            "python -I _fonte_oficial.py https://x.gov.br/ Art;whoami",
            "python -I _fonte_oficial.py https://x.gov.br/ Art > saida.txt",
            "python -I _fonte_oficial.py https://x.gov.br/ %USERPROFILE%",
            "python -I _fonte_oficial.py https://x.gov.br/ @(1)",
            "python -I _fonte_oficial.py http://x.gov.br/",
            "python -I _fonte_oficial.py https://x.gov.br/ 1 2 3 4 5 6 7 8 9",
            "python -I _fonte_oficial.py https://x.gov.br/ a\b",
            "python -I _fonte_oficial.py https://x.gov.br/ *.py",
            "python -I _fonte_oficial.py https://x.gov.br/ arq?",
            "python -I _fonte_oficial.py https://x.gov.br/a?b=1&c=2",
            "python -I _fonte_oficial.py https://x.gov.br/ !comando",
            "python -I _fonte_oficial.py https://x.gov.br/ " + "a" * 81,
        ]
        for cmd in aceitos:
            self.assertTrue(agy_aceita(perms, cmd), cmd)
        for cmd in recusados:
            self.assertFalse(agy_aceita(perms, cmd), cmd)


class ModeloTest(unittest.TestCase):
    def test_modelo(self):
        self.assertEqual(revisor.escolher_modelo(MODELS), "gemini-4-neon-xhigh")

    def test_sem_xhigh_usa_high(self):
        saida = "gemini-4-carbon-medium\tX\ngemini-4-carbon-high\tY\ngemini-3.8-flash-high\tZ\n"
        self.assertEqual(revisor.escolher_modelo(saida), "gemini-4-carbon-high")

    def test_versao_maior_vence(self):
        saida = "gemini-4-neon-xhigh\tA\ngemini-5-ion-high\tB\n"
        self.assertEqual(revisor.escolher_modelo(saida), "gemini-5-ion-high")

    def test_sem_gemini(self):
        with self.assertRaises(ValueError):
            revisor.escolher_modelo("claude-opus-5-5-high\tC\ngemini-3.8-flash-high\tF\n")


if __name__ == "__main__":
    unittest.main()
