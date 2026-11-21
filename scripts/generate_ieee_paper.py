# -*- coding: utf-8 -*-
"""
Master IEEE Research Paper Generator for EduGenius AI
Generates publication-quality, 13-15 page IEEE Conference Research Paper
Following strict IEEE A4 conference formatting requirements.
"""

import os
import sys
sys.path.insert(0, os.path.abspath('.'))
import copy
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

import scripts.build_paper_text as bpt
import scripts.paper_content as pc1
import scripts.paper_content_part2 as pc2
import scripts.paper_content_part3 as pc3
import scripts.paper_tables_and_algos as pta

def set_ieee_table_style(table):
    """Apply formal IEEE conference table borders and cell styling."""
    tblPr = table._tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    
    # Top border (1 pt)
    top = OxmlElement('w:top')
    top.set(qn('w:val'), 'single')
    top.set(qn('w:sz'), '8')
    top.set(qn('w:space'), '0')
    top.set(qn('w:color'), '000000')
    tblBorders.append(top)
    
    # Bottom border (1 pt)
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '8')
    bottom.set(qn('w:space'), '0')
    bottom.set(qn('w:color'), '000000')
    tblBorders.append(bottom)
    
    # Clear inside borders and vertical borders
    for b_name in ['left', 'right', 'insideV', 'insideH']:
        b = OxmlElement(f'w:{b_name}')
        b.set(qn('w:val'), 'none')
        tblBorders.append(b)
        
    tblPr.append(tblBorders)
    
    # Header row formatting
    for cell in table.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = OxmlElement('w:tcBorders')
        b_bottom = OxmlElement('w:bottom')
        b_bottom.set(qn('w:val'), 'single')
        b_bottom.set(qn('w:sz'), '4')
        b_bottom.set(qn('w:color'), '000000')
        tcBorders.append(b_bottom)
        tcPr.append(tcBorders)

def add_ieee_table(doc, table_spec):
    """Render a table with standard IEEE 'table head' above and 8pt text."""
    p_head = doc.add_paragraph(f"{table_spec['id']}\n{table_spec['title']}", style='table head')
    p_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    num_rows = len(table_spec['rows']) + 1
    num_cols = len(table_spec['headers'])
    table = doc.add_table(rows=num_rows, cols=num_cols)
    table.alignment = docx.enum.table.WD_TABLE_ALIGNMENT.CENTER
    
    # Header row
    for c_idx, h_text in enumerate(table_spec['headers']):
        cell = table.rows[0].cells[c_idx]
        cell.text = h_text
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(7.5)
                r.font.bold = True
                
    # Data rows
    for r_idx, row_data in enumerate(table_spec['rows']):
        row = table.rows[r_idx + 1]
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.text = str(val)
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx > 0 else WD_ALIGN_PARAGRAPH.CENTER
                for r in p.runs:
                    r.font.name = 'Times New Roman'
                    r.font.size = Pt(7.5)
                    
    set_ieee_table_style(table)
    # Add a small spacing paragraph
    p_space = doc.add_paragraph()
    p_space.paragraph_format.space_before = Pt(2)
    p_space.paragraph_format.space_after = Pt(4)

