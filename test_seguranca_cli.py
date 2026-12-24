import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
EXAMPLE = (ROOT / "exemplo.json").read_bytes()


def cli(payload=None, *flags, path="-"):
    return subprocess.run([sys.executable, str(ROOT / "app.py"), path, *flags],
                          input=payload, capture_output=True, timeout=5)


class SegurancaCliTest(unittest.TestCase):
    def assert_erro_privado(self, result):
        self.assertEqual((result.returncode, result.stdout), (2, b""))
        self.assertNotIn(b"PRIVADO-FICTICIO", result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)

    def test_chave_repetida_e_caminho_nao_vazam(self):
        self.assert_erro_privado(cli(b'{"PRIVADO-FICTICIO": 1, "PRIVADO-FICTICIO": 2}'))
        with tempfile.TemporaryDirectory() as folder:
            self.assert_erro_privado(cli(path=str(Path(folder) / "PRIVADO-FICTICIO.json")))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Requer FIFO POSIX")
    def test_fifo_e_link_simbolico_recusados(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            arquivo = root / "catalogo.json"
            arquivo.write_bytes(EXAMPLE)
            (root / "link").symlink_to(arquivo)
            os.mkfifo(root / "fila")
            for path in (root / "link", root / "fila", root):
                with self.subTest(path=path.name):
                    self.assert_erro_privado(cli(path=str(path)))
            self.assertEqual(arquivo.read_bytes(), EXAMPLE)

    def test_controles_perigosos_em_todos_os_formatos(self):
        for campo in ("titulo", "resumo", "origem"):
            for controle in ("\x00", "\x1b", "\x7f", "\x85", "\x9b"):
                for flags in ((), ("--csv",), ("--markdown",)):
                    with self.subTest(campo=campo, controle=repr(controle), flags=flags):
                        dados = json.loads(EXAMPLE)
                        dados["ilustracoes"][0][campo] += controle + "PRIVADO-FICTICIO"
                        self.assert_erro_privado(cli(json.dumps(dados).encode(), *flags))

    def test_limites_e_utf8_invalido(self):
        for payload in (b"\xff", EXAMPLE + b" " * (1_000_001 - len(EXAMPLE))):
            self.assert_erro_privado(cli(payload))
        result = cli(EXAMPLE + b" " * (1_000_000 - len(EXAMPLE)))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(json.loads(result.stdout)["sugeridas"]), 1)
