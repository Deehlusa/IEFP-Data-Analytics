# Projeto de Análise de Dados — UC10811

- **Código da UC:** UC10811
- **Carga Horária Associada:** 50h
- **Formadora:** Sónia Rodrigues Martins (`for202598@formacao.iefp.pt`)
- **Fonte:** `10811_ProjAnaliseDados.pdf` (26 páginas)

---

## Objetivos

- Desenvolver um projeto de análise de dados, com base num problema de negócio.

## Conteúdos

- Conceção de um modelo de dados
- Integração de dados de diversas fontes
- Limpeza, correção e transformação de dados
- Criação de novas variáveis
- Desenvolvimento de um relatório de análise exploratória
- Criação de visualizações para descrever os dados
- Criação de modelos descritivos (*clustering*)
- Criação de modelos preditivos simples

Referência do catálogo: <https://catalogo.snq.gov.pt/ufcdDetalhe/17555>

## Metodologia de Avaliação

- A avaliação terá os seguintes componentes:
  - Participação nas sessões de formação (10%)
  - Projeto Prático (90%)
    - Dividido por várias fases de entrega

---

## 1. Título e problema de negócio

- **Título:** Quem são os nossos clientes e quem vai voltar a comprar? Segmentação e previsão de recompra numa loja online.
- **Contexto:** uma empresa de comércio eletrónico sediada em Portugal e com clientes de todo o país tem muitos clientes que compram uma única vez. A administração quer saber:
  1. Que tipos de clientes existem e que valor têm para o negócio?
  2. Que fatores (preço, prazo de entrega, avaliação, categoria, região) influenciam a recompra e a satisfação?
  3. É possível prever que clientes vão voltar a comprar nos 6 meses seguintes, para dirigir campanhas de retenção?
- **Objetivo geral:** desenvolver um projeto completo de análise de dados que responda a este problema, do modelo de dados até ao modelo preditivo e às recomendações.

---

## 2. Fontes de Dados

Dataset **sintético com contexto português** (loja online com clientes em todos os 18 distritos e nas regiões autónomas dos Açores e da Madeira, vendas de janeiro de 2022 a junho de 2026, valores em euros), gerado pelo script do projeto. Tem várias tabelas relacionadas, ideal para integração de dados, e segue o esquema do **Olist Brazilian E-Commerce** (Kaggle):

<https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce>

*(Os dados que precisam estão todos na pasta "Data")*

| Fonte | Formato | Conteúdo |
| --- | --- | --- |
| `customers` | CSV | identificador do cliente, cliente único, código postal, distrito ou região autónoma (20 no total) |
| `orders` | CSV | encomendas, estados, datas (compra, aprovação, entrega, entrega estimada) |
| `order_items` | CSV | produtos por encomenda, preço (€), portes |
| `order_payments` | CSV | cartão de crédito, MB WAY, Multibanco, PayPal, contra-reembolso; prestações; valor |
| `order_reviews` | CSV | pontuação (1 a 5) |
| `products` + `category_translation` | CSV | categoria (em português) e peso do produto |
| `sellers` | CSV | vendedores e distrito |
| Fonte complementar real (INE, dados.gov.pt) | CSV/Excel | vendas ou emprego no comércio a retalho por mês, para enriquecer a análise |

---

## 3. Ferramentas

- **Python:** `pandas`, `numpy`, `matplotlib`/`plotly`, `scikit-learn`, Jupyter Notebook (facultativo).
- **SQL** (SQLite ou PostgreSQL) para o modelo de dados.
- **Power BI** ou **Tableau Public** (opcional) para dashboard final. – Sob análise
- **Git/GitHub** para versionamento e **Markdown/Word** para o relatório.

---

## 4. Fases do projeto

### Fase 1 – Conceção de um modelo de dados (5 h)

- Identificar entidades, atributos, chaves primárias e estrangeiras.
- Desenhar o **diagrama entidade-relação** e, para análise, um **modelo em estrela** (tabela de factos *Encomendas* e dimensões *Cliente*, *Produto*, *Vendedor*, *Tempo*, *Pagamento*).
- Criar a base de dados (SQLite) e documentar o dicionário de dados.
- **Entregável:** diagrama ER/estrela, dicionário de dados, script SQL de criação.

### Fase 2 – Integração de dados de diversas fontes (5 h)

