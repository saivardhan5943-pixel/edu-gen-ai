import docx

doc = docx.Document('template_transitional.docx')
body = doc._body._element
print(f"Total elements in body: {len(body)}")
for i, el in enumerate(body[:20]):
    tag = el.tag.split('}')[-1]
    ts = el.xpath('.//w:t')
    text = "".join([t.text for t in ts if t.text])
    pPr = el.xpath('./w:pPr/w:sectPr')
    has_sect = " [HAS sectPr]" if pPr else ""
    print(f"Element {i:02d}: <{tag}>{has_sect} | Text: {text[:60]}")
