import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXEMPLO = json.loads((ROOT / "exemplo.json").read_text(encoding="utf-8"))


class ExportacaoMarkdownTest(unittest.TestCase):
    def executar(self, dados, *argumentos):
        return subprocess.run(
            [sys.executable, str(ROOT / "app.py"), "-", "--markdown", *argumentos],
            input=json.dumps(dados).encode("utf-8"), capture_output=True, check=False,
        )

    def test_exporta_roteiro_com_origem_e_ultimo_uso(self):
        resultado = self.executar(EXEMPLO)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        saida = resultado.stdout.decode("utf-8")
        self.assertIn("# Ilustrações para pregação", saida)
        self.assertIn("## Sugeridas", saida)
        self.assertIn("### Mutirão da comunidade", saida)
        self.assertIn("**Último uso:** nunca usada", saida)
        self.assertIn("## Usadas recentemente", saida)
        self.assertIn("### Escala de voluntários", saida)
        self.assertIn("**Último uso:** 22/11/2026", saida)
        self.assertIn("**Origem:**", saida)

    def test_selecao_vazia_tem_mensagem_em_ambas_as_secoes(self):
        resultado = self.executar(dict(EXEMPLO, tema="diferente"))
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stdout.decode("utf-8").count("Nenhuma ilustração."), 2)

    def test_dados_nao_viram_titulos_ou_links(self):
        dados = dict(EXEMPLO, ilustracoes=[
            dict(EXEMPLO["ilustracoes"][0], titulo="Título\n# Outro",
                 origem="[site](https://example.com)"),
        ])
        resultado = self.executar(dados)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        saida = resultado.stdout.decode("utf-8")
        self.assertIn(r"### Título \# Outro", saida)
        self.assertNotIn("\n# Outro", saida)
        self.assertNotIn("[site](https://example.com)", saida)

    def test_nao_combina_markdown_com_csv(self):
        resultado = self.executar(EXEMPLO, "--csv")
        self.assertEqual(resultado.returncode, 2)
        self.assertEqual(resultado.stdout, b"")

    def test_mostra_corte_das_sugestoes_sem_ocultar_historico(self):
        catalogo = EXEMPLO["ilustracoes"]
        dados = dict(EXEMPLO, limite_sugestoes=1, ilustracoes=[
            *catalogo,
            dict(catalogo[0], titulo="Zeladoria do bairro"),
            dict(catalogo[0], titulo="Visita à escola"),
        ])
        resultado = self.executar(dados)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        saida = resultado.stdout.decode("utf-8")
        self.assertIn("Exibindo 1 de 3 sugestões", saida)
        self.assertNotIn("### Zeladoria do bairro", saida)
        self.assertNotIn("### Visita à escola", saida)
        self.assertIn("### Escala de voluntários", saida)
        self.assertLess(saida.index("Exibindo"), saida.index("### Mutirão da comunidade"))

    def test_nao_mostra_aviso_quando_o_limite_nao_corta_sugestoes(self):
        for dados in (EXEMPLO, dict(EXEMPLO, limite_sugestoes=5)):
            with self.subTest(dados=dados):
                resultado = self.executar(dados)
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
                self.assertNotIn("Exibindo", resultado.stdout.decode("utf-8"))
