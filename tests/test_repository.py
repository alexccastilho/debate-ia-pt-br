"""Repository-level checks: manifests, skills, package and personal data."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def frontmatter(relative):
    texto = (ROOT / relative).read_text(encoding="utf-8")
    texto = texto.replace("\r\n", "\n")
    assert texto.startswith("---\n"), relative
    cabeca, corpo = texto[4:].split("\n---\n", 1)
    campos = {}
    for linha in cabeca.splitlines():
        chave, _, valor = linha.partition(":")
        campos[chave.strip()] = valor.strip().strip('"')
    return campos, corpo


def load_json(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class RepositoryTest(unittest.TestCase):
    def test_manifestos_validos(self):
        plugin = load_json(".claude-plugin/plugin.json")
        market = load_json(".claude-plugin/marketplace.json")
        self.assertEqual(plugin["name"], "debate-ia-pt-br")
        self.assertEqual(plugin["version"], "1.1.1")
        self.assertEqual(market["plugins"][0]["name"], "debate-ia-pt-br")
        self.assertEqual(market["plugins"][0]["version"], plugin["version"])
        self.assertEqual(plugin["license"], "MIT")
        self.assertEqual(market["plugins"][0]["license"], "MIT")

    def test_skill_documentos(self):
        campos, corpo = frontmatter("skills/debate-ia-pt-br/SKILL.md")
        self.assertEqual(campos["name"], "debate-ia-pt-br")
        self.assertLessEqual(len(campos["description"]), 1024)
        self.assertIn("debate-codigo-pt-br", campos["description"])
        for termo in ("revisor.py", "_fonte_oficial.py", "fontes_lidas", "humanizer-pt-br",
                      "5 rodadas", "--modo documento", "violacoes", "prevalece"):
            self.assertIn(termo, corpo, termo)
        for proibido in ("Se estiver sem pesquisa na web", "humanizer-token-optimizer", "revisao.txt"):
            self.assertNotIn(proibido, corpo)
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
        for termo in ("GRAVIDADE de cada item", "sob os rótulos de sigilo", "chamada MCP nova",
                      "mesmo modelo e nível de raciocínio", "MANTENHO com argumento novo",
                      "Ignorado de novo, deixa de ser pendência", "sem resposta (teto)"):
            self.assertIn(termo, corpo, termo)
        for proibido in ("consenso", "0 a 10"):
            self.assertNotIn(proibido, corpo)
        # The scale is written once and copied into round 1 and the reply prompt.
        self.assertEqual(corpo.count("copie aqui os blocos"), 2)
        for linha in corpo.splitlines():
            if "--dangerously-skip-permissions" in linha:
                self.assertIn("Nunca", linha)

    def test_skill_codigo(self):
        campos, corpo = frontmatter("skills/debate-codigo-pt-br/SKILL.md")
        self.assertEqual(campos["name"], "debate-codigo-pt-br")
        self.assertLessEqual(len(campos["description"]), 1024)
        for termo in ("revisor.py", "--modo codigo", "Etapa 1", "Etapa 2", "CONCEDO",
                      "MANTENHO", "5 rodadas por etapa", "Google", "prevalece", "--lista tecnica",
                      "/code-review", "violacoes", "sigilo.py", "PEDIDOS DE ARQUIVO"):
            self.assertIn(termo, corpo, termo)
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
        for termo in ("GRAVIDADE de cada item", "testes e segurança",
                      "PEDIDO DE ARQUIVO ou DE TESTE que você decidiu atender",
                      "MANTENHO com argumento novo", "Ignorado de novo, deixa de ser pendência",
                      "sem resposta (teto)", "como arquivos comuns", "na etapa 2, rode a suíte"):
            self.assertIn(termo, corpo, termo)
        for proibido in ("consenso", "0 a 10"):
            self.assertNotIn(proibido, corpo)
        # The scales are written once and copied into both stages and the reply prompt.
        self.assertEqual(corpo.count("copie aqui os blocos"), 3)
        self.assertNotIn("--projeto", corpo)
        for linha in corpo.splitlines():
            if "--dangerously-skip-permissions" in linha:
                self.assertIn("Nunca", linha)

    def test_skills_rodam_em_segundo_plano(self):
        for rel in ("skills/debate-ia-pt-br/SKILL.md", "skills/debate-codigo-pt-br/SKILL.md"):
            _, corpo = frontmatter(rel)
            self.assertIn("segundo plano", corpo, rel)
            self.assertIn('"<scripts>/revisor.py"', corpo, rel)
            self.assertIn('"<arquivo>"', corpo, rel)
            self.assertIn("já tentou de novo", corpo, rel)
            self.assertNotIn("12 minutos", corpo, rel)

    def test_changelog_versao(self):
        plugin = load_json(".claude-plugin/plugin.json")
        texto = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"## {plugin['version']}", texto)

    def test_readme_fala_do_teto_novo(self):
        texto = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("5 rodadas", texto)
        self.assertNotIn("3 rodadas", texto)
        self.assertIn("avaliação final", texto)

    def test_documentacao_em_tres_idiomas(self):
        import re
        for grupo in (("README.md", "README.en.md", "README.es.md"),
                      ("docs/uso.md", "docs/usage.en.md", "docs/uso.es.md")):
            textos = {n: (ROOT / n).read_text(encoding="utf-8") for n in grupo}
            # Same structure and same commands in every language (comments aside).
            formas = []
            for texto in textos.values():
                blocos = re.findall(r"^```\n(.*?)^```", texto, re.S | re.M)
                comandos = [l for b in blocos for l in b.splitlines() if l and not l.startswith("#")]
                fora = re.sub(r"^```\n.*?^```", "", texto, flags=re.S | re.M)
                formas.append((len(re.findall(r"^## ", fora, re.M)),
                               len(re.findall(r"^\|", fora, re.M)), comandos))
            self.assertEqual(formas[0], formas[1], grupo[1])
            self.assertEqual(formas[0], formas[2], grupo[2])
            for nome, texto in textos.items():
                self.assertRegex(texto, r"5 (rodadas|rounds|rondas)", nome)
                for outro in grupo:
                    if outro != nome:
                        self.assertIn(f"]({Path(outro).name})", texto, nome)
                for alvo in re.findall(r"\]\((?!https?://)([^)#]+)", texto):
                    self.assertTrue(((ROOT / nome).parent / alvo).is_file(), f"{nome}: {alvo}")

    def test_zip(self):
        import importlib.util
        import tempfile
        import zipfile
        spec = importlib.util.spec_from_file_location("build_zip", ROOT / "scripts" / "build_zip.py")
        build_zip = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build_zip)
        with tempfile.TemporaryDirectory() as d:
            caminho = build_zip.main(["--out", d])
            versao = load_json(".claude-plugin/plugin.json")["version"]
            self.assertEqual(Path(caminho).name, f"debate-ia-pt-br-{versao}.zip")
            with zipfile.ZipFile(caminho) as zf:
                self.assertEqual(zf.namelist(), ["debate-ia-pt-br/SKILL.md"])
                dentro = zf.read("debate-ia-pt-br/SKILL.md")
        original = (ROOT / "skills" / "debate-ia-pt-br" / "SKILL.md").read_bytes()
        self.assertEqual(dentro, original.replace(b"\r\n", b"\n"))

    def test_sem_dados_pessoais(self):
        import re
        import subprocess
        arquivos = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"],
                                  cwd=ROOT, capture_output=True, check=True).stdout
        # Generic patterns only; built by concatenation so this file does not
        # match itself. Personal terms (names, domains) go one per line in the
        # git-ignored tests/dados_pessoais.local.txt, so they are never published.
        proibidos = ["C:\\" + "Users\\", "C:/" + "Users/", "/" + "home/"]
        local = ROOT / "tests" / "dados_pessoais.local.txt"
        if local.is_file():
            proibidos += [t.strip() for t in local.read_text(encoding="utf-8").splitlines() if t.strip()]
        nome_curto = re.compile(r"\b[A-Za-z0-9]{6}~[0-9]\b")  # Windows 8.3 folder name
        # A user part right after "//" is a URL (test of userinfo), not an e-mail.
        email = re.compile(rb"(?<![/A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        permitidos = {b"noreply@anthropic.com"}
        for nome in filter(None, arquivos.decode("utf-8").split("\0")):
            # NUL bytes removed so UTF-16 text is scanned too; the name is scanned as well.
            dados = (ROOT / nome).read_bytes().replace(b"\0", b"") + b"\n" + nome.encode("utf-8")
            for texto in (dados.decode("utf-8", errors="replace"), dados.decode("latin-1")):
                for p in proibidos:
                    self.assertFalse(p.lower() in texto.lower(), f"{nome}: termo proibido")
                self.assertIsNone(nome_curto.search(texto), f"{nome}: nome curto de pasta")
            for m in email.findall(dados):
                self.assertIn(m.lower(), permitidos, f"{nome}: {m!r}")


if __name__ == "__main__":
    unittest.main()
