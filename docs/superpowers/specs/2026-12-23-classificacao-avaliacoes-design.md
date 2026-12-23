# Classificação de avaliações: quantos exemplos o modelo clássico precisa?

**Data:** 2026-12-23. **Situação:** aguarda aprovação.

## Para quê
Quem precisa classificar avaliações escolhe entre etiquetar exemplos para treinar um modelo
clássico ou pedir direto a um LLM, sem exemplos. O projeto responde: **a partir de quantos
exemplos etiquetados o modelo clássico alcança o LLM?** É peça de portfólio (ciência de dados).

## Objetivos
- Uma curva de qualidade do modelo clássico por número de exemplos, contra a linha do LLM.
- F1 por classe, custo por 1.000 textos e tempo por texto.
- Uma página simples que responda a pergunta para quem não é da área.

## Fora do projeto
- Classificação por assunto (a base tem, fica para uma segunda fase).
- Modelo híbrido, ajuste fino de rede neural, API de produção.
- Publicar textos das avaliações ou o modelo treinado.

## O que não pode acontecer
- Ajustar modelo, instrução ou regra olhando o conjunto de teste.
- Afirmar mais do que a amostra permite.

## Dados
- [RePro](https://huggingface.co/datasets/lucasnil/repro): 10 mil avaliações de produtos em
  português, etiquetadas por pessoas ([artigo](https://aclanthology.org/2024.propor-1.44.pdf)).
- Licença tratada como **CC BY-NC-SA 4.0** (só uso não comercial), a mais restrita entre as
  declaradas. Crédito aos autores e à B2W Digital. A base não entra no repositório.
- Só três campos são lidos: título, texto e sentimento. Dados de quem avaliou são descartados na
  leitura. A nota em estrelas não é usada.
- Quatro classes: positivo, negativo, neutro e misto (elogio e crítica juntos).
- Textos repetidos são removidos antes da divisão.

## Divisão
| Parte | Tamanho | Uso |
|---|---|---|
| Teste | 30%, cerca de 3.000, mantendo a proporção das classes | Só na medição final |
| Treino | o restante, cerca de 7.000 | Modelo clássico e ajuste da instrução |
| Amostra do LLM | 500 do teste, na mesma proporção | Comparação lado a lado |

A semente do sorteio é fixa.

## Modelos
| Modelo | Como |
|---|---|
| Sempre a classe mais comum | piso |
| Lista de palavras | regra simples, escrita olhando só o treino |
| Clássico | TF-IDF (palavras e pedaços de palavras) com regressão logística, classes balanceadas. A regularização é escolhida por validação cruzada dentro dos exemplos sorteados |
| LLM | Claude Haiku 5.5, sem exemplos, com a definição de cada classe. Instrução ajustada em 100 avaliações do treino e fixada antes do teste |

**Tamanhos de treino:** 100, 300, 1.000, 3.000 e todos. Cada tamanho menor é sorteado 5 vezes;
a curva mostra a média, o menor e o maior resultado.

O LLM roda pelo Claude Code, no login pessoal, um texto por chamada. Não há cobrança por
chamada, mas usa o limite do plano. Resposta fora das quatro classes conta como erro, e a
rodada para se o modelo respondido não for o pedido.

## Medidas
- **Principal:** F1 médio das quatro classes (macro), na amostra de 500.
- **Regra fixada antes:** o clássico "alcança" o LLM no menor tamanho em que a média dos sorteios
  iguala ou passa o F1 do LLM. Ao lado vai o intervalo de 95% da diferença (reamostragem). Se o
  intervalo inclui zero, o texto diz que não dá para separar os dois.
- F1 por classe. O clássico também é medido no teste inteiro.
- **Custo por 1.000 textos:** do LLM, tokens usados a preço de lista da API (estimativa). Do
  clássico, o tempo de máquina.
- **Custo de etiquetar:** o número de exemplos, vezes um tempo por etiqueta que o leitor pode
  mudar na página (começa em 30 segundos, suposição declarada).

## O que aparece no fim
- Repositório com código, testes, decisões e README com resultado e limitações.
- Página no GitHub Pages: a resposta em uma frase, o gráfico da curva, a tabela por classe e o
  custo. Segue a identidade do portfólio e a skill `frontend-design`.
- No portfólio: página do projeto, e a lista "Na sequência" atualizada.
- Publicar só com o ok de Deikson na hora.

## Caminhos considerados
| Caminho | Ganha | Perde |
|---|---|---|
| **Curva por número de exemplos (escolhido)** | responde quando vale cada um | mais rodadas e mais a explicar |
| Comparação direta, com todo o treino | simples | favorece o clássico; poucos têm 7 mil exemplos |
| Híbrido (clássico manda os duvidosos ao LLM) | mais próximo do uso real | depende deste resultado |

## Limitações já conhecidas
- A base é pública desde antes do LLM ser treinado; ele pode ter visto esses textos.
- O neutro é raro (cerca de 4%): na amostra de 500 são uns 20, com intervalo largo.
- Avaliações de 2018, de uma loja só.
- O tempo do LLM pelo Claude Code não representa a API.
- O artigo da base obteve 0,91 com um modelo BERT; a divisão é outra, então não é comparação direta.

## Necessário
- Baixar `RePro.csv` (4,3 MB, Hugging Face, versão fixa).
- Instalar `scikit-learn` (com `numpy` e `scipy`) num ambiente do projeto.

## Fica a critério de quem constrói
Nomes de arquivos, formato dos resultados, lista de palavras e desenho da página.
