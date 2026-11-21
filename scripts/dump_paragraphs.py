import docx

doc = docx.Document('template_transitional.docx')
with open('template_paragraphs.txt', 'w', encoding='utf-8') as f:
    for i, p in enumerate(doc.paragraphs):
        sec_break = bool(p._p.xpath('./w:pPr/w:sectPr'))
        f.write(f"P{i:02d} | Style: {p.style.name:<16} | SecBreak: {sec_break} | Text: {p.text}\n")
print("Wrote template_paragraphs.txt, total:", len(doc.paragraphs))
