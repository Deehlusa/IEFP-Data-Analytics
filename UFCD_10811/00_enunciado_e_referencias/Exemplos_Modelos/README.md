# Modelos descritivos vs. preditivos — Exemplos práticos (Python + VS Code)

Cenário: **loja online** com 1000 clientes (dados sintéticos em `clientes.csv`).

| Tipo | Pergunta | Técnica | Ficheiro |
|---|---|---|---|
| **Descritivo** | "Que grupos de clientes existem?" | Clustering (K-Means) | `01_modelo_descritivo_clustering.py` |
| **Descritivo** (densidade e outliers) | "Que grupos existem e quem é atípico?" | DBSCAN | `02_modelo_descritivo_dbscan.py` |
| **Descritivo** (resumo de variáveis) | "Que variáveis andam juntas? Como ver os dados em 2D?" | PCA | `03_modelo_descritivo_pca.py` |
| **Descritivo** (padrões de compra) | "Que produtos se compram juntos?" | Regras de associação | `04_modelo_descritivo_regras_associacao.py` (usa `cestos_compras.csv`) |
| **Preditivo** (classificação) | "Este cliente vai abandonar?" (sim/não) | Regressão Logística, Random Forest | `05_modelo_preditivo_classificacao.py` |
| **Preditivo** (regressão) | "Quanto vai gastar nos próximos 90 dias?" (€) | Regressão Linear, Random Forest | `06_modelo_preditivo_regressao.py` |
| **Preditivo** (classificação interpretável) | "Que regras explicam o abandono?" | Árvore de Decisão | `07_modelo_preditivo_arvore_decisao.py` |
| **Preditivo** (classificação por semelhança) | "Que clientes do passado se parecem com este?" | K-Nearest Neighbors (KNN) | `08_modelo_preditivo_knn.py` |
| **Preditivo** (série temporal) | "Quanto vamos vender nos próximos meses?" | Baseline sazonal, Regressão com tendência + sazonalidade | `09_modelo_preditivo_serie_temporal.py` (usa `vendas_mensais.csv`) |

**Ideia-chave:** o modelo descritivo *não tem variável-alvo* (descobre estrutura nos dados);
o preditivo *aprende com exemplos em que já sabemos a resposta* (`abandonou`, `gasto_prox_90d`)
para prever casos novos.

## Como preparar (VS Code)
1. Instalar o Python 3.10+ e a extensão **Python** no VS Code.
2. `Ficheiro > Abrir Pasta...` e escolher esta pasta.
3. Abrir o terminal (`Ctrl+ù` ou `Ctrl+'`) e correr:
   ```
   python -m venv .venv
   .venv\Scripts\activate          (Windows)   |   source .venv/bin/activate   (Mac/Linux)
   pip install -r requirements.txt
   ```
4. Selecionar o interpretador: `Ctrl+Shift+P` → *Python: Select Interpreter* → `.venv`.

## Ordem de execução
```
python 00_gerar_dados.py
python 01_modelo_descritivo_clustering.py
python 02_modelo_descritivo_dbscan.py
python 03_modelo_descritivo_pca.py
python 04_modelo_descritivo_regras_associacao.py
python 05_modelo_preditivo_classificacao.py
python 06_modelo_preditivo_regressao.py
python 07_modelo_preditivo_arvore_decisao.py
python 08_modelo_preditivo_knn.py
python 09_modelo_preditivo_serie_temporal.py
```
Ou, para correr tudo de uma vez: `python executar_tudo.py`.
Gráficos e tabelas ficam na pasta `resultados/`.

## Exercícios para os alunos
**Clustering (Fase 7)**
1. Alterar `K` (3, 5, 6) e comparar os perfis. Qual faz mais sentido para o negócio?
   *(Nota: a silhueta é mais alta com k=2, mas dois segmentos são pouco úteis para marketing. O k não se escolhe só pela métrica!)*
2. Retirar a padronização (`StandardScaler`). O que acontece aos clusters? Porquê?
3. Remover `valor_total` das variáveis. Os segmentos mudam?
4. Escrever uma ação de marketing diferente para cada segmento e justificá-la com os números do perfil.

