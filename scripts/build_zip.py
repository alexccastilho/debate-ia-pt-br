"""Build dist/debate-ia-pt-br-<version>.zip for upload to claude.ai.

Only the documents skill goes in: the code skill needs the local agy CLI,
which claude.ai does not have. The ZIP holds debate-ia-pt-br/SKILL.md with
"/" separators, LF line endings, a fixed date and fixed permissions, so the
same input gives the same entries on Windows and Linux.

Usage: python scripts/build_zip.py [--out dist]
"""
import argparse
import json
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = "debate-ia-pt-br"
FIXED_DATE = (1980, 1, 1, 0, 0, 0)  # the earliest date a ZIP entry can hold


def main(argv=None) -> str:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "dist"))
    args = ap.parse_args(argv)
    versao = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    origem = ROOT / "skills" / SKILL / "SKILL.md"
    destino = pathlib.Path(args.out) / f"{SKILL}-{versao}.zip"
    destino.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zf:
        info = zipfile.ZipInfo(f"{SKILL}/SKILL.md", date_time=FIXED_DATE)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.create_system = 3  # Unix, so the attributes below mean the same everywhere
        info.external_attr = 0o100644 << 16  # regular file, rw-r--r--
        zf.writestr(info, origem.read_bytes().replace(b"\r\n", b"\n"))
    print(destino)
    return str(destino)


if __name__ == "__main__":
    main()
