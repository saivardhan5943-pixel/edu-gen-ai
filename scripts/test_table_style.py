import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

def set_ieee_table_style(table):
    """
    Apply standard IEEE conference table borders:
    Top horizontal line: 1 pt
    Header bottom line: 0.5 pt
    Table bottom line: 1 pt
    No vertical lines
    """
    tblPr = table._tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    
    # Top border
    top = OxmlElement('w:top')
    top.set(qn('w:val'), 'single')
    top.set(qn('w:sz'), '8')
    top.set(qn('w:space'), '0')
    top.set(qn('w:color'), '000000')
    tblBorders.append(top)
    
    # Bottom border
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '8')
    bottom.set(qn('w:space'), '0')
    bottom.set(qn('w:color'), '000000')
    tblBorders.append(bottom)
    
    # Inside horizontal border (light or none)
    insideH = OxmlElement('w:insideH')
    insideH.set(qn('w:val'), 'none')
    tblBorders.append(insideH)
    
    # Clear left, right, insideV
    for b_name in ['left', 'right', 'insideV']:
        b = OxmlElement(f'w:{b_name}')
        b.set(qn('w:val'), 'none')
        tblBorders.append(b)
        
    tblPr.append(tblBorders)
    
    # Header row formatting
    for cell in table.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = OxmlElement('w:tcBorders')
        b_bottom = OxmlElement('w:bottom')
        b_bottom.set(qn('w:val'), 'single')
        b_bottom.set(qn('w:sz'), '4')
        b_bottom.set(qn('w:color'), '000000')
        tcBorders.append(b_bottom)
        tcPr.append(tcBorders)

doc = docx.Document('test_output_sections.docx')
t = doc.add_table(rows=2, cols=2)
t.rows[0].cells[0].text = "Header 1"
t.rows[0].cells[1].text = "Header 2"
t.rows[1].cells[0].text = "Data 1"
t.rows[1].cells[1].text = "Data 2"
set_ieee_table_style(t)

doc.save('test_table_output.docx')
print("Table styled successfully!")
