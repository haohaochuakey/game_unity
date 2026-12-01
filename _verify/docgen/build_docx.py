# -*- coding: utf-8 -*-
# Sinh file Word "Phân tích thiết kế game & màn chơi" cho THE LAST ROOM
# bằng thư viện chuẩn của Python (zipfile + WordprocessingML), không cần cài đặt.
import os
import zipfile
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "TheLastRoom_PhanTich_ThietKe_Game.docx")
IMG_DIR = os.path.join(ROOT, "_verify", "capture10")

# ---------------------------------------------------------------- tokens
DOC_ACCENT = "0E6B5E"      # teal đậm cho tiêu đề in ấn
DOC_ACCENT_SOFT = "E7F3EF"
DOC_INK = "1F2933"
DOC_MUTED = "5E6E76"
DOC_BORDER = "C9D7D2"
DOC_ZEBRA = "F3F8F6"
DOC_DANGER = "B03A2E"
PAPER_FILL = "F7F3E8"
CALLOUT_FILL = "F1F8F5"

GAME = {  # palette thật của game (UiTheme)
    "Bg": "0B0F12", "Surface": "151C22", "SurfaceRaised": "1B242C",
    "Text": "E9EEF3", "Muted": "93A1AE", "Accent": "5BE0CF",
    "AccentInk": "05211D", "Danger": "FF6B5E", "Border": "2A353F",
    "Paper": "E9E2D0", "Ink": "22201B",
}

BODY_FONT = "Calibri"
HEAD_FONT = "Segoe UI Semibold"
MONO_FONT = "Consolas"

IMAGES = []          # (rel_id, filename)
_img_n = [0]

BODY = []
TBL_N = [0]

# ---------------------------------------------------------------- helpers
def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

def rel_for_image(fname):
    _img_n[0] += 1
    rid = "rIdImg%d" % _img_n[0]
    IMAGES.append((rid, fname))
    return rid

def run(text, bold=False, italic=False, color=None, size=None, font=None,
        caps=False, spacing=None, br_before=False):
    rpr = ""
    fonts = font or BODY_FONT
    rpr += '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s"/>' % (fonts, fonts, fonts)
    if bold:
        rpr += "<w:b/><w:bCs/>"
    if italic:
        rpr += "<w:i/><w:iCs/>"
    if caps:
        rpr += "<w:caps/>"
    if color:
        rpr += '<w:color w:val="%s"/>' % color
    if spacing:
        rpr += '<w:spacing w:val="%d"/>' % spacing
    if size:
        rpr += '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (size, size)
    r = "<w:r>"
    if br_before:
        r += "<w:br/>"
    r += "<w:rPr>%s</w:rPr><w:t xml:space=\"preserve\">%s</w:t></w:r>" % (rpr, esc(text))
    return r

def para(runs, align=None, before=None, after=None, line=None, style=None,
         ind_left=None, ind_hang=None, keep=False, keep_lines=False,
         page_break=False, shd=None, borders=None, tabs=None, ctx=None):
    ppr = ""
    if style:
        ppr += '<w:pStyle w:val="%s"/>' % style
    if keep:
        ppr += "<w:keepNext/>"
    if keep_lines:
        ppr += "<w:keepLines/>"
    if page_break:
        ppr += "<w:pageBreakBefore/>"
    if borders:
        ppr += borders
    if shd:
        ppr += '<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % shd
    if tabs:
        ppr += tabs
    spacing = "<w:spacing"
    spacing += ' w:before="%d"' % (before if before is not None else 0)
    spacing += ' w:after="%d"' % (after if after is not None else 160)
    if line:
        spacing += ' w:line="%d" w:lineRule="auto"' % line
    spacing += "/>"
    ppr += spacing
    if ind_left is not None or ind_hang is not None:
        ppr += "<w:ind"
        if ind_left is not None:
            ppr += ' w:left="%d"' % ind_left
        if ind_hang is not None:
            ppr += ' w:hanging="%d"' % ind_hang
        ppr += "/>"
    if align:
        ppr += '<w:jc w:val="%s"/>' % align
    if ctx:
        ppr += ctx
    return "<w:p><w:pPr>%s</w:pPr>%s</w:p>" % (ppr, "".join(runs))

def P(text, **kw):
    kw.setdefault("after", 160)
    add(para([run(text)], **kw))

def LEAD(text, **kw):
    add(para([run(text, color=DOC_MUTED, size=22)], **kw))

def H1(text, page_break=False):
    add(para([run(text)], style="Heading1", keep=True, page_break=page_break))

def H2(text):
    add(para([run(text)], style="Heading2", keep=True))

def H3(text):
    add(para([run(text)], style="Heading3", keep=True))

def BUL(items, **kw):
    for it in items:
        runs = [run("•  ", bold=True, color=DOC_ACCENT)]
        if isinstance(it, tuple):
            runs.append(run(it[0] + " — ", bold=True))
            runs.append(run(it[1]))
        else:
            runs.append(run(it))
        add(para(runs, ind_left=397, ind_hang=227, after=60, line=264, **kw))
    add(para([run("", size=2)], after=40))

def NUM(items, **kw):
    for i, it in enumerate(items, 1):
        runs = [run("%d.  " % i, bold=True, color=DOC_ACCENT)]
        if isinstance(it, tuple):
            runs.append(run(it[0] + " — ", bold=True))
            runs.append(run(it[1]))
        else:
            runs.append(run(it))
        add(para(runs, ind_left=454, ind_hang=284, after=60, line=264, **kw))
    add(para([run("", size=2)], after=40))

def QUOTE(text, who=None):
    add(para([run(text, italic=True, color="3A464E")],
             ind_left=397, ind_right=397, after=60, line=264,
             borders='<w:pBdr><w:left w:val="single" w:sz="18" w:space="10" w:color="%s"/></w:pBdr>' % DOC_ACCENT))
    if who:
        add(para([run(who, size=18, color=DOC_MUTED)], ind_left=397, after=160))

def CAPTION(text):
    add(para([run(text, italic=True, size=18, color=DOC_MUTED)],
             align="center", before=60, after=200))

def page_break():
    add(para([run("", size=2)], after=0, page_break=True))

def spacer(h=60):
    add(para([run("", size=2)], after=h))

def cell_paras(content, size=18, bold=False, color=None, align=None, font=None,
               after=20, line=None):
    paras = []
    lines = str(content).split("\n")
    for i, ln in enumerate(lines):
        last = i == len(lines) - 1
        runs = []
        if ln.startswith("**") and ln.endswith("**"):
            runs.append(run(ln[2:-2], bold=True, size=size, color=color, font=font))
        else:
            runs.append(run(ln, bold=bold, size=size, color=color, font=font))
        paras.append(para(runs, align=align, after=(after if last else 20),
                          line=(line if line else 240)))
    return paras

def TBL(headers, rows, widths, caption=None, size=18, first_bold=False,
        zebra=True, center_cols=(), header_fill=DOC_ACCENT, header_color="FFFFFF",
        fills=None, row_bold=None, border_color=DOC_BORDER):
    total = sum(widths)
    scale = 9600.0 / total
    widths = [int(w * scale) for w in widths]
    xml = ['<w:tbl><w:tblPr><w:tblW w:w="9600" w:type="dxa"/><w:jc w:val="center"/>']
    b = '<w:tblBorders>'
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b += '<w:%s w:val="single" w:sz="4" w:space="0" w:color="%s"/>' % (side, border_color)
    b += "</w:tblBorders>"
    xml.append(b)
    xml.append('<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="70" w:type="dxa"/><w:left w:w="90" w:type="dxa"/>'
               '<w:bottom w:w="70" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>')
    for w in widths:
        xml.append('<w:gridCol w:w="%d"/>' % w)
    xml.append("</w:tblGrid>")

    def make_row(cells, is_header=False, fill=None, bold_row=False):
        tr = "<w:tr><w:trPr><w:cantSplit/>"
        if is_header:
            tr += "<w:tblHeader/>"
        tr += "</w:trPr>"
        for ci, c in enumerate(cells):
            al = "center" if (is_header or ci in center_cols) else None
            col = header_color if is_header else None
            bd = True if (is_header or bold_row or (row_bold and ci in row_bold)) else False
            f = header_fill if is_header else fill
            if fills and not is_header and fills.get(ci) is not None:
                f = fills[ci]
            tcpr = '<w:tcPr><w:tcW w:w="%d" w:type="dxa"/>' % widths[ci]
            if f:
                tcpr += '<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % f
            tcpr += '<w:vAlign w:val="center"/></w:tcPr>'
            tr += "<w:tc>%s%s</w:tc>" % (tcpr, "".join(cell_paras(
                c, size=size, bold=bd, color=col, align=al,
                font=(HEAD_FONT if is_header else None), after=20)))
        tr += "</w:tr>"
        return tr

    if headers:
        xml.append(make_row(headers, is_header=True))
    for ri, r in enumerate(rows):
        f = DOC_ZEBRA if (zebra and ri % 2 == 1) else None
        xml.append(make_row(r, fill=f))
    xml.append("</w:tbl>")
    add("".join(xml))
    if caption:
        TBL_N[0] += 1
        add(para([run("Bảng %d. " % TBL_N[0], bold=True, size=18, color=DOC_ACCENT),
                  run(caption, italic=True, size=18, color=DOC_MUTED)],
                 align="center", before=80, after=220))
    else:
        spacer(140)

def CALLOUT(title, lines, fill=CALLOUT_FILL, bar=DOC_ACCENT, title_color=None,
            text_color=None, mono=False):
    inner = []
    if title:
        inner.append(para([run(title, bold=True, size=19,
                               color=title_color or DOC_ACCENT, font=HEAD_FONT,
                               caps=False, spacing=8)], after=70))
    for ln in lines:
        if mono:
            inner.append(para([run(ln, size=17, font=MONO_FONT, color=text_color or DOC_INK)],
                              after=30, line=250))
        else:
            inner.append(para([run(ln, size=20, color=text_color or DOC_INK)],
                              after=60, line=270))
    xml = ('<w:tbl><w:tblPr><w:tblW w:w="9600" w:type="dxa"/><w:jc w:val="center"/>'
           '<w:tblBorders>'
           '<w:top w:val="single" w:sz="4" w:space="0" w:color="%s"/>'
           '<w:left w:val="single" w:sz="24" w:space="0" w:color="%s"/>'
           '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="%s"/>'
           '<w:right w:val="single" w:sz="4" w:space="0" w:color="%s"/>'
           '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
           '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
           '</w:tblBorders>'
           '<w:tblLayout w:type="fixed"/>'
           '<w:tblCellMar><w:top w:w="130" w:type="dxa"/><w:left w:w="200" w:type="dxa"/>'
           '<w:bottom w:w="130" w:type="dxa"/><w:right w:w="200" w:type="dxa"/></w:tblCellMar>'
           '</w:tblPr>'
           '<w:tblGrid><w:gridCol w:w="9600"/></w:tblGrid>'
           '<w:tr><w:trPr><w:cantSplit/></w:trPr>'
           '<w:tc><w:tcPr><w:tcW w:w="9600" w:type="dxa"/>'
           '<w:shd w:val="clear" w:color="auto" w:fill="%s"/>'
           '<w:vAlign w:val="center"/></w:tcPr>%s</w:tc></w:tr></w:tbl>'
           % (DOC_BORDER, bar, DOC_BORDER, DOC_BORDER, fill, "".join(inner)))
    add(xml)
    spacer(160)

def img_paragraph(fname, width_in, rid):
    cx = int(width_in * 914400)
    cy = int(width_in * 914400 * 900 / 1600)
    return ('<w:p><w:pPr><w:spacing w:before="60" w:after="60"/><w:jc w:val="center"/></w:pPr>'
            '<w:r><w:drawing>'
            '<wp:inline distT="0" distB="0" distL="0" distR="0">'
            '<wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            '<wp:docPr id="%d" name="%s" descr="Ảnh chụp màn hình game THE LAST ROOM"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:nvPicPr><pic:cNvPr id="%d" name="%s"/><pic:cNvPicPr/></pic:nvPicPr>'
            '<pic:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
            % (cx, cy, _img_n[0] + 100, fname, _img_n[0] + 100, fname, rid, cx, cy))

def FIGURE(fname, caption, width_in=6.15):
    rid = rel_for_image(fname)
    add(img_paragraph(fname, width_in, rid))
    add(para([run(caption.split(". ", 1)[0] + ". ", bold=True, size=18, color=DOC_ACCENT),
              run(caption.split(". ", 1)[1], italic=True, size=18, color=DOC_MUTED)],
             align="center", before=40, after=220))

def GALLERY(items, width_in=3.0):
    """items: list of (fname, caption); đặt cạnh nhau trong bảng không viền."""
    n = len(items)
    w = int(9600 / n)
    cells = []
    for fname, cap in items:
        rid = rel_for_image(fname)
        parts = img_paragraph(fname, width_in, rid)
        num, txt = cap.split(". ", 1)
        parts += para([run(num + ". ", bold=True, size=17, color=DOC_ACCENT),
                       run(txt, italic=True, size=17, color=DOC_MUTED)],
                      align="center", before=20, after=40)
        cells.append('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>'
                     '<w:tcMar><w:top w:w="40" w:type="dxa"/><w:left w:w="60" w:type="dxa"/>'
                     '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tcMar>'
                     '<w:vAlign w:val="top"/></w:tcPr>%s</w:tc>' % (w, parts))
    xml = ('<w:tbl><w:tblPr><w:tblW w:w="9600" w:type="dxa"/><w:jc w:val="center"/>'
           '<w:tblBorders><w:insideV w:val="single" w:sz="4" w:space="0" w:color="' + DOC_BORDER + '"/>'
           '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/>'
           '</w:tblBorders><w:tblLayout w:type="fixed"/></w:tblPr>'
           '<w:tblGrid>' + "".join('<w:gridCol w:w="%d"/>' % w for _ in range(n)) +
           '</w:tblGrid><w:tr><w:trPr/>' + "".join(cells) + "</w:tr></w:tbl>")
    add(xml)
    spacer(160)

def add(x):
    BODY.append(x)
# -*- coding: utf-8 -*-
# (tiếp) khung tài liệu, bìa, mục lục, chương 1–2

STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults><w:rPrDefault><w:rPr>
<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>
<w:sz w:val="22"/><w:szCs w:val="22"/>
<w:lang w:val="vi-VN" w:eastAsia="en-US" w:bidi="ar-SA"/>
</w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="160" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault>
</w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>
<w:pPr><w:spacing w:after="160" w:line="276" w:lineRule="auto"/></w:pPr>
<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/><w:color w:val="1F2933"/><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:keepLines/><w:pBdr><w:bottom w:val="single" w:sz="8" w:space="6" w:color="0E6B5E"/></w:pBdr><w:spacing w:before="380" w:after="150"/><w:outlineLvl w:val="0"/></w:pPr>
<w:rPr><w:rFonts w:ascii="Segoe UI Semibold" w:hAnsi="Segoe UI Semibold" w:cs="Segoe UI Semibold"/><w:b/><w:color w:val="0E6B5E"/><w:sz w:val="34"/><w:szCs w:val="34"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="300" w:after="90"/><w:outlineLvl w:val="1"/></w:pPr>
<w:rPr><w:rFonts w:ascii="Segoe UI Semibold" w:hAnsi="Segoe UI Semibold" w:cs="Segoe UI Semibold"/><w:b/><w:color w:val="1F2933"/><w:sz w:val="27"/><w:szCs w:val="27"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="220" w:after="70"/><w:outlineLvl w:val="2"/></w:pPr>
<w:rPr><w:rFonts w:ascii="Segoe UI Semibold" w:hAnsi="Segoe UI Semibold" w:cs="Segoe UI Semibold"/><w:b/><w:color w:val="0E6B5E"/><w:sz w:val="23"/><w:szCs w:val="23"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="caption"/><w:basedOn w:val="Normal"/><w:qFormat/>
<w:pPr><w:spacing w:before="60" w:after="200"/><w:jc w:val="center"/></w:pPr>
<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:i/><w:color w:val="5E6E76"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>
</w:styles>'''

FOOTER = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:p><w:pPr><w:pBdr><w:top w:val="single" w:sz="4" w:space="8" w:color="C9D7D2"/></w:pBdr>
<w:tabs><w:tab w:val="right" w:pos="9638"/></w:tabs>
<w:spacing w:before="0" w:after="0"/></w:pPr>
<w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:color w:val="93A1AE"/><w:sz w:val="16"/></w:rPr><w:t>THE LAST ROOM  ·  PHÂN TÍCH THIẾT KẾ GAME VÀ MÀN CHƠI</w:t></w:r>
<w:r><w:tab/></w:r>
<w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:color w:val="5E6E76"/><w:sz w:val="16"/></w:rPr><w:t xml:space="preserve">Trang </w:t></w:r>
<w:r><w:fldChar w:fldCharType="begin"/></w:r>
<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>
<w:r><w:fldChar w:fldCharType="separate"/></w:r>
<w:r><w:rPr><w:sz w:val="16"/></w:rPr><w:t>1</w:t></w:r>
<w:r><w:fldChar w:fldCharType="end"/></w:r>
</w:p></w:ftr>'''

