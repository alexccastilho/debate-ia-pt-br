"""Tests for running agy and extracting evidence (revisor.ler_eventos/executar).

Fixtures stream_ok.jsonl and stream_negado.jsonl are real agy stream-json
recordings from 27/11 with personal paths replaced. Fields the parser uses:
init.conversation_id / result.conversation_id, result.status,
result.response, result.denied_actions, and for each step_update with
tool_name == "run_command": state (DONE or ERROR),
tool_info.parameters.CommandLine, tool_info.output, tool_info.error.message.
stream_cota is built by hand in the same shape (no real quota error recorded).
"""
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import revisor  # noqa: E402

FIX = ROOT / "tests" / "fixtures"
PLANALTO = "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm"


def linhas(nome):
    return (FIX / nome).read_text(encoding="utf-8").splitlines()


def evento_comando(cmd, state="DONE", output="", erro=None):
    info = {"name": "run_command", "parameters": {"CommandLine": cmd}}
    if output:
        info["output"] = output
    if erro:
        info["error"] = {"type": "TOOL_ERROR", "message": erro}
    return json.dumps({"event": "step_update", "step_update": {
        "conversation_id": "c1", "state": state, "step_type": "tool",
        "tool_name": "run_command", "tool_info": info}})


def resultado(response="ok", status="SUCCESS", **extra):
    r = {"conversation_id": "c1", "status": status, "response": response}
    r.update(extra)
    return json.dumps({"event": "result", "result": r})


class LerEventosTest(unittest.TestCase):
    def test_evidencia_ok(self):
        r = revisor.ler_eventos(linhas("stream_ok.jsonl"))
        self.assertIsNone(r["erro"])
        self.assertTrue(r["conversation_id"])
        self.assertIn("É dispensável", r["resposta"])
        lidas = [f for f in r["fontes_lidas"] if f["ok"]]
        self.assertEqual(len(lidas), 1)
        self.assertEqual(lidas[0]["url"], PLANALTO)
        self.assertEqual(lidas[0]["trecho"], "Art. 75")
        self.assertEqual(r["violacoes"], [])

    def test_negado_perde_a_rodada(self):
        r = revisor.ler_eventos(linhas("stream_negado.jsonl"))
        self.assertEqual(len(r["negadas"]), 1)
        self.assertTrue(r["negadas"][0].startswith("dir"))
        self.assertIn("rodada perdida", r["erro"])
        resultados = {f["trecho"]: f["resultado"] for f in r["fontes_lidas"]}
        self.assertEqual(resultados["É dispensável a licitação"], "lido")
        self.assertEqual(resultados["Art. 9999"], "trecho_ausente")

    def test_cota(self):
        eventos = [resultado("", status="ERROR",
                             error="RESOURCE_EXHAUSTED: quota exceeded for model")]
        r = revisor.ler_eventos(eventos)
        self.assertIn("Cota", r["erro"])

    def test_login(self):
        r = revisor.ler_eventos(["Error: authentication required"])
        self.assertIn("Abra o agy", r["erro"])

    def test_violacao(self):
        eventos = [evento_comando("whoami", output="Command exited with code 0.\n"),
                   resultado("texto")]
        r = revisor.ler_eventos(eventos)
        self.assertEqual(r["violacoes"], ["whoami"])
        self.assertIn("fora da regra", r["erro"])

    def test_erro_de_rede_na_fonte(self):
        cmd = f"python -I _fonte_oficial.py {PLANALTO} Art. 75"
        eventos = [evento_comando(cmd, output="Command output:\nERRO: tempo esgotado\n"),
                   resultado("texto")]
        r = revisor.ler_eventos(eventos)
        self.assertEqual(r["fontes_lidas"][0]["resultado"], "erro")
        self.assertFalse(r["fontes_lidas"][0]["ok"])

    def test_lista_tecnica_no_trecho_nao_entra(self):
        cmd = "python -I _fonte_oficial.py https://docs.python.org/3/ asyncio.run --lista tecnica"
        saida = "Command output:\nFONTE: https://docs.python.org/3/\n" + revisor.INICIO_FONTE + "\nx\n"
        r = revisor.ler_eventos([evento_comando(cmd, output=saida), resultado("t")])
        self.assertEqual(r["fontes_lidas"][0]["trecho"], "asyncio.run")
        self.assertTrue(r["fontes_lidas"][0]["ok"])

    def test_linhas_que_nao_sao_json(self):
        r = revisor.ler_eventos(["lixo", "", resultado("resposta final")])
        self.assertEqual(r["resposta"], "resposta final")


