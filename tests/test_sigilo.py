"""Tests for scripts/sigilo.py: sensitive-name check and the reviewer's empty folder."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import sigilo  # noqa: E402


class SigiloTest(unittest.TestCase):
    def test_eh_sensivel(self):
        for nome in (".env", ".env.local", "a/b/ID_RSA", "x.PEM", "secrets.yaml", "c.pfx",
                     "k.key", "home/.ssh/config", ".aws/config", "infra/secrets/db.txt",
                     ".npmrc", ".netrc", ".pypirc", ".htpasswd", "a.p12", "b.jks",
                     "c.keystore", "d.ppk", "terraform.tfstate", "terraform.tfstate.backup",
                     "gcp-service-account.json", ".git-credentials", "id_ed25519", "cofre.kdbx",
                     "C:\\projeto\\.env", "prod.env", "chave.gpg", "wp-config.php",
                     "appsettings.Production.json", ".git/config"):
            self.assertTrue(sigilo.eh_sensivel(nome), nome)
        for nome in ("environment.py", "keyboard.py", "src/main.py", "tokenizer.py",
                     "docs/secretaria.md"):
            self.assertFalse(sigilo.eh_sensivel(nome), nome)

    def test_preparar_pasta_so_tem_o_leitor(self):
        with tempfile.TemporaryDirectory(prefix="pasta com espaço ") as d:
            destino = Path(d) / "revisor"
            sigilo.preparar_pasta(destino)
            self.assertEqual(sorted(p.name for p in destino.iterdir()), [sigilo.NOME_FONTE])
            self.assertEqual((destino / sigilo.NOME_FONTE).read_bytes(),
                             (ROOT / "scripts" / "fonte.py").read_bytes())

    def test_cli_checar(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = sigilo.main(["--checar", "src/app.py", "config/.env", "chave.pem"])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out.getvalue()), {"sensiveis": ["config/.env", "chave.pem"]})
        out = io.StringIO()
        with redirect_stdout(out):
            code = sigilo.main(["--checar", "src/app.py"])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