# ================================================================ BÌA
def cover():
    band = (
        '<w:tbl><w:tblPr><w:tblW w:w="9600" w:type="dxa"/><w:jc w:val="center"/>'
        '<w:tblBorders><w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/></w:tblBorders>'
        '<w:tblLayout w:type="fixed"/>'
        '<w:tblCellMar><w:top w:w="360" w:type="dxa"/><w:left w:w="380" w:type="dxa"/>'
        '<w:bottom w:w="360" w:type="dxa"/><w:right w:w="380" w:type="dxa"/></w:tblCellMar>'
        '</w:tblPr><w:tblGrid><w:gridCol w:w="9600"/></w:tblGrid>'
        '<w:tr><w:trPr><w:cantSplit/><w:trHeight w:val="4300" w:hRule="atLeast"/></w:trPr>'
        '<w:tc><w:tcPr><w:tcW w:w="9600" w:type="dxa"/>'
        '<w:shd w:val="clear" w:color="auto" w:fill="0B0F12"/>'
        '<w:tcMar><w:top w:w="520" w:type="dxa"/><w:left w:w="520" w:type="dxa"/>'
        '<w:bottom w:w="420" w:type="dxa"/><w:right w:w="520" w:type="dxa"/></w:tcMar>'
        '<w:vAlign w:val="center"/></w:tcPr>'
        + para([run("ĐỒ ÁN PHÁT TRIỂN GAME  ·  UNITY 6  ·  PHIÊN BẢN 1.0", size=17,
                    color="5BE0CF", caps=True, spacing=30)], after=120)
        + para([run("THE LAST", size=76, bold=True, color="FFFFFF", font=HEAD_FONT, spacing=20)], after=0, line=220)
        + para([run("ROOM", size=76, bold=True, color="FFFFFF", font=HEAD_FONT, spacing=20)], after=90, line=220)
        + para([run("", size=2)], after=0, ind_left=0, ind_hang=0,
               borders='<w:pBdr><w:bottom w:val="single" w:sz="18" w:space="1" w:color="5BE0CF"/></w:pBdr>')
        + para([run("PHÂN TÍCH THIẾT KẾ GAME", size=30, bold=True, color="5BE0CF", font=HEAD_FONT, spacing=20)], before=120, after=20)
        + para([run("VÀ THIẾT KẾ MÀN CHƠI", size=30, bold=True, color="E9EEF3", font=HEAD_FONT, spacing=20)], after=140)
        + para([run("Escape room góc nhìn thứ nhất  ·  chơi đơn  ·  ngoại tuyến", size=21, color="93A1AE")], after=20)
        + para([run("PHÒNG 01 đã chơi được  ·  Màn 2–4 là thiết kế đề xuất", size=19, color="93A1AE")], after=0)
        + '</w:tc></w:tr></w:tbl>'
    )
    add(band)
    spacer(260)

    # dải màu nhận diện
    sw = [("0B0F12", "0B0F12", "FFFFFF"), ("151C22", "151C22", "93A1AE"),
          ("5BE0CF", "5BE0CF", "05211D"), ("FF6B5E", "FF6B5E", "2B0B08"),
          ("E9EEF3", "E9EEF3", "1F2933")]
    cells = []
    for fill, label, txt in sw:
        inner = para([run("#" + label, size=14, bold=True, color=txt, font="Consolas")],
                     align="center", before=40, after=40)
        cells.append('<w:tc><w:tcPr><w:tcW w:w="1920" w:type="dxa"/>'
                     '<w:shd w:val="clear" w:color="auto" w:fill="%s"/>'
                     '<w:tcMar><w:top w:w="120" w:type="dxa"/><w:bottom w:w="120" w:type="dxa"/></w:tcMar>'
                     '<w:vAlign w:val="center"/></w:tcPr>%s</w:tc>' % (fill, inner))
    add('<w:tbl><w:tblPr><w:tblW w:w="9600" w:type="dxa"/><w:jc w:val="center"/>'
        '<w:tblBorders><w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="single" w:sz="12" w:color="FFFFFF"/>'
        '</w:tblBorders><w:tblLayout w:type="fixed"/></w:tblPr>'
        '<w:tblGrid>' + "".join('<w:gridCol w:w="1920"/>' for _ in range(5)) +
        '</w:tblGrid><w:tr>' + "".join(cells) + '</w:tr></w:tbl>')
    add(para([run("Bảng màu gốc của game (UiTheme): nền than chì, một điểm nhấn cyan, đỏ cảnh báo chỉ dùng cho thất bại.",
                  italic=True, size=17, color=DOC_MUTED)], align="center", before=70, after=260))

    P("Tài liệu phân tích thiết kế của THE LAST ROOM, viết cho giảng viên phản biện và nhóm phát triển. "
      "Nội dung bám theo build Phase 1 đang chạy trong Assets/_Project: một phòng chơi được trọn vẹn vòng "
      "quan sát – suy luận – mở khóa – thoát, cùng với phân tích nhịp độ, phản hồi và bố cục không gian. "
      "Bốn màn của toàn bộ trò chơi được trình bày; Màn 2–4 ghi rõ là đề xuất chưa triển khai.", after=200)
    P("Ảnh chụp trong tài liệu lấy từ build Windows 1600×900 (ngày 01/12/2026), không qua chỉnh sửa ngoài việc thu nhỏ. "
      "Số liệu kiểm thử và benchmark ghi kèm ngày chạy; phần chưa chạy lại được nêu rõ ở mục 1.3.", after=220)

    TBL(None, [
        ["**Dự án**", "THE LAST ROOM — escape room 3D góc nhìn thứ nhất"],
        ["**Engine**", "Unity 6000.0.85f2 · Built-in Render Pipeline · C#"],
        ["**Nền tảng build**", "Windows 64-bit · 1600×900 · bàn phím + chuột"],
        ["**Phạm vi tài liệu**", "Phase 1 (desktop) đã triển khai; Màn 2–4 và VR là đề xuất"],
        ["**Ngôn ngữ trong game**", "Tiếng Việt toàn bộ giao diện và vật thể"],
        ["**Nguồn dữ liệu**", "Assets/_Project/Scripts · PLAN.md · Memory.md · _verify/capture10"],
        ["**Ngày phát hành**", "01/12/2026 · phiên bản 1.0"],
    ], [2200, 7400], size=19, zebra=False)
    page_break()

# ================================================================ MỤC LỤC
def toc():
    add(para([run("MỤC LỤC", size=40, bold=True, color=DOC_ACCENT, font=HEAD_FONT, spacing=30)], after=60))
    add(para([run("Dùng ngăn điều hướng của Word (View ▸ Navigation Pane) để nhảy tới từng tiêu đề.",
                  italic=True, size=18, color=DOC_MUTED)], after=220))
    entries = [
        ("1", "Tóm tắt dự án", "Bối cảnh, phạm vi, hiện trạng đã kiểm chứng"),
        ("2", "Định vị thiết kế", "Thể loại, người chơi, ba trụ cột, brief 5 dòng"),
        ("3", "Vòng lặp cốt lõi và máy trạng thái", "Nhịp một lượt chơi, nguyên tắc phản hồi"),
        ("4", "Phân tích cơ chế", "Di chuyển, tương tác, manh mối, bàn phím, gợi ý, thất bại"),
        ("5", "Thiết kế màn chơi", "PHÒNG 01 chi tiết; đề xuất Màn 2–4; tiêu chí nghiệm thu"),
        ("6", "Giao diện và trải nghiệm", "HUD, các màn hình, màu sắc, tương phản, âm thanh"),
        ("7", "Kiến trúc và kiểm chứng", "Phân lớp mã nguồn, test, benchmark, giới hạn"),
        ("8", "Đánh giá và đề xuất", "Điểm mạnh, rủi ro, ưu tiên cải tiến"),
        ("9", "Kết luận", "Tóm tắt giá trị thiết kế và bước tiếp theo"),
        ("A", "Phụ lục A — Điều khiển", "Bàn phím, chuột và các phím tắt"),
        ("B", "Phụ lục B — Tham số kỹ thuật", "Bảng số dùng trong cân bằng"),
        ("C", "Phụ lục C — Bản đồ mã nguồn", "File nào chịu trách nhiệm gì"),
    ]
    for num, title, desc in entries:
        add(para([run(num.ljust(2), bold=True, size=24, color=DOC_ACCENT, font="Consolas"),
                  run(title, bold=True, size=23, color=DOC_INK, font=HEAD_FONT)],
                 before=30, after=10, ind_left=340, ind_hang=340))
        add(para([run(desc, size=18, color=DOC_MUTED)],
                 after=100, ind_left=340, line=240))
    spacer(260)
    CALLOUT("CÁCH ĐỌC TÀI LIỆU", [
        "“Đã kiểm chứng” chỉ dùng khi có test, ảnh chụp hoặc benchmark tương ứng, ghi rõ ngày.",
        "Mọi nội dung về Màn 2–4 là thiết kế đề xuất; build hiện tại chỉ có PHÒNG 01 và hành lang.",
        "Các con số thiết kế (thời lượng mục tiêu, nhịp căng thẳng) là ước lượng có chủ đích, không phải số đo.",
    ])
    page_break()

# ================================================================ CHƯƠNG 1
def chapter1():
    H1("1. Tóm tắt dự án")
    P("THE LAST ROOM là một escape room góc nhìn thứ nhất, chơi đơn và ngoại tuyến, lấy bối cảnh một cơ sở "
      "nghiên cứu đã bị phong tỏa. Người chơi tỉnh dậy trong PHÒNG 01 mà không biết vì sao mình ở đó. "
      "Cánh cửa phía bắc khóa bằng bàn phím bốn chữ số; manh mối duy nhất là một tờ biên bản bảo trì trên bàn làm việc. "
      "Mở được cửa, người chơi đi qua hành lang thoát hiểm để kết thúc màn.")
    P("Phase 1 hoàn thành vòng chơi đầu tiên trên desktop. Đây là bước “vertical slice”: một phòng nhưng đủ "
      "mọi thành phần của sản phẩm cuối — quan sát, tương tác, manh mối, khóa, phản hồi thắng/thua, gợi ý, "
      "chơi lại và kiểm thử tự động. VR, kho đồ và bốn màn nối tiếp thuộc các phase sau; thiết kế của chúng "
      "được trình bày ở mục 5.3 như đề xuất có ràng buộc, không phải mô tả build.")

    TBL(["Hạng mục", "Giá trị hiện tại"], [
        ["Thể loại", "Escape room 3D, góc nhìn thứ nhất, puzzle nhẹ"],
        ["Chế độ", "Một người chơi, offline, không cần mạng"],
        ["Thời lượng một lượt (mục tiêu)", "Khoảng 2–4 phút cho người chơi lần đầu; dưới 60 giây nếu đã biết mã"],
        ["Nội dung trong build", "1 phòng (9,4 × 7,4 m) + hành lang thoát hiểm 1,9 × 3,4 m"],
        ["Nội dung trong thiết kế", "4 khu vực: Phòng khởi đầu, Phòng thí nghiệm, Phòng an ninh, Kho tiền"],
        ["Công cụ", "Unity 6000.0.85f2, C#, Built-in Render Pipeline"],
        ["Điều khiển Phase 1", "WASD, chuột, E, H, R, Esc"],
        ["Ngôn ngữ", "Tiếng Việt (toàn bộ chuỗi người chơi thấy)"],
    ], [3000, 6600], caption="Thông số nhận diện dự án. Thời lượng là mục tiêu thiết kế, chưa đo trên người chơi thật.")

    H2("1.1 Mục tiêu của tài liệu")
    BUL([
        ("Giải thích thiết kế", "vì sao phòng chơi được bố trí như hiện tại, từng cơ chế phục vụ cảm giác gì."),
        ("Chứng minh tính hoàn chỉnh", "vòng lặp đóng kín, trạng thái thắng/thua rõ, mọi lỗi đều có đường thoát."),
        ("Làm cơ sở mở rộng", "Màn 2–4 được đặc tả đủ để lập task, viết test và ước lượng công sức."),
        ("Tách sự thật khỏi đề xuất", "phân biệt rõ phần đã chạy, phần đã đo và phần còn là thiết kế."),
    ])

    H2("1.2 Vòng chơi trong một câu")
    CALLOUT("CÂU CHỐT THIẾT KẾ", [
        "Người chơi học cách quan sát trong 30 giây đầu, tìm ra mã trong 2 phút tiếp theo, "
        "rồi thực thi lời giải dưới áp lực ba lượt thử — và mọi phản hồi đều nói rõ điều gì vừa xảy ra.",
    ])

    H2("1.3 Hiện trạng đã kiểm chứng")
    P("Các kết quả dưới đây lấy từ hồ sơ kiểm thử của dự án và ảnh chụp trong _verify/capture10. "
      "Chúng được nêu kèm ngày để người đọc biết mức độ mới:")
    BUL([
        ("Vòng chơi đầy đủ", "tỉnh dậy → đọc biên bản → nhập 4712 → cửa mở → hành lang → màn thắng; "
         "nhập sai ba lần → phong tỏa → màn thua → R chơi lại."),
        ("Kiểm thử EditMode", "21/21 đạt (30/11/2026), bao phủ luật phiên chơi và bộ đệm bàn phím."),
        ("Kiểm thử PlayMode", "4/4 đạt (30/11/2026): khởi động; mã đúng mở cửa và thắng; ba mã sai phong tỏa; "
         "chơi lại trả đủ ba lượt."),
        ("Build Windows", "TheLastRoom.exe, 90.318.262 byte (30/11/2026)."),
        ("Ảnh chụp", "6 trạng thái ở 1600×900, toàn bộ chữ tiếng Việt hiển thị đủ dấu (01/12/2026)."),
        ("Hiệu năng", "benchmark 10 giây: 59,9 FPS trung bình, thấp nhất 30,0 (bản 30/11); "
         "60,0 FPS trung bình, thấp nhất 59,8 sau khi thay assembly runtime (01/12)."),
    ])
    P("Giới hạn cần nói thẳng: các lần chạy lại EditMode/PlayMode và rebuild sạch vào ngày 01/12 không thực hiện được "
      "trong môi trường tự động, vì Unity Package Manager và Licensing dùng named pipe bị chặn. Phần runtime đã được "
      "biên dịch lại bằng Roslyn của chính Unity (exit 0) và thay vào player cũ để chụp ảnh, đo FPS. "
      "Vì vậy các con số test là của bản 30/11, trước chỉnh sửa giao diện tiếng Việt; không có test mới nào bị báo đỏ, "
      "nhưng cũng không nên đọc chúng như bằng chứng cho từng dòng code ngày 01/12.")
    CALLOUT("GHI CHÚ KIỂM CHỨNG", [
        "Nguồn: Memory.md mục 12 và _verify/capture10. Ảnh 01-room … 06-lockdown là ảnh thật của build.",
        "Benchmark chỉ đo khung hình, chưa đo bộ nhớ, GC hay thời gian khởi động.",
    ], bar="B03A2E", fill="FBF1EF", title_color="B03A2E")

