"""Verifica duas construções, executa a distribuição limpa e mede casos sintéticos."""
import hashlib
import json
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile
from empacotar import empacotar, ARQUIVOS


def verificar():
    with TemporaryDirectory() as pasta:
        root = Path(pasta)
        a, b = root / "a.zip", root / "b.zip"
        digest = empacotar(a)
        assert digest == empacotar(b) and a.read_bytes() == b.read_bytes()
        extracted = root / "extraido"
        with ZipFile(a) as z:
            assert z.testzip() is None and set(z.namelist()) == set(ARQUIVOS)
            z.extractall(extracted)
        print(f"ZIP: {a.stat().st_size} bytes SHA256 {digest}", flush=True)
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-q"], cwd=extracted, check=True)
        example = extracted / "exemplo.json"
        original = hashlib.sha256(example.read_bytes()).hexdigest()
        cmd = [sys.executable, str(extracted / "app.py"), str(example)]
        result = json.loads(subprocess.check_output(cmd))
        assert len(result["sugeridas"]) == len(result["usadas_recentemente"]) == 1
        assert len(json.loads(subprocess.check_output(cmd + ["--data-sermao", "2026-12-22"]))["sugeridas"]) == 2
        assert b"Mutir" in subprocess.check_output(cmd + ["--csv"])
        assert b"## Sugeridas" in subprocess.check_output(cmd + ["--markdown"])
        assert hashlib.sha256(example.read_bytes()).hexdigest() == original
        print(f"SHA256 entrada intacta: {original}", flush=True)
        for n in (10, 100, 1000, 5000):
            data = {"tema": "serviço", "data_sermao": "2026-12-06", "intervalo_dias": 30,
                    "ilustracoes": [{"titulo": str(i), "temas": ["serviço"], "resumo": "Resumo fictício",
                                      "origem": "Fictícia", "ultimo_uso": None} for i in range(n)]}
            payload = json.dumps(data).encode()
            assert len(payload) <= 1_000_000
            times = []
            for _ in range(5):
                t = perf_counter()
                out = subprocess.check_output([sys.executable, str(extracted / "app.py"), "-"], input=payload)
                times.append((perf_counter() - t) * 1000)
                assert len(json.loads(out)["sugeridas"]) == n
            print(f"{n} registros / {len(payload)} bytes: mediana {statistics.median(times):.2f} ms", flush=True)


if __name__ == "__main__":
    verificar()
