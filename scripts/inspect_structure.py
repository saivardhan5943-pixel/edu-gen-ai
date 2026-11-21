import docx

doc = docx.Document('template_transitional.docx')

for i in range(15, len(doc.paragraphs)):
    p = doc.paragraphs[i]
    if p.style.name in ['Heading 1', 'Heading 2', 'Heading 3', 'references', 'figure caption', 'table head', 'table footnote']:
        print(f"P{i:02d} [{p.style.name}]: '{p.text}'")

print("\n--- TABLES DETAILS ---")
for t_idx, t in enumerate(doc.tables):
    print(f"Table {t_idx}: {len(t.rows)} rows x {len(t.columns)} cols")
    for r_idx, row in enumerate(t.rows):
        print(f"  Row {r_idx}: {[c.text.strip().replace(chr(10), ' ') for c in row.cells]}")