# ================================================================ CHƯƠNG 2
def chapter2():
    H1("2. Định vị thiết kế")
    H2("2.1 Thể loại và trải nghiệm mục tiêu")
    P("Escape room là thể loại tiến trình bị khóa sau thông tin chứ không phải sau kỹ năng tay. Người chơi thắng "
      "khi hiểu hệ thống và tìm ra mã; thua khi thử mò vượt giới hạn. Điều này đặt ra một yêu cầu công bằng: "
      "manh mối phải tồn tại, phải tìm thấy được, và hình phạt phải được báo trước. PHÒNG 01 thỏa cả ba: "
      "biên bản nằm trên bàn, có gợi ý leo thang, và câu “Nhập sai ba lần là hệ thống an ninh phong tỏa căn phòng này "
      "vĩnh viễn” xuất hiện ngay trong manh mối.")
    P("Khác với escape room vật lý, bản desktop thay thao tác tay bằng “ngắm và nhấn E”. Vì vậy mọi vật thể tương tác "
      "phải tự giới thiệu: prompt hiện khi ngắm trúng, tờ giấy có màu sáng hơn mặt bàn, bàn phím có đèn và nằm cạnh cửa. "
      "Thiết kế tương tác vì thế là thiết kế khả năng nhìn thấy, không chỉ là logic câu đố.")
    TBL(["Tham chiếu", "Điều học được", "Cách áp dụng trong build"], [
        ["Escape room vật lý", "Manh mối phân tán, khóa tuần tự, áp lực thời gian", "Một khóa, một manh mối chính, đồng hồ đếm tiến"],
        ["Environmental storytelling", "Kể chuyện bằng vật thể thay vì lời thoại", "Biên bản, poster, camera, thùng hàng, biển phòng"],
        ["Puzzle game tuyến tính", "Dạy cơ chế trước khi kiểm tra", "Phòng đầu dạy bốn thao tác: nhìn, đi, đọc, nhập"],
        ["Kinh dị không khí", "Ánh sáng và âm thanh tạo bất an rẻ hơn jumpscare", "Đèn nhấp nháy, tiếng ù nền, còi báo đỏ khi thất bại"],
    ], [2600, 3400, 3600], caption="Các tham chiếu thể loại và điểm áp dụng cụ thể, không phải so sánh sản phẩm.")

    H2("2.2 Người chơi mục tiêu")
    TBL(["Nhóm", "Đặc điểm", "Họ cần gì", "Thiết kế đáp ứng"], [
        ["Người chơi lần đầu\n(sinh viên 18–24)", "Quen FPS, ít quen puzzle 3D; kiên nhẫn ngắn khi demo",
         "Hiểu điều khiển trong 30 giây; biết mình phải làm gì", "HUD mục tiêu, toast nhập cảnh, gợi ý sau 40 giây, H ba bậc"],
        ["Giảng viên phản biện", "Đánh giá tính hoàn chỉnh, kiểm thử, khả năng mở rộng",
         "Thấy vòng lặp kín, trạng thái rõ, bằng chứng", "Màn kết có số liệu; 21 + 4 test; tài liệu này"],
        ["Người chơi VR (Phase 2)", "Đeo headset, di chuyển bằng teleport, tầm tay ngắn",
         "Tương tác tự nhiên, không chóng mặt, chữ đọc được", "Thiết kế lại reach, UI và chuyển động ở mục 5.3.5"],
    ], [2100, 2600, 2500, 3400], size=17,
       caption="Ba nhóm người chơi và yêu cầu thiết kế tương ứng.")

    H2("2.3 Ba trụ cột thiết kế")
    TBL(["Trụ cột", "Biểu hiện trong build", "Cách kiểm tra"], [
        ["1. Manh mối nằm trong thế giới", "Mã 4712 chỉ xuất hiện trong biên bản giấy; biển PHÒNG 01, poster, "
         "camera và thùng hàng kể bối cảnh mà không cần lời thoại", "Ảnh 02-note; chuỗi lời giải ở mục 5.2.4"],
        ["2. Phản hồi tức thời, đa kênh", "Mỗi lần nhập số có beep; sai có rung, đỏ và câu còn x/3 lượt; "
         "đúng có tiếng chime và cửa mở chậm", "Bảng tín hiệu mục 3.4; ảnh 03-keypad"],
        ["3. Căng thẳng đoán trước", "Ba lượt thử, cảnh báo nằm trong biên bản, gợi ý ba bậc, không jumpscare",
         "Luật GameSession; test ba mã sai; ảnh 06-lockdown"],
    ], [2700, 4900, 2000], caption="Ba trụ cột và bằng chứng tương ứng trong build.")

    H2("2.4 Brief thiết kế năm dòng")
    CALLOUT("BRIEF", [
        "Người chơi: sinh viên 18–24 quen FPS, chơi 2–4 phút tại buổi demo đồ án, có thể chưa từng chơi escape room.",
        "Một việc mỗi màn hình: HUD chỉ mục tiêu và tài nguyên; biên bản chỉ để đọc; bàn phím chỉ để nhập; màn kết chỉ để chốt và chơi lại.",
        "Cảm xúc: lạnh, tĩnh, bất an — không hài, không anh hùng.",
        "Hướng: “atmospheric technical” — nền than chì, một điểm nhấn cyan, chữ hoa, đường kẻ mảnh, không trang trí thừa.",
        "Khoảnh khắc nhớ: cửa mở, ánh sáng xanh từ hành lang tràn vào căn phòng tối.",
    ])
    P("Bố cục và màu sắc tuân theo brief này: HUD dùng chữ hoa, số tabular, đường kẻ 1 px; gam màu lấy từ UiTheme "
      "(#0B0F12 nền, #5BE0CF nhấn, #FF6B5E cảnh báo). Không có gradient trang trí, không có hình nền minh họa — "
      "không gian 3D tự lo phần hình ảnh.")

    H2("2.5 Ngoài phạm vi Phase 1")
    BUL([
        ("VR", "chưa cài XR Interaction Toolkit hay OpenXR; toàn bộ tương tác là chuột + bàn phím."),
        ("Kho đồ", "chưa có; người chơi không nhặt vật phẩm, chỉ đọc và nhập mã."),
        ("Nhiều phòng", "Màn 2–4 mới ở mức thiết kế; build chỉ dựng PHÒNG 01 và hành lang."),
        ("Lưu tiến trình", "chưa có save/load; mỗi lượt chơi là một phiên mới."),
        ("Điều khiển khác", "chưa hỗ trợ gamepad, cảm ứng hay remap phím."),
    ])
    page_break()
# -*- coding: utf-8 -*-
# (tiếp) chương 3–4

def chapter3():
    H1("3. Vòng lặp cốt lõi và máy trạng thái")
    P("Vòng chơi của PHÒNG 01 gồm bảy bước, mỗi bước đều có phản hồi thấy được. Điểm quan trọng không nằm ở "
      "số bước mà ở chỗ người chơi không bao giờ phải đoán hệ thống đang nghĩ gì: đang ngắm gì có prompt, "
      "nhập số có tiếng, sai có câu nói còn bao nhiêu lượt, đúng có cửa mở và tiếng chime.")
    TBL(["Bước", "Người chơi làm", "Hệ thống trả lời", "Kênh"], [
        ["1. Quan sát", "Nhìn quanh phòng, đọc HUD", "Mục tiêu “TÌM MÃ MỞ CỬA”, toast nhập cảnh, đồng hồ 00:00", "Chữ"],
        ["2. Tiếp cận", "Đi tới bàn làm việc, ngắm tờ giấy", "Prompt “Nhấn E để đọc”; aim-assist chọn đúng vật thể", "Chữ"],
        ["3. Tương tác", "Nhấn E", "Tay với ra 0,55 giây, thẻ giấy mở, âm thanh giấy", "Hình + âm"],
        ["4. Suy luận", "Đọc “Mã mới: 4-7-1-2”", "Khóa di chuyển, nền tối, đồng hồ dừng", "Chữ"],
        ["5. Thực thi", "Tới bàn phím, nhập bốn số", "Ô số sáng dần, “Còn 3/3 lượt thử”, beep mỗi phím", "Chữ + âm"],
        ["6. Phản hồi", "Nhấn XÁC NHẬN", "Đúng: chime + cửa mở 1,1 giây. Sai: rung + buzz + trừ lượt", "Hình + âm + chữ"],
        ["7. Tiến/Thoát", "Bước qua cửa, đi tới vùng sáng", "Màn thắng; hoặc sai ba lần → phong tỏa", "Hình + chữ"],
    ], [1900, 3000, 3800, 1500], size=17, caption="Bảy bước của một lượt chơi và kênh phản hồi tương ứng.")
    P("Bước 7 có hai nhánh nhưng chỉ một nhánh là “thoát”. Việc đặt màn thua ngay sau bàn phím, trước hành lang, "
      "khiến thất bại luôn xảy ra ở nơi người chơi hiểu rõ nguyên nhân nhất — ngay trên thiết bị họ vừa dùng.")

    H2("3.1 Máy trạng thái")
    P("Có hai lớp trạng thái. Lớp luật (GameSession) chỉ biết ba trạng thái: Playing, Escaped, LockedDown. "
      "Lớp điều phối giao diện (GameManager.Phase) có sáu trạng thái tạm thời: Exploring, Reading, Keypad, Paused, "
      "Lockdown, Ended. Cách tách này giữ cho luật chơi không phụ thuộc Unity, đồng thời cho phép UI khóa di chuyển "
      "khi mở biên bản mà không làm bẩn mô hình phiên chơi.")
    TBL(["Phase (UI)", "Vào khi", "Điều khiển / đồng hồ", "Ra khi"], [
        ["Exploring", "Bắt đầu hoặc đóng mọi bảng", "Di chuyển bật; đồng hồ chạy; raycast bật", "E vào vật thể, Esc tạm dừng"],
        ["Reading", "Mở biên bản", "Khóa di chuyển; đồng hồ dừng; chuột tự do", "E hoặc Esc"],
        ["Keypad", "Mở bàn phím", "Khóa di chuyển; đồng hồ dừng; nhận số và Enter", "Esc, hoặc cửa mở"],
        ["Paused", "Esc khi đang chơi", "Khóa toàn bộ; đồng hồ dừng", "Tiếp tục, chơi lại, thoát"],
        ["Lockdown", "Sai lượt thứ ba", "Khóa toàn bộ; còi báo; đèn đỏ", "R chơi lại hoặc thoát"],
        ["Ended", "Chạm vùng LỐI RA", "Khóa toàn bộ; hiện thống kê", "R chơi lại hoặc thoát"],
    ], [1900, 2700, 3500, 2400], size=17, caption="Sáu phase giao diện. Chỉ Exploring chạy đồng hồ.")
    P("Chi tiết đáng chú ý: đồng hồ chỉ chạy trong Exploring. Đọc biên bản và nhập mã không bị tính giờ, nên áp lực "
      "đến từ tài nguyên ba lượt chứ không từ thời gian. Đây là lựa chọn thiết kế có chủ đích: người chơi được phép "
      "suy nghĩ chậm mà không bị phạt, nhưng không được phép thử mò vô hạn.")

    H2("3.2 Nhịp một lượt chơi")
    P("Bảng dưới là nhịp mục tiêu cho người chơi lần đầu, dùng để cân chỉnh độ dài phòng và vị trí manh mối. "
      "Đây là ước lượng thiết kế, không phải số đo từ playtest — dự án chưa có buổi chơi thử người thật.")
    TBL(["Thời điểm (mục tiêu)", "Sự kiện", "Căng thẳng", "Mục đích"], [
        ["0–5 giây", "Tỉnh dậy, toast “Bạn tỉnh dậy, bị nhốt trong PHÒNG 01”, HUD hiện mục tiêu", "1/5", "Định vị: tôi ở đâu, tôi phải làm gì"],
        ["5–30 giây", "Nhìn quanh: cửa, bàn phím, poster, camera, bàn làm việc", "2/5", "Bán không gian và gieo manh mối thị giác"],
        ["30–60 giây", "Tới bàn, đọc biên bản; đồng hồ dừng", "2/5", "Trao thông tin; thưởng cho việc khám phá"],
        ["60–120 giây", "Tới cửa, nhập 4-7-1-2; beep từng phím", "3/5", "Thực thi lời giải dưới áp lực ba lượt"],
        ["Nếu nhập sai", "Thẻ rung, buzz, “Còn 2/3 lượt thử”", "4–5/5", "Tăng stakes, nhắc người chơi đọc lại manh mối"],
        ["Khi cửa mở", "Chime, cửa xoay 102°, ánh sáng hành lang tràn vào", "2/5", "Giải tỏa; thưởng bằng không gian mới"],
        ["120–180 giây", "Đi hết hành lang, vào vùng LỐI RA, màn thắng có thời gian và lượt còn lại", "1/5", "Chốt vòng lặp, mời chơi lại"],
    ], [2000, 4000, 1100, 3100], size=17, caption="Nhịp mục tiêu của một lượt chơi. Cột căng thẳng là ước lượng thiết kế 1–5.")
    P("Nhịp này cố tình không có “đỉnh” ở giữa phòng. Căng thẳng chỉ tăng ở bàn phím, nơi người chơi đã có đủ thông tin "
      "và quyết định. Một phòng nhỏ không cần cao trào dài; nó cần một khoảnh khắc rõ ràng và một lối ra sạch.")

    H2("3.3 Nguyên tắc phản hồi")
    P("Mỗi hành động phải được trả lời trong khoảng 100 ms, và mọi trạng thái lỗi phải có ba lớp: hình, chữ và âm. "
      "Không tín hiệu nào chỉ dựa vào màu — kể cả khi người chơi mù màu đỏ-lục, câu chữ vẫn nói rõ còn bao nhiêu lượt.")
    TBL(["Tình huống", "Hình", "Chữ", "Âm", "Thời lượng"], [
        ["Ngắm trúng vật thể", "Prompt hiện dưới tâm ngắm", "“Nhấn E để đọc / mở”", "—", "Tức thời"],
        ["Mở biên bản", "Thẻ giấy sáng trên nền tối, nền mờ", "“CẤT ĐI [E]”", "Tiếng giấy 0,18 giây", "Tức thời"],
        ["Nhập một số", "Ô số sáng, chấm tiến độ đầy dần", "Số vừa nhập", "Beep 900 Hz, 0,06 giây", "Tức thời"],
        ["Nhập thiếu", "Không đổi trạng thái", "“Nhập đủ bốn chữ số.”", "Không", "Tức thời"],
        ["Sai mã", "Thẻ rung ±7 px tắt dần", "“Mã sai. Còn 1/3 lượt thử.”", "Buzz 220→140 Hz, 0,32 giây", "Khoảng 0,4 giây"],
        ["Đúng mã", "Đèn cửa chuyển xanh, cửa mở", "“Đã mở khóa.”", "Chime 620→1040 Hz, 0,36 giây", "1,1 giây"],
        ["Phong tỏa", "Đèn đỏ nhấp nháy, đèn chính giảm còn 12%", "“PHONG TỎA” + lý do", "Còi lặp 620/430 Hz", "Liên tục"],
    ], [1900, 2300, 2500, 2200, 1700], size=17, caption="Ma trận phản hồi: mỗi sự kiện có ít nhất hai kênh, lỗi luôn có câu giải thích.")

