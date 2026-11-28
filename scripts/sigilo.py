"""Secrecy helpers for the debate skills.

The reviewer never reads the disk: every file read is denied and Claude sends
the content it chooses. Before sending a file, Claude checks its name here.
preparar_pasta builds the reviewer's work folder, which holds only the
official-source reader.

Usage: python -I sigilo.py --checar <arquivo> [...]   (exit 1 if any is sensitive)
"""
import argparse
import fnmatch
import json
import shutil
import sys
from pathlib import Path

NOME_FONTE = "_fonte_oficial.py"
FONTE = Path(__file__).resolve().parent / "fonte.py"

# File names that hold secrets (matched case-insensitively against the name).
SENSIVEIS = (
    ".env*", "*.pem", "*.key", "*.pfx", "*.p12", "*.jks", "*.keystore", "*.ppk",
    "*.kdbx", "id_rsa*", "id_dsa*", "id_ecdsa*", "id_ed25519*", "credentials*",
    "secrets*", ".netrc", ".npmrc", ".pypirc", ".htpasswd", ".git-credentials",
    "*.tfstate", "*.tfstate.*", "*service-account*.json",
    "*.env", "*.gpg", "wp-config.php", "appsettings*.json",
)
# Folders whose whole content is secret, wherever they appear in the path.
PASTAS_SENSIVEIS = (".ssh", ".aws", ".azure", ".gnupg", ".kube", ".docker", "secrets", ".git")


def eh_sensivel(caminho: str) -> bool:
    partes = [p for p in caminho.replace("\\", "/").lower().split("/") if p]
    if not partes:
        return False
    if any(p in PASTAS_SENSIVEIS for p in partes[:-1]):
        return True
    return any(fnmatch.fnmatchcase(partes[-1], padrao) for padrao in SENSIVEIS)


def preparar_pasta(destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(FONTE, destino / NOME_FONTE)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Confere nomes de arquivo sensíveis.")
    parser.add_argument("--checar", nargs="+", required=True)
    args = parser.parse_args(argv)
    sensiveis = [c for c in args.checar if eh_sensivel(c)]
    print(json.dumps({"sensiveis": sensiveis}, ensure_ascii=False))
    return 1 if sensiveis else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
