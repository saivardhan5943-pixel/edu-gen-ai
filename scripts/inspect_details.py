import docx
from lxml import etree

doc = docx.Document('template_transitional.docx')

print("=== SECTIONS ===")
for i, s in enumerate(doc.sections):
    print(f"\n--- Section {i} ---")
    print(f"Orientation: {s.orientation}")
    print(f"Page width: {s.page_width.pt} pt ({s.page_width.inches:.2f} in / {s.page_width.cm:.2f} cm)")
    print(f"Page height: {s.page_height.pt} pt ({s.page_height.inches:.2f} in / {s.page_height.cm:.2f} cm)")
    print(f"Top margin: {s.top_margin.pt} pt")
    print(f"Bottom margin: {s.bottom_margin.pt} pt")
    print(f"Left margin: {s.left_margin.pt} pt")
    print(f"Right margin: {s.right_margin.pt} pt")
    print(f"Header distance: {s.header_distance.pt} pt")
    print(f"Footer distance: {s.footer_distance.pt} pt")
    cols = s._sectPr.xpath('./w:cols')
    if cols:
        print("Columns XML:", etree.tostring(cols[0]).decode('utf-8'))

print("\n=== PARAGRAPH STYLES ===")
styles_used = set()
for p in doc.paragraphs:
    styles_used.add(p.style.name)

for name in sorted(styles_used):
    try:
        st = doc.styles[name]
        font = st.font
        pf = st.paragraph_format
        font_name = font.name if font else "None"
        font_size = font.size.pt if (font and font.size) else "None"
        bold = font.bold if font else "None"
        italic = font.italic if font else "None"
        space_before = pf.space_before.pt if pf.space_before else "0"
        space_after = pf.space_after.pt if pf.space_after else "0"
        line_spacing = pf.line_spacing if pf.line_spacing else "None"
        alignment = pf.alignment
        print(f"Style: '{name}' | Font: {font_name} {font_size}pt (bold={bold}, italic={italic}) | Space: before={space_before}pt, after={space_after}pt, line={line_spacing} | Align: {alignment}")
    except Exception as e:
        print(f"Style: '{name}' error: {e}")

print("\n=== PARAGRAPHS OVERVIEW ===")
for i, p in enumerate(doc.paragraphs):
    if p.text.strip():
        print(f"[{i:02d}] ({p.style.name}) {p.text.strip()[:60]}")

print("\n=== TABLES ===")
for i, t in enumerate(doc.tables):
    print(f"Table {i} style: {t.style.name if t.style else 'None'}, rows: {len(t.rows)}, cols: {len(t.columns)}")
    for r_idx, row in enumerate(t.rows):
        row_txt = [c.text.strip().replace('\n', ' ') for c in row.cells]
        print(f"  Row {r_idx}: {row_txt[:4]}")
