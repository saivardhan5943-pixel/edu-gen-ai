import docx
from lxml import etree

doc = docx.Document('template_transitional.docx')

print("--- HEADING 1 XML ---")
for p in doc.paragraphs:
    if p.style.name == 'Heading 1':
        print(etree.tostring(p._p).decode('utf-8')[:300])
        break

print("\n--- TABLE 0 XML ---")
if doc.tables:
    t = doc.tables[0]
    print(etree.tostring(t._tbl).decode('utf-8')[:600])

print("\n--- AUTHOR BLOCK XML ---")
for i in range(1, 10):
    p = doc.paragraphs[i]
    if p.text.strip():
        print(f"P{i}: style={p.style.name}")
        print(etree.tostring(p._p).decode('utf-8')[:250])
