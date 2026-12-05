import csv
import math
from datetime import datetime

enc_path = 'data/processed/tabela_analitica_encomendas.csv'
cli_path = 'data/processed/tabela_analitica_clientes.csv'

with open(enc_path, 'r', encoding='utf-8') as f:
    enc_rows = list(csv.DictReader(f))

with open(cli_path, 'r', encoding='utf-8') as f:
    cli_rows = list(csv.DictReader(f))

# 1. Mediana de review_score
scores = [float(r['review_score']) for r in enc_rows if r['review_score'] != '']
scores.sort()
mediana_review = scores[len(scores)//2]

# 2. Mediana de prazo por distrito para delivered
distrito_prazos = {}
for r in enc_rows:
    if r['order_status'] == 'delivered' and r['prazo_entrega_dias'] != '':
        dist = r['customer_state']
        distrito_prazos.setdefault(dist, []).append(float(r['prazo_entrega_dias']))

distrito_mediana_prazo = {}
for dist, prazos in distrito_prazos.items():
    prazos.sort()
    distrito_mediana_prazo[dist] = prazos[len(prazos)//2]

# 3. IQR para valor_total_pago
valores = [float(r['valor_total_pago']) for r in enc_rows]
valores.sort()
n = len(valores)
q1 = valores[int(n*0.25)]
q3 = valores[int(n*0.75)]
iqr = q3 - q1
lim_sup_valor = q3 + 1.5 * iqr
p99_valor = valores[int(n*0.99)]

# 4. Processar encomendas
enc_limpo_rows = []
for r in enc_rows:
    row = dict(r)
    
    # Tratamento de review_score
    if row['review_score'] == '':
        row['review_score_tratado'] = str(mediana_review)
        row['review_imputado'] = '1'
    else:
        row['review_score_tratado'] = row['review_score']
        row['review_imputado'] = '0'
        
    # Tratamento de prazo para delivered
    if row['order_status'] == 'delivered' and row['prazo_entrega_dias'] == '':
        med_dist = distrito_mediana_prazo.get(row['customer_state'], 5.0)
        row['prazo_entrega_dias'] = str(med_dist)
        row['prazo_imputado'] = '1'
    else:
        row['prazo_imputado'] = '0'
        
    # Outliers
    val = float(row['valor_total_pago'])
    row['is_outlier_valor'] = '1' if val > lim_sup_valor else '0'
    row['valor_total_pago_capped'] = str(min(val, p99_valor))
    
    # Normalizacao de texto
    row['customer_city'] = row['customer_city'].strip().title()
    row['categoria_principal'] = row['categoria_principal'].strip().lower()
    
    # Decomposicao temporal
    dt = datetime.strptime(row['order_purchase_timestamp'], '%Y-%m-%d')
    row['ano_compra'] = str(dt.year)
    row['mes_compra'] = str(dt.month)
    row['trimestre_compra'] = str((dt.month - 1) // 3 + 1)
    
    # One-Hot Encoding de pagamento
    metodo = row['metodo_pagamento_principal']
    for m in ['cartao_credito', 'mbway', 'multibanco', 'paypal', 'contra_reembolso']:
        row[f'pag_{m}'] = '1' if metodo == m else '0'
        
    enc_limpo_rows.append(row)

# Gravar encomendas limpas
with open('entregaveis_fase3/tabela_encomendas_limpa.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=list(enc_limpo_rows[0].keys()))
    writer.writeheader()
    writer.writerows(enc_limpo_rows)

# 5. Processar clientes
cli_limpo_rows = []
for r in cli_rows:
    row = dict(r)
    if row['media_review_score'] == '':
        row['media_review_score_tratada'] = str(mediana_review)
        row['review_imputado'] = '1'
    else:
        row['media_review_score_tratada'] = row['media_review_score']
        row['review_imputado'] = '0'
        
    row['concelho'] = row['concelho'].strip().title()
    row['distrito'] = row['distrito'].strip().title()
    cli_limpo_rows.append(row)

# Gravar clientes limpos
with open('entregaveis_fase3/tabela_clientes_limpa.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=list(cli_limpo_rows[0].keys()))
    writer.writeheader()
    writer.writerows(cli_limpo_rows)

# 6. Gravar log de qualidade
log_dados = [
    {
        'tabela': 'encomendas',
        'coluna': 'review_score',
        'problema': '321 valores em falta (3.05%) por clientes que nao avaliaram a encomenda.',
        'acao_tomada': 'Imputacao pela mediana global (4.0) e criacao da flag review_imputado.',
        'impacto': 'Permite manter 100% das encomendas em analises multivariadas e modelos preditivos.'
    },
    {
        'tabela': 'encomendas',
        'coluna': 'order_delivered_customer_date / prazo_entrega_dias',
        'problema': '269 registos nulos (206 canceladas e 63 entregues sem data de entrega registada).',
        'acao_tomada': 'Canceladas mantidas sem prazo de entrega; 63 entregues receberam a mediana do distrito.',
        'impacto': 'Evita distorcao no calculo de SLA logistico sem descartar vendas concluidas.'
    },
    {
        'tabela': 'encomendas',
        'coluna': 'valor_total_pago',
        'problema': '506 encomendas com valores acima de 382.28 EUR (outliers estatisticos por IQR).',
        'acao_tomada': 'Flag is_outlier_valor e capping winsorizado no P99 (986.35 EUR). Linhas mantidas.',
        'impacto': 'Preserva faturacao real da empresa e protege algoritmos sensiveis a extremos.'
    },
    {
        'tabela': 'encomendas / clientes',
        'coluna': 'customer_city / categoria_principal',
        'problema': 'Potencial inconsistencia de espacos e capitalizacao de texto.',
        'acao_tomada': 'Normalizacao sistematica com strip(), title() e lower().',
        'impacto': 'Agrupamentos e relatorios geograficos 100% consistentes.'
    },
    {
        'tabela': 'clientes',
        'coluna': 'media_review_score',
        'problema': '244 clientes (2.71%) sem qualquer avaliacao registada.',
        'acao_tomada': 'Imputacao pela mediana (4.0) e flag booleana de imputacao.',
        'impacto': 'Matriz de clientes completa, pronta para tecnicas de clustering (K-Means).'
    }
]

with open('entregaveis_fase3/log_qualidade_dados.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['tabela', 'coluna', 'problema', 'acao_tomada', 'impacto'])
    writer.writeheader()
    writer.writerows(log_dados)

print("Processamento concluído com sucesso:")
print(f"- Encomendas limpas: {len(enc_limpo_rows)}")
print(f"- Clientes limpos: {len(cli_limpo_rows)}")
print("- Log de qualidade exportado")
