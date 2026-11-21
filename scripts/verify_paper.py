import docx
from lxml import etree

doc = docx.Document('EduGenius_AI_IEEE_Research_Paper.docx')

print("=== RESEARCH PAPER VERIFICATION ===")
print(f"Total Sections: {len(doc.sections)}")
print(f"Total Paragraphs: {len(doc.paragraphs)}")
print(f"Total Tables: {len(doc.tables)}")

for i, s in enumerate(doc.sections):
    cols = s._sectPr.xpath('./w:cols')
    col_str = etree.tostring(cols[0]).decode('utf-8') if cols else "None"
    print(f"\nSection {i}: start_type={s.start_type}, page_width={s.page_width.pt} pt, page_height={s.page_height.pt} pt")
    print(f"  Margins: Top={s.top_margin.pt}pt, Bottom={s.bottom_margin.pt}pt, Left={s.left_margin.pt}pt, Right={s.right_margin.pt}pt")
    print(f"  Columns: {col_str}")

# Check styles used
styles_used = set(p.style.name for p in doc.paragraphs)
print(f"\nStyles Used in Document ({len(styles_used)}):")
for s in sorted(styles_used):
    count = sum(1 for p in doc.paragraphs if p.style.name == s)
    print(f"  {s:<20} : {count} paragraphs")

# Check headings breakdown
print("\nHeadings Hierarchy:")
for p in doc.paragraphs:
    if 'Heading' in p.style.name:
        print(f"  [{p.style.name}] {p.text[:70]}")

# Check tables breakdown
print(f"\nTables Breakdown ({len(doc.tables)}):")
for i, t in enumerate(doc.tables):
    rows = len(t.rows)
    cols = len(t.columns)
    header_text = " | ".join([c.text.strip().replace('\n', ' ') for c in t.rows[0].cells])
    print(f"  Table {i:02d} ({rows}x{cols}): {header_text[:75]}")

# Check inline shapes (pictures)
pictures = 0
for p in doc.paragraphs:
    runs_with_pic = [r for r in p.runs if 'drawing' in r._r.xml]
    pictures += len(runs_with_pic)
print(f"\nTotal Embedded Pictures: {pictures}")

# References count
ref_count = sum(1 for p in doc.paragraphs if p.style.name == 'references')
print(f"Total References Entries: {ref_count}")
