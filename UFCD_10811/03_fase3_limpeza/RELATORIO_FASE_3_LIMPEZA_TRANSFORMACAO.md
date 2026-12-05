# Relatório Técnico: Fase 3: Limpeza, correção e transformação de dados

UC10811: Projeto de Análise de Dados
Formadora: Sónia Rodrigues Martins
Formando: André

## 1. Enquadramento

Após a integração das oito tabelas na Fase 2, esta etapa cobre a limpeza e transformação dos dados antes da criação de novas variáveis e da modelagem. O trabalho incide sobre as duas tabelas consolidadas na fase anterior: 10.534 encomendas (28 colunas) e 9.000 clientes únicos (14 colunas), com compras entre 1 de janeiro de 2022 e 31 de dezembro de 2024.

O código da Fase 3 está em `scripts/fase3_limpeza_transformacao.py` e no notebook `01_notebook_limpeza_transformacao.ipynb`. A padronização numérica segue a mesma estrutura de `StandardScaler` usada nos scripts de referência da pasta `Exemplos_Modelos`.

## 2. Perfil inicial e anomalias encontradas

A verificação inicial avaliou chaves repetidas, datas incoerentes e campos vazios.

Não existem duplicados nas chaves primárias: `order_id` tem 10.534 valores únicos e `customer_unique_id` tem 9.000. Também não existe nenhuma encomenda com data de entrega anterior à data de compra (`order_delivered_customer_date < order_purchase_timestamp` deu 0 casos).

Os valores nulos concentram-se em três pontos:

- `review_score` tem 321 nulos (3,05% das encomendas), porque parte dos clientes não responde ao pedido de avaliação.
- `order_delivered_customer_date`, `prazo_entrega_dias`, `atraso_entrega_dias` e `entrega_atrasada` têm 269 nulos cada. O cruzamento com `order_status` mostra que 206 correspondem a encomendas canceladas (`canceled`) e 63 a encomendas entregues (`delivered`) sem data de entrega gravada.
- `media_review_score` na tabela de clientes tem 244 nulos (2,71% dos clientes).

## 3. Tratamento de valores nulos

Apagar linhas com valores em falta reduziria a amostra em mais de 3% e retiraria vendas reais do faturamento. Cada campo foi tratado conforme o seu significado de negócio.

Em `review_score`, a mediana global (4,0) foi imputada na nova coluna `review_score_tratado`, acompanhada pela flag binária `review_imputado` (1 quando estimado, 0 quando real). A mediana faz mais sentido do que a média numa escala ordinal de 1 a 5, e a flag permite verificar mais tarde se a imputação influencia algum modelo. A mesma regra aplica-se a `media_review_score` na tabela de clientes (`media_review_score_tratada` e `review_imputado`).

Nos prazos de entrega, os dois cenários ficaram separados. As 206 encomendas canceladas mantiveram o prazo nulo, porque nunca chegaram a ser entregues. Nas 63 encomendas entregues sem data, foi imputada a mediana do prazo de entrega do respectivo distrito (`customer_state`), com recálculo de `atraso_entrega_dias` e `entrega_atrasada` e marcação com `prazo_imputado = 1`.

## 4. Detecção e tratamento de outliers

Os extremos de `valor_total_pago` e `valor_portes` foram avaliados pelo método do Intervalo Interquartil (IQR = Q3 - Q1, limite superior = Q3 + 1,5 * IQR) e comparados com o critério de Z-score (Z-score > 3).

| Variável | Q1 | Mediana | Q3 | Limite sup. IQR | P99 | Máximo | Outliers IQR | Z-score > 3 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `valor_total_pago` (€) | 55,36 | 103,77 | 186,11 | 382,24 | 643,94 | 8.621,43 | 506 (4,80%) | 68 |
| `valor_portes` (€) | 13,16 | 22,12 | 38,37 | 76,19 | 104,85 | 1.255,65 | 311 (2,95%) | 82 |

Em uma loja online, encomendas caras ou fretes altos costumam corresponder a carrinhos com vários itens ou produtos pesados, não a erros de registro. Nenhuma linha foi eliminada. Os valores originais foram mantidos, com adição das flags `is_outlier_valor` e `is_outlier_portes` e criação de versões com teto no percentil 99 (`valor_total_pago_capped` em 643,94 € e `valor_portes_capped` em 104,85 €). O faturamento real fica intacto e os algoritmos sensíveis à escala ficam protegidos de valores extremos.

