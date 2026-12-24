"""Gera uma distribuição fonte reproduzível, sem incorporar catálogos locais."""
from pathlib import Path
import argparse
import hashlib
from zipfile import ZipFile, ZipInfo, ZIP_STORED

ROOT = Path(__file__).resolve().parent
VERSION = "1.0.0"
ARQUIVOS = (
    "LICENSE", "README.md", "app.py", "relatorio_csv.py", "relatorio_markdown.py",
    "exemplo.json", "empacotar.py", "verificar_distribuicao.py",
    "docs/ENGENHARIA_REVERSA.md", "docs/specs/limite-de-sugestoes-cli.md",
    "docs/specs/texto-utf8-em-relatorios.md",
    "test_app.py", "test_data_sermao_cli.py", "test_datas_calendario.py",
    "test_json_size_limit.py", "test_limite_cli.py", "test_limite_sugestoes.py",
    "test_saida_csv.py", "test_saida_markdown.py", "test_seguranca_cli.py",
    "test_stdin.py", "test_temas_cli.py", "test_texto_utf8.py", "test_validation.py",
)


def empacotar(destino):
    with ZipFile(destino, "x", compression=ZIP_STORED) as archive:
        for nome in sorted(ARQUIVOS):
            caminho = ROOT / nome
            if not caminho.is_file() or caminho.is_symlink():
                raise ValueError(f"Fonte de distribuição inválida: {nome}")
            info = ZipInfo(nome, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, caminho.read_bytes())
    return hashlib.sha256(Path(destino).read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", nargs="?", default=f"ilustracoes-para-pregacao-{VERSION}.zip")
    args = parser.parse_args()
    print(empacotar(args.destino))
