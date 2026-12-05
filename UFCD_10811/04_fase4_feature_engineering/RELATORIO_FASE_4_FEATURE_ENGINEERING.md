# Relatório Técnico: Fase 4: Criação de novas variáveis (Feature Engineering)

UC10811: Projeto de Análise de Dados
Formadora: Sónia Rodrigues Martins
Formando: André

## 1. Objetivo

Com os dados limpos na Fase 3, foram construídas a tabela final de variáveis (`feature_table_clientes.csv`) e a tabela enriquecida de encomendas (`feature_table_encomendas.csv`). O objetivo é fornecer variáveis de negócio prontas para a análise exploratória (Fase 5), a segmentação por clustering (Fase 7) e a previsão de recompra em 6 meses (Fase 8).

Os nomes das variáveis RFM e a padronização com `StandardScaler` seguem o padrão da pasta `Exemplos_Modelos` (`recencia_dias`, `frequencia`, `valor_total`, `ticket_medio`, `n_categorias`, `antiguidade_meses`), permitindo reutilizar diretamente os modelos de K-Means, PCA, Regressão Logística e Árvore de Decisão nas fases seguintes.

## 2. Variáveis RFM e antiguidade

A data de referência foi definida em `2025-01-01`, um dia depois da última encomenda do histórico (`2024-12-31`). A partir dela foram calculadas para os 9.000 clientes:

- `recencia_dias`: dias desde a última compra até 2025-01-01 (mediana de 528 dias).
- `frequencia`: número total de encomendas do cliente (mediana de 1 encomenda; 7.603 clientes compraram 1 vez, 1.266 compraram 2 vezes, 125 compraram 3 vezes e 6 compraram 4 vezes).
- `valor_total` e `valor_total_capped`: soma do valor pago pelo cliente, em valor real e com o teto P99 por encomenda (mediana de 117,91 €).
- `antiguidade_dias` e `antiguidade_meses`: tempo desde a primeira compra do cliente até a data de referência.
- `r_score`, `f_score`, `m_score` e `rfm_score`: pontuações de 1 a 4 por quartis (com ordenação estável para lidar com empates em `frequencia = 1`) e soma composta de 3 a 12.

## 3. Variáveis operacionais, de comportamento e temporais

Em nível de encomenda e depois agregadas por cliente, foram criadas as métricas pedidas no enunciado:

- `prazo_entrega_dias` e `prazo_medio_entrega`: tempo real entre a compra e a entrega. Para os 147 clientes cuja única encomenda foi cancelada, a mediana global do prazo foi imputada com a flag `sem_entrega_concluida = 1` para evitar nulos no clustering.
- `atraso_entrega_dias`, `atraso_medio_entrega` e `taxa_entrega_atrasada`: diferença em relação ao prazo previsto e proporção de encomendas entregues fora do prazo.
- `ticket_medio`: valor médio gasto por encomenda.
- `peso_portes_pct` e `peso_portes_medio_pct`: razão entre `valor_portes` e `valor_total_pago`. Em média, o frete representa 24,23% do valor pago por cliente.
- `n_categorias`: número de categorias distintas compradas por cada cliente, obtido pelo cruzamento direto de `olist_order_items_dataset.csv` com `olist_products_dataset.csv`. Do total de 9.000 clientes, 7.631 compraram em 1 categoria, 1.232 em 2, 127 em 3, 9 em 4 e 1 cliente em 5 categorias.
- `usa_prestacoes`, `media_parcelas` e `max_parcelas`: 27,29% dos clientes recorreram a pagamento parcelado (`max_parcelas > 1`).
- `media_review_score_tratada` e `review_imputado`: satisfação média tratada do cliente.
- Variáveis temporais por encomenda: `mes_compra`, `dia_semana_num`, `dia_semana_nome`, `fim_de_semana` e `epoca_comercial` (`Natal` de 1 a 25 de dezembro, `Black Friday` de 20 a 30 de novembro, `Saldos` em janeiro e agosto, `Normal` no resto do ano), além das flags `is_natal` e `is_black_friday`. Nas 10.534 encomendas, 7.679 ocorreram em época normal, 1.821 em saldos, 732 no Natal e 302 na Black Friday.

## 4. Variável alvo (`recompra_6m`) e prevenção de data leakage

A variável alvo `recompra_6m` assume valor 1 se o cliente voltou a comprar até 180 dias após a primeira compra, e 0 caso contrário.

| Conjunto | Clientes | Recompra em 6 meses (`recompra_6m = 1`) | Taxa de recompra |
| :--- | ---: | ---: | ---: |
| Base completa | 9.000 | 1.299 | 14,43% |
| Elegíveis com janela completa (>= 180 dias antes de 2024-12-31) | 7.496 | 1.153 | 15,38% |