def chapter4():
    H1("4. Phân tích cơ chế")
    P("Chương này đi từ tay người chơi tới luật chơi: di chuyển, tương tác, manh mối, bàn phím, cửa, gợi ý và thất bại. "
      "Mỗi mục nêu con số thật trong mã nguồn, lý do thiết kế và rủi ro đi kèm.")

    H2("4.1 Di chuyển và góc nhìn")
    TBL(["Tham số", "Giá trị", "Ý nghĩa thiết kế"], [
        ["Tốc độ đi", "3,2 m/s", "Băng ngang phòng 9,4 m trong khoảng 3 giây; đủ chậm để đọc không gian"],
        ["Tốc độ chạy (Shift)", "5,0 m/s", "Cho người chơi đã biết lời giải; không cần thiết lần đầu"],
        ["Trọng lực", "−18 m/s²", "Rơi nhanh, không lơ lửng; không có nhảy"],
        ["Cao mắt", "1,62 m", "Tầm mắt người trưởng thành; hợp với bàn và bàn phím"],
        ["FOV", "68°", "Đủ rộng để thấy cửa và bàn phím cùng lúc, ít méo hình"],
        ["Near clip", "0,03 m", "Tránh cắt vật thể khi đứng sát tường"],
        ["Độ nhạy chuột", "2,0", "Mặc định; chưa có màn hình chỉnh trong game"],
    ], [2600, 1800, 5200], caption="Tham số di chuyển trong PlayerController và camera của GameManager.")
    P("Không có nhảy và không có nghiêng đầu là lựa chọn đúng cho escape room: người chơi không thể kẹt trên đồ đạc, "
      "và không có chuyển động thừa gây mất tập trung. Chạy là tuỳ chọn cho lần chơi lại, không phải cách để vượt khó.")

    H2("4.2 Tương tác: aim-assist thay vì raycast tuyệt đối")
    P("PlayerInteractor không chỉ bắn một tia từ tâm ngắm. Nó chấm điểm mọi vật thể tương tác trong tầm 3,2 m: "
      "vật nào gần tâm ngắm nhất so với dung sai của nó sẽ được chọn. Dung sai tăng theo khoảng cách — 0,1 m khi đứng sát, "
      "0,45 m ở cuối tầm — nên tờ giấy nhỏ trên bàn vẫn dễ ngắm, nhưng không thể tương tác xuyên tường nhờ kiểm tra "
      "đường nhìn. Một tia trúng trực tiếp luôn được ưu tiên tuyệt đối.")
    TBL(["Tham số", "Giá trị", "Vì sao"], [
        ["Tầm tương tác", "3,2 m", "Đủ để mở bàn phím khi đứng trước cửa, không đủ để chạm từ góc phòng"],
        ["Dung sai gần", "0,1 m", "Chính xác khi đứng sát vật thể"],
        ["Dung sai xa", "0,45 m", "Bù sai số ngắm ở cuối tầm; giảm “pixel hunting”"],
        ["Đường nhìn", "Bắt buộc", "Không tương tác qua tường, kể cả khi vật thể nằm trong hình nón"],
        ["Tay với", "0,55 giây, sin", "Phản hồi cơ thể; không chặn input"],
        ["Phím tương tác", "E", "Một phím cho mọi tương tác; không cần học mới"],
    ], [2600, 2200, 4800], caption="Cơ chế chọn mục tiêu và các tham số đi kèm.")
    P("Rủi ro: người chơi có thể ngắm trúng một vật thể lớn nằm gần tâm hơn vật thể nhỏ họ muốn. Trong PHÒNG 01, "
      "các vật tương tác được đặt tách nhau (biên bản trên bàn, bàn phím trên tường, cửa ở giữa) nên xung đột gần như "
      "không xảy ra. Khi thêm màn có nhiều vật phẩm trên cùng một kệ, cần ưu tiên theo mục đích hoặc cho phép chuyển mục tiêu "
      "bằng con lăn.")

    H2("4.3 Manh mối: tờ biên bản")
    P("Toàn bộ lời giải nằm trong một tờ giấy. Đây là quyết định thiết kế trung tâm của màn đầu: dạy người chơi rằng "
      "thông tin nằm trong thế giới, không nằm trong menu. Tờ giấy có tiêu đề, người ký, con dấu MẬT và bốn đoạn ngắn — "
      "đủ để trông thật mà không buộc người chơi đọc văn bản dài.")
    CALLOUT("BIÊN BẢN BẢO TRÌ   ·   MẬT", [
        "Ban quản lý - ngày 14 tháng 3.",
        "Cửa phía bắc đã được đặt lại mã sau buổi diễn tập. Mã mới: 4-7-1-2.",
        "Đừng viết mã lên tường nữa. Nhập sai ba lần là hệ thống an ninh phong tỏa căn phòng này vĩnh viễn.",
        "Hành lang thoát hiểm nằm sau cửa phía bắc.",
        "— V. HALE, BAN QUẢN LÝ",
    ], fill="F7F3E8", bar="A33B32", title_color="A33B32", text_color="22201B")
    FIGURE("02-note.png", "Hình 1. Màn đọc biên bản: thẻ giấy sáng trên nền tối, đồng hồ dừng, nút “CẤT ĐI [E]”.")
    P("Cấu trúc thông tin của tờ giấy đáng phân tích. Câu đầu xác lập người viết và thời gian; câu hai chứa mã; "
      "câu ba cảnh báo hình phạt; câu bốn chỉ đường. Bốn câu trả lời bốn câu hỏi của người chơi: ai, mã là gì, "
      "sai thì sao, đi đâu tiếp. Mã nằm giữa câu, không in đậm — người chơi phải đọc, và đây là lý do hệ gợi ý tồn tại.")
    P("Điểm yếu có thể thấy trước: người chơi quen tốc độ có thể lướt qua dòng mã. Bù lại, gợi ý bậc 1 nhắc đọc tờ giấy, "
      "bậc 2 nói rõ mã nằm trong đó, bậc 3 đọc toàn bộ mã. Không ai bị kẹt vĩnh viễn vì đọc nhanh.")

    H2("4.4 Bàn phím mã")
    P("Bàn phím là thiết bị duy nhất người chơi thao tác trực tiếp bằng số. Nó nhận tối đa bốn chữ số, có XÓA và "
      "XÁC NHẬN, hiển thị “Còn x/3 lượt thử” và đóng bằng Esc. Mọi kết quả nhập đều đi qua một mô hình duy nhất "
      "(KeypadModel → GameSession) nên giao diện không thể tự quyết định đúng/sai.")
    FIGURE("03-keypad.png", "Hình 2. Bàn phím: ô số, số lượt còn lại, XÓA/XÁC NHẬN và lối thoát Esc.")
    TBL(["Kết quả", "Điều kiện", "Hệ quả", "Thông điệp người chơi thấy"], [
        ["Accepted", "Đúng mã 4 chữ số", "Mở cửa; các lần nhập sau bị bỏ qua", "“Đã mở khóa.” + chime"],
        ["Wrong", "Đủ 4 số nhưng sai", "Trừ 1 lượt; lượt cuối chuyển LockedDown", "“Mã sai. Còn 1/3 lượt thử.”"],
        ["Incomplete", "Ít hơn 4 số", "Không trừ lượt", "“Nhập đủ bốn chữ số.”"],
        ["LockedOut", "Phiên đã kết thúc", "Không nhận thêm", "Màn kết tương ứng"],
    ], [1900, 2700, 3000, 3000], caption="Bốn kết quả của một lần nhập, lấy từ CodeResult trong GameSession.cs.")
    P("Việc nhập thiếu không bị trừ lượt là chi tiết nhỏ nhưng quan trọng: người chơi bấm nhầm XÁC NHẬN khi mới nhập hai số "
      "không bị phạt. Đồng thời, không gian mã 10⁴ và chỉ ba lượt khiến xác suất đoán mò thành công là 0,03% — "
      "bài toán là bài toán thông tin, không phải may mắn. Đây là lý do manh mối bắt buộc phải tìm thấy.")
    P("Khi bàn phím mở, đồng hồ dừng. Áp lực được dồn vào số lượt, thứ người chơi nhìn thấy ngay trên màn hình. "
      "Nếu đồng hồ vẫn chạy, người chơi sẽ nhập vội và tiêu lượt vì lý do không liên quan tới câu đố — một kiểu khó chịu "
      "thiết kế cần tránh.")

    H2("4.5 Cửa, hành lang và lối thoát")
    P("Khi mã đúng, cửa không mở ngay lập tức: nó xoay 102° trong 1,1 giây theo ease-out bậc ba. Chuyển động bắt đầu nhanh "
      "rồi chậm dần, tạo cảm giác cánh cửa có khối lượng. Cùng lúc, đèn trạng thái chuyển xanh và âm thanh mở khóa đi lên "
      "từ 620 Hz tới 1040 Hz — âm đi lên là tín hiệu thành công phổ quát, không cần chữ.")
    P("Sau cửa là hành lang 1,9 m × 3,4 m, trần thấp 2,55 m, hai bên tường tối, cuối hành lang là tấm phát sáng và biển "
      "“LỐI RA”. Vùng kích hoạt thắng rộng 1,5 × 2 × 0,7 m đặt ở z = 6,25, trước bức tường cuối 0,7 m, nên người chơi "
      "không thể đi qua mà không chạm. Đây là thiết kế chống “suýt thắng”: không có khe hở để lọt qua trigger.")
    P("Chiều dài hành lang là bài toán cân bằng. 3,4 m đủ để ánh sáng đổi màu và người chơi cảm nhận mình đã rời phòng, "
      "nhưng không đủ để mất phương hướng. Với một màn mở đầu, đây là độ dài đúng: phần thưởng ngắn, không kéo dài "
      "khoảnh khắc chiến thắng.")

    H2("4.6 Hệ gợi ý ba bậc")
    P("Người chơi bấm H để mở gợi ý. Nội dung phụ thuộc vào việc họ đang ở giai đoạn nào: chưa tìm thấy manh mối, "
      "chưa mở cửa, hay đã mở cửa. Mỗi giai đoạn có ba bậc, đi từ định hướng tới đáp án. Ở bậc cuối, bấm H lần nữa "
      "sẽ đóng bảng. Sau 40 giây mà chưa đọc biên bản, hệ thống tự hiện toast “Bí rồi? Nhấn H để xem gợi ý.” — "
      "một lời mời, không phải một bảng gợi ý bật lên.")
    FIGURE("08-hint.png", "Hình 3. Gợi ý bậc 1 của giai đoạn tìm manh mối, kèm chỉ dẫn H cho bậc tiếp theo.")
    TBL(["Giai đoạn", "Bậc 1", "Bậc 2", "Bậc 3"], [
        ["Tìm manh mối", "Phòng trực nào cũng để lại giấy tờ. Nhìn quanh chỗ bàn làm việc ở góc tây.",
         "Có một tờ giấy trên bàn.", "Ngắm tờ giấy rồi nhấn E. Mã cửa nằm trong đó."],
        ["Nhập mã", "Cửa thoát hiểm khóa bằng bàn phím số trên tường phía bắc.",
         "Bàn phím bên trái khung cửa; mã bốn chữ số như biên bản ghi.", "Nhập 4 7 1 2 rồi Enter. Sai ba lần sẽ bị phong tỏa."],
        ["Rời phòng", "Cửa đã mở; hành lang ở ngay sau khung cửa.",
         "Bước qua cửa bắc, đi thẳng tới cuối hành lang.", "Đi vào vùng sáng có chữ “LỐI RA” để kết thúc."],
    ], [2100, 3000, 2500, 3000], size=17, caption="Ba giai đoạn × ba bậc gợi ý, nguyên văn từ HintBook.cs.")
    P("Thiết kế gợi ý ở đây là nội dung, không phải nút “bỏ qua”. Bậc 1 dạy cách quan sát, bậc 2 thu hẹp phạm vi, "
      "bậc 3 đưa đáp án. Người chơi phải chủ động ba lần mới tới đáp án, nên cảm giác tự giải vẫn được giữ. "
      "Hệ thống không phạt vì dùng gợi ý; đồng hồ vẫn dừng khi bảng mở.")

    H2("4.7 Thất bại và phong tỏa")
    P("Sai lượt thứ ba, phiên chơi chuyển LockedDown vĩnh viễn. Căn phòng phản ứng ngay: đèn chính giảm còn 12% độ sáng, "
      "đèn báo đỏ trên trần nhấp nháy theo hàm sin 9 rad/s (khoảng 1,43 Hz), chóa đèn phát màu đỏ, còi báo lặp, "
      "và màn hình kết thúc hiện “PHONG TỎA” cùng lý do “Bạn đã nhập sai. Căn phòng tự phong tỏa.”")
    P("Thiết kế này công bằng vì hình phạt được báo trước trong biên bản, số lượt được hiển thị liên tục, và gợi ý bậc 3 "
      "đưa đáp án trước khi người chơi hết lượt. Thất bại cũng không phá dữ liệu: R dựng lại phòng trong chưa tới một giây, "
      "đồng hồ về 00:00, đủ ba lượt, toast nhập cảnh hiện lại.")
    P("Rủi ro trong bối cảnh demo: một người chơi mới có thể thử ba mã liên tiếp vì tò mò và kết thúc buổi chơi trong 20 giây. "
      "Đây là lý do nên có người hướng dẫn đứng cạnh ở buổi demo, hoặc cân nhắc chế độ “thử nghiệm” không phong tỏa cho "
      "triển lãm. Bản thân luật chơi không nên đổi: cảnh báo ba lượt là một phần của câu chuyện.")

    H2("4.8 Tạm dừng, chơi lại và tính nhất quán")
    P("Esc mở bảng tạm dừng với ba lựa chọn: tiếp tục, chơi lại, thoát. Chơi lại không tải lại scene mà dựng lại toàn bộ "
      "phòng qua RoomBuilder, xóa phiên cũ và tạo GameSession mới. Cách này giữ mọi thứ trong một scene, khởi động lại nhanh, "
      "và cho phép test PlayMode kiểm tra cả vòng đời: boot → thắng → chơi lại → trạng thái sạch.")
    P("Ba lỗi đã được sửa trong quá trình hoàn thiện đáng được ghi lại vì chúng ảnh hưởng trực tiếp tới cảm giác chơi: "
      "toast nhập cảnh còn sót sau khi chơi lại; nhãn nút thoát ở màn kết bị sai; và màn phong tỏa không chụp được vì "
      "camera bị tắt. Sau khi sửa, ảnh 05-win và 06-lockdown đều chụp được, và kịch bản PlayMode chơi lại trả đủ ba lượt.")

    H2("4.9 Bảng cân bằng tổng hợp")
    TBL(["Tham số", "Giá trị", "Mục đích", "Nguồn"], [
        ["Mã cửa", "4712 (4 chữ số)", "Không gian 10⁴; đoán mò gần như bất khả thi", "GameRules.cs"],
        ["Số lượt thử", "3", "Đủ để sửa một lần nhập nhầm, đủ ít để có sức nặng", "GameRules.cs"],
        ["Gợi ý tự động", "40 giây", "Bắt người chơi lạc trước khi họ bỏ cuộc", "GameManager.cs"],
        ["Số bậc gợi ý", "3 × 3 giai đoạn", "Từ định hướng tới đáp án, không nhảy cóc", "HintBook.cs"],
        ["Tầm tương tác", "3,2 m", "Đủ rộng cho người chơi đứng trước cửa", "PlayerInteractor.cs"],
        ["Cửa mở", "102° / 1,1 giây", "Cảm giác nặng, không bắt chờ lâu", "DoorController.cs"],
        ["Tay với", "0,55 giây", "Phản hồi cơ thể, không khóa input", "PlayerArms.cs"],
        ["Còi báo", "9 rad/s", "Nhịp gấp, gây bất an nhưng không chói", "RoomLights.cs"],
    ], [2400, 2400, 3300, 2500], size=17, caption="Các con số cân bằng chính, tất cả lấy từ mã nguồn đang chạy.")

    H2("4.10 Cảm giác: thời lượng và đường cong chuyển động")
    TBL(["Tín hiệu", "Thời lượng / tần số", "Vì sao chọn"], [
        ["Tay với", "0,55 giây, sin", "Đủ để thấy tay mình làm gì; không đủ để thành animation chậm"],
        ["Cửa xoay", "1,1 giây, ease-out bậc ba", "Bắt đầu dứt khoát, dừng mềm; cảm giác khối lượng"],
        ["Beep phím", "900 Hz, 0,06 giây", "Ngắn, cao, tách khỏi tiếng ù nền"],
        ["Buzz lỗi", "220→140 Hz, 0,32 giây, sóng vuông", "Đi xuống + sóng vuông = cảnh báo, không thể nhầm với beep"],
        ["Chime mở khóa", "620→1040 Hz, 0,36 giây", "Đi lên = thành công; ăn khớp với đèn xanh"],
        ["Còi phong tỏa", "620/430 Hz lặp, đèn sin 9 rad/s", "Hai tông xen kẽ tạo nhịp báo động"],
        ["Đèn nhấp nháy", "2 nháy 0,04/0,06 giây mỗi 3–7 giây", "Bất an ngẫu nhiên, không đủ để gây khó chịu"],
        ["Tiếng ù nền", "55 Hz và hài, âm lượng 0,16", "Lấp im lặng, khiến phòng “sống”"],
    ], [2300, 3100, 4200], size=17, caption="Các tín hiệu cảm giác và lý do chọn thời lượng.")
    P("Nguyên tắc chung: phản hồi thành công thì đi lên và sáng, phản hồi thất bại thì đi xuống và đỏ. "
      "Người chơi không cần đọc chữ để biết mình vừa đúng hay sai; chữ chỉ xác nhận điều tai và mắt đã nói.")
    page_break()
