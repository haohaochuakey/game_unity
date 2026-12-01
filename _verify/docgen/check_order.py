# -*- coding: utf-8 -*-
"""Kiểm tra thứ tự phần tử theo schema và tính nhất quán của bảng."""
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
PATH = "BaoCaoDoAn_Game_TheLastRoom.docx"

ORDER = {
    "pPr": ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl",
            "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens",
            "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN",
            "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind", "contextualSpacing",
            "mirrorIndents", "suppressOverlap", "jc", "textDirection", "textAlignment",
            "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr", "pPrChange"],
    "rPr": ["rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps", "strike", "dstrike",
            "outline", "shadow", "emboss", "imprint", "noProof", "snapToGrid", "vanish",
            "webHidden", "color", "spacing", "w", "kern", "position", "sz", "szCs", "highlight",
            "u", "effect", "bdr", "shd", "fitText", "vertAlign", "rtl", "cs", "em", "lang",
            "eastAsianLayout", "specVanish", "oMath"],
    "tcPr": ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap",
             "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark"],
    "trPr": ["cnfStyle", "divId", "gridBefore", "gridAfter", "wBefore", "wAfter", "cantSplit",
             "trHeight", "tblHeader", "tblCellSpacing", "jc", "hidden"],
    "tblPr": ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
              "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders",
              "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription"],
    "sectPr": ["headerReference", "footerReference", "footnotePr", "endnotePr", "type", "pgSz",
               "pgMar", "paperSrc", "pgBorders", "lnNumType", "pgNumType", "cols", "formProt",
               "vAlign", "noEndnote", "titlePg", "textDirection", "bidi", "rtlGutter",
               "docGrid", "printerSettings"],
}

z = zipfile.ZipFile(PATH)
errors = []

for part in ("word/document.xml", "word/footer1.xml", "word/styles.xml"):
    root = ET.fromstring(z.read(part))
    for el in root.iter():
        tag = el.tag.replace(W, "")
        if tag not in ORDER:
            continue
        order = ORDER[tag]
        idx = -1
        for child in el:
            ct = child.tag.replace(W, "")
            if ct not in order:
                continue
            pos = order.index(ct)
            if pos < idx:
                errors.append("%s: %s con %s sai thứ tự" % (part, tag, ct))
            idx = pos

# Bảng: số cột lưới so với tổng gridSpan của từng hàng
doc = ET.fromstring(z.read("word/document.xml"))
for ti, tbl in enumerate(doc.iter(W + "tbl"), 1):
    grid = tbl.find(W + "tblGrid")
    ncols = len(grid.findall(W + "gridCol")) if grid is not None else 0
    for ri, tr in enumerate(tbl.findall(W + "tr"), 1):
        span = 0
        for tc in tr.findall(W + "tc"):
            tcpr = tc.find(W + "tcPr")
            gs = tcpr.find(W + "gridSpan") if tcpr is not None else None
            span += int(gs.get(W + "val")) if gs is not None else 1
        if span != ncols:
            errors.append("bảng %d hàng %d: %d ô so với %d cột lưới" % (ti, ri, span, ncols))

if errors:
    print("LỖI:")
    for e in errors[:40]:
        print(" -", e)
    sys.exit(1)
print("Không phát hiện lỗi thứ tự phần tử; mọi bảng khớp số cột.")

# Thống kê
paras = doc.findall(".//" + W + "p")
print("Tổng đoạn:", len(paras), "| Bảng:", len(doc.findall(".//" + W + "tbl")))
sect = doc.find(W + "body").find(W + "sectPr")
print("Trang A4:", sect.find(W + "pgSz").get(W + "w"), "x", sect.find(W + "pgSz").get(W + "h"))
