# -*- coding: utf-8 -*-
"""Kiểm tra cấu trúc file .docx vừa sinh."""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

PATH = "BaoCaoDoAn_Game_TheLastRoom.docx"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

z = zipfile.ZipFile(PATH)
print("zip_test:", z.testzip())

names = z.namelist()
for n in names:
    if n.endswith(".xml") or n.endswith(".rels"):
        try:
            ET.fromstring(z.read(n))
        except Exception as e:
            print("XML LỖI:", n, e)
            sys.exit(1)
print("XML hợp lệ:", len([n for n in names if n.endswith(('.xml', '.rels'))]), "part")

doc = ET.fromstring(z.read("word/document.xml"))
body = doc.find(W + "body")
paras = body.findall(".//" + W + "p")
tbls = body.findall(".//" + W + "tbl")
print("Đoạn văn:", len(paras), "| Bảng:", len(tbls))

heads = []
for p in body.findall(W + "p"):
    ppr = p.find(W + "pPr")
    if ppr is None:
        continue
    st = ppr.find(W + "pStyle")
    if st is not None and st.get(W + "val") in ("Heading1", "Heading2", "Heading3"):
        txt = "".join(t.text or "" for t in p.iter(W + "t"))
        heads.append((st.get(W + "val"), txt))
print("Tiêu đề:", len(heads))
for lvl, t in heads:
    print("  ", lvl, "|", t)

text = "".join(t.text or "" for t in body.iter(W + "t"))
print("Còn dấu **:", "**" in text)
print("Số từ xấp xỉ:", len(re.findall(r"\w+", text)))

rels = ET.fromstring(z.read("word/_rels/document.xml.rels"))
relmap = {r.get("Id"): r.get("Target") for r in rels}
embeds = [b.get(R + "embed") for b in body.iter(A + "blip")]
print("Ảnh nhúng:", len(embeds), "| Có rels:", all(e in relmap for e in embeds))
print("File media:", sorted(n for n in names if n.startswith("word/media/")))
ids = [d.get("id") for d in body.iter(WP + "docPr")]
print("docPr id duy nhất:", len(ids) == len(set(ids)))

sect = body.find(W + "sectPr")
order = [c.tag.replace(W, "") for c in sect]
print("sectPr:", order)
print("pgSz:", sect.find(W + "pgSz").attrib)
print("pgMar:", sect.find(W + "pgMar").attrib)

settings = ET.fromstring(z.read("word/settings.xml"))
print("updateFields:", [e.get(W + "val") for e in settings.iter(W + "updateFields")])
print("Dung lượng:", __import__("os").path.getsize(PATH), "byte")