def add_ieee_algorithm(doc, algo_spec):
    """Render an algorithm box with IEEE borders and pseudo-code indentation."""
    # Box table with 1 column, 2 rows
    tbl = doc.add_table(rows=2, cols=1)
    tbl.alignment = docx.enum.table.WD_TABLE_ALIGNMENT.CENTER
    
    # Header cell (Algorithm Title)
    c0 = tbl.rows[0].cells[0]
    c0.text = f"{algo_spec['id']}: {algo_spec['title']}"
    for p in c0.paragraphs:
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(8.0)
            r.font.bold = True
            
    # Body cell (Algorithm Lines)
    c1 = tbl.rows[1].cells[0]
    c1.text = "\n".join(algo_spec['lines'])
    for p in c1.paragraphs:
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(7.5)
            
    # Set borders: top 1pt, bottom of header 0.5pt, bottom of box 1pt, no vertical borders
    tblPr = tbl._tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    
    top = OxmlElement('w:top')
    top.set(qn('w:val'), 'single')
    top.set(qn('w:sz'), '8')
    top.set(qn('w:space'), '0')
    top.set(qn('w:color'), '000000')
    tblBorders.append(top)
    
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '8')
    bottom.set(qn('w:space'), '0')
    bottom.set(qn('w:color'), '000000')
    tblBorders.append(bottom)
    
    for b_name in ['left', 'right', 'insideV', 'insideH']:
        b = OxmlElement(f'w:{b_name}')
        b.set(qn('w:val'), 'none')
        tblBorders.append(b)
        
    tblPr.append(tblBorders)
    
    # Border under header
    tcPr0 = c0._tc.get_or_add_tcPr()
    tcBorders0 = OxmlElement('w:tcBorders')
    b_bot0 = OxmlElement('w:bottom')
    b_bot0.set(qn('w:val'), 'single')
    b_bot0.set(qn('w:sz'), '4')
    b_bot0.set(qn('w:color'), '000000')
    tcBorders0.append(b_bot0)
    tcPr0.append(tcBorders0)
    
    p_space = doc.add_paragraph()
    p_space.paragraph_format.space_before = Pt(2)
    p_space.paragraph_format.space_after = Pt(4)

def add_ieee_figure(doc, img_path, caption_text, width_inches=3.35):
    """Insert figure image centered with 'figure caption' below."""
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(2)
        run_img = p_img.add_run()
        run_img.add_picture(img_path, width=Inches(width_inches))
        
        p_cap = doc.add_paragraph(caption_text, style='figure caption')
        p_cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(6)

def add_formatted_text(doc, text_items):
    """Add paragraphs supporting headings, formulas, and body text."""
    for item in text_items:
        # Check if heading
        if item.startswith("A. ") or item.startswith("B. ") or item.startswith("C. ") or \
           item.startswith("D. ") or item.startswith("E. ") or item.startswith("F. ") or \
           item.startswith("G. "):
            lines = item.split("\n", 1)
            h_line = lines[0].strip()
            p_h2 = doc.add_paragraph(h_line, style='Heading 2')
            if len(lines) > 1 and lines[1].strip():
                p_b = doc.add_paragraph(lines[1].strip(), style='Body Text')
        elif item.startswith("1) ") or item.startswith("2) ") or item.startswith("3) ") or \
             item.startswith("4) ") or item.startswith("5) "):
            lines = item.split("\n", 1)
            # If it's a sub-subheading
            if ":" in lines[0] and len(lines[0]) < 60:
                p_h3 = doc.add_paragraph(lines[0].strip(), style='Heading 3')
                if len(lines) > 1 and lines[1].strip():
                    doc.add_paragraph(lines[1].strip(), style='Body Text')
            else:
                doc.add_paragraph(item, style='Body Text')
        elif "\\begin{equation}" in item:
            # Extract equation text
            eq_text = item.replace("\\begin{equation}", "").replace("\\end{equation}", "").strip()
            p_eq = doc.add_paragraph(eq_text, style='equation')
            p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            doc.add_paragraph(item, style='Body Text')

