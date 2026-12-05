"""
build_docx_f3_f4.py
Converte os relatorios Markdown da Fase 3 e Fase 4 em documentos Word (.docx)
limpos usando python-docx, sem marcadores Markdown residuais.
"""
from pathlib import Path
import re
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE_DIR = Path(__file__).resolve().parent.parent


def set_cell_shading(cell, fill_hex: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tc_pr.append(shd)


def add_inline_runs(paragraph, text: str) -> None:
    # Renderiza codigo inline `...` em fonte monoespacada e limpa **...** se houver
    parts = re.split(r"(`[^`]+`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("`") and part.endswith("`"):
            r = paragraph.add_run(part[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(9.5)
        else:
            clean = part.replace("**", "")
            r = paragraph.add_run(clean)
            r.font.name = "Calibri"
            r.font.size = Pt(10.5)


def md_para_docx(md_path: Path, docx_path: Path) -> None:
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.9)
        section.bottom_margin = Inches(0.9)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    style_normal = doc.styles["Normal"]
    style_normal.font.name = "Calibri"
    style_normal.font.size = Pt(10.5)

    lines = md_path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line:
            i += 1
            continue

        if line.startswith("# "):
            p = doc.add_heading(line[2:].strip(), level=1)
            for r in p.runs:
                r.font.name = "Calibri"
                r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
            i += 1
            continue

        if line.startswith("## "):
            p = doc.add_heading(line[3:].strip(), level=2)
            for r in p.runs:
                r.font.name = "Calibri"
                r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
            i += 1
            continue

        if line.startswith("### "):
            p = doc.add_heading(line[4:].strip(), level=3)
            for r in p.runs:
                r.font.name = "Calibri"
            i += 1
            continue

        if line.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            if len(tbl_lines) >= 3:
                headers = [c.strip() for c in tbl_lines[0].split("|")[1:-1]]
                rows = [[c.strip() for c in rl.split("|")[1:-1]] for rl in tbl_lines[2:]]
                table = doc.add_table(rows=1 + len(rows), cols=len(headers))
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                table.style = "Table Grid"
                for c_idx, h in enumerate(headers):
                    cell = table.rows[0].cells[c_idx]
                    set_cell_shading(cell, "E8EEF5")
                    p = cell.paragraphs[0]
                    r = p.add_run(h.replace("`", ""))
                    r.bold = True
                    r.font.name = "Calibri"
                    r.font.size = Pt(9.5)
                for r_idx, row in enumerate(rows, start=1):
                    for c_idx, val in enumerate(row[: len(headers)]):
                        cell = table.rows[r_idx].cells[c_idx]
                        p = cell.paragraphs[0]
                        r = p.add_run(val.replace("`", ""))
                        r.font.name = "Calibri"
                        r.font.size = Pt(9)
                doc.add_paragraph("")
            continue

        if line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            add_inline_runs(p, line[2:].strip())
            i += 1
            continue

        if re.match(r"^\d+\.\s+", line):
            p = doc.add_paragraph(style="List Number")
            add_inline_runs(p, re.sub(r"^\d+\.\s+", "", line).strip())
            i += 1
            continue

        p = doc.add_paragraph()
        add_inline_runs(p, line)
        i += 1

    doc.save(docx_path)
    print(f"DOCX gerado: {docx_path}")


def main() -> None:
    md_para_docx(
        BASE_DIR / "03_fase3_limpeza" / "RELATORIO_FASE_3_LIMPEZA_TRANSFORMACAO.md",
        BASE_DIR / "03_fase3_limpeza" / "Relatorio_Fase3_Limpeza_Transformacao.docx",
    )
    md_para_docx(
        BASE_DIR / "04_fase4_feature_engineering" / "RELATORIO_FASE_4_FEATURE_ENGINEERING.md",
        BASE_DIR / "04_fase4_feature_engineering" / "Relatorio_Fase4_Feature_Engineering.docx",
    )


if __name__ == "__main__":
    main()
