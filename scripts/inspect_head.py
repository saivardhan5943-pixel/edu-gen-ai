import docx

doc = docx.Document('template_transitional.docx')

for i in range(15):
    p = doc.paragraphs[i]
    print(f"P{i:02d} [{p.style.name}]: text='{p.text}'")
    for r in p.runs:
        print(f"   run: font={r.font.name}, size={r.font.size.pt if r.font.size else None}, bold={r.font.bold}, italic={r.font.italic}, text='{r.text}'")
