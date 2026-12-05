"""
UC10811 - Projeto de Analise de Dados
Script para gerar o relatorio Word da Fase 2.
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUTPUT_DIR = os.path.join(BASE_DIR, "entregaveis_fase2")
DOCX_PATH = os.path.join(OUTPUT_DIR, "Relatorio_Fase2_Integracao_Dados_v2.docx")

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def format_table(table, col_widths, headers, data):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_shading(hdr_cells[i], "E2E8F0")
        set_cell_margins(hdr_cells[i], top=100, bottom=100, left=130, right=130)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for run in p.runs:
            run.font.name = "Calibri"
            run.font.size = Pt(9.5)
            run.font.bold = True
            run.font.color.rgb = RGBColor(15, 23, 42)

    for row_idx, row_data in enumerate(data):
        row_cells = table.add_row().cells
        bg_color = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for i, val in enumerate(row_data):
            row_cells[i].text = str(val)
            set_cell_shading(row_cells[i], bg_color)
            set_cell_margins(row_cells[i], top=80, bottom=80, left=130, right=130)
            p = row_cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(9)
                run.font.color.rgb = RGBColor(30, 41, 59)

    for row in table.rows:
        for i, w in enumerate(col_widths):
            row.cells[i].width = Inches(w)

def build_document():
    doc = docx.Document()

    for s in doc.sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)

    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(34, 34, 34)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(6)

    # Identificacao
    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_after = Pt(2)
    r_inst = p_meta.add_run("IEFP | Programa Pessoas 2030 | Portugal 2030\n")
    r_inst.font.size = Pt(9.5)
    r_inst.font.color.rgb = RGBColor(100, 116, 139)
    r_inst.bold = True

    r_uc = p_meta.add_run("UC10811 – Projeto de Análise de Dados (50 Horas)\n")
    r_uc.font.size = Pt(9.5)
    r_uc.font.color.rgb = RGBColor(100, 116, 139)

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(10)
    p_title.paragraph_format.space_after = Pt(4)
    r_title = p_title.add_run("Fase 2: Integração de Dados de Diversas Fontes")
    r_title.font.name = 'Calibri'
    r_title.font.size = Pt(22)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(15, 23, 42)

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(16)
    r_sub = p_sub.add_run("Consolidação analítica de encomendas e clientes a partir do modelo relacional")
    r_sub.font.size = Pt(12)
    r_sub.font.color.rgb = RGBColor(71, 85, 105)

    p_box = doc.add_paragraph()
    p_box.paragraph_format.space_after = Pt(18)
    r_box = p_box.add_run("Formadora: Sónia Rodrigues Martins\nFormando: André\nData: Novembro de 2026")
    r_box.font.size = Pt(10)
    r_box.font.color.rgb = RGBColor(51, 65, 85)
    p_box.paragraph_format.left_indent = Inches(0.2)

    p_line = doc.add_paragraph()
    p_line.paragraph_format.space_after = Pt(14)
    p_line_border = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="1" w:color="CBD5E1"/></w:pBdr>')
    p_line._p.get_or_add_pPr().append(p_line_border)

    # 1. O que foi feito
    h1 = doc.add_paragraph()
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(6)
    r_h1 = h1.add_run("1. O que foi feito nesta fase")
    r_h1.font.size = Pt(15)
    r_h1.font.bold = True
    r_h1.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph(
        "Depois de termos a base de dados relacional estruturada na Fase 1, o objetivo desta Fase 2 foi juntar as tabelas num formato "
        "analítico para podermos fazer a análise exploratória e os modelos nas fases seguintes."
    )

    doc.add_paragraph(
        "Para responder ao problema colocado pela loja online — analisar a retenção de clientes e prever quem volta a comprar —, "
        "criámos duas tabelas com níveis de detalhe diferentes:\n"
        "• Tabela de Encomendas: uma linha por pedido, com os dados do cliente, produtos, valores pagos, prazos e avaliação.\n"
        "• Tabela de Clientes: uma linha por cliente único, resumindo o total de compras, ticket médio e compras repetidas."
    )

    # 2. Decisoes na juncao
    h2 = doc.add_paragraph()
    h2.paragraph_format.space_before = Pt(14)
    h2.paragraph_format.space_after = Pt(6)
    r_h2 = h2.add_run("2. Principais decisões na junção das tabelas")
    r_h2.font.size = Pt(15)
    r_h2.font.bold = True
    r_h2.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph(
        "Ao fazer os cruzamentos entre tabelas, foi necessário resolver três situações práticas:\n\n"
        "1. Vários itens por encomenda: Uma encomenda pode conter vários produtos. Se fizéssemos a junção direta, a mesma encomenda "
        "aparecia duplicada. Para evitar isso, agregámos primeiro os itens por encomenda (somando preços e portes e guardando a categoria "
        "principal), garantindo que cada encomenda mantém uma única linha.\n\n"
        "2. Pagamentos combinados: Algumas compras são pagas através de métodos divididos ou com prestações. Agrupámos os pagamentos por "
        "encomenda para obter o valor total liquidado, o número máximo de prestações e o método de pagamento principal.\n\n"
        "3. Avaliações facultativas: Nem todos os clientes deixam avaliação após receber o pedido. Utilizámos um LEFT JOIN para que nenhuma "
        "encomenda ficasse de fora só por não ter avaliação. Nesses casos, o campo da nota fica vazio para ser tratado na fase de limpeza."
    )

    # 3. Verificacoes e Prazos
    h3 = doc.add_paragraph()
    h3.paragraph_format.space_before = Pt(14)
    h3.paragraph_format.space_after = Pt(6)
    r_h3 = h3.add_run("3. Verificações de integridade e prazos de entrega")
    r_h3.font.size = Pt(15)
    r_h3.font.bold = True
    r_h3.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph(
        "A junção das tabelas foi feita de forma sequencial no notebook (encomendas -> clientes -> itens -> pagamentos -> avaliações). "
        "A cada passo, confirmámos que o número de encomendas permaneceu inalterado, sem perda de registos nem multiplicações indevidas."
    )

    doc.add_paragraph(
        "Com as datas reunidas na mesma tabela, calculámos três variáveis de prazos:\n"
        "• Prazo real de entrega: dias que demorou entre a data da compra e a entrega ao cliente.\n"
        "• Prazo estimado: dias previstos comunicados ao cliente na altura da compra.\n"
        "• Atraso na entrega: dias decorridos após a data prevista (com valor 0 se foi entregue a tempo)."
    )

    # 4. Tabelas Finais
    h4 = doc.add_paragraph()
    h4.paragraph_format.space_before = Pt(14)
    h4.paragraph_format.space_after = Pt(6)
    r_h4 = h4.add_run("4. Tabelas Analíticas Finais")
    r_h4.font.size = Pt(15)
    r_h4.font.bold = True
    r_h4.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph(
        "Campos da tabela analítica de encomendas:"
    )

    enc_cols = [
        ["order_id", "TEXT", "Identificador único da encomenda"],
        ["customer_unique_id", "TEXT", "Código permanente do cliente físico"],
        ["customer_state", "TEXT", "Distrito ou Região Autónoma de entrega"],
        ["order_status", "TEXT", "Estado da encomenda (delivered, etc.)"],
        ["total_itens", "INTEGER", "Quantidade de artigos na encomenda"],
        ["valor_produtos", "REAL", "Montante gasto em produtos (€)"],
        ["valor_portes", "REAL", "Custo do frete (€)"],
        ["valor_total_itens", "REAL", "Valor total da encomenda (€)"],
        ["categoria_principal", "TEXT", "Categoria predominante dos artigos comprados"],
        ["metodo_pagamento_principal", "TEXT", "Método de pagamento (MB WAY, Cartão, etc.)"],
        ["max_parcelas", "INTEGER", "Número de prestações"],
        ["prazo_entrega_dias", "REAL", "Dias reais até à entrega"],
        ["atraso_entrega_dias", "REAL", "Dias de atraso face ao prazo previsto (0 se a tempo)"],
        ["review_score", "REAL", "Avaliação atribuída pelo cliente (1 a 5)"]
    ]
    t_enc = doc.add_table(rows=1, cols=3)
    format_table(t_enc, [1.8, 1.0, 3.6], ["Campo", "Tipo", "Descrição"], enc_cols)

    doc.add_paragraph().paragraph_format.space_before = Pt(8)
    doc.add_paragraph(
        "Campos da tabela analítica ao nível do cliente:"
    )

    cli_cols = [
        ["customer_unique_id", "TEXT", "Identificador persistente do cliente físico"],
        ["total_encomendas", "INTEGER", "Número de encomendas feitas pelo cliente"],
        ["total_itens_comprados", "INTEGER", "Total de artigos comprados no acumulado"],
        ["valor_total_gasto", "REAL", "Montante total gasto na loja (€)"],
        ["ticket_medio", "REAL", "Valor médio por encomenda (€)"],
        ["media_review_score", "REAL", "Média das avaliações deixadas pelo cliente"],
        ["primeira_compra", "TEXT", "Data da primeira compra"],
        ["ultima_compra", "TEXT", "Data da compra mais recente"],
        ["dias_entre_compras", "REAL", "Diferença em dias entre a primeira e a última compra"],
        ["cliente_recorrente", "INTEGER", "Indicador de cliente que comprou mais de uma vez (1 = Sim, 0 = Não)"],
        ["distrito", "TEXT", "Distrito de residência habitual"]
    ]
    t_cli = doc.add_table(rows=1, cols=3)
    format_table(t_cli, [1.8, 1.0, 3.6], ["Campo", "Tipo", "Descrição"], cli_cols)

    # 5. Conclusao
    h5 = doc.add_paragraph()
    h5.paragraph_format.space_before = Pt(14)
    h5.paragraph_format.space_after = Pt(6)
    r_h5 = h5.add_run("5. Ficheiros Entregues")
    r_h5.font.size = Pt(15)
    r_h5.font.bold = True
    r_h5.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph(
        "Na pasta entregaveis_fase2:\n"
        "• Notebook Jupyter (01_notebook_integracao.ipynb): Código documentado passo a passo com importação, junção e validação.\n"
        "• Tabela de Encomendas (CSV): tabela_analitica_encomendas.csv.\n"
        "• Tabela de Clientes (CSV): tabela_analitica_clientes.csv.\n"
        "• Base de Dados SQLite: As duas tabelas foram também guardadas no ficheiro ecommerce.db.\n"
        "• Relatório Técnico: Documentação do processo de integração."
    )

    doc.save(DOCX_PATH)
    print(f"[OK] Word Fase 2 atualizado em: {DOCX_PATH}")

if __name__ == "__main__":
    build_document()
