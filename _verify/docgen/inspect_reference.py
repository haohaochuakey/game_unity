# -*- coding: utf-8 -*-
import zipfile
import xml.etree.ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
SRC = "bao cao phan mem quan ly sinh vien web.docx"
OUT = "_verify/docgen/reference_outline.txt"

z = zipfile.ZipFile(SRC)
print("parts:", len(z.namelist()))
print([n for n in z.namelist() if n.endswith(('.xml', '.rels'))][:30])
doc = ET.fromstring(z.read('word/document.xml'))
body = doc.find(W + 'body')


def txt(el):
    return ''.join(t.text or '' for t in el.iter(W + 't'))


def pstyle(p):
    ps = p.find(W + 'pPr/' + W + 'pStyle')
    return ps.get(W + 'val') if ps is not None else ''


blocks = []
for el in body:
    tag = el.tag.split('}')[-1]
    if tag == 'p':
        t = txt(el).strip()
        st = pstyle(el)
        img = len(list(el.iter(W + 'drawing')))
        if t or img:
            blocks.append(('P', st, t[:180], img))
    elif tag == 'tbl':
        rows = el.findall(W + 'tr')
        first = ' | '.join(txt(c).strip().replace('\n', ' ')[:40]
                           for c in (rows[0].findall(W + 'tc') if rows else []))
        blocks.append(('TBL', '', '%d rows :: %s' % (len(rows), first), 0))

print("blocks", len(blocks))
with open(OUT, 'w', encoding='utf-8') as f:
    for kind, st, t, img in blocks:
        f.write('%s\t%s\t%s\t%s\n' % (kind, st, t, img))

print("headings:")
for kind, st, t, img in blocks:
    if st.lower().startswith('heading') or st.lower().startswith('title'):
        print(st, '|', t[:110])

sect = list(body.iter(W + 'sectPr'))[-1]
pg = sect.find(W + 'pgSz')
mar = sect.find(W + 'pgMar')
print("page", pg.attrib if pg is not None else None)
print("margin", mar.attrib if mar is not None else None)
print("images", len(list(doc.iter(W + 'drawing'))), "tables", len(list(doc.iter(W + 'tbl'))))
