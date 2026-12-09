# Limite de sugestões pela linha de comando

- A opção --limite-sugestoes aceita um inteiro positivo e tem precedência
  sobre o limite do JSON. Funciona com arquivo ou entrada padrão, sem gravar.
- Mantém a ordem, as contagens de sugestões e o histórico de usos recentes.
  A opção se aplica da mesma forma a JSON, CSV e Markdown.
- Sem a opção, o comportamento antigo permanece. Um limite inválido na
  linha de comando encerra com código 2 e não emite parte do relatório.
