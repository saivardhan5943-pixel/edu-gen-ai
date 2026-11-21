import os
import win32com.client

doc_path = os.path.abspath('EduGenius_AI_IEEE_Research_Paper.docx')
pdf_path = os.path.abspath('EduGenius_AI_IEEE_Research_Paper.pdf')

word = None
try:
    word = win32com.client.Dispatch('Word.Application')
    word.Visible = False
    doc = word.Documents.Open(doc_path)
    
    # Force pagination
    doc.Repaginate()
    
    # Get page count
    pages = doc.ComputeStatistics(2) # 2 = wdStatisticPages
    words = doc.ComputeStatistics(0) # 0 = wdStatisticWords
    chars = doc.ComputeStatistics(3) # 3 = wdStatisticCharacters
    paras = doc.ComputeStatistics(4) # 4 = wdStatisticParagraphs
    
    print(f"WORD REPORT: Pages = {pages}")
    print(f"WORD REPORT: Words = {words}")
    print(f"WORD REPORT: Characters = {chars}")
    print(f"WORD REPORT: Paragraphs = {paras}")
    
    # Export to PDF as well
    doc.SaveAs(pdf_path, FileFormat=17) # 17 = wdFormatPDF
    print(f"WORD REPORT: Exported PDF to {pdf_path}")
    print(f"PDF File Size: {os.path.getsize(pdf_path)} bytes")
    
    doc.Close(False)
except Exception as e:
    print(f"Word automation error: {e}")
finally:
    if word:
        try:
            word.Quit()
        except:
            pass