def main():
    print("Beginning generation of IEEE Conference Research Paper...")
    
    # 1. Load transitional template
    doc = docx.Document('template_transitional.docx')
    
    # 2. Extract section definitions
    s0_sectPr = copy.deepcopy(doc.sections[0]._sectPr)
    for mar in s0_sectPr.xpath('./w:pgMar'):
        mar.set(qn('w:top'), '54pt')
        
    s3_sectPr = copy.deepcopy(doc.sections[3]._sectPr)
    
    # 3. Clear all old body elements from document
    body = doc._body._element
    for child in list(body):
        body.remove(child)
        
    # 4. SECTION 0: Title & Single Author Block (1 Column, Centered)
    p_title = doc.add_paragraph(bpt.TITLE, style='paper title')
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Author Block
    p_author_name = doc.add_paragraph(style='Author')
    p_author_name.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_name = p_author_name.add_run(bpt.AUTHOR_INFO['name'])
    r_name.font.name = 'Times New Roman'
    r_name.font.size = Pt(11.0)
    r_name.font.bold = True
    
    p_author_affil = doc.add_paragraph(style='Author')
    p_author_affil.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_affil = p_author_affil.add_run(
        f"{bpt.AUTHOR_INFO['department']}\n"
        f"{bpt.AUTHOR_INFO['institution']}\n"
        f"{bpt.AUTHOR_INFO['location']}\n"
        f"[Author Email: {bpt.AUTHOR_INFO['email']}]"
    )
    r_affil.font.name = 'Times New Roman'
    r_affil.font.size = Pt(10.0)
    r_affil.font.italic = True
    
    # Attach s0_sectPr to p_author_affil to create the section break into 2 columns!
    pPr_affil = p_author_affil._p.get_or_add_pPr()
    pPr_affil.append(copy.deepcopy(s0_sectPr))
    
    # 5. SECTION 1: Two-Column Continuous Body Begins
    # Abstract
    p_abs = doc.add_paragraph(style='Abstract')
    r_abs_lead = p_abs.add_run("Abstract—")
    r_abs_lead.bold = True
    r_abs_lead.italic = True
    r_abs_text = p_abs.add_run(bpt.ABSTRACT)
    
    # Keywords
    p_kw = doc.add_paragraph(style='Keywords')
    r_kw_lead = p_kw.add_run("Keywords—")
    r_kw_lead.bold = True
    r_kw_lead.italic = True
    r_kw_text = p_kw.add_run(", ".join(bpt.KEYWORDS))
    
    # SECTION I: INTRODUCTION
    doc.add_paragraph(pc1.SEC_I_TITLE, style='Heading 1')
    add_formatted_text(doc, pc1.SEC_I_TEXT)
    
    # SECTION II: RELATED WORK
    doc.add_paragraph(pc1.SEC_II_TITLE, style='Heading 1')
    add_formatted_text(doc, pc1.SEC_II_TEXT)
    
    # SECTION III: PROBLEM FORMULATION
    doc.add_paragraph(pc1.SEC_III_TITLE, style='Heading 1')
    add_formatted_text(doc, pc1.SEC_III_TEXT)
    
    # SECTION IV: SYSTEM ARCHITECTURE
    doc.add_paragraph(pc2.SEC_IV_TITLE, style='Heading 1')
    add_formatted_text(doc, pc2.SEC_IV_TEXT[:3])
    # Fig. 1 Architecture Diagram
    add_ieee_figure(doc, 'figures/fig1_system_architecture.png',
                    "Fig. 1. Overall architectural topology of EduGenius AI showing multi-agent orchestration, core domain engines, sandboxed execution runtime, and persistent relational data layers.")
    add_formatted_text(doc, pc2.SEC_IV_TEXT[3:])
    # TABLE I Subsystems
    add_ieee_table(doc, pta.TABLES[0])
    
    # SECTION V: DETAILED METHODOLOGY
    doc.add_paragraph(pc2.SEC_V_TITLE, style='Heading 1')
    # Subsection A Tutor
    add_formatted_text(doc, pc2.SEC_V_TEXT[:4])
    add_ieee_algorithm(doc, pta.ALGORITHMS[0])
    add_ieee_table(doc, pta.TABLES[2]) # TABLE III Prompt Directives
    
    # Subsection B RAG
    add_formatted_text(doc, pc2.SEC_V_TEXT[4:9])
    add_ieee_figure(doc, 'figures/fig2_rag_pipeline.png',
                    "Fig. 2. End-to-end Retrieval-Augmented Generation (RAG) and page-level provenance verification pipeline.")
    add_ieee_algorithm(doc, pta.ALGORITHMS[1])
    
    # Subsection C Video
    add_formatted_text(doc, pc2.SEC_V_TEXT[9:16])
    add_ieee_figure(doc, 'figures/fig3_video_pipeline.png',
                    "Fig. 3. Multimodal educational video generation pipeline coordinating script authoring, visual frame rendering, acoustic TTS, and FFmpeg muxing.")
    add_ieee_algorithm(doc, pta.ALGORITHMS[2])
    
    # Subsection D Code Sandbox
    add_formatted_text(doc, pc2.SEC_V_TEXT[16:22])
    
    # Subsection E & F Doubt & Assessment
    add_formatted_text(doc, pc2.SEC_V_TEXT[22:])
    
    # SECTION VI: DATABASE ARCHITECTURE
    doc.add_paragraph(pc3.SEC_VI_TITLE, style='Heading 1')
    add_formatted_text(doc, pc3.SEC_VI_TEXT[:2])
    # TABLE II Schemas
    add_ieee_table(doc, pta.TABLES[1])
    add_formatted_text(doc, pc3.SEC_VI_TEXT[2:])
    
    # SECTION VII: EMPIRICAL BENCHMARKS
    doc.add_paragraph(pc3.SEC_VII_TITLE, style='Heading 1')
    # A & B Unit tests
    add_formatted_text(doc, pc3.SEC_VII_TEXT[:3])
    add_ieee_table(doc, pta.TABLES[7]) # TABLE VIII Unit Tests
    
    # C Latency
    add_formatted_text(doc, pc3.SEC_VII_TEXT[3:5])
    add_ieee_table(doc, pta.TABLES[3]) # TABLE IV Component Latencies
    
    # D RAG Scaling
    add_formatted_text(doc, pc3.SEC_VII_TEXT[5:7])
    add_ieee_table(doc, pta.TABLES[4]) # TABLE V RAG Scaling
    add_ieee_figure(doc, 'figures/fig4_benchmarks.png',
                    "Fig. 4. Empirical performance benchmarks: (a) RAG indexing and retrieval latency across document volumes; (b) Multimodal video pipeline phase latency breakdown.")
    
    # E Compiler Sandbox
    add_formatted_text(doc, pc3.SEC_VII_TEXT[7:9])
    add_ieee_table(doc, pta.TABLES[5]) # TABLE VI Sandbox Boundaries
    
    # F Video Profiling
    add_formatted_text(doc, pc3.SEC_VII_TEXT[9:])
    add_ieee_table(doc, pta.TABLES[6]) # TABLE VII Video Profiling
    
    # SECTION VIII: DISCUSSION
    doc.add_paragraph(pc3.SEC_VIII_TITLE, style='Heading 1')
    add_formatted_text(doc, pc3.SEC_VIII_TEXT)
    
    # SECTION IX: CONCLUSION
    doc.add_paragraph(pc3.SEC_IX_TITLE, style='Heading 1')
    add_formatted_text(doc, pc3.SEC_IX_TEXT)
    
    # ACKNOWLEDGMENT
    doc.add_paragraph(pc3.SEC_ACK_TITLE, style='Heading 5')
    doc.add_paragraph(pc3.SEC_ACK_TEXT, style='Body Text')
    
    # REFERENCES
    doc.add_paragraph("REFERENCES", style='Heading 5')
    for ref_str in pc3.REFERENCES_LIST:
        p_ref = doc.add_paragraph(ref_str, style='references')
        p_ref.paragraph_format.space_before = Pt(0)
        p_ref.paragraph_format.space_after = Pt(2.5)
        p_ref.paragraph_format.left_indent = Inches(0.2)
        p_ref.paragraph_format.first_line_indent = Inches(-0.2)
        
    # Append final 2-column sectPr to body
    body.append(copy.deepcopy(s3_sectPr))
    
    output_filename = "EduGenius_AI_IEEE_Research_Paper.docx"
    doc.save(output_filename)
    print(f"Successfully generated research paper: {output_filename}")
    print(f"File size: {os.path.getsize(output_filename)} bytes")

if __name__ == "__main__":
    main()
