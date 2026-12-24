'Encontre ilustrações por assunto e veja quando cada uma foi usada pela última vez.'


from unicodedata import combining, normalize


def texto(value, campo="texto"):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Use texto não vazio.")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError(f"{campo}: contém caractere Unicode incompleto.") from None
    if any((ord(c) < 32 and c not in "\t\r\n") or 127 <= ord(c) <= 159 for c in value):
        raise ValueError(f"{campo}: contém caractere de controle não permitido.")
    return value.strip()


def textos(items):
    if not isinstance(items, list):
        raise ValueError("Use uma lista de textos.")
    return [texto(item, "temas") for item in items]


def inteiro(value, minimo=0):
    if type(value) is not int or value < minimo:
        raise ValueError(f"Use um número inteiro a partir de {minimo}.")
    return value


def chave(value, campo="texto"):
    return "".join(c for c in normalize("NFKD", texto(value, campo).casefold()) if not combining(c))


def chave_tema(value):
    normalizado = chave(value, "tema")
    if not normalizado.strip():
        raise ValueError("Use texto não vazio para o tema após normalização.")
    return normalizado


from datetime import date


def data_calendario(valor, campo):
    try:
        token = texto(valor)
        dia = date.fromisoformat(token)
        if token != dia.isoformat():
            raise ValueError
    except ValueError:
        raise ValueError(f"{campo}: informe uma data válida no formato AAAA-MM-DD.") from None
    return dia


def run(data, *, temas_consulta=None):
    if not isinstance(data, dict):
        raise ValueError("A entrada deve ser um objeto JSON.")
    if not isinstance(data["ilustracoes"], list) or any(not isinstance(item, dict) for item in data["ilustracoes"]):
        raise ValueError("O campo ilustracoes deve ser uma lista de objetos.")
    temas = {chave_tema(tema) for tema in (
        [data["tema"]] if temas_consulta is None else temas_consulta
    )}
    hoje = data_calendario(data["data_sermao"], "data_sermao")
    intervalo = inteiro(data["intervalo_dias"])
    limite = inteiro(data["limite_sugestoes"], 1) if "limite_sugestoes" in data else None
    sugeridas, recentes = [], []
    for item in data["ilustracoes"]:
        if temas.isdisjoint({chave_tema(t) for t in textos(item["temas"])}):
            continue
        uso = item.get("ultimo_uso")
        dia = None if uso is None else data_calendario(uso, "ultimo_uso")
        if dia is not None and dia > hoje:
            raise ValueError("O último uso precisa ser anterior ou igual à data do sermão.")
        resultado = {k: texto(item[k], k) for k in ("titulo", "resumo", "origem")}
        resultado["ultimo_uso"] = dia.isoformat() if dia else None
        grupo = sugeridas if dia is None or (hoje - dia).days >= intervalo else recentes
        grupo.append(resultado)
    sugeridas.sort(key=lambda item: (item["ultimo_uso"] or "", item["titulo"]))
    recentes.sort(key=lambda item: (-date.fromisoformat(item["ultimo_uso"]).toordinal(), chave(item["titulo"])))
    resultado = {"sugeridas": sugeridas, "usadas_recentemente": recentes}
    if limite is not None:
        resultado["total_sugeridas"] = len(sugeridas)
        resultado["sugeridas"] = sugeridas[:limite]
        resultado["sugeridas_omitidas"] = len(sugeridas) - len(resultado["sugeridas"])
    return resultado


import argparse
import sys
import os
import stat
from relatorio_csv import escrever_csv
from relatorio_markdown import gerar_markdown
import json
from pathlib import Path


def objeto_sem_campos_repetidos(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("Campo JSON repetido.")
        objeto[chave] = valor
    return objeto


def rejeitar_constante_json(constante):
    raise ValueError(f"Constante numérica inválida em JSON: {constante}.")


MAX_JSON_BYTES = 1_000_000


def ler_entrada(entrada):
    """Limita a leitura e recusa arquivos especiais antes de processá-los."""
    if entrada == "-":
        return sys.stdin.buffer.read(MAX_JSON_BYTES + 1)
    caminho = Path(entrada)
    anterior = caminho.lstat()
    if not stat.S_ISREG(anterior.st_mode):
        raise ValueError("A entrada deve ser um arquivo regular, sem link simbólico.")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(caminho, flags)
    with os.fdopen(fd, "rb") as source:
        atual = os.fstat(source.fileno())
        if not stat.S_ISREG(atual.st_mode) or not os.path.samestat(anterior, atual):
            raise ValueError("A entrada mudou durante a abertura.")
        return source.read(MAX_JSON_BYTES + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", help="Arquivo JSON com os dados ou - para a entrada padrão")
    formatos = parser.add_mutually_exclusive_group()
    formatos.add_argument("--markdown", action="store_true", help="Exportar a seleção em Markdown")
    formatos.add_argument("--csv", action="store_true", help="Exportar as ilustrações e seu histórico de uso em CSV")
    parser.add_argument("--limite-sugestoes", type=int, metavar="N",
                        help="Substituir o limite do JSON por um inteiro positivo")
    parser.add_argument("--tema", action="append", metavar="TEMA",
                        help="Substituir o tema do JSON; repita para buscar qualquer um dos temas")
    parser.add_argument("--data-sermao", metavar="AAAA-MM-DD",
                        help="Substituir a data do sermão sem alterar o JSON")
    parser.add_argument("--intervalo-dias", type=int, metavar="N",
                        help="Simular outro intervalo mínimo de reutilização sem editar o JSON")
    args = parser.parse_args()

    try:
        raw = ler_entrada(args.entrada)
        if len(raw) > MAX_JSON_BYTES:
            raise ValueError("JSON excede o limite de 1 MB.")
        data = json.loads(
            raw.decode("utf-8-sig"),
                object_pairs_hook=objeto_sem_campos_repetidos,
                parse_constant=rejeitar_constante_json,
            )
        if not isinstance(data, dict):
            raise ValueError("A entrada deve ser um objeto JSON.")
        if args.limite_sugestoes is not None:
            data["limite_sugestoes"] = args.limite_sugestoes
        if args.data_sermao is not None:
            data["data_sermao"] = args.data_sermao
        if args.intervalo_dias is not None:
            data["intervalo_dias"] = args.intervalo_dias
        result = run(data, temas_consulta=args.tema)
    except RecursionError:
        parser.exit(2, "O JSON tem níveis de aninhamento demais.\n")
    except OSError:
        parser.exit(2, "Não foi possível ler o arquivo de entrada.\n")
    except UnicodeDecodeError:
        parser.exit(2, "A entrada deve usar UTF-8 válido.\n")
    except json.JSONDecodeError as exc:
        parser.exit(2, f"JSON inválido na linha {exc.lineno}, coluna {exc.colno}.\n")
    except (KeyError, TypeError):
        parser.exit(2, "Estrutura de dados incompleta ou inválida.\n")
    except ValueError as exc:
        parser.exit(2, f"Erro nos dados ou na execução: {exc}\n")

    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if args.csv:
        escrever_csv(result, sys.stdout)
    elif args.markdown:
        print(gerar_markdown(result))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

