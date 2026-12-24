# Engenharia reversa e estudo — Arquivo de ilustrações para pregação

## Objetivo e fluxo

Catálogo temático e controle de reaproveitamento de ilustrações. app.py organiza o catálogo, o filtro temático e as datas de uso. relatorio_csv.py adapta o resultado da consulta.

**Tecnologias identificadas** · Python.

**Revisão de referência** · distribuição fonte 1.0.0.

```mermaid
flowchart TD
    Input["Arquivo JSON regular ou stdin"] --> Read["app.py · ler_entrada"]
    Read --> CLI["app.py · main / JSON estrito"]
    CLI --> Rules["app.py · run"]
    Rules --> Standard["Resultado da análise"]
    Standard --> CSV["relatorio_csv.py"]
    Standard --> Markdown["relatorio_markdown.py"]
    Standard --> JSON["app.py · saída JSON"]
```

## Mapa do código

| Caminho | Papel de leitura | Símbolos selecionados |
| --- | --- | --- |
| [app.py](../app.py) | Ponto de leitura para entrada ou composição | `texto`, `textos`, `inteiro`, `chave`, `run`, `objeto_sem_campos_repetidos`, `rejeitar_constante_json`, `ler_entrada`, `main` |
| [relatorio_csv.py](../relatorio_csv.py) | Implementação | `celula`, `linhas`, `escrever_csv` |
| [relatorio_markdown.py](../relatorio_markdown.py) | Exportação para leitura | `gerar_markdown` |

## Roteiro de estudo e desenvolvimento

1. Comece pelo fluxo descrito acima e localize seus pontos de entrada no mapa. Acompanhe uma entrada válida até a transformação ou a resposta.
2. Abra um teste relacionado ao fluxo e descreva qual regra ele protege. Compare o tratamento esperado para entradas válidas, inválidas e nos limites.
3. Ao adicionar uma regra, determine qual módulo controla o dado e cubra o caso nesse nível. Em seguida, confira o efeito no comando, na API ou na interface de entrada.

**Pergunta de entrevista**

Como ordenar ilustrações quando uma ainda não foi usada e outra foi usada recentemente?

## Testes versionados

Arquivos para começar a leitura dos cenários de teste: [test_app.py](../test_app.py), [test_json_size_limit.py](../test_json_size_limit.py), [test_saida_csv.py](../test_saida_csv.py), [test_stdin.py](../test_stdin.py), [test_validation.py](../test_validation.py).

Os comandos e versões de runtime usados no CI ficam em [.github/workflows/testes.yml](../.github/workflows/testes.yml).

[Voltar ao README](../README.md).