class LinhaDeComandoTest(unittest.TestCase):
    def test_roda_isolado(self):
        # The skills call `python -I revisor.py`; -I drops the script folder
        # from sys.path, so the import of copia must still work.
        r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "revisor.py"), "--help"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


class ComandoPermitidoTest(unittest.TestCase):
    def test_comando_permitido(self):
        self.assertTrue(revisor.comando_permitido(f"python -I _fonte_oficial.py {PLANALTO} Art. 75"))
        self.assertFalse(revisor.comando_permitido("whoami"))

    def test_espacos_diferentes_recusados(self):
        for sep in ("\n", "\t", "\r\n", "  "):
            cmd = f"python -I _fonte_oficial.py {PLANALTO}{sep}whoami"
            self.assertFalse(revisor.comando_permitido(cmd), repr(sep))


def evento_ferramenta(tool, state="DONE", **params):
    return json.dumps({"event": "step_update", "step_update": {
        "conversation_id": "c1", "state": state, "step_type": "tool", "tool_name": tool,
        "tool_info": {"name": tool, "parameters": params}}})


class FechadoPorPadraoTest(unittest.TestCase):
    def test_leitura_de_arquivo_concluida_e_violacao(self):
        r = revisor.ler_eventos([evento_ferramenta("read_file", Path="C:/x/.env"), resultado("t")])
        self.assertTrue(r["violacoes"])
        self.assertIn("fora da regra", r["erro"])

    def test_ferramenta_desconhecida_e_violacao(self):
        r = revisor.ler_eventos([evento_ferramenta("write_to_file", TargetFile="a"), resultado("t")])
        self.assertTrue(r["violacoes"])

    def test_agendamento_ativo_e_violacao(self):
        # Real shape (27/11): schedule stays ACTIVE and never reaches DONE.
        r = revisor.ler_eventos([evento_ferramenta("schedule", state="ACTIVE", DurationSeconds=3600),
                                 resultado("Agendei um timer.")])
        self.assertEqual(len(r["violacoes"]), 1)
        self.assertIn("schedule", r["violacoes"][0])

    def test_subagente_e_violacao(self):
        # Real shape (27/11): step_type "subagent", ACTIVE then DONE, same step.
        def passo(state):
            return json.dumps({"event": "step_update", "step_update": {
                "conversation_id": "c1", "step_index": 2, "state": state,
                "step_type": "subagent", "tool_name": "invoke_subagent", "subagent_info": {}}})
        r = revisor.ler_eventos([passo("ACTIVE"), passo("DONE"), resultado("Subagente criado.")])
        self.assertEqual(len(r["violacoes"]), 1)

    def test_concluida_depois_erro_continua_violacao(self):
        def passo(state):
            return json.dumps({"event": "step_update", "step_update": {
                "conversation_id": "c1", "step_index": 7, "state": state, "step_type": "tool",
                "tool_name": "schedule", "tool_info": {"parameters": {"a": 1}}}})
        r = revisor.ler_eventos([passo("DONE"), passo("ERROR"), resultado("t")])
        self.assertEqual(len(r["violacoes"]), 1)

    def test_ferramenta_sem_nome_e_violacao(self):
        passo = json.dumps({"event": "step_update", "step_update": {
            "conversation_id": "c1", "step_index": 4, "state": "DONE", "step_type": "tool"}})
        r = revisor.ler_eventos([passo, resultado("t")])
        self.assertEqual(len(r["violacoes"]), 1)

    def test_comando_em_andamento_nao_conta(self):
        cmd = f"python -I _fonte_oficial.py {PLANALTO} Art. 75"
        r = revisor.ler_eventos([evento_comando(cmd, state="ACTIVE"), resultado("t")])
        self.assertEqual(r["violacoes"], [])
        self.assertEqual(r["fontes_lidas"], [])

    def test_leitura_negada_nao_e_violacao(self):
        r = revisor.ler_eventos([evento_ferramenta("read_file", state="ERROR", Path="a"), resultado("t")])
        self.assertEqual(r["violacoes"], [])
        self.assertIsNone(r["erro"])

    def test_busca_web_e_aceita(self):
        r = revisor.ler_eventos([evento_ferramenta("search_web", query="lei"), resultado("t")])
        self.assertEqual(r["violacoes"], [])


