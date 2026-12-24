# Classificação de avaliações de produtos: modelo clássico x LLM

**Quantos exemplos etiquetados um modelo clássico precisa para alcançar um LLM que não viu nenhum?**

Neste teste, nem os 7.002 exemplos disponíveis bastaram.

| Quem classifica | Exemplos de treino | F1 macro |
|---|---|---|
| Sempre a classe mais comum | 0 | 0,15 |
| Lista de palavras | 0 | 0,51 |
| TF-IDF + regressão logística | 100 | 0,53 |
| TF-IDF + regressão logística | 300 | 0,65 |
| TF-IDF + regressão logística | 1.000 | 0,76 |
| TF-IDF + regressão logística | 3.000 | 0,82 |
| TF-IDF + regressão logística | 7.002 | 0,85 |
| Claude Haiku 5.5 | 0 | **0,92** |

F1 macro vai de 0 a 1 e pesa as quatro classes por igual. Todos foram medidos nas mesmas 500
avaliações, fora do treino. Abaixo de 7.002, cada tamanho é a média de 5 sorteios. Com todos os
exemplos, a diferença para o LLM fica entre 0,02 e 0,12 (intervalo de 95% por reamostragem).

![Desenho da comparação: avaliações públicas em português são divididas em 7.002 de treino e 500 de prova. O modelo clássico treina com 100 a 7.002 exemplos e o Claude Haiku recebe só a definição das quatro classes. Na mesma prova, o clássico chega a 0,85 e o LLM a 0,92.](docs/desenho.webp)

## Por classe

| Classe | Clássico com 7.002 | LLM |
|---|---|---|
| Positivo | 0,95 | 0,98 |
| Negativo | 0,88 | 0,96 |
| Neutro | 0,84 | 0,84 |
| Misto | 0,73 | 0,92 |

A maior distância está no **misto**, a avaliação que elogia e reclama ao mesmo tempo.

## Custo

- **LLM:** cerca de US$ 0,13 por 1.000 avaliações, pelo preço de lista.
- **Clássico:** classifica 1.000 textos em cerca de 1 segundo num computador comum. O custo está
  em etiquetar: a 30 segundos por avaliação (suposição minha), 7.002 exemplos são 58 horas.

## Como reproduzir

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python dados/baixar.py
.venv/Scripts/python -m avaliacao.rodar_classico
.venv/Scripts/python -m avaliacao.rodar_llm teste
.venv/Scripts/python -m avaliacao.resultados
.venv/Scripts/python -m unittest discover -s tests -t .
.venv/Scripts/python servir.py
```

As respostas do LLM estão guardadas em `avaliacao/resultados`, sem os textos, e não são pedidas
de novo. Mudar a instrução ou o modelo pede tudo outra vez e precisa do Claude Code instalado.

## Limitações

- A base é pública há anos. O LLM pode ter visto esses textos no treinamento.
- O neutro é cerca de 4% da base: são poucas avaliações na amostra, e o número oscila muito.
- São avaliações de 2018, de uma loja só. Outro assunto pode dar outro resultado.
- O LLM foi chamado pelo Claude Code, e não pela API. O custo é estimado e o tempo medido não
  representa a API.
- A instrução do LLM foi conferida em apenas 100 avaliações do treino.
- O clássico é simples de propósito. O artigo da base relata F1 de 0,91 com BERT, em outra
  divisão dos dados, então os números não se comparam diretamente.

## Dados

[RePro](https://huggingface.co/datasets/lucasnil/repro), de Silva e colegas (2024), feita a partir
do B2W-Reviews01, da B2W Digital. Licença CC BY-NC-SA 4.0, uso não comercial. A base e o modelo
treinado não são publicados aqui.

Decisões: [base e licença](docs/decisoes/0001-base-e-licenca.md) e
[LLM pelo Claude Code](docs/decisoes/0002-llm-pelo-claude-code.md).

## Licença

Código sob a [licença MIT](LICENSE). A licença do código não vale para a base.
