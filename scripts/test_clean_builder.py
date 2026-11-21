import docx
from lxml import etree
import copy

# Load transitional template
doc = docx.Document('template_transitional.docx')

# 1. Grab s0_sectPr and s3_sectPr
s0_sectPr = copy.deepcopy(doc.sections[0]._sectPr)
for mar in s0_sectPr.xpath('./w:pgMar'):
    mar.set(docx.oxml.ns.qn('w:top'), '54pt')

s3_sectPr = copy.deepcopy(doc.sections[3]._sectPr)

# 2. Clear all elements from doc._body._element EXCEPT styles/settings
body = doc._body._element
# Remove all children from body
for child in list(body):
    body.remove(child)

# 3. Add Title in Section 0
p_title = doc.add_paragraph(
    "EduGenius AI: An Intelligent Personalized Learning Platform Using Large Language Models and Multi-Agent Artificial Intelligence",
    style='paper title'
)

# 4. Add Author
p_author1 = doc.add_paragraph("Kothamasu Ramya", style='Author')
p_author2 = doc.add_paragraph("Department of Information Technology\nVignan's Foundation for Science, Technology and Research\nAndhra Pradesh, India\n[Author Email: kothamasuramya@example.edu]", style='Author')

# On p_author2, attach s0_sectPr into its pPr!
pPr2 = p_author2._p.get_or_add_pPr()
pPr2.append(copy.deepcopy(s0_sectPr))

# 5. Add Abstract in Section 1 (2 columns)
p_abs = doc.add_paragraph(style='Abstract')
r1 = p_abs.add_run("Abstract—")
r1.bold = True
r1.italic = True
r2 = p_abs.add_run("This is a test abstract text verifying two-column layout.")

# 6. Add Keywords
p_kw = doc.add_paragraph(style='Keywords')
r_kw1 = p_kw.add_run("Keywords—")
r_kw1.bold = True
r_kw1.italic = True
r_kw2 = p_kw.add_run("Large Language Models, Artificial Intelligence, Personalized Learning.")

# 7. Add Heading 1 and Body Text
p_h1 = doc.add_paragraph("I. INTRODUCTION", style='Heading 1')
p_b1 = doc.add_paragraph("This is the introductory text in column format.", style='Body Text')

# 8. Set final sectPr on body to s3_sectPr (2 columns)
body.append(copy.deepcopy(s3_sectPr))

# Save test
doc.save('test_output_sections.docx')
print("Saved test_output_sections.docx")

# Re-open and verify sections
doc2 = docx.Document('test_output_sections.docx')
print(f"Re-opened sections count: {len(doc2.sections)}")
for i, s in enumerate(doc2.sections):
    cols = s._sectPr.xpath('./w:cols')
    col_str = etree.tostring(cols[0]).decode('utf-8') if cols else "None"
    print(f"Section {i}: start_type={s.start_type}, cols={col_str}")
