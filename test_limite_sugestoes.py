import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

from app import run

APP = Path(__file__).with_name("app.py")


class LimiteSugestoesTest(unittest.TestCase):
    def setUp(self):
        self.data = {
            "tema": "fé",
            "data_sermao": "2026-12-03",
            "intervalo_dias": 30,
            "ilustracoes": [
                {"titulo": titulo, "resumo": "Resumo", "origem": "Fonte", "temas": ["Fé"],
                 "ultimo_uso": "2026-11-28" if titulo == "C" else None}
                for titulo in ("B", "C", "A")
            ],
        }

    def test_limite_mantem_ordem_e_nao_trunca_historico(self):
        resultado = run({**self.data, "limite_sugestoes": 1})
        self.assertEqual([x["titulo"] for x in resultado["sugeridas"]], ["A"])
        self.assertEqual([x["titulo"] for x in resultado["usadas_recentemente"]], ["C"])
        self.assertEqual(resultado["total_sugeridas"], 2)
        self.assertEqual(resultado["sugeridas_omitidas"], 1)

    def test_sem_limite_preserva_contrato_e_limite_alto_nao_omite(self):
        original = run(self.data)
        self.assertEqual(set(original), {"sugeridas", "usadas_recentemente"})
        self.assertEqual([x["titulo"] for x in original["sugeridas"]], ["A", "B"])
        limitado = run({**self.data, "limite_sugestoes": 5})
        self.assertEqual(limitado["sugeridas"], original["sugeridas"])
        self.assertEqual(limitado["sugeridas_omitidas"], 0)

    def test_limite_invalido_e_rejeitado_antes_da_selecao(self):
        for valor in (0, -1, True, "1", None, 1.5):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                run({**self.data, "limite_sugestoes": valor, "ilustracoes": []})

    def test_csv_filtra_sugestoes_sem_perder_recentes(self):
        resultado = subprocess.run(
            [sys.executable, str(APP), "-", "--csv"],
            input=json.dumps({**self.data, "limite_sugestoes": 1}),
            capture_output=True, encoding="utf-8", check=True,
        )
        linhas = csv.DictReader(io.StringIO(resultado.stdout), delimiter=";")
        self.assertEqual([x["titulo"] for x in linhas], ["A", "C"])
