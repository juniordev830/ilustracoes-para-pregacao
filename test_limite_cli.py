import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

APP = Path(__file__).with_name("app.py")
DADOS = dict(
    tema="Exemplo", data_sermao="2026-11-07", intervalo_dias=30, limite_sugestoes=2,
    ilustracoes=[
        dict(titulo=titulo, resumo="Fictício", origem="Exemplo", temas=["Exemplo"], ultimo_uso=dia)
        for titulo, dia in [("B", None), ("A", None), ("Recente", "2026-11-02")]
    ],
)


class LimiteCliTest(unittest.TestCase):
    def cli(self, *args, entrada="-"):
        return subprocess.run(
            [sys.executable, str(APP), str(entrada), *args],
            input=json.dumps(DADOS).encode(), capture_output=True, timeout=5,
        )

    def test_substitui_limite_do_arquivo_sem_alterar_a_fonte(self):
        with tempfile.TemporaryDirectory() as pasta:
            entrada = Path(pasta) / "ilustracoes.json"
            original = json.dumps(DADOS).encode()
            entrada.write_bytes(original)
            resultado = self.cli("--limite-sugestoes", "1", entrada=entrada)
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            self.assertEqual(entrada.read_bytes(), original)
        selecao = json.loads(resultado.stdout)
        self.assertEqual([item["titulo"] for item in selecao["sugeridas"]], ["A"])
        self.assertEqual([item["titulo"] for item in selecao["usadas_recentemente"]], ["Recente"])
        self.assertEqual((selecao["total_sugeridas"], selecao["sugeridas_omitidas"]), (2, 1))

    def test_opcao_funciona_tambem_em_markdown_e_csv(self):
        csv_result = self.cli("--limite-sugestoes", "1", "--csv")
        self.assertEqual(csv_result.returncode, 0, csv_result.stderr)
        leitor = csv.DictReader(io.StringIO(csv_result.stdout.decode()), delimiter=";")
        self.assertEqual([linha["titulo"] for linha in leitor], ["A", "Recente"])
        markdown = self.cli("--limite-sugestoes", "1", "--markdown")
        self.assertEqual(markdown.returncode, 0, markdown.stderr)
        self.assertIn("Recente", markdown.stdout.decode())
        self.assertNotIn("### B", markdown.stdout.decode())

    def test_valida_limite_separadamente(self):
        for entrada in ("0", "-2", "1.5"):
            with self.subTest(entrada=entrada):
                resultado = self.cli("--limite-sugestoes", entrada)
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, b"")
        resultado = self.cli()
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(len(json.loads(resultado.stdout)["sugeridas"]), 2)
