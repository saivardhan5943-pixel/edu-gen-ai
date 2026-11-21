import docx
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

doc = docx.Document('template_transitional.docx')

print(f"Initial sections: {len(doc.sections)}")
print(f"Initial paragraphs: {len(doc.paragraphs)}")

# Let's inspect section 0 and section 3 sectPr
s0_sectPr = doc.sections[0]._sectPr
s3_sectPr = doc.sections[3]._sectPr

print("Section 0 XML:")
print(s0_sectPr.xml[:300])

print("\nSection 3 XML:")
print(s3_sectPr.xml[:300])
