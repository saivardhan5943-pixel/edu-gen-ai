import zipfile
import re

with zipfile.ZipFile('conference-template-a4.docx') as z:
    for name in z.namelist():
        if name.endswith('.xml') or name.endswith('.rels'):
            data = z.read(name)
            purl = b'purl.oclc.org' in data
            if purl:
                print(f"PURL found in: {name}")

    doc_xml = z.read('word/document.xml').decode('utf-8')
    m = re.search(r'xmlns:w="([^"]+)"', doc_xml)
    if m:
        print("xmlns:w in word/document.xml is:", m.group(1))

    content_types = z.read('[Content_Types].xml').decode('utf-8')
    print("Has purl in [Content_Types].xml:", "purl.oclc.org" in content_types)