# -*- coding: utf-8 -*-
# (tiếp) chương 5–6

def floor_plan():
    W = [760, 2200, 3680, 2200, 760]
    DARK = "0B0F12"
    WALL = "D9E3E0"
    FURN = "F1F6F4"
    CORR = "DFF2EA"
    FLOOR = "FFFFFF"

    def tc(text, w, fill, color="1F2933", bold=False, size=14, align="center", height=None, span=1):
        ps = []
        lines = text.split("\n") if text else [""]
        for ln in lines:
            ps.append(para([run(ln, size=size, bold=bold, color=color,
                                font=(HEAD_FONT if bold else None))],
                           align=align, after=0, line=240))
        gs = ('<w:gridSpan w:val="%d"/>' % span) if span > 1 else ""
        return ('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s'
                '<w:shd w:val="clear" w:color="auto" w:fill="%s"/>'
                '<w:tcMar><w:top w:w="70" w:type="dxa"/><w:left w:w="70" w:type="dxa"/>'
                '<w:bottom w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tcMar>'
                '<w:vAlign w:val="center"/></w:tcPr>%s</w:tc>' % (w, gs, fill, "".join(ps)))

    rows = []
    rows.append(('trHeight 820', tc("", W[0], DARK) + tc("", W[1], DARK) + tc("", W[2], DARK)
                 + tc("HÀNH LANG\n1,9 × 3,4 m\n↑ LỐI RA", W[3], CORR, "0E6B5E", True, 15)
                 + tc("", W[4], DARK)))
    rows.append(('trHeight 460', tc("", W[0], DARK)
                 + tc("TƯỜNG BẮC  ·  CỬA PHÒNG 01 (x = 2,20)  ·  BÀN PHÍM (x = 3,18; cao 1,32 m)",
                      sum(W[1:4]), WALL, "1F2933", True, 14, span=3)
                 + tc("", W[4], DARK)))
    rows.append(('trHeight 1000', tc("TƯỜNG\nTÂY", W[0], WALL, "5E6E76", False, 12)
                 + tc("BÀN LÀM VIỆC\n+ BIÊN BẢN\n(góc tây)", W[1], FURN, "1F2933", True, 13)
                 + tc("SÀN PHÒNG 01\n9,4 × 7,4 m · cao 3,2 m\n\n●  ĐIỂM XUẤT PHÁT (0; −2,35)", W[2], FLOOR, "1F2933", False, 13)
                 + tc("KỆ HỒ SƠ\n+ POSTER", W[3], FURN, "1F2933", True, 13)
                 + tc("TƯỜNG\nĐÔNG", W[4], WALL, "5E6E76", False, 12)))
    rows.append(('trHeight 1000', tc("", W[0], WALL)
                 + tc("TỦ HỒ SƠ", W[1], FURN, "1F2933", True, 13)
                 + tc("Hướng nhìn ban đầu:\ncửa bắc", W[2], FLOOR, "5E6E76", False, 13)
                 + tc("THÙNG HÀNG\n+ CAMERA", W[3], FURN, "1F2933", True, 13)
                 + tc("", W[4], WALL)))
    rows.append(('trHeight 460', tc("", W[0], DARK)
                 + tc("TƯỜNG NAM", sum(W[1:4]), WALL, "1F2933", True, 14, span=3)
                 + tc("", W[4], DARK)))

    xml = ['<w:tbl><w:tblPr><w:tblW w:w="9600" w:type="dxa"/><w:jc w:val="center"/>'
           '<w:tblBorders>']
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        xml.append('<w:%s w:val="single" w:sz="8" w:space="0" w:color="8FA3A0"/>' % side)
    xml.append('</w:tblBorders><w:tblLayout w:type="fixed"/>'
               '<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="40" w:type="dxa"/>'
               '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="40" w:type="dxa"/></w:tblCellMar>'
               '</w:tblPr><w:tblGrid>')
    for w in W:
        xml.append('<w:gridCol w:w="%d"/>' % w)
    xml.append('</w:tblGrid>')
    for h, cells in rows:
        xml.append('<w:tr><w:trPr><w:cantSplit/><w:%s w:val="%s" w:hRule="atLeast"/></w:trPr>%s</w:tr>'
                   % (h.split()[0], h.split()[1], cells))
    xml.append('</w:tbl>')
    add("".join(xml))
    add(para([run("Hình 4. ", bold=True, size=18, color=DOC_ACCENT),
              run("Sơ đồ khối mặt bằng PHÒNG 01 (bắc ở trên, không theo tỉ lệ tuyệt đối).",
                  italic=True, size=18, color=DOC_MUTED)], align="center", before=80, after=60))
    add(para([run("Chú thích: nền tối = ngoài phòng; xám = tường; xanh nhạt = hành lang; trắng = sàn; "
                  "ô xanh lá = khu vực có vật thể tương tác hoặc manh mối.",
                  size=17, color=DOC_MUTED)], align="center", after=220))

