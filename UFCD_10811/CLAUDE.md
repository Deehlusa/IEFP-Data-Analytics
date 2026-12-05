# UFCD 10811 - Data Analytics

## Contexto

Projeto de analise de dados organizado por fases curriculares. O trabalho usa
Python, pandas, scikit-learn, notebooks Jupyter e SQLite.

## Estrutura

- `00_enunciado_e_referencias/`: enunciado e exemplos de modelos.
- `01_fase1_modelo_dados/`: modelagem relacional e scripts SQLite.
- `02_fase2_integracao/`: integracao das fontes em tabelas analiticas.
- `03_fase3_limpeza/`: limpeza, tratamento de nulos e transformacao.
- `04_fase4_feature_engineering/`: variaveis RFM e features de comportamento.
- `data/`: dados raw, processados e intermediarios.
- `scripts/`: pipelines Python e geracao de notebooks/documentos.
- `_arquivo/`: arquivos historicos; nao usar como fonte atual.

## Convencoes

- Preservar os entregaveis historicos em `_arquivo/entregas/` e os arquivos principais de cada fase.
- Identificar a fase antes de modificar arquivos ou dados.
- Nao misturar dados de treino e teste em modelos preditivos.
- Evitar data leakage e documentar a divisao temporal ou aleatoria usada.
- Preferir nomes e comentarios em portugues para artefatos da disciplina.
- Tratar dados brutos como entrada; gravar resultados em pasta processada ou de entrega.

## Fluxo principal

1. Criar ou atualizar o modelo de dados na Fase 1.
2. Integrar os dados na Fase 2.
3. Limpar e padronizar na Fase 3.
4. Criar features na Fase 4.
5. Validar notebooks e scripts a partir das saidas geradas.