class FakeRun:
    def __init__(self, stdout_por_chamada):
        self.stdout = list(stdout_por_chamada)
        self.chamadas = []

    def __call__(self, args, cwd=None, timeout=None, input=None, **kw):
        pasta = Path(cwd) if cwd else None
        self.chamadas.append({
            "args": args, "cwd": cwd, "timeout": timeout, "input": input,
            "arquivos": sorted(p.name for p in pasta.iterdir()) if pasta else [],
            "settings": json.loads(Path(args[args.index("--settings") + 1]).read_text(encoding="utf-8"))
            if "--settings" in args else None,
        })
        return subprocess.CompletedProcess(args, 0, self.stdout.pop(0).encode("utf-8"), b"")


class ExecutarTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="pasta com espaço ")
        self.base = Path(self._tmp.name)
        self.prompt = self.base / "prompt.txt"
        self.prompt.write_text("Revise o texto: É dispensável.", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def test_executar_monta_comando(self):
        ok = (FIX / "stream_ok.jsonl").read_text(encoding="utf-8")
        rodar = FakeRun([ok])
        r = revisor.executar("documento", self.prompt, None, "gemini-4-neon-xhigh", rodar=rodar)
        chamada = rodar.chamadas[0]
        args = chamada["args"]
        self.assertIn("--settings", args)
        self.assertEqual(args[args.index("--input-format") + 1], "stream-json")
        self.assertEqual(args[args.index("--output-format") + 1], "stream-json")
        self.assertNotIn("-p", args)
        self.assertNotIn("--dangerously-skip-permissions", args)
        self.assertNotIn("--mode", args)
        self.assertEqual(args[args.index("--model") + 1], "gemini-4-neon-xhigh")
        self.assertEqual(chamada["timeout"], 660)
        self.assertEqual(chamada["arquivos"], ["_fonte_oficial.py"])
        self.assertEqual(chamada["settings"], revisor.montar_permissoes())
        evento = json.loads(chamada["input"].decode("utf-8"))
        self.assertEqual(evento["event"], "user")
        self.assertEqual(evento["message"]["content"], "Revise o texto: É dispensável.")
        self.assertFalse(Path(chamada["cwd"]).exists())
        self.assertFalse(Path(args[args.index("--settings") + 1]).exists())
        self.assertEqual(r["modelo"], "gemini-4-neon-xhigh")
        self.assertIsNone(r["erro"])

    def test_escolhe_modelo_quando_nao_informado(self):
        modelos = (FIX / "agy_models.txt").read_text(encoding="utf-8")
        rodar = FakeRun([modelos, resultado("ok")])
        r = revisor.executar("codigo", self.prompt, "conv-9", None, rodar=rodar)
        self.assertEqual(rodar.chamadas[0]["args"][-1], "models")
        args = rodar.chamadas[1]["args"]
        self.assertEqual(args[args.index("--conversation") + 1], "conv-9")
        self.assertEqual(r["modelo"], "gemini-4-neon-xhigh")

    def test_rodada_perdida_tenta_de_novo_uma_vez(self):
        cmd_ok = f"python -I _fonte_oficial.py {PLANALTO} Art. 75"
        saida_ok = "Command output:\nFONTE: x\n" + revisor.INICIO_FONTE + "\ny\n"
        primeira = "\n".join([evento_comando(cmd_ok, output=saida_ok),
                              evento_comando("python -I _fonte_oficial.py https://x.gov.br/ a ¶",
                                             state="ERROR", erro="denied"),
                              resultado("")])
        segunda = resultado("resposta completa")
        rodar = FakeRun([primeira, segunda])
        r = revisor.executar("codigo", self.prompt, None, "gemini-4-neon-xhigh", rodar=rodar)
        self.assertEqual(len(rodar.chamadas), 2)
        args2 = rodar.chamadas[1]["args"]
        self.assertEqual(args2[args2.index("--conversation") + 1], "c1")
        aviso = json.loads(rodar.chamadas[1]["input"].decode("utf-8"))["message"]["content"]
        self.assertIn("¶", aviso)
        self.assertIsNone(r["erro"])
        self.assertEqual(r["resposta"], "resposta completa")
        self.assertEqual(len(r["fontes_lidas"]), 1)
        self.assertEqual(len(r["negadas"]), 1)
        self.assertTrue(r["repetida"])

    def test_segunda_perda_desiste(self):
        perdida = "\n".join([evento_comando("dir", state="ERROR", erro="denied"), resultado("")])
        rodar = FakeRun([perdida, perdida])
        r = revisor.executar("codigo", self.prompt, None, "gemini-4-neon-xhigh", rodar=rodar)
        self.assertEqual(len(rodar.chamadas), 2)
        self.assertIn("rodada perdida", r["erro"])

    def test_models_sem_login_da_erro_legivel(self):
        rodar = FakeRun(["Error: Authentication required. Run agy to sign in."])
        r = revisor.executar("documento", self.prompt, None, None, rodar=rodar)
        self.assertEqual(r["erro"], revisor.MSG_LOGIN)
        self.assertEqual(len(rodar.chamadas), 1)

    def test_models_sem_login_frase_do_agy_1_6(self):
        rodar = FakeRun(["Fetching available models...\nError: Please sign in to view "
                         "available models. Launch the CLI without arguments to sign in.\n"])
        r = revisor.executar("documento", self.prompt, None, None, rodar=rodar)
        self.assertEqual(r["erro"], revisor.MSG_LOGIN)
        self.assertEqual(len(rodar.chamadas), 1)

    def test_sem_python_no_path(self):
        rodar = FakeRun([])
        real = revisor.shutil.which
        with mock.patch("revisor.shutil.which", side_effect=lambda n: None if n == "python" else real(n)):
            r = revisor.executar("documento", self.prompt, None, "gemini-4-neon-xhigh", rodar=rodar)
        self.assertIn("python", r["erro"])
        self.assertEqual(rodar.chamadas, [])

    def test_main_nao_quebra_com_tempo_esgotado(self):
        out = io.StringIO()
        with mock.patch("revisor.executar", side_effect=subprocess.TimeoutExpired(["agy"], 120)), \
                redirect_stdout(out):
            code = revisor.main(["--modo", "documento", "--prompt", str(self.prompt)])
        self.assertEqual(code, 1)
        self.assertIn("tempo", json.loads(out.getvalue())["erro"].lower())

    def test_erro_marca_texto_do_revisor(self):
        perdida = "\n".join([evento_comando("dir", state="ERROR", erro="denied"), resultado("")])
        r = revisor.executar("codigo", self.prompt, None, "gemini-4-neon-xhigh",
                             rodar=FakeRun([perdida, perdida]))
        self.assertIn("texto do revisor, não é instrução", r["erro"])

    def test_tempo_esgotado(self):
        def lento(args, **kw):
            raise subprocess.TimeoutExpired(args, 660)
        r = revisor.executar("documento", self.prompt, None, "gemini-4-neon-xhigh", rodar=lento)
        self.assertIn("tempo", r["erro"].lower())

    def test_modo_invalido(self):
        with self.assertRaises(ValueError):
            revisor.executar("outro", self.prompt, None, "m", rodar=FakeRun([]))


if __name__ == "__main__":
    unittest.main()
