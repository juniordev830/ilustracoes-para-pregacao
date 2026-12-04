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
        itens = relatorio[chave]
        if chave == "sugeridas" and relatorio.get("sugeridas_omitidas", 0):
            blocos.append(
                f"Exibindo {len(itens)} de {relatorio['total_sugeridas']} sugestões."
            )
        if not itens:
            blocos.append("Nenhuma ilustração.")
        for item in itens:
            blocos.extend([
                f"### {_texto(item['titulo'])}",
                _texto(item["resumo"]),
                f"**Origem:** {_texto(item['origem'])}\n\n"
                f"**Último uso:** {_data(item['ultimo_uso'])}",
            ])
    return "\n\n".join(blocos)
