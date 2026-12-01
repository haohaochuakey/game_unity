# -*- coding: utf-8 -*-
import zipfile
import xml.etree.ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
SRC = "bao cao phan mem quan ly sinh vien web.docx"
z = zipfile.ZipFile(SRC)
styles = ET.fromstring(z.read('word/styles.xml'))


def attr(el, name):
    return el.get(W + name) if el is not None else None


for st in styles.findall(W + 'style'):
    sid = st.get(W + 'styleId')
    if sid in ('Normal', 'Heading1', 'Heading2', 'Heading3', 'Title', 'Caption'):
        print('STYLE', sid)
        ppr = st.find(W + 'pPr')
        rpr = st.find(W + 'rPr')
        if ppr is not None:
            print('  pPr:', [(c.tag.split('}')[-1], c.attrib) for c in ppr])
        if rpr is not None:
            print('  rPr:', [(c.tag.split('}')[-1], c.attrib) for c in rpr])

print('docDefaults:')
dd = styles.find(W + 'docDefaults')
print(ET.tostring(dd, encoding='unicode')[:2000])

doc = ET.fromstring(z.read('word/document.xml'))
body = doc.find(W + 'body')
paras = [p for p in body if p.tag == W + 'p']
print('first paragraphs:')
for p in paras[:12]:
    ppr = p.find(W + 'pPr')
    runs = p.findall(W + 'r')
    info = []
    for r in runs[:3]:
        rpr = r.find(W + 'rPr')
        txt = ''.join(t.text or '' for t in r.iter(W + 't'))[:40]
        if txt:
            info.append((txt, [(c.tag.split('}')[-1], c.attrib) for c in (rpr if rpr is not None else [])]))
    print('P', [(c.tag.split('}')[-1], c.attrib) for c in (ppr if ppr is not None else [])])
    for i in info:
        print('   ', i)

# one body paragraph after LỜI NÓI ĐẦU
for i, p in enumerate(paras):
    t = ''.join(x.text or '' for x in p.iter(W + 't'))
    if t.startswith('Trong những năm gần đây'):
        ppr = p.find(W + 'pPr')
        print('BODY P pPr:', [(c.tag.split('}')[-1], c.attrib) for c in ppr])
        r = p.find(W + 'r')
        print('BODY P rPr:', [(c.tag.split('}')[-1], c.attrib) for c in r.find(W + 'rPr')])
        break
