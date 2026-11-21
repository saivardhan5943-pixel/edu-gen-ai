import docx
from lxml import etree

doc = docx.Document('template_transitional.docx')
s3 = doc.sections[3]._sectPr
print(etree.tostring(s3, pretty_print=True).decode('utf-8'))