## 5. Correção de tipos, normalização e padronização

As cinco colunas de data foram convertidas para `datetime` para validar a cronologia e extrair `ano_compra`, `mes_compra` e `trimestre_compra`.

Nos campos de texto, os espaços nas extremidades foram removidos com `strip()`, cidades e distritos ficaram em formato título com `title()` e `categoria_principal` passou para minúsculas com `lower()`.

Para preparar a entrada nos modelos das fases seguintes, foram aplicadas duas transformações:

1. One-Hot Encoding dos cinco métodos de pagamento (`pag_cartao_credito`, `pag_mbway`, `pag_multibanco`, `pag_paypal` e `pag_contra_reembolso`).
2. Padronização com `StandardScaler` (média 0 e desvio padrão 1) nas variáveis numéricas principais, seguindo o mesmo padrão usado nos exemplos de clustering, PCA e regressão logística da pasta `Exemplos_Modelos`. Nas encomendas foram criadas `valor_produtos_z`, `valor_portes_capped_z`, `valor_total_pago_capped_z` e `prazo_entrega_dias_z`. Nos clientes foram criadas `total_encomendas_z`, `valor_total_gasto_z`, `ticket_medio_z` e `media_review_score_tratada_z`.

## 6. Log de qualidade de dados

O registro completo das intervenções foi exportado para `log_qualidade_dados.csv`.

| Tabela | Coluna | Problema | Ação tomada | Impacto |
| :--- | :--- | :--- | :--- | :--- |
| encomendas | `review_score` | 321 nulos (3,05%) sem avaliação enviada. | Imputação pela mediana (4,0) em `review_score_tratado` e flag `review_imputado`. | Mantém as 10.534 encomendas sem perder o controle sobre valores estimados. |
| encomendas | `order_delivered_customer_date` / `prazo_entrega_dias` | 269 nulos (206 canceladas e 63 entregues sem data). | Canceladas mantidas nulas; 63 entregues imputadas pela mediana do distrito com recálculo de atraso e flag `prazo_imputado`. | Evita distorcer prazos com pedidos cancelados e recupera 63 entregas reais. |
| encomendas | `valor_total_pago` | 506 outliers IQR (4,80%), máximo 8.621,43 € (68 com Z-score > 3). | Flag `is_outlier_valor` e teto no P99 (643,94 €) em `valor_total_pago_capped`. | Preserva o faturamento real e reduz distorção em modelos baseados em distância. |
| encomendas | `valor_portes` | 311 outliers IQR (2,95%), máximo 1.255,65 €. | Flag `is_outlier_portes` e teto no P99 (104,85 €) em `valor_portes_capped`. | Controla fretes extremos sem eliminar vendas legítimas. |
| encomendas / clientes | `customer_city`, `customer_state`, `categoria_principal`, `concelho`, `distrito` | Risco de espaços extras e maiúsculas irregulares. | Normalização com `strip()`, `title()` e `lower()`. | Agrupamentos geográficos e por categoria consistentes. |
| encomendas | Pagamento e variáveis numéricas | Categorias em texto e escalas distintas (euros vs dias). | One-Hot Encoding (`pag_*`) e `StandardScaler` (`*_z`). | Tabela pronta para correlações, PCA e modelos lineares. |
| clientes | `media_review_score` e métricas numéricas | 244 clientes (2,71%) sem avaliação e variáveis em escalas diferentes. | Imputação pela mediana (4,0), flag `review_imputado` e `StandardScaler` (`*_z`). | Matriz de clientes sem nulos e padronizada para clustering. |

## 7. Arquivos entregues nesta fase

- `tabela_encomendas_limpa.csv` (10.534 linhas, 47 colunas)
- `tabela_clientes_limpa.csv` (9.000 linhas, 20 colunas)
- `log_qualidade_dados.csv` (7 registros de qualidade)
- `01_notebook_limpeza_transformacao.ipynb` (Notebook Jupyter executado com outputs reais)
- `Relatorio_Fase3_Limpeza_Transformacao.docx`
