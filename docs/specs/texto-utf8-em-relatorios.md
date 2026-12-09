# Validar texto antes de exportar

- Texto utilizado em uma consulta ou ilustração selecionada deve ser
  representável em UTF-8. Um surrogate isolado vindo de um escape JSON
  deve resultar em código 2, com indicação do campo, sem expor o valor,
  sem traceback e sem saída parcial.
- JSON, CSV e Markdown aceitam acentos e símbolos Unicode válidos e
  não mudam seu formato. Registros fora do tema continuam não sendo
  validados nos campos que não são utilizados.
