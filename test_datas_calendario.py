import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent


class DatasCalendarioTest(unittest.TestCase):
    def test_cli_rejeita_datas_fora_do_formato_em_ambos_os_campos(self):
        for alternativa in ("20261203", "2026-W49-4"):
            for campo in ("data_sermao", "ultimo_uso"):
                with self.subTest(alternativa=alternativa, campo=campo):
                    dados = {
                        "tema": "fé",
                        "data_sermao": "2026-12-03",
                        "intervalo_dias": 10,
                        "ilustracoes": [{
                            "titulo": "Exemplo", "resumo": "Resumo",
                            "origem": "Fonte", "temas": ["fé"],
                            "ultimo_uso": "2026-12-03",
                        }],
                    }
                    entrada = dados if campo == "data_sermao" else dados["ilustracoes"][0]
                    entrada[campo] = alternativa
                    resultado = subprocess.run(
                        [sys.executable, str(ROOT / "app.py"), "-"],
                        input=json.dumps(dados),
                        encoding="utf-8",
                        capture_output=True,
                    )
                    self.assertEqual(resultado.returncode, 2)
                    self.assertEqual(resultado.stdout, "")
                    self.assertIn(campo, resultado.stderr)
                    self.assertIn("AAAA-MM-DD", resultado.stderr)
