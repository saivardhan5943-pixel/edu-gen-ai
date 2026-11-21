import docx
from lxml import etree
import copy

# Load transitional template
doc = docx.Document('template_transitional.docx')

# Clone s3_sectPr (the 2-column section properties)
s3_sectPr = copy.deepcopy(doc.sections[3]._sectPr)

# Clone s0_sectPr (the 1-column section properties for top of page 1)
s0_sectPr = copy.deepcopy(doc.sections[0]._sectPr)
# Adjust top margin to 54pt if needed
for mar in s0_sectPr.xpath('./w:pgMar'):
    mar.set(docx.oxml.ns.qn('w:top'), '54pt')

print("Cloned sectPr successfully!")
