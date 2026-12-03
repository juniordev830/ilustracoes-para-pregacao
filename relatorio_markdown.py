"""Exportação compacta das ilustrações para leitura durante a preparação."""

import re


def _texto(valor):
    uma_linha = " ".join(valor.split())
    return re.sub(r"([\\`*_{}\[\]()<>#+!|~&.\-])", r"\\\1", uma_linha)


def _data(valor):
    if valor is None:
        return "nunca usada"
    ano, mes, dia = valor.split("-")
    return f"{dia}/{mes}/{ano}"


def gerar_markdown(relatorio):
    blocos = ["# Ilustrações para pregação"]
    for chave, titulo in (
        ("sugeridas", "Sugeridas"),
        ("usadas_recentemente", "Usadas recentemente"),
    ):
        blocos.append(f"## {titulo}")
        if not relatorio[chave]:
            blocos.append("Nenhuma ilustração.")
        for item in relatorio[chave]:
            blocos.extend([
                f"### {_texto(item['titulo'])}",
                _texto(item["resumo"]),
                f"**Origem:** {_texto(item['origem'])}\n\n"
                f"**Último uso:** {_data(item['ultimo_uso'])}",
            ])
    return "\n\n".join(blocos)