- Importar os 8 ficheiros.
- Relacionar tabelas através de *joins* (cliente → encomenda → itens → pagamentos → avaliações).
- Validar a integridade referencial e o número de registos após cada junção.
- **Entregável:** notebook de integração / tabela analítica consolidada (uma linha por encomenda e por cliente).

### Fase 3 – Limpeza, correção e transformação de dados (5 h)

- Perfil dos dados: tipos, valores nulos, duplicados, *outliers*, inconsistências (ex.: datas de entrega anteriores à compra).
- Tratamento de nulos (remoção, imputação por média/mediana/moda, justificada).
- Correção de tipos, normalização de texto (categorias, cidades), tratamento de *outliers* (IQR ou *z-score*).
- Transformações: conversão de datas, codificação de variáveis categóricas, normalização/standardização de variáveis numéricas.
- Registar um **log de qualidade de dados** (problema, ação tomada, impacto).
- **Entregável:** dataset limpo e log de qualidade.

### Fase 4 – Criação de novas variáveis (*feature engineering*) (5 h)

- Variáveis **RFM** por cliente: *Recency* (dias desde a última compra), *Frequency* (nº de encomendas), *Monetary* (valor total gasto).
- Prazo real de entrega, atraso face ao previsto, valor médio por encomenda, peso dos portes no preço.
- Nº de categorias distintas compradas, uso de prestações, pontuação média de avaliação.
- Variáveis temporais: mês, dia da semana, época (Natal, *Black Friday*).
- **Variável alvo:** `recompra_6m` (1 se o cliente voltou a comprar nos 6 meses após a primeira compra, 0 caso contrário).
- **Entregável:** tabela final de variáveis (*feature table*) documentada.

### Fase 5 – Relatório de análise exploratória (EDA) (5 h)

- Estatística descritiva (média, mediana, desvio-padrão, quartis) e distribuições.
- Análise de correlações entre variáveis (matriz de correlação, testes simples).
- Análise por segmento: região, categoria, método de pagamento, avaliação.
- Hipóteses a testar, por exemplo: *entregas atrasadas reduzem a avaliação e a recompra*.
- Redigir o relatório com conclusões intermédias.
- **Entregável:** relatório de EDA (notebook / PDF).

### Fase 6 – Criação de visualizações (5 h)

- Pelo menos **8 visualizações** adequadas ao tipo de dado: histogramas, *boxplots*, gráficos de barras, linhas temporais, mapas de calor (correlação), dispersão, mapa por distrito.
- Boas práticas: títulos claros, eixos legendados, escolha de cores, ausência de elementos redundantes.
- Dashboard interativo (Power BI/Tableau/Plotly Dash) com filtros por período, região e categoria e indicadores-chave (receita, nº de clientes, taxa de recompra, avaliação média).
- **Entregável:** galeria de gráficos e dashboard.

### Fase 7 – Modelos descritivos: *clustering* (5 h)

- Selecionar variáveis (RFM + comportamento) e padronizá-las.
- Aplicar **K-Means**; escolher *k* com o método do cotovelo (*elbow*) e o coeficiente de silhueta.
- (Opcional) comparar com *clustering* hierárquico.
- Interpretar e nomear os segmentos (ex.: *Campeões*, *Clientes ocasionais*, *Em risco*, *Perdidos*), caracterizando-os com perfis médios e gráficos de radar/barras.
- Propor uma ação de marketing para cada segmento.
- **Entregável:** ficha de caracterização dos segmentos (Relatório).

### Fase 8 – Modelos preditivos simples (5 h)

- Dividir dados em treino e teste (ex.: 70/30, estratificado).
- Modelos: **regressão logística** (base) e **árvore de decisão** (interpretável); opcionalmente *Random Forest* para comparação.
- Avaliação: *accuracy*, precisão, *recall*, F1, matriz de confusão e curva ROC/AUC; validação cruzada.
- Análise da importância das variáveis e discussão de limitações (desequilíbrio de classes, *overfitting*).
- Opcional: regressão linear simples para prever o valor gasto.
- **Entregável:** notebook do modelo, tabela comparativa de métricas e conclusões.

### Fase 9 – Conclusões, recomendações e apresentação (5 h)

- Responder às perguntas de negócio com base nos resultados.
- Recomendações acionáveis (ex.: melhorar prazos de entrega nas regiões com pior avaliação; campanhas para o segmento *Em risco*).
- **Entregável:** relatório final e repositório do projeto.

---

## 5. Cronograma (50 horas)