Dois cuidados metodológicos ficaram resolvidos já nesta fase, seguindo o alerta de armadilhas da pasta `Exemplos_Modelos`:

1. Censura à direita: clientes cuja primeira compra ocorreu depois de 4 de julho de 2024 não tiveram 6 meses completos de observação até o fim de 2024. A coluna `elegivel_janela_6m` identifica os 7.496 clientes com janela completa para treino e teste confiáveis na Fase 8.
2. Prevenção de data leakage: variáveis agregadas de todo o histórico (`frequencia`, `valor_total`, `recencia_dias`) contêm informação das compras futuras. Se entrassem no modelo de classificação para prever `recompra_6m`, o modelo teria desempenho artificialmente alto e inútil em produção. Por isso foram criadas 14 variáveis com prefixo `p1_*` (`p1_valor_total`, `p1_peso_portes_pct`, `p1_prazo_entrega`, `p1_atraso_entrega`, `p1_entrega_atrasada`, `p1_review_score`, `p1_usa_prestacoes`, `p1_max_parcelas`, `p1_mes_compra`, `p1_dia_semana_num`, `p1_fim_de_semana`, `p1_epoca_comercial`, `p1_is_natal`, `p1_is_black_friday`), calculadas exclusivamente sobre a primeira compra. Na Fase 7 (clustering) entram as variáveis RFM agregadas; na Fase 8 (previsão de recompra) entram as variáveis `p1_*`.

## 5. Padronização para clustering

Assim como em `01_modelo_descritivo_clustering.py`, as sete variáveis destinadas à segmentação (`recencia_dias`, `frequencia`, `valor_total_capped`, `ticket_medio`, `n_categorias`, `peso_portes_medio_pct` e `media_review_score_tratada`) foram padronizadas com `StandardScaler` e gravadas nas colunas com sufixo `_z`. Todas as 20 colunas da Fase 3 foram preservadas na tabela final para manter continuidade com as Fases 1 e 2; todas as variáveis tratadas e novas têm 0 valores nulos.

## 6. Dicionário de variáveis criadas

O dicionário completo está em `dicionario_variaveis_fase4.csv`.

| Grupo | Variáveis principais | Descrição |
| :--- | :--- | :--- |
| RFM | `recencia_dias`, `frequencia`, `valor_total`, `valor_total_capped`, `r_score`, `f_score`, `m_score`, `rfm_score` | Recência, frequência, valor monetário e pontuações por quartis. |
| Comportamento | `ticket_medio`, `peso_portes_medio_pct`, `n_categorias` | Valor médio por pedido, peso do frete no preço e diversidade de categorias. |
| Pagamento | `usa_prestacoes`, `media_parcelas`, `max_parcelas` | Uso de pagamento parcelado e número médio/máximo de parcelas. |
| Logística | `prazo_medio_entrega`, `atraso_medio_entrega`, `taxa_entrega_atrasada`, `sem_entrega_concluida` | Desempenho de entrega sentido pelo cliente. |
| Satisfação | `media_review_score_tratada`, `review_imputado` | Avaliação média de 1 a 5 e controle de imputação. |
| Temporal | `antiguidade_dias`, `antiguidade_meses`, `comprou_natal`, `comprou_black_friday`, `epoca_comercial` | Tempo de relação e compras em períodos sazonais. |
| Sem leakage | `p1_valor_total`, `p1_peso_portes_pct`, `p1_prazo_entrega`, `p1_atraso_entrega`, `p1_review_score`, `p1_usa_prestacoes`, `p1_epoca_comercial` (14 colunas) | Atributos observados apenas na primeira compra para a Fase 8. |
| Alvo e controle | `recompra_6m`, `elegivel_janela_6m` | Alvo binário de recompra em 180 dias e filtro de janela observável. |
| Padronização | `*_z` (7 colunas) | Variáveis de clustering escaladas com `StandardScaler`. |

## 7. Arquivos entregues nesta fase

- `feature_table_clientes.csv` (9.000 linhas, 66 colunas, todas as colunas da Fase 2/3 preservadas e 0 nulos nas variáveis tratadas/novas)
- `feature_table_encomendas.csv` (10.534 linhas, 55 colunas)
- `dicionario_variaveis_fase4.csv` (documentação das variáveis)
- `01_notebook_feature_engineering.ipynb` (Notebook Jupyter executado com outputs reais)
- `Relatorio_Fase4_Feature_Engineering.docx`