**DBSCAN**
1. Quantos grupos encontrou o DBSCAN e quantos o K-Means? Porque é que não coincidem?
2. Alterar `EPS` (0.6, 0.9, 1.5). O que acontece ao nº de grupos e ao ruído? E se `EPS` for demasiado grande ou demasiado pequeno?
3. Quem são os clientes "atípicos"? Que ação propõe para cada tipo de atípico (muito valiosos vs. muitas devoluções)?
4. Quando é preferível o DBSCAN ao K-Means? (pista: formas dos grupos, outliers, não saber k)

**PCA**
1. Quantas componentes são precisas para reter 90% da informação? O que ganhamos em usar menos variáveis?
2. Interpretar PC1 e PC2 a partir dos loadings. Que "eixos" do cliente representam?
3. Identificar no mapa 2D (biplot) onde estão os Campeões e os Perdidos.
4. Porque é que é obrigatório padronizar antes do PCA? Testar sem `StandardScaler`.

**Regras de associação**
1. Explicar com palavras suas suporte, confiança e lift. Porque é que o lift é a métrica mais importante?
2. "Leite" é o produto mais comprado: porque é que não aparece nas regras fortes? (pista: lift ≈ 1)
3. A regra Fraldas → Batatas fritas aparece porque as Fraldas se associam à Cerveja, e a Cerveja às Batatas fritas. Discutir: associação não é causalidade.
4. Alterar `MIN_SUPORTE`, `MIN_CONFIANCA` e `MIN_LIFT` e ver como muda o nº de regras. Propor 3 ações de cross-selling.

**Classificação**
1. Que variável mais influencia o abandono? Concordam com a intuição de negócio?
2. O recall de "Abandonou" é baixo (~60%). Baixar o limiar de decisão de 0,5 para 0,3 (`predict_proba(...) > 0.3`). O que ganha e o que perde?
3. Comparar o desempenho da Árvore de Decisão (ficheiro 04) com a Regressão Logística e a Random Forest. Qual escolhia para apresentar a um gestor? Porquê?

**Árvore de Decisão**
1. No gráfico de overfitting, a partir de que profundidade o desempenho no teste começa a piorar? O que significa a árvore acertar quase 100% no treino?
2. Alterar `PROFUNDIDADE` (2, 4, 6) e `min_samples_leaf`. Como mudam a árvore e as regras?
3. Escrever 3 regras da árvore em linguagem de negócio (ex.: "Clientes sem comprar há mais de 225 dias têm risco muito alto").
4. Introduzir um cliente novo e seguir à mão o caminho de decisão.

**KNN**
1. Ver o gráfico da escolha de K. Porque é que K=1 tem pior desempenho do que K maiores?
2. Retirar o `StandardScaler` e comparar. Em que situações a diferença seria enorme? (ex.: variáveis em € e em nº de visitas)
3. Olhar para os 5 vizinhos do cliente novo: concordam com a previsão do modelo? Faz sentido como explicação a um gestor?
4. Comparar o KNN com a Árvore de Decisão e a Regressão Logística: qual é mais fácil de explicar? Qual é mais lento a prever com muitos dados?

**Série temporal**
1. Porque é que, numa série temporal, o teste são os últimos 12 meses e não uma amostra aleatória?
2. Porque é que o baseline "mesmo mês do ano anterior" erra tanto? (pista: tendência de crescimento)
3. Mudar `N_TESTE` para 6 e para 18. O erro (MAPE) muda? Porquê?
4. Que mês tem o maior efeito sazonal? Que ação de marketing/stock sugere para esse período?

**Regressão**
1. Qual o erro médio (MAE) em euros? É aceitável para a empresa?
2. Testar `max_depth` = 3, 8, 20 no Random Forest. Quando há *overfitting*?

**Integração:** usar o segmento do ficheiro `clientes_segmentados.csv` como nova variável no modelo preditivo. Melhora?

## Armadilhas 
- **Data leakage:** usar `gasto_prox_90d` para prever `abandonou` (ou vice-versa) daria resultados "perfeitos" mas falsos.
- Avaliar sempre em **dados de teste**, nunca nos de treino.
- Exatidão (*accuracy*) engana quando as classes estão desequilibradas: olhar também para precision, recall e AUC.
