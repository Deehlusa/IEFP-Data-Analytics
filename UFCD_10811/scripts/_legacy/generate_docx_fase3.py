import zipfile
import xml.etree.ElementTree as ET
import os

TEMPLATE_DOCX = 'entregaveis_fase2/Relatorio_Fase2_Integracao_Dados_v2.docx'
OUTPUT_DOCX = 'entregaveis_fase3/Relatorio_Fase3_Limpeza_Transformacao.docx'

with open('entregaveis_fase3/RELATORIO_FASE_3_LIMPEZA_TRANSFORMACAO.md', 'r', encoding='utf-8') as f:
    md_content = f.read()

# Construir novo document.xml formatado de forma limpa
sections = md_content.split('\n\n')

p_elements = []

def make_p(text, style='Normal', bold=False, italic=False, size=22, align='left', space_after=120):
    align_xml = f'<w:jc w:val="{align}"/>' if align != 'left' else ''
    b_xml = '<w:b/>' if bold else ''
    i_xml = '<w:i/>' if italic else ''
    
    # Escape xml entities
    clean_text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    
    return f'''<w:p>
        <w:pPr>
            <w:pStyle w:val="{style}"/>
            {align_xml}
            <w:spacing w:after="{space_after}" w:line="276" w:lineRule="auto"/>
        </w:pPr>
        <w:r>
            <w:rPr>
                <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
                {b_xml}
                {i_xml}
                <w:sz w:val="{size}"/>
            </w:rPr>
            <w:t xml:space="preserve">{clean_text}</w:t>
        </w:r>
    </w:p>'''

def make_table(headers, rows):
    tbl_xml = ['<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/><w:tblBorders><w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/><w:left w:val="none"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/><w:right w:val="none"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="E0E0E0"/><w:insideV w:val="none"/></w:tblBorders></w:tblPr>']
    
    # Header
    tbl_xml.append('<w:tr><w:trPr><w:tblHeader/></w:trPr>')
    for h in headers:
        clean_h = h.strip().replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        tbl_xml.append(f'''<w:tc><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="F2F4F7"/><w:tcMar><w:top w:w="120" w:type="dxa"/><w:bottom w:w="120" w:type="dxa"/><w:left w:w="120" w:type="dxa"/><w:right w:w="120" w:type="dxa"/></w:tcMar></w:tcPr>
            <w:p><w:pPr><w:spacing w:after="0"/></w:pPr><w:r><w:rPr><w:b/><w:sz w:val="18"/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr><w:t>{clean_h}</w:t></w:r></w:p></w:tc>''')
    tbl_xml.append('</w:tr>')
    
    # Data rows
    for r in rows:
        tbl_xml.append('<w:tr>')
        for c in r:
            clean_c = c.strip().replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            tbl_xml.append(f'''<w:tc><w:tcPr><w:tcMar><w:top w:w="100" w:type="dxa"/><w:bottom w:w="100" w:type="dxa"/><w:left w:w="120" w:type="dxa"/><w:right w:w="120" w:type="dxa"/></w:tcMar></w:tcPr>
                <w:p><w:pPr><w:spacing w:after="0"/></w:pPr><w:r><w:rPr><w:sz w:val="18"/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr><w:t>{clean_c}</w:t></w:r></w:p></w:tc>''')
        tbl_xml.append('</w:tr>')
    
    tbl_xml.append('</w:tbl>')
    return ''.join(tbl_xml)

# Processar markdown para OpenXML
for sec in sections:
    sec = sec.strip()
    if not sec:
        continue
    
    if sec.startswith('# '):
        p_elements.append(make_p(sec[2:], style='Heading1', bold=True, size=34, space_after=180))
    elif sec.startswith('## '):
        p_elements.append(make_p(sec[3:], style='Heading2', bold=True, size=26, space_after=140))
    elif sec.startswith('### '):
        p_elements.append(make_p(sec[4:], style='Heading3', bold=True, size=22, space_after=100))
    elif sec.startswith('|'):
        lines = [l.strip() for l in sec.split('\n') if l.strip()]
        if len(lines) >= 3:
            raw_headers = [c.strip() for c in lines[0].split('|')[1:-1]]
            raw_rows = []
            for r_line in lines[2:]:
                raw_rows.append([c.strip() for c in r_line.split('|')[1:-1]])
            p_elements.append(make_table(raw_headers, raw_rows))
            p_elements.append(make_p('', space_after=120))
    elif sec.startswith('* ') or sec.startswith('- '):
        for bullet in sec.split('\n'):
            b_text = bullet.strip().lstrip('*-').strip()
            if b_text:
                p_elements.append(make_p(f'• {b_text}', size=20, space_after=80))
    else:
        p_elements.append(make_p(sec, size=20, space_after=120))

doc_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
    <w:body>
        {''.join(p_elements)}
        <w:sectPr>
            <w:pgSz w:w="11906" w:h="16838"/>
            <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>
        </w:sectPr>
    </w:body>
</w:document>'''

# Criar docx copiando assets do template
with zipfile.ZipFile(TEMPLATE_DOCX, 'r') as zin:
    with zipfile.ZipFile(OUTPUT_DOCX, 'w') as zout:
        for item in zin.infolist():
            if item.filename == 'word/document.xml':
                zout.writestr('word/document.xml', doc_xml.encode('utf-8'))
            else:
                zout.writestr(item, zin.read(item.filename))

print(f"Documento Word criado com sucesso em: {OUTPUT_DOCX}")
