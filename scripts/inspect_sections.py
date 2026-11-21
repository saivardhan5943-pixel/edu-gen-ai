import docx
from lxml import etree

doc = docx.Document('template_transitional.docx')

print(f"Total sections: {len(doc.sections)}")
for i, s in enumerate(doc.sections):
    cols = s._sectPr.xpath('./w:cols')
    col_str = etree.tostring(cols[0]).decode('utf-8') if cols else "None"
    print(f"Section {i}: start_type={s.start_type}, page_width={s.page_width.pt}, margins(T={s.top_margin.pt}, B={s.bottom_margin.pt}, L={s.left_margin.pt}, R={s.right_margin.pt})")
    print(f"  Cols: {col_str}")

# Check which paragraphs contain section breaks
for idx, p in enumerate(doc.paragraphs):
    pPr = p._p.xpath('./w:pPr/w:sectPr')
    if pPr:
        print(f"Paragraph {idx} has a section break (w:sectPr)! Text: {p.text[:40]}")
