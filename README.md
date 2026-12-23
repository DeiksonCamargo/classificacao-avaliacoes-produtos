# Classificação de avaliações de produtos: modelo clássico x LLM

**Situação: em planejamento.** Ainda não há código nem resultado.

## Pergunta
Para classificar avaliações de produtos em português, quando vale pagar por um LLM em vez de
usar um modelo clássico?

## Ideia
- Comparar regra simples, modelo clássico (TF-IDF com regressão logística) e LLM no mesmo
  conjunto de teste.
- Medir F1 por classe, custo por 1.000 textos e tempo por texto.

## Dados em estudo
B2W-Reviews01, avaliações reais de produtos em português. **Licença a confirmar na fonte
original antes de usar:** há registros divergentes (CC BY-NC-SA 4.0 e CC BY 4.0). A base não
será redistribuída aqui, e colunas com dados de quem avaliou ficam de fora.

## Licença
Código sob a [licença MIT](LICENSE).