def chapter5():
    H1("5. Thiết kế màn chơi")
    P("Chương này là phần trọng tâm của tài liệu. Màn 1 được phân tích tới từng mét và từng giây vì nó đã chạy; "
      "Màn 2–4 được đặc tả ở mức đủ để lập task, viết test và dựng blockout, nhưng chưa có trong build. "
      "Cách đọc: mọi mục 5.2 là sự thật kiểm chứng được bằng mã nguồn; mọi mục 5.3 là thiết kế đề xuất.")

    H2("5.1 Nguyên tắc thiết kế màn chơi")
    NUM([
        ("Dạy bằng môi trường", "không có tutorial text. Người chơi học “E để đọc” từ prompt, học “ba lượt” từ câu ghi trên giấy."),
        ("Một manh mối chính", "không đặt manh mối giả gây nhiễu. Đồ vật phụ chỉ để kể chuyện, không cạnh tranh với biên bản."),
        ("Không softlock", "mọi trạng thái đều có lối thoát: nhập thiếu không mất lượt, gợi ý ba bậc, chơi lại bằng R."),
        ("Tuyến ngắn, không mê cung", "một phòng, một cửa, một hành lang. Độ phức tạp đến từ thông tin, không từ bản đồ."),
        ("Khó tăng theo chiều sâu suy luận", "Màn 1 là tìm-đọc-nhập; Màn 2 là kho đồ; Màn 3 là đối chiếu chéo; Màn 4 là tổng hợp. "
         "Không tăng độ khó bằng phản xạ tay."),
    ])

    H2("5.2 Màn 1 — PHÒNG 01 (đã triển khai)")
    H3("5.2.1 Sơ đồ và thông số không gian")
    P("PHÒNG 01 là một khối hộp 9,4 × 7,4 m, cao 3,2 m, trần có ba dầm thép và hai bộ đèn huỳnh quang. "
      "Cửa duy nhất nằm trên tường bắc, lệch phải tâm phòng 2,2 m; bàn phím gắn tường ngay bên phải khung cửa. "
      "Hành lang thoát hiểm nối thẳng sau cửa, dài 3,4 m, rộng 1,9 m, trần thấp 2,55 m.")
    floor_plan()
    TBL(["Hạng mục", "Kích thước / vị trí", "Ghi chú"], [
        ["Phòng", "9,4 × 7,4 × 3,2 m", "Tường bê tông xám, sàn tối, trần có dầm"],
        ["Cửa bắc", "x = 2,20; z = 3,70; cao 2,2 m", "Cửa đôi một cánh, có đèn trạng thái đỏ/xanh"],
        ["Bàn phím", "x = 3,18; y = 1,32; z = 3,55", "Ngay phải khung cửa, trong tầm ngắm từ spawn"],
        ["Điểm xuất phát", "(0; 0,02; −2,35)", "Hướng nhìn về cửa bắc"],
        ["Bàn làm việc + biên bản", "x = −3,98; z = −0,40; mặt bàn 0,77 m", "Biên bản ở z = −0,12, dưới đèn bàn"],
        ["Hành lang + LỐI RA", "x = 2,20; z = 3,70 → 6,95", "Vùng thắng ở z = 6,25; biển LỐI RA ở z = 6,84"],
        ["Ánh sáng", "2 đèn trần, 1 đèn bàn, đèn báo đỏ", "Đèn trần nhấp nháy 2 nháy mỗi 3–7 giây"],
    ], [2400, 3600, 3600], caption="Thông số không gian của PHÒNG 01, đối chiếu RoomBuilder.cs.")

    H3("5.2.2 Bố cục và vai trò từng vật thể")
    P("Căn phòng được bố trí theo một trục chính — cửa bắc — và một trục phụ — bàn làm việc ở góc tây. "
      "Người chơi nhìn thấy ổ khóa trước khi biết chìa khóa ở đâu; đó là câu hỏi mở của màn chơi.")
    TBL(["Vật thể / khu vực", "Vị trí (x; z)", "Vai trò thiết kế", "Tương tác"], [
        ["Cửa + bàn phím", "2,20; 3,70 / 3,18; 3,55", "Điểm hội tụ thị giác, mục tiêu của màn; đèn đỏ báo khóa", "E để thử cửa; mở bàn phím"],
        ["Biên bản trên bàn", "−3,98; −0,12", "Manh mối duy nhất; nằm ngoài trục nhìn, buộc người chơi quay đầu", "E để đọc"],
        ["Điểm xuất phát", "0; −2,35", "Định vị và dạy điều khiển; cửa nằm chếch phải", "—"],
        ["Đèn bàn", "−4,30; 0,55; cao 1,14", "Vệt sáng ấm duy nhất trong phòng lạnh; dẫn mắt tới tờ giấy", "—"],
        ["Poster", "4,575; 0,30", "Kể chuyện: “CHỈ NHÂN VIÊN ĐƯỢC PHÉP”; tạo lý do cho bàn phím", "—"],
        ["Kệ hồ sơ", "4,33; −1,60", "Che góc đông-nam, tạo chiều sâu; không tương tác", "—"],
        ["Tủ hồ sơ", "−2,80; −3,25", "Cân bằng góc tây-nam, tạo dead-end ngắn", "—"],
        ["Thùng hàng", "3,40; −2,90", "Bối cảnh cơ sở nghiên cứu đang dở dang", "—"],
        ["CCTV", "4,35; 2,85", "Ám chỉ giám sát; đèn LED đỏ nhỏ trong tầm mắt", "—"],
        ["Hành lang + LỐI RA", "2,20; 5,30 / 6,25", "Phần thưởng không gian; vùng thắng không thể bỏ lỡ", "Trigger"],
    ], [2300, 2200, 3900, 1700], size=17, caption="Mười vật thể chính và vai trò của chúng trong màn.")
    FIGURE("01-room.png", "Hình 5. Góc nhìn xuất phát: cửa bắc và bàn phím là tâm điểm, bàn làm việc nằm ngoài mép trái.")

    H3("5.2.3 Tuyến quan sát và tuyến di chuyển")
    P("Khoảng cách dưới đây đo theo tọa độ trong mã nguồn, thời gian tính ở tốc độ đi 3,2 m/s và chưa gồm thời gian "
      "quay đầu, đọc chữ hay ngắm. Trên thực tế người chơi sẽ mất lâu hơn nhiều.")
    TBL(["Tuyến", "Khoảng cách", "Thời gian đi bộ", "Điều thay đổi trên đường"], [
        ["Xuất phát → bàn làm việc", "4,56 m", "≈ 1,43 giây", "Rời vùng sáng lạnh, bước vào vệt đèn bàn"],
        ["Bàn làm việc → bàn phím", "8,04 m", "≈ 2,51 giây", "Đi ngang qua tâm phòng, cửa hiện rõ dần"],
        ["Xuất phát → bàn phím", "6,70 m", "≈ 2,09 giây", "Tuyến tắt nếu người chơi đã biết mã"],
        ["Cửa → vùng LỐI RA", "2,55 m", "≈ 0,80 giây", "Ánh sáng đổi từ xanh lạnh sang trắng ấm"],
    ], [3000, 1900, 2100, 3000], caption="Bốn tuyến chính và thời gian đi bộ lý thuyết.")
    P("Ba quyết định bố cục đáng phân tích:")
    BUL([
        ("Manh mối lệch trục", "cửa ở +x, bàn ở −x. Người chơi phải quay gần 100° sang trái — hành động chủ động đầu tiên, "
         "và là điều kiện để tìm ra lời giải. Nếu tờ giấy đặt ngay dưới tầm nhìn, màn chơi sẽ tự giải trong 5 giây."),
        ("Ổ khóa nhìn thấy trước", "bàn phím nằm cạnh cửa, trong khung hình đầu tiên. Người chơi hiểu ngay “tôi cần mã”, "
         "từ đó việc khám phá có mục đích thay vì đi lang thang."),
        ("Phần thưởng bị che", "cửa đặc, hành lang không lộ ra từ đầu. Khi cửa mở, ánh sáng trắng tràn vào — "
         "thay đổi ánh sáng lớn nhất của màn, dùng làm phần thưởng thị giác."),
    ])
    P("Về giao thông trong phòng: không có dead-end dài hơn 2 m, không có vật cản tạo ngõ cụt. Kệ và tủ chỉ che góc, "
      "không che cửa. Người chơi luôn có thể nhìn thấy lối ra từ bất kỳ điểm nào — điều kiện để một phòng nhỏ "
      "không gây bực bội.")

    H3("5.2.4 Chuỗi lời giải")
    TBL(["Bước", "Người chơi", "Hệ thống", "Nếu không xảy ra"], [
        ["1", "Tỉnh dậy, xoay camera", "HUD mục tiêu + toast nhập cảnh", "Sau 40 giây hiện mời gợi ý"],
        ["2", "Nhìn quanh", "Biển PHÒNG 01, đèn bàn phím, poster, CCTV", "Gợi ý bậc 1 chỉ về bàn làm việc"],
        ["3", "Tới bàn, ngắm tờ giấy", "Prompt “Nhấn E để đọc”, aim-assist chọn tờ giấy", "Không có prompt nếu ngoài tầm 3,2 m"],
        ["4", "Nhấn E", "Thẻ giấy mở, đồng hồ dừng, khóa di chuyển", "Esc đóng lại"],
        ["5", "Đọc mã 4-7-1-2", "Manh mối + cảnh báo ba lượt", "Gợi ý bậc 2, 3 đọc lại mã"],
        ["6", "Tới bàn phím, nhập bốn số", "Ô số, beep, “Còn 3/3 lượt thử”", "Nhập thiếu: báo lỗi, không mất lượt"],
        ["7", "XÁC NHẬN", "Đúng: chime + cửa mở 102° / 1,1 giây", "Sai: rung, buzz, trừ lượt; lần ba phong tỏa"],
        ["8", "Bước qua cửa tới LỐI RA", "Màn thắng, thống kê thời gian và lượt còn lại", "Trigger rộng nên khó bỏ lỡ"],
    ], [700, 2700, 3600, 2600], size=17, caption="Tám bước của chuỗi lời giải trong Màn 1.")
    FIGURE("04-door.png", "Hình 6. Khoảnh khắc phần thưởng: cửa mở, ánh sáng hành lang tràn vào phòng tối.")

    H3("5.2.5 Thắng, thua và màn kết")
    P("Hai màn kết dùng cùng một bố cục, chỉ đổi màu và thông điệp. Sự nhất quán này giúp người chơi hiểu ngay "
      "kết quả mà không phải học lại giao diện: tiêu đề lớn, một câu giải thích, hai khối số liệu, nút chính, nút phụ.")
    GALLERY([
        ("05-win.png", "Hình 7. Màn thắng: tiêu đề cyan, thời gian 00:04, lượt còn 3/3, nút CHƠI LẠI [R]."),
        ("06-lockdown.png", "Hình 8. Màn thua: tiêu đề đỏ “PHONG TỎA”, 0/3 lượt, nút THỬ LẠI [R]."),
    ], width_in=3.0)
    P("Màn thắng trả lời ba câu: tôi đã làm được chưa, mất bao lâu, còn bao nhiêu lượt. Nút chơi lại là nút chính "
      "vì hành vi mong muốn sau một màn ngắn là chơi lại để cải thiện thời gian. Màn thua đặt nút THỬ LẠI ở cùng vị trí, "
      "giảm thao tác và giữ nhịp.")
    P("Lưu ý khi đọc ảnh: con số 00:04 là thời gian của kịch bản chụp tự động (nhập mã bằng script), không phải "
      "thời gian người chơi thật. Ảnh chỉ dùng để kiểm tra bố cục và chuỗi trạng thái, không dùng để suy ra độ khó.")

    H3("5.2.6 Kiểm chứng Màn 1")
    BUL([
        ("PlayMode 4/4", "khởi động dựng đủ phòng, người chơi và UI; mã đúng mở cửa và chạm LỐI RA thì thắng; "
         "ba mã sai chuyển phong tỏa; chơi lại trả đủ ba lượt và đóng cửa."),
        ("EditMode 21/21", "luật phiên chơi (lượt, trạng thái, đồng hồ) và bộ đệm bàn phím (nhập, xóa, giới hạn bốn số)."),
        ("Ảnh chụp 6 trạng thái", "phòng, biên bản, bàn phím, cửa mở, thắng, phong tỏa — đủ để kiểm tra bằng mắt toàn bộ luồng."),
        ("Benchmark", "59,9–60,0 FPS trung bình ở 1600×900; khung hình thấp nhất 30,0 ở lần đo đầu (spike khởi động) "
         "và 59,8 sau khi thay assembly."),
    ])
    P("Những gì bằng chứng này chưa chứng minh: người chơi thật có đọc được biên bản trong 30 giây không, "
      "ba lượt có quá khắt khe không, và phòng có gây cảm giác bất an như thiết kế không. Đây là việc của playtest, "
      "chưa được thực hiện. Tài liệu ghi rõ để tránh đọc quá mức các con số test.")

    H2("5.3 Các màn tiếp theo — thiết kế đề xuất")
    CALLOUT("PHẠM VI", [
        "Mục 5.3 là thiết kế đề xuất cho Phase 2–3. Không có mã nguồn, asset hay test nào cho Màn 2–4 trong build hiện tại. "
        "Các con số thời lượng là mục tiêu, không phải số đo.",
    ], bar="B03A2E", fill="FBF1EF", title_color="B03A2E")
    P("Bốn màn tạo thành một tuyến leo thang kỹ năng: mỗi màn thêm đúng một thao tác mới và một kiểu thất bại mới, "
      "trong khi vẫn giữ ba trụ cột của Màn 1. Tổng thời lượng mục tiêu 15–21 phút — độ dài phù hợp một buổi demo đồ án, "
      "không cần save giữa chừng.")
    TBL(["Màn", "Mục tiêu", "Cơ chế mới", "Manh mối chính", "Thời lượng mục tiêu", "Trạng thái"], [
        ["1. PHÒNG 01", "Mở cửa bắc, thoát khỏi phòng", "Đọc – nhập mã – mở cửa", "Biên bản bảo trì (4712)", "2–4 phút", "Đã có"],
        ["2. LAB", "Khôi phục điện, mở cửa an ninh", "Nhặt và lắp cầu chì, gạt cầu dao", "Sơ đồ màu + 3 cầu chì", "4–6 phút", "Đề xuất"],
        ["3. SECURITY", "Mở cửa kho tiền", "Quẹt thẻ + PIN + đọc camera", "Bảng phân ca, màn hình camera", "4–6 phút", "Đề xuất"],
        ["4. VAULT", "Mở cửa thoát hiểm cuối", "Xoay bốn đĩa ký hiệu theo thứ tự", "Thứ tự ký hiệu từ camera", "3–5 phút", "Đề xuất"],
    ], [1800, 2400, 2400, 2100, 1800, 1100], size=16,
       caption="Tổng quan bốn màn. Chỉ Màn 1 nằm trong build hiện tại.")

    H3("5.3.1 Màn 2 — LAB (đề xuất)")
    P("Màn 2 dạy kho đồ. Người chơi bước vào phòng thí nghiệm mất điện, thấy ba ổ cầu chì trống trên bảng điện và "
      "một sơ đồ màu dán phía trên. Ba cầu chì nằm rải ở kệ, tủ và thùng hàng — mỗi vật thể đã quen từ Màn 1.")
    BUL([
        ("Cơ chế mới", "nhặt vật phẩm (E), kho đồ ba ô (phím 1–3), dùng vật phẩm lên ổ cầu chì."),
        ("Lời giải", "đọc sơ đồ: đỏ → trái, vàng → giữa, xanh → phải; lắp đủ ba, gạt cầu dao."),
        ("Phản hồi", "mỗi ổ sáng đèn khi đúng; cầu dao kêu “clunk”; tiếng ù nền tăng dần; đèn phòng từ đỏ chuyển trắng."),
        ("Thất bại mềm", "lắp sai ổ: cầu dao nhảy, cầu chì bật ra, đèn nháy 2 giây; không mất vật phẩm, không khóa cửa."),
        ("Chống softlock", "cầu chì không bao giờ biến mất; cầu dao tự reset sau 2 giây; gợi ý chỉ vị trí từng cầu chì."),
        ("Bài test bắt buộc", "Pickup_AddsToInventory; WrongSocket_ReturnsFuse; AllFuses_PowerOn_UnlocksSecurityDoor; "
         "Restart_ClearsInventory."),
        ("Ý đồ thiết kế", "đối lập có chủ đích với Màn 1: sai ở đây chỉ mất thời gian, không mất màn. "
         "Người chơi học rằng không phải mọi lỗi đều bị phong tỏa."),
    ])

    H3("5.3.2 Màn 3 — SECURITY (đề xuất)")
    P("Màn 3 dạy đối chiếu chéo. Cửa kho tiền cần hai yếu tố: thẻ nhân viên và mã PIN. Thẻ nằm trong LAB (người chơi "
      "đã đi qua), PIN suy ra từ bảng phân ca trên tường: ca kết thúc lúc 18:40, mã là 1840. Màn hình camera "
      "phát bốn ký hiệu theo thứ tự — thông tin này không dùng ngay, mà dành cho Màn 4.")
    BUL([
        ("Cơ chế mới", "dùng vật phẩm lên đầu đọc; đọc thông tin từ màn hình; ghi chú tự động lưu ký hiệu vào nhật ký."),
        ("Lời giải", "quẹt thẻ → nhập 1840 → cửa mở; ghi lại thứ tự ký hiệu trên camera."),
        ("Phản hồi", "đèn đầu đọc đỏ → xanh; tiếng click cơ; cửa trượt sang bên; màn hình nhấp nháy khi đổi ký hiệu."),
        ("Thất bại mềm", "PIN sai: khóa 10 giây, không mất lượt, không phong tỏa; thẻ không bị nuốt."),
        ("Chống softlock", "bảng phân ca luôn hiện; nhật ký lưu ký hiệu ngay cả khi người chơi quên; gợi ý nhắc đọc bảng."),
        ("Bài test bắt buộc", "CardWithoutPin_NoOpen; CorrectPin_OpensVaultDoor; WrongPin_Cooldown_NoLockout; "
         "MonitorOrder_MatchesVaultSolution."),
        ("Ý đồ thiết kế", "tăng độ khó bằng quan hệ giữa hai nguồn thông tin, không bằng câu đố mẹo. "
         "Đây là màn “điều tra” đầu tiên."),
    ])

    H3("5.3.3 Màn 4 — VAULT (đề xuất)")
    P("Màn cuối là bài tổng hợp. Bốn đĩa ký hiệu quanh cửa thoát hiểm phải được xoay đúng thứ tự đã thấy trên camera "
      "ở Màn 3, xác nhận lại bằng một tấm kim loại khắc trong LAB. Khi đúng, người chơi kéo cần và cửa mở ra ánh sáng ban mai.")
    BUL([
        ("Cơ chế mới", "xoay đĩa (A/D hoặc chuột), xác nhận từng ký hiệu, kéo cần nặng."),
        ("Lời giải", "đặt bốn ký hiệu theo thứ tự camera; kéo cần; cửa mở; màn kết tổng có thời gian toàn bộ 4 màn."),
        ("Phản hồi", "mỗi nấc đĩa có tiếng “tick”; ký hiệu sáng khi đúng; cần kéo có kháng lực; cửa mở chậm, ánh sáng ấm."),
        ("Thất bại mềm", "sai thứ tự: chuông báo, đĩa reset, không phong tỏa; được thử lại không giới hạn."),
        ("Chống softlock", "không có trạng thái thua ở màn cuối; gợi ý ba bậc vẫn hoạt động."),
        ("Bài test bắt buộc", "SequenceValidator_AcceptsCorrectOrder; WrongOrder_ResetsDials; FinaleTrigger_FiresOnce; "
         "EndStats_SumAllRooms."),
        ("Ý đồ thiết kế", "kết thúc bằng giải tỏa, không bằng trừng phạt. Sau ba màn căng thẳng, người chơi cần "
         "một khoảnh khắc thắng sạch và một cái kết nhìn thấy được."),
    ])

    H3("5.3.4 Ma trận phụ thuộc")
    TBL(["Vật phẩm / thông tin", "Tìm ở", "Dùng ở", "Nếu bỏ lỡ"], [
        ["Mã 4712", "Biên bản, Màn 1", "Bàn phím cửa bắc, Màn 1", "Gợi ý bậc 3 đọc mã"],
        ["Ba cầu chì", "Kệ, tủ, thùng — Màn 2", "Bảng điện, Màn 2", "Gợi ý chỉ từng vị trí"],
        ["Thẻ nhân viên", "Bàn trong LAB, Màn 2", "Đầu đọc cửa kho tiền, Màn 3", "Gợi ý nhắc quay lại bàn"],
        ["PIN 1840", "Bảng phân ca, Màn 3", "Bàn phím cửa kho tiền, Màn 3", "Gợi ý đọc giờ tan ca"],
        ["Thứ tự ký hiệu", "Camera, Màn 3", "Bốn đĩa, Màn 4", "Nhật ký tự lưu; gợi ý nhắc mở nhật ký"],
    ], [2600, 2800, 2800, 2400], size=17, caption="Chuỗi phụ thuộc giữa bốn màn. Không có vật phẩm nào dùng một lần rồi mất.")

    H3("5.3.5 Ràng buộc khi chuyển sang VR (Phase 2)")
    P("Thiết kế hiện tại là desktop: tầm tương tác 3,2 m, HUD dán màn hình, cửa xoay bằng script. VR cần thay cả ba. "
      "Các ràng buộc dưới đây là điều kiện để Màn 1–4 không phải làm lại từ đầu:")
    BUL([
        ("Di chuyển", "teleport mặc định + snap turn; smooth locomotion là tuỳ chọn tắt. Không dùng chuyển động camera cưỡng bức."),
        ("Tầm với", "giảm còn 1,5–2,2 m và chuyển sang grab trực tiếp; bàn phím phải là bàn phím vật lý trong thế giới, nút ≥ 4 cm."),
        ("Chữ", "biên bản đặt trong tầm đọc 0,4–0,6 m, cỡ chữ tương đương ≥ 24 pt ở khoảng cách đó; không dùng HUD dán mắt."),
        ("Hành lang", "rộng 1,9 m đủ cho teleport; trần 2,55 m không gây bí; cần thêm điểm teleport ở hai đầu."),
        ("An toàn", "đèn nhấp nháy 1,43 Hz nằm dưới ngưỡng 3 Hz; vẫn nên có tuỳ chọn giảm hiệu ứng. Không có camera shake."),
        ("Phản hồi", "thêm haptic 0,15–0,25 giây cho lỗi và mở khóa; âm thanh chuyển từ 2D sang không gian 3D."),
        ("Tương tác tay", "nắm/cầm thay cho E; prompt chuyển thành highlight vật thể khi tay gần."),
    ])
    P("Quan trọng nhất: câu đố không đổi. Mã 4712, ba lượt, biên bản và hành lang vẫn giữ nguyên; chỉ cách chạm vào "
      "chúng thay đổi. Đây là lợi ích của việc tách luật chơi khỏi tầng trình bày ngay từ Phase 1.")

    H3("5.3.6 Tiêu chí nghiệm thu từng màn")
    TBL(["Màn", "Điều kiện hoàn thành", "Test tối thiểu", "Thời lượng", "Trạng thái"], [
        ["1. PHÒNG 01", "Mã đúng mở cửa; chạm LỐI RA hiện màn thắng; ba sai hiện phong tỏa", "4 PlayMode + 21 EditMode", "2–4 phút", "Đạt"],
        ["2. LAB", "Lắp đủ ba cầu chì đúng ổ; gạt cầu dao; cửa an ninh mở", "4 test mới", "4–6 phút", "Chưa"],
        ["3. SECURITY", "Thẻ + PIN đúng; cửa kho tiền mở; ký hiệu được lưu", "4 test mới", "4–6 phút", "Chưa"],
        ["4. VAULT", "Bốn đĩa đúng thứ tự; cần kéo; màn kết tổng hiện", "4 test mới", "3–5 phút", "Chưa"],
    ], [1800, 4300, 2100, 1400, 1200], size=17,
       caption="Định nghĩa hoàn thành cho từng màn. Màn 2–4 chưa có mã nguồn nên chưa thể kiểm thử.")

