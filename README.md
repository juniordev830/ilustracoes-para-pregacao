# Arquivo de ilustrações para pregação

**Navegação** · [Rodar](#rodar) · [Uso](#uso) · [Fontes e exemplos](#fontes-e-exemplos) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Encontre ilustrações por assunto e veja quando cada uma foi usada pela última vez.

<!-- mapa-arquitetura: referencia-2026-12-17 -->
## Mapa da arquitetura

A CLI produz sugestões e lista ilustrações recentes a partir do JSON fornecido. Não consulta um catálogo externo.

```mermaid
flowchart TD
  subgraph MAPA["Fluxo do projeto"]
    A("Leitura limitada / arquivo regular<br/>ler_entrada em app.py")
    B("JSON estrito e normalização<br/>app.py")
    C("Seleção por tema e histórico<br/>run em app.py")
    D("Relatório JSON<br/>app.py")
    E("Exportação tabular<br/>relatorio_csv.py")
    F("Seleção para leitura<br/>relatorio_markdown.py")
    A -->|"lê"| B
    B -->|"valida e aplica filtros"| C
    C -->|"emite por padrão"| D
    C -->|"escreve com opção CSV"| E
    C -->|"formata com opção Markdown"| F
  end
  classDef componente fill:#f1f3ff,stroke:#8b80ad,color:#222440;
  classDef resultado fill:#e6f4ea,stroke:#82a993,color:#20362b;
  class A,B,C componente;
  class D,E,F resultado;
  style MAPA fill:#e4e8fb,stroke:#9b8cba,color:#232642;
```

Código e referência: [`app.py`](app.py) · [`relatorio_csv.py`](relatorio_csv.py) · [`relatorio_markdown.py`](relatorio_markdown.py).

## Rodar

Na raiz do projeto, use Python 3.10 ou mais recente. Não há dependências
para instalar. O catálogo é só de leitura: a ferramenta imprime o relatório,
mas não registra um novo uso automaticamente.

```bash
python app.py exemplo.json
python -m unittest discover -v
```

No exemplo incluído, o sermão está marcado para 6 de dezembro de 2026 e
o intervalo mínimo é de 30 dias. Confira os dois grupos do relatório:

| Ilustração fictícia | Resultado em 06/12 | Motivo |
| --- | --- | --- |
| Mutirão da comunidade | Sugerida | Ainda não foi usada |
| Escala de voluntários | Usada recentemente | O último uso foi em 22/11, 14 dias antes |

Para conferir a data em que a segunda ilustração volta a ser sugerida,
rode o comando abaixo. Em 22 de dezembro completam-se exatamente 30 dias;
as duas aparecem em `sugeridas` e `usadas_recentemente` fica vazio.

```bash
python app.py exemplo.json --data-sermao 2026-12-22
```

Copie `exemplo.json` para outro arquivo se quiser montar seu próprio
catálogo. Edite o tema do sermão e a lista de ilustrações na cópia, usando
`null` em `ultimo_uso` para um item ainda não usado.

## Uso

Registre assunto, resumo, origem e data do último uso. O filtro permite reservar um intervalo entre usos. Use o formato `AAAA-MM-DD` em `data_sermao` e `ultimo_uso`. Itens sem data de uso aparecem primeiro. Os textos utilizados precisam ser representáveis em UTF-8; caracteres incompletos são recusados antes de gerar o relatório.

Para limitar a lista depois de ordenada, adicione `"limite_sugestoes": 3` ao JSON de entrada. Use um inteiro positivo. O resultado JSON inclui `total_sugeridas` antes do corte e `sugeridas_omitidas`; as usadas recentemente continuam completas. O CSV aplica o limite sem alterar as colunas. Sem esse campo, a saída permanece igual.

Para escolher o limite sem editar o arquivo, use `python app.py exemplo.json --markdown --limite-sugestoes 3`. A opção substitui o valor do JSON e também funciona com CSV ou com a saída JSON padrão.

Para reutilizar o arquivo em outra aula sem editá-lo, use
`python app.py exemplo.json --markdown --tema serviço --tema discipulado`.
As opções substituem o `tema` do JSON. A seleção inclui ilustrações de qualquer
um dos temas informados, sem repetir a mesma entrada se ela corresponder a mais
de um. A busca usa temas completos, sem distinguir maiúsculas ou acentos. Um tema
composto só por acentos isolados ou espaços é recusado.
O intervalo de uso e o limite de sugestões se aplicam à seleção combinada.

Para planejar outro sermão com o mesmo arquivo, use, por exemplo,
`python app.py exemplo.json --data-sermao 2026-12-20 --markdown`.
A data substitui a do JSON apenas nesta consulta e serve de base para o
intervalo entre usos. A consulta recusa uma data anterior ao último uso de
uma ilustração selecionada e não altera o arquivo.

Use `--intervalo-dias N` para testar uma regra diferente de reutilização sem
alterar o arquivo. Por exemplo, `python app.py exemplo.json --intervalo-dias 30`
considera elegíveis as ilustrações usadas há pelo menos 30 dias. Aceita zero,
combina com `--data-sermao` e preserva a seleção padrão quando omitido.

## Fontes e exemplos

Os exemplos incluem referências bíblicas, perguntas e anotações de demonstração. Consulte o texto e o contexto em uma [tradução publicada pela Sociedade Bíblica do Brasil](https://www.sbb.org.br/traducoes-da-biblia). Para aprofundar, o catálogo da [Nova Bíblia de Estudo Almeida](https://www.sbb.org.br/nova-almeida/biblias-de-estudo/biblia-de-estudo-almeida) e o do [Comentário Bíblico Pentecostal do Novo Testamento, CPAD](https://www.cpad.com.br/comentario-biblico-pentecostal-novo-testamento-/p) ajudam a identificar edições. Registre as páginas verificadas na sua própria consulta.

## Exportação para planilha

Use `python app.py exemplo.json --csv > relatorio.csv` para exportar as ilustrações e seu histórico de uso. O CSV usa ponto e vírgula, conserva a ordem do relatório e inclui o cabeçalho mesmo quando a seleção está vazia. O JSON continua sendo a saída padrão.

Também é possível encadear a ferramenta com outro comando usando `-` como entrada. Exemplo em um terminal Bash:

```bash
cat exemplo.json | python app.py -
```

## Seleção para leitura em Markdown

Use `python app.py exemplo.json --markdown > ilustracoes.md` para abrir a
seleção em um tablet ou no Obsidian. O documento separa as ilustrações
sugeridas das usadas recentemente e mostra resumo, origem e último uso.
Se o limite cortar a lista, o Markdown informa quantas sugestões aparecem
e quantas estavam disponíveis, sem cortar a seção de usos recentes.

## Código e roteiro de estudo

Como ordenar ilustrações quando uma ainda não foi usada e outra foi usada recentemente? O [guia de engenharia reversa](docs/ENGENHARIA_REVERSA.md) reúne o mapa dos módulos e uma pergunta técnica baseada no projeto.

Mantido por [João Junior](https://github.com/juniordev830).

## Distribuição fonte 1.0.0 (Linux)

Versão para uso individual, local e offline. Inclui consultas de tema e data,
controle de reaproveitamento e três formatos de relatório. Não é um editor de
catálogo, não armazena o histórico automaticamente nem certifica a origem ou
os direitos de uso de textos inseridos por terceiros.

Use um arquivo regular UTF-8 de até 1.000.000 bytes ou stdin. Links simbólicos
no arquivo final, dispositivos e FIFOs são recusados; o programa não emite
o caminho de entrada nem chaves repetidas do JSON em erros. Controles C0/C1
e DEL são recusados, salvo tabulação e quebras de linha (tratadas na
exportação). Saída 0 indica sucesso; 2 indica dados, opções ou leitura
inválidos. Os relatórios contêm os textos escolhidos, portanto controle
o acesso às exportações e evite redirecionar a saída para o próprio catálogo:
o shell pode truncá-lo antes mesmo de a CLI iniciar.

Para construir a distribuição a partir de um checkout limpo:

```bash
python empacotar.py
python verificar_distribuicao.py
```

O pacote inclui arquivos explicitamente selecionados, licença, demonstração
fictícia e testes, sem catálogos particulares nem runtime Python. O verificador
gera dois ZIPs, compara bytes e SHA-256, executa os testes e os três formatos
a partir de uma extração temporária e mede consultas de 10 a 5.000 registros
fictícios, com cinco execuções por tamanho (mediana incluindo inicialização
do processo). Não substitui ZIP existente. Para reverter, use a versão anterior
do código em uma pasta separada; os dados JSON não precisam de migração.

A [licença MIT](LICENSE) existente cobre o código e a documentação autorais.
Os exemplos são fictícios, sem transcrição de edições bíblicas ou comentários.
Os links bibliográficos são referências, não materiais redistribuídos.
Não há bibliotecas de terceiros incluídas, apenas a biblioteca padrão do
Python 3.10+. O usuário precisa obter autorização para textos próprios de
terceiros antes de redistribuí-los.