| Fase | Horas |
| --- | --- |
| 1. Modelo de dados | 5 |
| 2. Integração de dados | 5 |
| 3. Limpeza e transformação | 5 |
| 4. Novas variáveis | 5 |
| 5. Análise exploratória | 5 |
| 6. Visualizações | 5 |
| 7. Clustering | 5 |
| 8. Modelos preditivos | 5 |
| 9. Conclusões e apresentação | 5 |
| **Total** | **45 (5h extra)** |

---

## 6. Estrutura do relatório final

1. Resumo executivo
2. Problema de negócio e objetivos
3. Dados e modelo de dados
4. Integração, limpeza e transformação
5. Novas variáveis
6. Análise exploratória e visualizações
7. Modelo descritivo (*clustering*)
8. Modelo preditivo
9. Conclusões, limitações e recomendações
10. Anexos (dicionário de dados, código, log de qualidade)

---

## 8. Critérios de avaliação

| Critério | Peso |
| --- | --- |
| Modelo de dados e integração | 15% |
| Limpeza, correção e transformação | 15% |
| Criação de variáveis | 10% |
| Análise exploratória e visualizações | 20% |
| Clustering | 15% |
| Modelo preditivo | 15% |
| Relatório e conclusões | 10% |

---

## Bibliografia

### Análise de dados, estatística e aprendizagem automática

- Géron, A. (2022). *Hands-on machine learning with Scikit-Learn, Keras, and TensorFlow* (3.ª ed.). O'Reilly Media.
- James, G., Witten, D., Hastie, T., & Tibshirani, R. (2021). *An introduction to statistical learning: With applications in R* (2.ª ed.). Springer.
- Hosmer, D. W., Lemeshow, S., & Sturdivant, R. X. (2013). *Applied logistic regression* (3.ª ed.). Wiley.
- Breiman, L., Friedman, J. H., Olshen, R. A., & Stone, C. J. (1984). *Classification and regression trees*. Wadsworth.
- Tukey, J. W. (1977). *Exploratory data analysis*. Addison-Wesley.
- MacQueen, J. (1967). Some methods for classification and analysis of multivariate observations. In *Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability* (Vol. 1, pp. 281–297). University of California Press.
- Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics*, 20, 53–65.
- Fawcett, T. (2006). An introduction to ROC analysis. *Pattern Recognition Letters*, 27(8), 861–874.
- Fader, P. S., Hardie, B. G. S., & Lee, K. L. (2005). RFM and CLV: Using iso-value curves for customer base analysis. *Journal of Marketing Research*, 42(4), 415–430.

### Python e ferramentas

- McKinney, W. (2022). *Python for data analysis* (3.ª ed.). O'Reilly Media.
- VanderPlas, J. (2016). *Python data science handbook*. O'Reilly Media.
- McKinney, W. (2010). Data structures for statistical computing in Python. In *Proceedings of the 9th Python in Science Conference* (pp. 56–61).
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362.
- Pedregosa, F., Varoquaux, G., Gramfort, A., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95.
- Waskom, M. L. (2021). seaborn: Statistical data visualization. *Journal of Open Source Software*, 6(60), 3021.

### Modelação de dados e qualidade de dados

- Chen, P. P. (1976). The entity-relationship model: Toward a unified view of data. *ACM Transactions on Database Systems*, 1(1), 9–36.
- Kimball, R., & Ross, M. (2013). *The data warehouse toolkit: The definitive guide to dimensional modeling* (3.ª ed.). Wiley.
- Wickham, H. (2014). Tidy data. *Journal of Statistical Software*, 59(10), 1–23.

### Visualização e comunicação

- Few, S. (2012). *Show me the numbers: Designing tables and graphs to enlighten* (2.ª ed.). Analytics Press.
- Knaflic, C. N. (2015). *Storytelling with data: A data visualization guide for business professionals*. Wiley.

### Documentação e referências adicionais

- Documentation Pandas: *pandas: powerful Python data analysis toolkit*. Disponível em: <https://pandas.pydata.org>
- Documentation NumPy: *NumPy v1.26 Manual*. Disponível em: <https://numpy.org/doc>
- Documentation Scikit-Learn: *scikit-learn: machine learning in Python*. Disponível em: <https://scikit-learn.org>
- Bruce, P., Bruce, A., & Gedeck, P. (2020). *Practical Statistics for Data Scientists: 50+ Essential Concepts Using R and Python* (2nd ed.). O'Reilly Media.
