import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")


class TextoUtf8Test(unittest.TestCase):
    def executar(self, entrada, opcoes):
        return subprocess.run(
            [sys.executable, str(APP), "-", *opcoes],
            input=json.dumps(entrada).encode("ascii"),
            capture_output=True, timeout=10,
        )

    @staticmethod
    def catalogo():
        return {"tema": "tema fictício", "data_sermao": "2026-12-08", "intervalo_dias": 30,
                "ilustracoes": [
                    {"titulo": "Ação fictícia 🌱", "resumo": "Resumo inventado",
                     "origem": "Fonte fictícia", "temas": ["tema fictício"]},
                    {"titulo": "Outro título", "resumo": "Texto de teste",
                     "origem": "Origem inventada", "temas": ["tema fictício"]},
                ]}

    def test_rejeita_texto_incompleto_sem_emitir_relatorio_parcial(self):
        for campo in ("titulo", "resumo", "origem"):
            for opcoes in ((), ("--csv",), ("--markdown",)):
                with self.subTest(campo=campo, opcoes=opcoes):
                    dados = self.catalogo()
                    dados["ilustracoes"][1][campo] = "VALOR-FICTICIO\ud800"
                    resultado = self.executar(dados, opcoes)
                    self.assertEqual(resultado.stdout, b"")
                    self.assertEqual(resultado.returncode, 2)
                    self.assertIn(campo.encode("ascii"), resultado.stderr)
                    self.assertNotIn(b"VALOR-FICTICIO", resultado.stderr)
                    self.assertNotIn(b"Traceback", resultado.stderr)

    def test_indica_campo_do_filtro_sem_repetir_o_valor(self):
        dados = self.catalogo()
        dados["tema"] = "CONSULTA-FICTICIA\ud800"
        filtro = self.executar(dados, ())
        self.assertEqual((filtro.returncode, filtro.stdout), (2, b""))
        self.assertIn(b"tema:", filtro.stderr)
        self.assertNotIn(b"CONSULTA-FICTICIA", filtro.stderr)

        dados = self.catalogo()
        dados["ilustracoes"][1]["temas"] = ["ETIQUETA-FICTICIA\udfff"]
        etiqueta = self.executar(dados, ())
        self.assertEqual((etiqueta.returncode, etiqueta.stdout), (2, b""))
        self.assertIn(b"temas:", etiqueta.stderr)
        self.assertNotIn(b"ETIQUETA-FICTICIA", etiqueta.stderr)

    def test_preserva_unicode_valido_e_nao_exige_campos_fora_do_tema(self):
        dados = self.catalogo()
        dados["ilustracoes"][1].update(temas=["outro tema"], resumo="\udfff")
        for opcoes in ((), ("--csv",), ("--markdown",)):
            with self.subTest(opcoes=opcoes):
                resultado = self.executar(dados, opcoes)
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
                self.assertEqual(resultado.stderr, b"")
                self.assertIn("Ação fictícia 🌱".encode("utf-8"), resultado.stdout)
                self.assertNotIn(b"Outro", resultado.stdout)
