"""
UC10811 - Projeto de Analise de Dados
Script para gerar o relatorio Word da Fase 1.
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUTPUT_DIR = os.path.join(BASE_DIR, "entregaveis_fase1")
DOCX_PATH = os.path.join(OUTPUT_DIR, "Relatorio_Fase1_Modelo_Dados_v2.docx")
DIAGRAM_PATH = os.path.join(OUTPUT_DIR, "01_diagrama_er_relacional.png")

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

    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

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
    r_title = p_title.add_run("Fase 1: Conceção do Modelo de Dados")
    r_title.font.name = 'Calibri'
    r_title.font.size = Pt(22)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(15, 23, 42)

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(16)
    r_sub = p_sub.add_run("Modelação relacional da base de dados de comércio eletrónico em Portugal")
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

    # 1. Problema de Negocio
    h1 = doc.add_paragraph()
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(6)
    r_h1 = h1.add_run("1. Problema de Negócio e Enquadramento")
    r_h1.font.size = Pt(15)
    r_h1.font.bold = True
    r_h1.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph(
        "Este trabalho baseia-se numa loja online que vende para todo o território português (os 18 distritos do continente "
        "e as Regiões Autónomas dos Açores e da Madeira), com registos de transações entre janeiro de 2022 e junho de 2026."
    )

    doc.add_paragraph(
        "A questão colocada pela gerência prende-se com a retenção de clientes: muitos clientes fazem apenas uma compra. "
        "O objetivo do projeto é analisar quem são estes clientes, perceber que fatores (prazos de entrega, valor dos portes, "
        "avaliações ou categorias de produtos) influenciam a recompra e tentar prever quem voltará a comprar nos 6 meses seguintes."
    )

    doc.add_paragraph(
        "Nesta primeira fase, o trabalho consistiu em estruturar os dados num modelo relacional limpo no SQLite, "
        "definir as chaves primárias e estrangeiras, desenhar o diagrama ER e documentar o dicionário de dados."
    )

    # 2. Estrutura do Modelo Relacional
    h2 = doc.add_paragraph()
    h2.paragraph_format.space_before = Pt(14)
    h2.paragraph_format.space_after = Pt(6)
    r_h2 = h2.add_run("2. Estrutura do Modelo Relacional")
    r_h2.font.size = Pt(15)
    r_h2.font.bold = True
    r_h2.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph(
        "A partir dos ficheiros da pasta de dados, foram identificadas 8 tabelas relacionais:"
    )

    entities = [
        ("customers:", " Localização dos clientes. O customer_id identifica a transação da encomenda e customer_unique_id identifica o cliente físico, permitindo associar compras repetidas do mesmo comprador."),
        ("orders:", " Registo de cada encomenda, com o respetivo estado e datas de compra, envio e entrega."),
        ("order_items:", " Artigos incluídos em cada encomenda, indicando o produto, preço e portes de envio."),
        ("order_payments:", " Métodos de pagamento utilizados (MB WAY, Multibanco, Cartão, Contra-reembolso ou PayPal) e número de prestações."),
        ("order_reviews:", " Avaliações de 1 a 5 deixadas pelos clientes após a entrega do pedido."),
        ("products:", " Catálogo de produtos, com categoria e peso em gramas."),
        ("sellers:", " Vendedores parceiros e localidade de envio."),
        ("product_category_name_translation:", " Tradução dos nomes das categorias de português para inglês.")
    ]

    for title, desc in entities:
        p_ent = doc.add_paragraph(style='List Bullet')
        p_ent.paragraph_format.space_after = Pt(2)
        r_t = p_ent.add_run(title)
        r_t.bold = True
        r_t.font.color.rgb = RGBColor(15, 23, 42)
        p_ent.add_run(desc)

    # Relacionamentos
    h2_sub = doc.add_paragraph()
    h2_sub.paragraph_format.space_before = Pt(10)
    h2_sub.paragraph_format.space_after = Pt(4)
    r_h2sub = h2_sub.add_run("2.1. Relações e Cardinalidades")
    r_h2sub.font.size = Pt(12.5)
    r_h2sub.font.bold = True
    r_h2sub.font.color.rgb = RGBColor(30, 41, 59)

    doc.add_paragraph(
        "As relações entre tabelas seguem o funcionamento da loja:\n"
        "• customers para orders (1 : N): Um cliente pode realizar várias encomendas ao longo do tempo.\n"
        "• orders para order_items (1 : N): Uma encomenda pode conter vários produtos.\n"
        "• orders para order_payments (1 : N): O pagamento pode ser feito de uma só vez ou com métodos divididos.\n"
        "• orders para order_reviews (1 : 1): Cada encomenda tem no máximo uma avaliação atribuída.\n"
        "• products para order_items (1 : N): O mesmo produto pode ser vendido em encomendas diferentes.\n"
        "• sellers para order_items (1 : N): Um vendedor expede itens para várias encomendas.\n"
        "• product_category_name_translation para products (1 : N): Cada categoria abrange vários produtos do catálogo."
    )

    # 3. Diagrama ER
    h3 = doc.add_paragraph()
    h3.paragraph_format.space_before = Pt(14)
    h3.paragraph_format.space_after = Pt(6)
    r_h3 = h3.add_run("3. Diagrama Entidade-Relação (ERD)")
    r_h3.font.size = Pt(15)
    r_h3.font.bold = True
    r_h3.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph(
        "O diagrama abaixo mostra a estrutura das 8 tabelas em notação 2D simples, com retângulos, "
        "chaves primárias (PK), chaves estrangeiras (FK) e linhas de ligação com as cardinalidades."
    )

    if os.path.exists(DIAGRAM_PATH):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(DIAGRAM_PATH, width=Inches(6.4))

        p_caption = doc.add_paragraph()
        p_caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_caption.paragraph_format.space_after = Pt(12)
        r_cap = p_caption.add_run("Figura 1: Diagrama Entidade-Relação das 8 tabelas do sistema.")
        r_cap.font.size = Pt(9.5)
        r_cap.font.italic = True
        r_cap.font.color.rgb = RGBColor(100, 116, 139)

    # 4. Dicionario de Dados
    h4 = doc.add_paragraph()
    h4.paragraph_format.space_before = Pt(14)
    h4.paragraph_format.space_after = Pt(6)
    r_h4 = h4.add_run("4. Dicionário de Dados")
    r_h4.font.size = Pt(15)
    r_h4.font.bold = True
    r_h4.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph(
        "Campos, tipos de dados em SQLite e regras definidas para cada tabela:"
    )

    dict_tables = [
        ("customers (Clientes)", [
            ["customer_id", "TEXT", "PK", "Código da sessão do cliente na encomenda"],
            ["customer_unique_id", "TEXT", "Obrigatório", "Código do cliente físico (cruza recompras)"],
            ["customer_zip_code_prefix", "INTEGER", "Obrigatório", "Prefixo do código postal"],
            ["customer_city", "TEXT", "Obrigatório", "Concelho de residência"],
            ["customer_state", "TEXT", "Obrigatório", "Distrito ou Região Autónoma de Portugal"]
        ]),
        ("orders (Encomendas)", [
            ["order_id", "TEXT", "PK", "Código da encomenda"],
            ["customer_id", "TEXT", "FK", "Referência à tabela customers"],
            ["order_status", "TEXT", "Obrigatório", "Estado da encomenda (delivered, canceled, etc.)"],
            ["order_purchase_timestamp", "TEXT", "Obrigatório", "Data e hora da compra"],
            ["order_approved_at", "TEXT", "-", "Data e hora de aprovação do pagamento"],
            ["order_delivered_carrier_date", "TEXT", "-", "Data de envio para a transportadora"],
            ["order_delivered_customer_date", "TEXT", "-", "Data de entrega ao cliente"],
            ["order_estimated_delivery_date", "TEXT", "Obrigatório", "Data estimada de entrega"]
        ]),
        ("order_items (Itens de Encomenda)", [
            ["order_id", "TEXT", "PK, FK", "Encomenda a que pertence o item"],
            ["order_item_id", "INTEGER", "PK", "Número sequencial do item na encomenda"],
            ["product_id", "TEXT", "FK", "Produto vendido"],
            ["seller_id", "TEXT", "FK", "Vendedor responsável pelo envio"],
            ["shipping_limit_date", "TEXT", "Obrigatório", "Data limite para envio"],
            ["price", "REAL", "Obrigatório", "Preço do produto em euros (€)"],
            ["freight_value", "REAL", "Obrigatório", "Valor dos portes em euros (€)"]
        ]),
        ("order_payments (Pagamentos)", [
            ["order_id", "TEXT", "PK, FK", "Encomenda liquidada"],
            ["payment_sequential", "INTEGER", "PK", "Sequencial do pagamento"],
            ["payment_type", "TEXT", "Obrigatório", "Método de pagamento (MB WAY, Cartão, etc.)"],
            ["payment_installments", "INTEGER", "Obrigatório", "Número de prestações"],
            ["payment_value", "REAL", "Obrigatório", "Valor pago nesta modalidade (€)"]
        ]),
        ("order_reviews (Avaliações)", [
            ["review_id", "TEXT", "PK", "Código da avaliação"],
            ["order_id", "TEXT", "FK", "Encomenda avaliada"],
            ["review_score", "INTEGER", "CHECK (1 a 5)", "Classificação dada pelo cliente (1 a 5)"],
            ["review_comment_title", "TEXT", "-", "Título do comentário"],
            ["review_comment_message", "TEXT", "-", "Texto da avaliação"],
            ["review_creation_date", "TEXT", "Obrigatório", "Data de envio do pedido de avaliação"],
            ["review_answer_timestamp", "TEXT", "Obrigatório", "Data de resposta do cliente"]
        ]),
        ("products (Produtos)", [
            ["product_id", "TEXT", "PK", "Código do produto no catálogo"],
            ["product_category_name", "TEXT", "FK", "Categoria do produto"],
            ["product_weight_g", "REAL", "-", "Peso do produto em gramas"]
        ]),
        ("sellers (Vendedores)", [
            ["seller_id", "TEXT", "PK", "Código do vendedor parceiro"],
            ["seller_zip_code_prefix", "INTEGER", "Obrigatório", "Prefixo do código postal"],
            ["seller_city", "TEXT", "Obrigatório", "Localidade do comerciante"],
            ["seller_state", "TEXT", "Obrigatório", "Distrito ou Região Autónoma de expedição"]
        ]),
        ("product_category_name_translation (Categorias)", [
            ["product_category_name", "TEXT", "PK", "Nome da categoria em português"],
            ["product_category_name_english", "TEXT", "Obrigatório", "Nome em inglês"]
        ])
    ]

    col_widths = [1.8, 0.9, 1.2, 2.5]
    headers = ["Campo", "Tipo", "Restrição", "Descrição"]

    for table_title, rows in dict_tables:
        p_t = doc.add_paragraph()
        p_t.paragraph_format.space_before = Pt(8)
        p_t.paragraph_format.space_after = Pt(2)
        r_t = p_t.add_run(table_title)
        r_t.font.size = Pt(11)
        r_t.bold = True
        r_t.font.color.rgb = RGBColor(30, 41, 59)

        table = doc.add_table(rows=1, cols=4)
        format_table(table, col_widths, headers, rows)

    # 5. Criacao da Base de Dados
    h5 = doc.add_paragraph()
    h5.paragraph_format.space_before = Pt(14)
    h5.paragraph_format.space_after = Pt(6)
    r_h5 = h5.add_run("5. Implementação no SQLite")
    r_h5.font.size = Pt(15)
    r_h5.font.bold = True
    r_h5.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph(
        "A base de dados foi criada no ficheiro ecommerce.db a partir do script SQL. "
        "Na importação dos ficheiros, detetou-se que o ficheiro de avaliações tinha registos repetidos com o mesmo review_id. "
        "Esses duplicados foram filtrados na inserção para garantir que a chave primária mantinha a sua unicidade."
    )

    doc.add_paragraph(
        "Foi executado o comando PRAGMA foreign_key_check no SQLite, confirmando que todas as chaves estrangeiras "
        "têm correspondência e que a integridade entre tabelas está correta."
    )

    doc.save(DOCX_PATH)
    print(f"[OK] Word Fase 1 atualizado em: {DOCX_PATH}")

if __name__ == "__main__":
    build_document()