def chapter6():
    H1("6. Giao diện và trải nghiệm")
    P("Giao diện được dựng hoàn toàn bằng mã (uGUI), không dùng prefab hay asset store. Cách này giữ project nhẹ, "
      "dễ test và cho phép tái tạo chính xác trong ảnh chụp. Đổi lại, mọi khoảng cách và cỡ chữ phải được quyết định "
      "trong code, nên tài liệu này ghi lại chúng như một phần của thiết kế.")

    H2("6.1 HUD")
    TBL(["Thành phần", "Vị trí", "Cỡ / kiểu", "Nhiệm vụ"], [
        ["Thanh nhấn", "trên trái, 64; −52", "44 × 4 px, pill, accent", "Mỏ neo thị giác, không mang thông tin"],
        ["Eyebrow", "trên trái, 64; −64", "14 px, muted, in hoa", "Ngữ cảnh: CĂN PHÒNG CUỐI CÙNG // PHÒNG 01"],
        ["Mục tiêu", "trên trái, 64; −88", "27 px, đậm, trắng, một dòng", "Việc cần làm ngay: TÌM MÃ MỞ CỬA"],
        ["Đồng hồ", "trên giữa, −58", "17 px, muted, tabular", "Thời gian đã chơi; chỉ chạy khi Exploring"],
        ["Lượt thử", "trên phải, −64; −52", "nhãn 13 px + 3 pip 28 × 8", "Tài nguyên: ba lượt, pip tắt dần khi sai"],
        ["Tâm ngắm", "giữa màn hình", "chấm 6 px, trắng 85%", "Biết đang ngắm vào đâu"],
        ["Prompt", "dưới giữa, y = 84", "panel 640 × 60; phím 36 × 36; chữ 22 px", "Hành động khả dụng: E để đọc"],
        ["Toast", "dưới giữa, trên prompt", "20 px", "Thông báo ngắn: nhập cảnh, gợi ý, nhắc việc"],
        ["Dòng điều khiển", "dưới trái", "14 px, muted", "WASD · SHIFT · E · ESC"],
    ], [2000, 2500, 3000, 3100], size=16, caption="Giải phẫu HUD, số đo lấy từ HudView.cs.")
    P("HUD dùng bốn góc và một điểm giữa; vùng trung tâm để trống cho thế giới. Thứ tự đọc tự nhiên là "
      "mục tiêu → đồng hồ → lượt thử → tâm ngắm, đúng thứ tự ưu tiên thông tin. Chỉ hai thành phần là thiết yếu "
      "(mục tiêu và lượt thử); đồng hồ và dòng điều khiển có thể bỏ đi mà không mất chức năng.")
    P("Điểm chưa hoàn thiện: nhãn lượt thử 13 px là cỡ chữ nhỏ nhất trong HUD; ở 1600×900 đọc được, nhưng trên "
      "màn hình 1366×768 hoặc khi ngồi xa sẽ khó. Nên nâng lên 14–15 px hoặc dùng biểu tượng lớn hơn. "
      "Chưa có tuỳ chọn giảm chuyển động cho người nhạy cảm với ánh sáng nhấp nháy.")

    H2("6.2 Các màn hình nội dung")
    TBL(["Màn hình", "Một việc duy nhất", "Thành phần chính", "Nền"], [
        ["Biên bản", "Đọc manh mối", "Thẻ giấy, tiêu đề, con dấu MẬT đỏ, chữ ký, nút CẤT ĐI [E]", "Tối + mờ"],
        ["Bàn phím", "Nhập bốn số", "Tiêu đề 32 px, ô số 40 px, Còn x/3, XÓA, XÁC NHẬN, Esc", "Tối + mờ"],
        ["Gợi ý", "Đưa người chơi tiến một bước", "Bước, Gợi ý x/3, nội dung, phím H", "Panel phải"],
        ["Tạm dừng", "Dừng và chọn", "Tiếp tục, chơi lại, thoát", "Tối"],
        ["Kết thúc", "Chốt kết quả", "Tiêu đề 70 px, hai khối số, nút chính/phụ, phím tắt", "Tối"],
    ], [1800, 3000, 4200, 1800], size=17, caption="Năm màn hình nội dung và nhiệm vụ duy nhất của mỗi màn.")
    P("Biên bản và bàn phím đều khóa di chuyển và làm mờ nền, nhưng không che HUD phía trên. Người chơi vẫn thấy "
      "mục tiêu và lượt thử khi đang đọc hoặc nhập — thông tin quan trọng không bao giờ biến mất. Đây là chi tiết "
      "nhỏ nhưng giúp giảm cảm giác mất kiểm soát.")
    P("Màn tạm dừng chưa có ảnh trong bộ capture; mô tả dựa trên PauseView. Đây là một khoảng trống kiểm chứng cần "
      "bổ sung khi chụp lại bộ ảnh.")

    H2("6.3 Ngôn ngữ hình ảnh")
    P("Bảng màu gồm mười hai token, tất cả khai báo một lần trong UiTheme và dùng qua tên. Không có mã màu rời rạc "
      "trong các view. Tương phản được tính theo công thức WCAG 2.x; ngưỡng AA cho chữ thường là 4,5:1.")
    TBL(["Token", "Hex", "Vai trò", "Cặp kiểm tra", "Tương phản"], [
        ["Bg", "#0B0F12", "Nền toàn màn hình", "—", "—"],
        ["Surface", "#151C22", "Thẻ, panel", "Text trên Surface", "14,7:1"],
        ["SurfaceRaised", "#1B242C", "Nút phụ", "Text trên SurfaceRaised", "13,5:1"],
        ["Text", "#E9EEF3", "Chữ chính", "trên Bg", "16,5:1"],
        ["Muted", "#93A1AE", "Nhãn, chữ phụ", "trên Bg", "7,3:1"],
        ["Accent", "#5BE0CF", "Nhấn, nút chính", "trên Bg", "11,9:1"],
        ["AccentInk", "#05211D", "Chữ trên nút accent", "trên Accent", "10,5:1"],
        ["Danger", "#FF6B5E", "Lỗi, phong tỏa", "trên Bg", "6,9:1"],
        ["Border", "#2A353F", "Viền 1 px", "không dùng cho chữ", "—"],
        ["Paper", "#E9E2D0", "Biên bản", "Ink trên Paper", "12,6:1"],
        ["PaperMuted", "#6A6355", "Chữ phụ trên giấy", "trên Paper", "4,6:1"],
        ["PaperStamp", "#A33B32", "Con dấu MẬT", "trên Paper", "5,0:1"],
    ], [1900, 1700, 2900, 2200, 1500], size=16,
       caption="Mười hai token màu, tỉ lệ tương phản tính theo WCAG. Mọi cặp chữ đều đạt AA.")
    P("Typography dùng một họ font duy nhất: font động của hệ điều hành theo thứ tự Arial → Segoe UI → Tahoma, "
      "fallback LegacyRuntime. Cách này đảm bảo tiếng Việt đủ dấu trên Windows mà không cần nhúng font. "
      "Thang cỡ chữ hiện tại khá rộng: 70 (tiêu đề kết thúc), 40 (số bàn phím), 32 (tiêu đề bàn phím), "
      "27 (mục tiêu), 22 (prompt), 20 (toast), 17 (đồng hồ, phụ đề), 14 (eyebrow), 13 (nhãn lượt thử). "
      "Đề xuất rút còn năm bậc — 70 / 32 / 22 / 17 / 13 — để giảm nhiễu thị giác.")
    P("Bán kính và đổ bóng cũng chỉ có hai mức: sprite rounded bán kính 14/64 cho thẻ và nút, pill 31/64 cho pip và "
      "thanh nhấn; shadow đen 45% lệch 6 px cho panel nổi. Nhờ vậy giao diện trông có hệ thống dù dựng bằng code.")

    H2("6.4 Khả năng tiếp cận")
    BUL([
        ("Bàn phím", "toàn bộ trò chơi chơi được chỉ bằng bàn phím và chuột; không có hành động nào yêu cầu giữ đồng thời."),
        ("Đa kênh", "mỗi tín hiệu quan trọng có ít nhất hai kênh (hình + chữ hoặc âm + chữ); màu không phải tín hiệu duy nhất."),
        ("Tiếng Việt", "font động hỗ trợ đủ dấu; đã kiểm tra bằng ảnh chụp toàn bộ chuỗi."),
        ("Tương phản", "mọi cặp chữ/nền đạt AA; chữ trên giấy đạt 4,6:1 ở mức thấp nhất."),
        ("Khoảng trống", "chưa có chỉnh độ nhạy, âm lượng, cỡ chữ UI, remap phím hay tắt hiệu ứng nhấp nháy."),
        ("Ảnh hưởng", "đèn báo 1,43 Hz thấp hơn ngưỡng 3 Hz khuyến nghị, nhưng vẫn nên có tuỳ chọn giảm hiệu ứng."),
    ])

    H2("6.5 Âm thanh và ánh sáng như một hệ thống")
    P("Toàn bộ âm thanh được tổng hợp bằng code, không dùng file ngoài. Điều này loại bỏ rủi ro bản quyền và giữ "
      "project nhẹ, nhưng giới hạn chất lượng ở mức prototype. Ba nguồn âm thanh đều là 2D (spatialBlend = 0): "
      "nền 0,16; hiệu ứng một lần; còi báo lặp 0,28. Với một phòng, 2D là đủ; khi có bốn phòng, cần chuyển sang "
      "AudioSource 3D để người chơi định vị được tiếng.")
    P("Ánh sáng làm ba việc: dẫn mắt (đèn bàn sáng hơn nền), báo trạng thái (đèn cửa đỏ → xanh) và tạo nhịp "
      "(nhấp nháy 2 nháy mỗi 3–7 giây). Khi phong tỏa, đèn chính giảm còn 12% và đèn đỏ trên trần nhấp nháy — "
      "cùng lúc với còi và màn hình đỏ. Ba kênh cùng nói một điều, nên không thể hiểu sai.")
    P("Điểm cần cân nhắc: phòng khá tối và chỉ có một vệt sáng ấm. Trên màn hình thường, người chơi có thể phải "
      "tăng độ sáng. Nên thêm tuỳ chọn gamma trong bản phát hành, hoặc tăng nhẹ cường độ đèn bàn mà không phá không khí.")
    page_break()
# -*- coding: utf-8 -*-
# (tiếp) chương 7–9, phụ lục, đóng gói file .docx

def chapter7():
    H1("7. Kiến trúc và kiểm chứng")
    P("Kiến trúc phục vụ thiết kế: luật chơi tách khỏi Unity, mọi thứ dựng bằng code, và test tự động bọc vòng chơi. "
      "Kết quả là một phòng có thể kiểm chứng bằng máy, và các màn sau có thể thêm vào mà không phá phần cũ.")
    CALLOUT("QUYẾT ĐỊNH KỸ THUẬT CHỦ ĐẠO", [
        "Engine và render: Unity 6, Built-in Render Pipeline, toàn bộ vật thể và vật liệu dựng bằng code, không asset ngoài.",
        "Phạm vi cơ chế Phase 1: một phòng, đọc manh mối – nhập mã – mở cửa; kho đồ và VR để phase sau.",
        "Ngân sách khung hình: 60 FPS ở 1600×900; hiện đạt 59,8–60,0 FPS trong benchmark 10 giây.",
        "Điều khiển: bàn phím + chuột; gamepad, cảm ứng và VR chưa hỗ trợ, được ghi vào ràng buộc Phase 2.",
    ])

    H2("7.1 Phân lớp mã nguồn")
    TBL(["Tầng", "Nơi ở", "Nhiệm vụ", "Quy tắc"], [
        ["Core — luật chơi", "Scripts/Core", "GameRules, GameSession, KeypadModel, HintBook", "Không using UnityEngine; test được bằng unit test"],
        ["World — thế giới", "Scripts/World", "GameManager, RoomBuilder, RoomLights, AudioDirector, DoorController", "Dựng và điều phối; giữ logic trong Core"],
        ["Player — người chơi", "Scripts/Player", "PlayerController, PlayerInteractor, PlayerArms", "Di chuyển, ngắm, tương tác"],
        ["Interaction — vật thể", "Scripts/Interaction", "InteractableBase, NoteInteractable, KeypadInteractable", "Mỗi vật thể một hành vi, prompt tự khai báo"],
        ["UI — trình bày", "Scripts/UI", "UiFactory (kèm UiTheme), GameUi, HudView, NoteView, KeypadView, HintView, PauseView, EndView", "Chỉ vẽ trạng thái; không tự quyết định luật"],
        ["Tests", "Tests/EditMode, Tests/PlayMode", "25 test trên luật và vòng đời", "Chạy được không cần màn hình"],
    ], [2300, 2300, 3400, 2200], size=16, caption="Sáu tầng và quy tắc ranh giới giữa chúng.")
    P("Lợi ích thiết kế rõ nhất ở tầng Core: vì GameSession không biết Unity, EditMode chạy trong vài giây và có thể "
      "kiểm tra cả trường hợp “nhập thiếu không mất lượt” — đúng loại chi tiết dễ bị giao diện làm hỏng. "
      "Khi thêm Màn 2–4, luật kho đồ và PIN sẽ nằm trong Core, giao diện chỉ vẽ, và test viết trước khi dựng phòng.")

    H2("7.2 Luồng dữ liệu của một lần nhập mã")
    NUM([
        "Người chơi bấm số: KeypadView nhận sự kiện (phím vật lý hoặc nút) và gọi KeypadModel.Push; bộ đệm tối đa bốn chữ số.",
        "XÁC NHẬN: KeypadModel.Submit gửi chuỗi bốn số tới GameSession.SubmitCode.",
        "GameSession so với mã trong GameRules, trả về một CodeResult; nếu Wrong thì trừ lượt, nếu là lượt cuối chuyển LockedDown.",
        "GameManager phản ứng theo kết quả: Unlock() cửa hoặc kích hoạt phong tỏa; đồng thời cập nhật HUD.",
        "KeypadView chỉ hiển thị kết quả (ô số, lỗi, số lượt) — không tự quyết định đúng sai.",
    ])
    P("Điểm then chốt ở bước 3: mọi thay đổi trạng thái đi qua GameSession. Giao diện không thể “tự mở cửa”, "
      "và test PlayMode bấm đúng chuỗi phím như người chơi — nên vòng lặp được kiểm chứng ở đúng tầng người dùng.")

    H2("7.3 Kiểm thử tự động")
    TBL(["Bộ test", "Số lượng", "Phạm vi", "Kết quả"], [
        ["EditMode — GameSessionTests", "phần của 21 test", "Lượt thử, trạng thái phiên, đồng hồ, kết quả nhập", "21/21 đạt (30/11/2026)"],
        ["EditMode — KeypadModelTests", "phần của 21 test", "Bộ đệm số, xóa, giới hạn bốn chữ số", "21/21 đạt (30/11/2026)"],
        ["PlayMode — boot", "1 test", "Khởi động dựng đủ phòng, người chơi, camera, UI", "Đạt"],
        ["PlayMode — thắng", "1 test", "Nhập mã đúng, cửa mở, chạm LỐI RA, màn thắng", "Đạt"],
        ["PlayMode — phong tỏa", "1 test", "Ba mã sai, màn thua", "Đạt"],
        ["PlayMode — chơi lại", "1 test", "Reset trả đủ ba lượt, đóng cửa, phiên mới", "Đạt"],
    ], [3200, 1700, 3500, 1800], size=16,
       caption="25 test phủ luật và vòng đời. Số liệu là lần chạy 30/11/2026; chưa chạy lại vào 01/12 (giới hạn môi trường).")

    H2("7.4 Hiệu năng")
    TBL(["Lần đo", "Bối cảnh", "FPS trung bình", "FPS thấp nhất"], [
        ["30/11/2026", "Player Windows, 1600×900, 10 giây", "59,9", "30,0"],
        ["01/12/2026", "Player Windows, 1600×900, 10 giây, assembly runtime mới", "60,0", "59,8"],
    ], [1900, 4600, 1600, 1500], size=17,
       caption="Hai lần benchmark. Giá trị thấp nhất 30,0 của lần đầu là spike khởi động trong cửa sổ đo.")
    P("Ngân sách 60 FPS đạt ở cả hai lần đo. Mức thấp nhất 30 FPS của lần đầu xảy ra đúng lúc đo bắt đầu, "
      "phù hợp với spike khởi động (shader compile, âm thanh tạo clip); lần đo sau khi thay assembly không còn spike. "
      "Chưa đo: bộ nhớ, GC từng khung, thời gian khởi động lạnh và hành vi dài hơn 10 giây — cần bổ sung khi có "
      "phiên đo dài trước khi trình demo.")

    H2("7.5 Giới hạn kỹ thuật ảnh hưởng thiết kế")
    BUL([
        ("Vật liệu tự dựng", "phòng trông như blockout sạch; chưa có texture, normal map hay ánh sáng nướng. "
         "Phù hợp giai đoạn thiết kế, chưa phù hợp video quảng bá."),
        ("Built-in Render Pipeline", "không dùng post-processing; ánh sáng realtime không bóng đổ phức tạp. "
         "Nếu chuyển URP sẽ phải làm lại vật liệu."),
        ("Input cũ (Input Manager)", "đủ cho bàn phím/chuột; VR và gamepad cần Input System mới."),
        ("Không VR", "chưa cài XR; các ràng buộc VR ghi ở mục 5.3.5."),
        ("Không save", "mỗi lượt chơi độc lập; bốn màn sẽ cần checkpoint giữa các phòng."),
        ("Kiểm chứng trong môi trường tự động", "UPM/licensing bị chặn nên không rebuild sạch hay chạy lại test trong sandbox; "
         "các thay đổi UI ngày 01/12 đã biên dịch bằng Roslyn (exit 0) và chạy trong player cũ."),
    ])

