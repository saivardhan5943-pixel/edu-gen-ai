import zipfile
import re
import docx

replacements = [
    (b'http://purl.oclc.org/ooxml/wordprocessingml/main', b'http://schemas.openxmlformats.org/wordprocessingml/2006/main'),
    (b'http://purl.oclc.org/ooxml/officeDocument/relationships', b'http://schemas.openxmlformats.org/officeDocument/2006/relationships'),
    (b'http://purl.oclc.org/ooxml/drawingml/main', b'http://schemas.openxmlformats.org/drawingml/2006/main'),
]

with zipfile.ZipFile('conference-template-a4.docx', 'r') as zin, zipfile.ZipFile('template_transitional.docx', 'w', compression=zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        for old, new in replacements:
            data = data.replace(old, new)
        zout.writestr(item, data)

print("Saved template_transitional.docx")

doc = docx.Document('template_transitional.docx')
print("Opened successfully with python-docx!")
print(f"Total Paragraphs: {len(doc.paragraphs)}")
print(f"Total Tables: {len(doc.tables)}")
print(f"Total Sections: {len(doc.sections)}")

for i, p in enumerate(doc.paragraphs[:30]):
    t = p.text.strip()
    if t:
        print(f"P{i:02d} [{p.style.name}]: {t[:90]}")
