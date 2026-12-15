import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

APP = Path(__file__).with_name("app.py")
DADOS = {
    "tema": "Serviço",
    "data_sermao": "2026-12-04",
    "intervalo_dias": 7,
    "ilustracoes": [{
        "titulo": "Ilustração sintética", "resumo": "Um exemplo fictício.",
        "origem": "Dados de teste", "temas": ["Serviço"], "ultimo_uso": "2026-12-01",
    }],
}


class DataSermaoCliTest(unittest.TestCase):
    def executar(self, entrada, *args, dados=None):
        return subprocess.run(
            [sys.executable, str(APP), str(entrada), *args],
            input=json.dumps(dados) if dados is not None else None,
            encoding="utf-8", capture_output=True,
        )

    def test_nova_data_atualiza_classificacao_sem_alterar_arquivo(self):
        with tempfile.TemporaryDirectory() as pasta:
            entrada = Path(pasta) / "dados.json"
            original = json.dumps(DADOS).encode("utf-8")
            entrada.write_bytes(original)
            padrao = self.executar(entrada)
            self.assertEqual(padrao.returncode, 0, padrao.stderr)
            self.assertEqual(len(json.loads(padrao.stdout)["usadas_recentemente"]), 1)
            resultado = self.executar(entrada, "--data-sermao", "2026-12-08")
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            self.assertEqual(len(json.loads(resultado.stdout)["sugeridas"]), 1)
            self.assertEqual(json.loads(resultado.stdout)["usadas_recentemente"], [])
            csv = self.executar(entrada, "--data-sermao", "2026-12-08", "--csv")
            self.assertEqual(csv.returncode, 0, csv.stderr)
            self.assertIn('"sugeridas";"Ilustração sintética"', csv.stdout)
            self.assertEqual(entrada.read_bytes(), original)

    def test_datas_invalidas_ou_anteriores_ao_ultimo_uso_nao_geram_saida(self):
        for data, erro in (("2026-02-30", "data_sermao"), ("2026-11-30", "último uso")):
            with self.subTest(data=data):
                resultado = self.executar("-", "--data-sermao", data, dados=DADOS)
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, "")
                self.assertIn(erro, resultado.stderr)

    def test_simula_intervalo_junto_com_data_sem_editar_o_catalogo(self):
        with tempfile.TemporaryDirectory() as pasta:
            entrada = Path(pasta) / "dados.json"
            original = json.dumps(DADOS).encode("utf-8")
            entrada.write_bytes(original)
            base = self.executar(entrada, "--data-sermao", "2026-12-04")
            self.assertEqual(len(json.loads(base.stdout)["usadas_recentemente"]), 1)
            result = self.executar(entrada, "--data-sermao", "2026-12-04", "--intervalo-dias", "3")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(json.loads(result.stdout)["sugeridas"]), 1)
            self.assertEqual(entrada.read_bytes(), original)

    def test_intervalo_zero_e_valido_e_negativo_nao_produz_saida(self):
        zero = self.executar("-", "--intervalo-dias", "0", dados=DADOS)
        self.assertEqual(zero.returncode, 0, zero.stderr)
        self.assertEqual(len(json.loads(zero.stdout)["sugeridas"]), 1)
        invalid = self.executar("-", "--intervalo-dias", "-1", dados=DADOS)
        self.assertEqual(invalid.returncode, 2)
        self.assertEqual(invalid.stdout, "")
        self.assertIn("inteiro a partir de 0", invalid.stderr)