def chapter8():
    H1("8. Đánh giá và đề xuất")
    H2("8.1 Điểm mạnh")
    TBL(["Điểm mạnh", "Bằng chứng"], [
        ["Vòng lặp đóng kín, không có trạng thái kẹt", "Máy trạng thái 6 phase; nhập thiếu không mất lượt; R luôn khả dụng"],
        ["Phản hồi đa kênh, nhất quán", "Ma trận phản hồi mục 3.3; âm đi lên khi thắng, đi xuống khi lỗi"],
        ["Câu đố công bằng", "Mã nằm trong manh mối; hình phạt được báo trước trong chính tờ giấy"],
        ["Bố cục phòng có chủ đích", "Ổ khóa trước, chìa khóa sau; manh mối lệch trục tạo hành động đầu tiên"],
        ["Kiến trúc tách luật khỏi trình bày", "21 EditMode test không cần Unity; dễ thêm màn mới"],
        ["Giao diện có hệ thống", "12 token màu, mọi cặp chữ đạt AA; hai bán kính, một họ font"],
        ["Kiểm chứng bằng máy", "25 test + ảnh 6 trạng thái + benchmark 60 FPS"],
    ], [4200, 5400], size=17, caption="Bảy điểm mạnh với bằng chứng tương ứng.")

    H2("8.2 Rủi ro và cách giảm nhẹ")
    TBL(["Rủi ro", "Tác động", "Giảm nhẹ", "Khi nào"], [
        ["Câu đố phụ thuộc một tờ giấy", "Người chơi lướt qua mã, đứng im, bỏ cuộc", "Gợi ý ba bậc; mời gợi ý sau 40 giây; bậc 3 đọc mã", "Đã có"],
        ["Demo: phong tỏa cứng", "Người mới thử ba mã tò mò và kết thúc sớm buổi demo", "Người hướng dẫn cạnh; cân nhắc chế độ thử nghiệm cho triển lãm", "Trước demo"],
        ["Chưa có playtest người thật", "Mọi con số thời lượng là mục tiêu, không phải số đo", "Tổ chức 5–8 người, đo thời gian, lượt sai, gợi ý dùng", "Ngay"],
        ["Kho đồ chưa tồn tại", "Màn 2 cần tầng UI và input mới, dễ sai phạm", "Đặc tả trước (mục 5.3.1), test trước khi dựng phòng", "Phase 2"],
        ["VR chưa cài", "Phải làm lại tầng tương tác nếu cài muộn", "Luật đã tách khỏi trình bày; ràng buộc VR đã ghi", "Phase 2"],
        ["Hiệu năng dài hạn chưa đo", "GC spike khi còi báo lặp có thể rớt khung", "Đo 5–10 phút với alarm bật", "Phase 2"],
        ["Chưa chạy lại test sau thay UI", "Lỗi có thể chưa bị bắt", "Chạy lại 25 test và rebuild sạch khi Unity sẵn", "Ngay"],
    ], [2700, 2900, 2900, 1500], size=16, caption="Bảy rủi ro chính, mức ảnh hưởng và kế hoạch xử lý.")

    H2("8.3 Ưu tiên cải tiến")
    TBL(["Mức", "Việc", "Lý do"], [
        ["P0", "Playtest 5–8 người, đo thời gian tới biên bản, số lần sai, gợi ý dùng", "Chuyển mục tiêu thiết kế thành số đo thật"],
        ["P0", "Chạy lại 25 test + rebuild sạch + chụp bộ ảnh mới (gồm màn tạm dừng)", "Bộ kiểm chứng đang dừng ở bản 30/11"],
        ["P0", "Rút thang cỡ chữ còn 5 bậc; nâng nhãn lượt thử lên 14–15 px", "Giảm nhiễu thị giác, đọc được ở 1366×768"],
        ["P1", "Tuỳ chọn gamma, âm lượng, độ nhạy trong màn tạm dừng", "Phòng quá tối; hiện không chỉnh được"],
        ["P1", "Blockout Màn 2 (LAB) + tầng kho đồ trong Core + 4 test", "Bước tiếp theo của lộ trình màn chơi"],
        ["P1", "Checkpoint giữa các phòng khi có Màn 2", "Bốn màn không thể chơi trong một hơi thở thiếu save"],
        ["P2", "Gamepad, tuỳ chọn giảm hiệu ứng nhấp nháy, cỡ chữ UI", "Mở rộng đối tượng người chơi"],
        ["P2", "Chế độ mã ngẫu nhiên (tắt mặc định để test giữ deterministic)", "Tăng độ chơi lại sau khi có đủ màn"],
    ], [800, 5600, 3200], size=16, center_cols=(0,), caption="Ưu tiên cải tiến theo ba mức. P0 làm trước buổi demo.")

    H2("8.4 Bài học thiết kế rút ra")
    BUL([
        ("Hạn chế tạo ra sự rõ ràng", "Một phòng, không asset, một phím tương tác — mọi quyết định thừa buộc phải bị loại, "
         "và phần còn lại là phần cần thiết."),
        ("Manh mối diegetic dạy người chơi tin thế giới", "Khi mã nằm trong tờ giấy chứ không trong menu, người chơi học "
         "quan sát — và điều này trả tiền cho các màn sau."),
        ("Tách model khỏi view là công cụ thiết kế", "Vì luật nằm trong Core, việc đổi thông điệp lỗi hay thêm bậc gợi ý "
         "không đụng gameplay, và test bắt được lỗi logic trước khi vào phòng."),
        ("Gợi ý là nội dung, không là bản vá", "Ba bậc gợi ý được viết như lời của hệ thống, giữ cảm giác tự giải "
         "thay vì phá câu đố."),
        ("Áp lực nên đến từ thông tin", "Đồng hồ dừng khi đọc và nhập; sức nặng nằm ở ba lượt — một tài nguyên "
         "người chơi hiểu và kiểm soát được."),
    ])

def chapter9():
    H1("9. Kết luận")
    P("THE LAST ROOM đã có một phòng chơi được trọn vẹn: mở đầu bằng câu hỏi “mã ở đâu”, khép lại bằng ánh sáng "
      "trong hành lang. Thiết kế của Màn 1 đạt ba trụ cột tự đặt ra — manh mối trong thế giới, phản hồi đa kênh, "
      "căng thẳng đoán trước — và được chứng minh bằng 25 test, sáu ảnh trạng thái và benchmark 60 FPS.")
    P("Giá trị lớn hơn của Phase 1 không nằm ở độ dài mà ở nền móng: luật chơi tách khỏi Unity, giao diện có token "
      "riêng, vòng chơi có test bọc ngoài. Nhờ đó, bốn màn của thiết kế tổng thể là việc mở rộng có kế hoạch chứ "
      "không phải viết lại: Màn 2 thêm kho đồ, Màn 3 thêm đối chiếu chéo, Màn 4 tổng hợp — tất cả vẫn dùng cùng "
      "một bộ cơ chế và ngôn ngữ hình ảnh đã được kiểm chứng.")
    P("Việc cần làm ngay trước buổi demo: playtest người thật để thay các con số mục tiêu bằng số đo, chạy lại bộ "
      "test sau thay đổi giao diện, và chụp bổ sung màn tạm dừng. Sau đó, blockout Màn 2 là bước tiếp theo.")
    CALLOUT("TRẠNG THÁI MỘT CÂU", [
        "Màn 1: hoàn thành, kiểm chứng bằng máy, chờ playtest người thật. Màn 2–4: thiết kế sẵn, chưa có mã nguồn. "
        "VR: ràng buộc đã xác định, chưa cài.",
    ])

def appendices():
    H1("Phụ lục A — Điều khiển")
    TBL(["Phím / thao tác", "Chức năng", "Ghi chú"], [
        ["W A S D", "Di chuyển", "Tương đối hướng nhìn"],
        ["Chuột", "Quay camera", "Độ nhạy 2,0, chưa chỉnh trong game"],
        ["SHIFT", "Chạy (5,0 m/s)", "Tuỳ chọn, không cần thiết lần đầu"],
        ["E", "Tương tác", "Đọc biên bản, mở bàn phím, thử cửa, cất giấy"],
        ["0–9", "Nhập số khi bàn phím mở", "Cả hàng số trên và bàn số bên phải"],
        ["BACKSPACE", "Xóa số vừa nhập", "Trong bàn phím mã"],
        ["ENTER", "Xác nhận mã", "Cả Enter chính và Enter bàn số"],
        ["H", "Gợi ý", "Bấm tiếp để qua bậc sau; ở bậc cuối để đóng"],
        ["R", "Chơi lại", "Ở màn kết và màn tạm dừng"],
        ["ESC", "Đóng bảng / tạm dừng", "Không thoát game trực tiếp"],
    ], [2200, 4200, 3200], caption="Toàn bộ điều khiển của Phase 1, lấy từ mã nguồn Input và các view.")

    H1("Phụ lục B — Tham số kỹ thuật tổng hợp")
    TBL(["Nhóm", "Tham số", "Giá trị"], [
        ["Không gian", "Phòng", "9,4 × 7,4 m, cao 3,2 m"],
        ["Không gian", "Hành lang", "1,9 × 3,4 m, trần 2,55 m"],
        ["Không gian", "Cửa", "Khung 1,2 × 2,2 m tại x = 2,20; mở 102° trong 1,1 giây"],
        ["Di chuyển", "Đi / chạy / trọng lực", "3,2 / 5,0 m/s / −18 m/s²"],
        ["Camera", "FOV / cao mắt / near clip", "68° / 1,62 m / 0,03 m"],
        ["Tương tác", "Tầm / dung sai gần / xa", "3,2 m / 0,1 m / 0,45 m"],
        ["Câu đố", "Mã / lượt / không gian mã", "4712 / 3 / 10⁴ (xác suất đoán trúng 0,03%)"],
        ["Gợi ý", "Mời tự động / bậc / giai đoạn", "40 giây / 3 bậc / 3 giai đoạn"],
        ["Âm thanh", "Nền / SFX / còi báo", "0,16 / một lần / 0,28, tất cả 2D"],
        ["Âm thanh", "Beep / lỗi / mở khóa", "900 Hz 0,06 giây / 220→140 Hz 0,32 giây / 620→1040 Hz 0,36 giây"],
        ["Ánh sáng", "Nhấp nháy thường", "2 nháy 0,04/0,06 giây mỗi 3–7 giây"],
        ["Ánh sáng", "Phong tỏa", "Đèn chính còn 12%; đèn đỏ sin 9 rad/s, cường độ 0,5–2,7"],
        ["UI", "Font", "Arial → Segoe UI → Tahoma (font động OS), fallback LegacyRuntime"],
        ["UI", "Thang cỡ chữ", "70 / 40 / 32 / 27 / 22 / 20 / 17 / 14 / 13 px"],
        ["UI", "Tương phản chữ thấp nhất", "4,6:1 (PaperMuted trên Paper) — đạt AA"],
        ["Build", "Kích thước / ngày", "90.318.262 byte / 30/11/2026"],
        ["Hiệu năng", "FPS trung bình / thấp nhất", "59,9–60,0 / 30,0→59,8 sau sửa assembly"],
        ["Test", "EditMode / PlayMode", "21 / 4 — đều đạt (30/11/2026)"],
    ], [1800, 3400, 4400], size=16, caption="Bảng tra nhanh mọi con số dùng trong tài liệu.")

    H1("Phụ lục C — Bản đồ mã nguồn")
    TBL(["Đường dẫn", "Trách nhiệm"], [
        ["Assets/_Project/Scripts/Core/GameRules.cs", "Luật authored: mã cửa, số lượt, thông số authored"],
        ["Assets/_Project/Scripts/Core/GameSession.cs", "Máy trạng thái phiên chơi, kết quả nhập mã, đồng hồ"],
        ["Assets/_Project/Scripts/Core/KeypadModel.cs", "Bộ đệm bốn chữ số, xóa, giới hạn"],
        ["Assets/_Project/Scripts/Core/HintBook.cs", "Ba giai đoạn × ba bậc gợi ý"],
        ["Assets/_Project/Scripts/World/GameManager.cs", "Điều phối tổng: dựng thế giới, phase, input, chuỗi trạng thái"],
        ["Assets/_Project/Scripts/World/RoomBuilder.cs", "Dựng phòng, nội thất, hành lang bằng code"],
        ["Assets/_Project/Scripts/World/RoomLights.cs", "Nhấp nháy, báo động, giảm sáng khi phong tỏa"],
        ["Assets/_Project/Scripts/World/AudioDirector.cs", "Tổng hợp toàn bộ âm thanh bằng code"],
        ["Assets/_Project/Scripts/World/DoorController.cs", "Mở cửa, đèn trạng thái"],
        ["Assets/_Project/Scripts/Player/PlayerController.cs", "Di chuyển, trọng lực, camera"],
        ["Assets/_Project/Scripts/Player/PlayerInteractor.cs", "Aim-assist chọn mục tiêu, đường nhìn"],
        ["Assets/_Project/Scripts/Player/PlayerArms.cs", "Animation tay với 0,55 giây"],
        ["Assets/_Project/Scripts/Interaction/", "InteractableBase, NoteInteractable, KeypadInteractable"],
        ["Assets/_Project/Scripts/UI/UiFactory.cs", "UiTheme (12 token) + widget dựng bằng code"],
        ["Assets/_Project/Scripts/UI/", "HudView, NoteView, KeypadView, HintView, PauseView, EndView, GameUi"],
        ["Assets/_Project/Tests/EditMode/", "GameSessionTests + KeypadModelTests (21 test)"],
        ["Assets/_Project/Tests/PlayMode/", "Bốn test vòng đời: boot, thắng, phong tỏa, chơi lại"],
        ["_verify/capture10/", "Sáu ảnh trạng thái 1600×900 dùng trong tài liệu"],
    ], [5200, 4400], size=16, caption="Mỗi file một dòng trách nhiệm, để tìm code nhanh khi đọc lại thiết kế.")

    H1("Phụ lục D — Tài liệu nội bộ tham chiếu")
    BUL([
        ("PLAN.md", "kế hoạch xây dựng theo phase, tiêu chí nghiệm thu từng phase."),
        ("Memory.md", "hồ sơ dự án: quyết định, kết quả test, benchmark, lịch sử sửa lỗi."),
        ("Instructions.md", "quy ước làm việc với mã nguồn và kiểm thử của dự án."),
        ("_verify/", "ảnh chụp từng vòng kiểm tra, log build, thư mục capture10 là bộ ảnh mới nhất."),
    ])
    P("Tài liệu phân tích này tổng hợp từ các nguồn trên tại thời điểm 01/12/2026. Khi mã nguồn thay đổi, "
      "các bảng tham số ở Phụ lục B và hình minh họa cần được cập nhật cùng lúc để tài liệu không lệch thực tế.")

# ================================================================ ĐÓNG GÓI
def build_document():
    cover()
    toc()
    chapter1()
    chapter2()
    chapter3()
    chapter4()
    chapter5()
    chapter6()
    chapter7()
    chapter8()
    chapter9()
    appendices()

def save():
    body = "".join(BODY)
    sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rId2"/>'
            '<w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" '
            'w:header="708" w:footer="708" w:gutter="0"/>'
            '<w:cols w:space="708"/><w:titlePg/><w:docGrid w:linePitch="360"/></w:sectPr>')
    document = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document '
                'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
                'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
                '<w:body>' + body + sect + '</w:body></w:document>')

    doc_rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>']
    for i, (rid, fname) in enumerate(IMAGES, 1):
        doc_rels.append('<Relationship Id="%s" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image%d.png"/>' % (rid, i))
    doc_rels.append('</Relationships>')

    root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Id="rIdDoc" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                 '<Relationship Id="rIdCore" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                 '<Relationship Id="rIdApp" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
                 '</Relationships>')

    ctypes = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/>'
              '<Default Extension="png" ContentType="image/png"/>'
              '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
              '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
              '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
              '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
              '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>']
    for i in range(1, len(IMAGES) + 1):
        pass  # png đã nằm ở Default
    ctypes.append('</Types>')

    now = "2026-12-01T09:00:00Z"
    core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<cp:coreProperties '
            'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" '
            'xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<dc:title>THE LAST ROOM — Phân tích thiết kế game và màn chơi</dc:title>'
            '<dc:subject>Đồ án phát triển game · Unity 6 · escape room</dc:subject>'
            '<dc:creator>Nhóm THE LAST ROOM</dc:creator>'
            '<cp:keywords>escape room, level design, Unity, phân tích thiết kế</cp:keywords>'
            '<dc:language>vi-VN</dc:language>'
            '<dcterms:created xsi:type="dcterms:W3CDTF">' + now + '</dcterms:created>'
            '<dcterms:modified xsi:type="dcterms:W3CDTF">' + now + '</dcterms:modified>'
            '</cp:coreProperties>')

    app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
           '<Application>docgen</Application><DocSecurity>0</DocSecurity>'
           '</Properties>')

    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", "".join(ctypes))
        z.writestr("_rels/.rels", root_rels)
        z.writestr("word/document.xml", document)
        z.writestr("word/styles.xml", STYLES)
        z.writestr("word/footer1.xml", FOOTER)
        z.writestr("word/_rels/document.xml.rels", "".join(doc_rels))
        z.writestr("docProps/core.xml", core)
        z.writestr("docProps/app.xml", app)
        for i, (rid, fname) in enumerate(IMAGES, 1):
            with open(os.path.join(IMG_DIR, fname), "rb") as f:
                z.writestr("word/media/image%d.png" % i, f.read())
    print("OK", OUT, os.path.getsize(OUT), "bytes,", len(IMAGES), "images")

if __name__ == "__main__":
    build_document()
    save()
