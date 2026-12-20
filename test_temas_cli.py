import json
import subprocess
import sys
import unittest
from pathlib import Path


APP = Path(__file__).resolve().with_name("app.py")


class TemasCliTest(unittest.TestCase):
    def executar(self, *opcoes, tema_json="paciência", etiqueta="fé"):
        def ilustracao(titulo, *temas):
            return {"titulo": titulo, "temas": list(temas), "resumo": "Resumo", "origem": "Fictícia"}

        entrada = {
            "tema": tema_json,
            "data_sermao": "2026-12-06",
            "intervalo_dias": 30,
            "ilustracoes": [
                ilustracao("A", etiqueta),
                ilustracao("B", "oração", "fé"),
                ilustracao("C", "oração"),
                ilustracao("D", "paciência"),
                ilustracao("E", "fé e oração"),
            ],
        }
        return subprocess.run(
            [sys.executable, str(APP), "-", *opcoes],
            input=json.dumps(entrada).encode("utf-8"),
            capture_output=True,
        )

    def test_combina_temas_sem_repetir_a_mesma_ilustracao(self):
        processo = self.executar("--tema", " FE ", "--tema", "OrAÇÃO")
        self.assertEqual(processo.returncode, 0, processo.stderr.decode("utf-8"))
        resultado = json.loads(processo.stdout)
        self.assertEqual([x["titulo"] for x in resultado["sugeridas"]], ["A", "B", "C"])

    def test_aplica_limite_global_depois_de_combinar_temas(self):
        processo = self.executar("--tema", "fé", "--tema", "oração", "--limite-sugestoes", "2")
        self.assertEqual(processo.returncode, 0, processo.stderr.decode("utf-8"))
        resultado = json.loads(processo.stdout)
        self.assertEqual([x["titulo"] for x in resultado["sugeridas"]], ["A", "B"])
        self.assertEqual(resultado["total_sugeridas"], 3)
        self.assertEqual(resultado["sugeridas_omitidas"], 1)

    def test_recusa_tema_vazio_sem_gerar_saida(self):
        processo = self.executar("--tema", " ")
        self.assertEqual(processo.returncode, 2)
        self.assertEqual(processo.stdout, b"")
        self.assertIn("Use texto não vazio.".encode("utf-8"), processo.stderr)

    def test_tema_deve_conservar_conteudo_apos_normalizacao(self):
        apenas_acento = "\u0301"
        for processo in (
            self.executar("--tema", apenas_acento),
            self.executar(tema_json=apenas_acento),
            self.executar(etiqueta=apenas_acento),
        ):
            with self.subTest(stderr=processo.stderr):
                self.assertEqual((processo.returncode, processo.stdout), (2, b""))
                self.assertIn(b"Use texto", processo.stderr)
