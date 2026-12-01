# -*- coding: utf-8 -*-
"""Sinh báo cáo đồ án game THE LAST ROOM (.docx) bám theo cấu trúc báo cáo mẫu.

Chỉ dùng thư viện chuẩn của Python (zipfile + WordprocessingML).
"""
import os
import re
import struct
import zipfile
import datetime
from xml.sax.saxutils import escape as _escape

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
IMG_DIR = os.path.join(ROOT, "_verify", "capture10")
OUT = os.path.join(ROOT, "BaoCaoDoAn_Game_TheLastRoom.docx")

PAGE_W, PAGE_H = 11906, 16838          # A4
MARGIN_L, MARGIN_R = 1701, 1134        # 3 cm / 2 cm
CONTENT_W = PAGE_W - MARGIN_L - MARGIN_R   # 9071 twips

FONT = "Times New Roman"
MONO = "Times New Roman"
ACCENT = "1F497D"
COVER_LOGO_PATH = os.path.join(ROOT, "_verify", "docgen", "ref_assets", "cover_logo.png")

BODY = []
IMAGES = []
_img_id = [0]
TBL_N = [0]


def esc(s):
    return _escape(s)


def run(text, bold=False, italic=False, size=None, color=None, font=None,
        underline=False, caps=False, spacing=None, vertical=None):
    rpr = []
    if font:
        rpr.append('<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s" w:eastAsia="%s"/>'
                   % (font, font, font, font))
    if bold:
        rpr.append("<w:b/><w:bCs/>")
    if italic:
        rpr.append("<w:i/><w:iCs/>")
    if caps:
        rpr.append('<w:caps w:val="true"/>')
    if color:
        rpr.append('<w:color w:val="%s"/>' % color)
    if spacing:
        rpr.append('<w:spacing w:val="%d"/>' % spacing)
    if size:
        rpr.append('<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (size, size))
    if underline:
        rpr.append('<w:u w:val="single"/>')
    if vertical:
        rpr.append('<w:vertAlign w:val="%s"/>' % vertical)
    pr = "<w:rPr>%s</w:rPr>" % "".join(rpr) if rpr else ""
    return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (pr, esc(text))


def tab_run():
    return "<w:r><w:tab/></w:r>"


def rich(text, **kw):
    """Chia chuỗi theo **đậm** và trả về danh sách run."""
    out = []
    for part in re.split(r"(\*\*.+?\*\*)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            out.append(run(part[2:-2], bold=True, **kw))
        else:
            out.append(run(part, **kw))
    return out


def para(runs, style=None, align=None, before=None, after=None, line=None,
         ind_left=None, ind_right=None, ind_hang=None, ind_first=None,
         page_break=False, keep_next=False, keep_lines=False, tabs=None,
         borders=None, shd=None, outline=None, line_rule="auto"):
    if isinstance(runs, str):
        runs = rich(runs)
    pr = []
    if style:
        pr.append('<w:pStyle w:val="%s"/>' % style)
    if keep_next:
        pr.append("<w:keepNext/>")
    if keep_lines:
        pr.append("<w:keepLines/>")
    if page_break:
        pr.append("<w:pageBreakBefore/>")
    if borders:
        pr.append(borders)
    if shd:
        pr.append('<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % shd)
    if tabs:
        pr.append(tabs)
    sp = []
    if before is not None:
        sp.append('w:before="%d"' % before)
    if after is not None:
        sp.append('w:after="%d"' % after)
    if line is not None:
        sp.append('w:line="%d" w:lineRule="%s"' % (line, line_rule))
    if sp:
        pr.append("<w:spacing %s/>" % " ".join(sp))
    ind = []
    if ind_left is not None:
        ind.append('w:left="%d"' % ind_left)
    if ind_right is not None:
        ind.append('w:right="%d"' % ind_right)
    if ind_hang is not None:
        ind.append('w:hanging="%d"' % ind_hang)
    if ind_first is not None:
        ind.append('w:firstLine="%d"' % ind_first)
    if ind:
        pr.append("<w:ind %s/>" % " ".join(ind))
    if align:
        pr.append('<w:jc w:val="%s"/>' % align)
    if outline is not None:
        pr.append('<w:outlineLvl w:val="%d"/>' % outline)
    ppr = "<w:pPr>%s</w:pPr>" % "".join(pr) if pr else ""
    return "<w:p>%s%s</w:p>" % (ppr, "".join(runs))


def P(text="", **kw):
    BODY.append(para(text, **kw))


def H1(text, page_break=True):
    BODY.append(para([run(text, size=24, bold=True)], style="Heading1",
                     align="center", before=0, after=120, line=360,
                     page_break=page_break, keep_next=True, outline=0))


def H2(text):
    BODY.append(para([run(text, size=24, bold=True)], style="Heading2",
                     before=360, after=120, line=360, keep_next=True, outline=1))


def H3(text):
    BODY.append(para([run(text, size=24, bold=True)], style="Heading3",
                     before=280, after=80, line=360, keep_next=True, outline=2))


def SPACER(n=100):
    BODY.append(para([run("")], after=n, line=240))


def BUL(text, level=0):
    ind = 1140 + level * 454
    tabs = '<w:tabs><w:tab w:val="left" w:pos="%d"/></w:tabs>' % ind
    runs = [run("•"), tab_run()] + rich(text)
    BODY.append(para(runs, ind_left=ind, ind_hang=280, tabs=tabs,
                     after=80, line=360))


def NUM(text, n, level=0):
    ind = 1140 + level * 454
    tabs = '<w:tabs><w:tab w:val="left" w:pos="%d"/></w:tabs>' % ind
    runs = [run("%d." % n), tab_run()] + rich(text)
    BODY.append(para(runs, ind_left=ind, ind_hang=280, tabs=tabs,
                     after=80, line=360))


def CALLOUT(text):
    BODY.append(para(rich(text), ind_left=454, ind_right=454, after=160,
                     line=300, shd="F2F2F2", borders=(
                         '<w:pBdr><w:left w:val="single" w:sz="18" w:space="6" w:color="%s"/>'
                         '</w:pBdr>' % ACCENT)))


def caption(text):
    BODY.append(para([run(text, bold=True)], align="center",
                     before=80, after=240, line=360))


def TABLE_CAPTION(text):
    BODY.append(para([run(text, bold=True)], align="left",
                     before=200, after=80, line=360, keep_next=True))


def cell(text, width, bold=False, fill=None, align="left", size=24, span=None,
         valign="center"):
    tcpr = ['<w:tcW w:w="%d" w:type="dxa"/>' % width]
    if span:
        tcpr.append('<w:gridSpan w:val="%d"/>' % span)
    tcpr.append('<w:tcBorders>'
                '<w:top w:val="single" w:sz="6" w:space="0" w:color="808080"/>'
                '<w:left w:val="single" w:sz="6" w:space="0" w:color="808080"/>'
                '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="808080"/>'
                '<w:right w:val="single" w:sz="6" w:space="0" w:color="808080"/>'
                '</w:tcBorders>')
    if fill:
        tcpr.append('<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % fill)
    tcpr.append('<w:tcMar><w:top w:w="60" w:type="dxa"/><w:left w:w="90" w:type="dxa"/>'
                '<w:bottom w:w="60" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tcMar>')
    tcpr.append('<w:vAlign w:val="%s"/>' % valign)
    lines = text.split("\n")
    body = "".join(para(rich(t, size=size, bold=bold), after=120, line=360, align=align)
                   for t in lines)
    return "<w:tc><w:tcPr>%s</w:tcPr>%s</w:tc>" % ("".join(tcpr), body)


def TBL(header, rows, widths, title=None, size=24, center_cols=(), fill_header="E7ECF4",
        bold_first=False):
    assert abs(sum(widths) - CONTENT_W) < 40, "Độ rộng bảng phải bằng %d twips" % CONTENT_W
    if title:
        TABLE_CAPTION(title)
    tblpr = ('<w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/>'
             '<w:tblBorders>'
             '<w:top w:val="single" w:sz="6" w:space="0" w:color="808080"/>'
             '<w:left w:val="single" w:sz="6" w:space="0" w:color="808080"/>'
             '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="808080"/>'
             '<w:right w:val="single" w:sz="6" w:space="0" w:color="808080"/>'
             '<w:insideH w:val="single" w:sz="6" w:space="0" w:color="808080"/>'
             '<w:insideV w:val="single" w:sz="6" w:space="0" w:color="808080"/>'
             '</w:tblBorders><w:tblLayout w:type="fixed"/>'
             '<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="80" w:type="dxa"/>'
             '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
             '</w:tblPr>') % CONTENT_W
    grid = "<w:tblGrid>%s</w:tblGrid>" % "".join(
        '<w:gridCol w:w="%d"/>' % w for w in widths)
    head = "<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>%s</w:tr>" % "".join(
        cell(h, widths[i], bold=True, fill=fill_header, align="center", size=size)
        for i, h in enumerate(header))
    body = []
    for r in rows:
        tds = []
        for i, v in enumerate(r):
            al = "center" if i in center_cols else "left"
            tds.append(cell(v, widths[i],
                            bold=(bold_first and i == 0),
                            align=al, size=size))
        body.append("<w:tr><w:trPr><w:cantSplit/></w:trPr>%s</w:tr>" % "".join(tds))
    BODY.append("<w:tbl>%s%s%s%s</w:tbl>" % (tblpr, grid, head, "".join(body)))
    BODY.append(para([run("")], after=60, line=120))


def IMAGE(fname, width_in=6.2, before=120, after=40, line=240):
    _img_id[0] += 1
    n = _img_id[0]
    rid = "rIdImg%d" % n
    src = fname if os.path.isabs(fname) else os.path.join(IMG_DIR, fname)
    IMAGES.append((rid, "image%d.png" % n, src))
    with open(src, "rb") as f:
        data = f.read(33)
    w, h = struct.unpack(">II", data[16:24])
    cx = int(width_in * 914400)
    cy = int(cx * h / w)
    return ('<w:p><w:pPr><w:spacing w:before="%d" w:after="%d" w:line="%d" w:lineRule="auto"/>'
            '<w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
            '<wp:inline distT="0" distB="0" distL="0" distR="0">'
            '<wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            '<wp:docPr id="%d" name="Hinh %d"/><wp:cNvGraphicFramePr>'
            '<a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/>'
            '</wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:nvPicPr><pic:cNvPr id="%d" name="%s"/><pic:cNvPicPr/></pic:nvPicPr>'
            '<pic:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
            '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
            % (before, after, line, cx, cy, n, n, n,
               esc(os.path.basename(fname)), rid, cx, cy))


def FIGURE(fname, cap, width_in=6.2):
    BODY.append(IMAGE(fname, width_in))
    caption(cap)


def CODE(path, text, size=20):
    BODY.append(para([run(path, bold=True, size=22, font=MONO)],
                     before=80, after=40, line=240, keep_next=True))
    lines = text.replace("\t", "    ").rstrip("\n").split("\n")
    paras = "".join(para([run(ln if ln else " ", size=size, font=MONO)], after=0,
                         line=240, align="left") for ln in lines)
    tbl = ('<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/>'
           '<w:tblBorders>'
           '<w:top w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
           '<w:left w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
           '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
           '<w:right w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
           '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
           '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
           '</w:tblBorders><w:tblLayout w:type="fixed"/>'
           '<w:tblCellMar><w:top w:w="100" w:type="dxa"/><w:left w:w="140" w:type="dxa"/>'
           '<w:bottom w:w="100" w:type="dxa"/><w:right w:w="140" w:type="dxa"/></w:tblCellMar>'
           '</w:tblPr><w:tblGrid><w:gridCol w:w="%d"/></w:tblGrid>'
           '<w:tr><w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>'
           '<w:shd w:val="clear" w:color="auto" w:fill="F5F5F5"/></w:tcPr>%s</w:tc></w:tr></w:tbl>'
           % (CONTENT_W, CONTENT_W, CONTENT_W, paras))
    BODY.append(tbl)
    BODY.append(para([run("")], after=80, line=120))


def TOC():
    ppr = ('<w:pPr><w:spacing w:before="0" w:after="120" '
           'w:line="360" w:lineRule="auto"/></w:pPr>')
    BEGIN = '<w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
    INSTR = ('<w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>')
    SEP = '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
    PH = run('Mục lục chưa được cập nhật. Nhấn Ctrl+A rồi F9 (hoặc chuột phải → Update Field) để tạo mục lục.',
             italic=True, color="808080")
    END = '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
    BODY.append("<w:p>%s%s%s%s%s%s</w:p>" % (ppr, BEGIN, INSTR, SEP, PH, END))


# ---------------------------------------------------------------- styles
STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults><w:rPrDefault><w:rPr>
<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>
<w:sz w:val="24"/><w:szCs w:val="24"/><w:lang w:val="vi-VN" w:eastAsia="vi-VN" w:bidi="ar-SA"/>
</w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>
<w:spacing w:after="120" w:line="360" w:lineRule="auto"/>
</w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal">
<w:name w:val="Normal"/><w:qFormat/>
<w:pPr><w:spacing w:after="120" w:line="360" w:lineRule="auto"/></w:pPr>
<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>
<w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:styleId="Heading1">
<w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
<w:uiPriority w:val="9"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="0" w:after="120" w:line="360" w:lineRule="auto"/>
<w:jc w:val="center"/><w:outlineLvl w:val="0"/></w:pPr>
<w:rPr><w:b/><w:bCs/><w:color w:val="000000"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:styleId="Heading2">
<w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
<w:uiPriority w:val="9"/><w:unhideWhenUsed/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="360" w:after="120" w:line="360" w:lineRule="auto"/>
<w:jc w:val="left"/><w:outlineLvl w:val="1"/></w:pPr>
<w:rPr><w:b/><w:bCs/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:styleId="Heading3">
<w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
<w:uiPriority w:val="9"/><w:unhideWhenUsed/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="280" w:after="80" w:line="360" w:lineRule="auto"/>
<w:jc w:val="left"/><w:outlineLvl w:val="2"/></w:pPr>
<w:rPr><w:b/><w:bCs/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:styleId="Caption">
<w:name w:val="caption"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
<w:uiPriority w:val="35"/><w:unhideWhenUsed/><w:qFormat/>
<w:pPr><w:spacing w:before="80" w:after="240" w:line="360" w:lineRule="auto"/>
<w:jc w:val="center"/></w:pPr>
<w:rPr><w:b/><w:bCs/><w:color w:val="000000"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:styleId="TOC1">
<w:name w:val="toc 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
<w:uiPriority w:val="39"/><w:unhideWhenUsed/>
<w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9071"/></w:tabs>
<w:spacing w:before="120" w:after="0" w:line="360" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr>
<w:rPr><w:b/><w:bCs/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:styleId="TOC2">
<w:name w:val="toc 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
<w:uiPriority w:val="39"/><w:unhideWhenUsed/>
<w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9071"/></w:tabs>
<w:spacing w:before="0" w:after="0" w:line="360" w:lineRule="auto"/>
<w:ind w:left="360"/><w:jc w:val="left"/></w:pPr>
</w:style>
<w:style w:type="paragraph" w:styleId="TOC3">
<w:name w:val="toc 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
<w:uiPriority w:val="39"/><w:unhideWhenUsed/>
<w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9071"/></w:tabs>
<w:spacing w:before="0" w:after="0" w:line="360" w:lineRule="auto"/>
<w:ind w:left="720"/><w:jc w:val="left"/></w:pPr>
</w:style>
<w:style w:type="table" w:default="1" w:styleId="TableNormal">
<w:name w:val="Normal Table"/><w:uiPriority w:val="99"/><w:semiHidden/><w:unhideWhenUsed/>
<w:tblPr><w:tblInd w:w="0" w:type="dxa"/><w:tblCellMar>
<w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/>
<w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr>
</w:style>
</w:styles>'''

SETTINGS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:zoom w:percent="100"/>
<w:defaultTabStop w:val="708"/>
<w:updateFields w:val="true"/>
<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>
</w:settings>'''

FOOTER = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr>
<w:r><w:fldChar w:fldCharType="begin"/></w:r>
<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>
<w:r><w:fldChar w:fldCharType="separate"/></w:r>
<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="24"/></w:rPr><w:t>1</w:t></w:r>
<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>
</w:ftr>'''


def cover():
    def line(t, after):
        BODY.append(para([run(t, bold=True)], align="center",
                         before=0, after=after, line=360))
    line("TRƯỜNG ĐẠI HỌC KINH DOANH VÀ CÔNG NGHỆ HÀ NỘI", 120)
    line("KHOA CÔNG NGHỆ THÔNG TIN", 480)
    line("ĐỒ ÁN PHẦN MỀM GAME", 240)
    line("BÁO CÁO ĐỒ ÁN", 240)
    line("GAME THE LAST ROOM", 960)
    BODY.append(IMAGE(COVER_LOGO_PATH, width_in=3.45, before=0, after=960, line=360))
    for t in ("Sinh viên:  PHẠM VĂN CHINH",
              "Mã sinh viên:  2924117781",
              "Lớp:  TH 29.20"):
        BODY.append(para([run(t, bold=True)], align="left",
                         before=0, after=160, line=360, ind_left=3300))


def preface():
    H1("LỜI NÓI ĐẦU")
    P("Trong khoảng mười năm trở lại đây, game độc lập (indie game) đã trở thành một "
      "khu vực sôi động của ngành công nghiệp giải trí số. Nhờ các engine miễn phí và "
      "kho tài nguyên phong phú, một nhóm nhỏ — thậm chí một người — có thể hoàn thành "
      "một sản phẩm chơi được trong vài tuần. Trong số các thể loại phù hợp với quy mô "
      "đó, game giải đố thoát phòng (escape room) nổi bật vì không đòi hỏi đồ hoạ nặng, "
      "âm thanh phức tạp hay hệ thống chiến đấu, mà dồn trọng tâm vào thiết kế câu đố "
      "và luồng trải nghiệm.")
    P("Xuất phát từ nhận định trên, em chọn đề tài **“Xây dựng game giải đố thoát phòng "
      "THE LAST ROOM bằng Unity 6 và C#”**. Sản phẩm đưa người chơi vào vai một nhân viên "
      "trực ca bị khoá trong phòng làm việc của toà nhà đang phong toả. Người chơi phải "
      "đọc biên bản bàn giao, tìm ra mã cửa và rời khỏi phòng trước khi hệ thống an ninh "
      "khoá vĩnh viễn căn phòng sau ba lần nhập sai.")
    P("Về kỹ thuật, đồ án vận dụng lập trình hướng đối tượng trong C#, kiến trúc tách "
      "luật chơi khỏi phần hiển thị, máy trạng thái cho luồng chơi, ánh sáng và âm thanh "
      "thời gian thực, cùng bộ kiểm thử tự động của Unity Test Framework. Về thiết kế, "
      "đồ án tập trung vào một không gian nhỏ nhưng dày đặc manh mối, nhịp phản hồi ngắn "
      "và giao diện tối giản để người chơi không phải học cách dùng phần mềm trước khi chơi.")
    P("Báo cáo được chia làm ba chương. Chương 1 trình bày công nghệ sử dụng. Chương 2 "
      "phân tích thiết kế game, hệ thống và bốn màn chơi. Chương 3 giới thiệu những đoạn "
      "mã tiêu biểu và giao diện của chương trình. Phần kết luận tổng kết kết quả đạt "
      "được, hạn chế còn tồn tại và hướng phát triển tiếp theo.")
    P("Do thời gian và kinh nghiệm còn hạn chế, báo cáo khó tránh khỏi thiếu sót. Em mong "
      "nhận được góp ý của thầy cô để sản phẩm và báo cáo được hoàn thiện hơn.")
    P("Em xin chân thành cảm ơn thầy cô Khoa Công nghệ thông tin, Trường Đại học Kinh "
      "doanh và Công nghệ Hà Nội đã hướng dẫn và tạo điều kiện trong suốt quá trình "
      "thực hiện đồ án.", after=200)
    BODY.append(para([run("Sinh viên thực hiện", bold=True)], align="right", before=240, after=0))
    BODY.append(para([run("PHẠM VĂN CHINH", bold=True)], align="right", before=0, after=0))


# ---------------------------------------------------------------- chương 1
def chapter1():
    H1("CHƯƠNG 1. TỔNG QUAN VỀ CÔNG NGHỆ SỬ DỤNG")
    P("Chương này giới thiệu những công cụ và nền tảng được dùng để xây dựng game "
      "THE LAST ROOM: engine Unity 6, ngôn ngữ C#, các thành phần dựng cảnh — giao diện "
      "— âm thanh, và khái niệm game giải đố thoát phòng. Việc nắm rõ đặc điểm của từng "
      "công nghệ giúp giải thích các quyết định thiết kế ở Chương 2.")

    H2("1.1. Giới thiệu về Unity 6")
    P("Unity là engine phát triển game đa nền tảng do Unity Technologies phát hành. "
      "Phiên bản đầu tiên ra mắt năm 2005; đến nay Unity được dùng cho game, ứng dụng "
      "thực tế ảo, mô phỏng công nghiệp và cả phim hoạt hình thời gian thực. Điểm mạnh "
      "của Unity là quy trình làm việc trực quan, hệ sinh thái tài nguyên lớn và khả năng "
      "xuất bản sang Windows, macOS, Android, iOS, WebGL cùng nhiều nền tảng console.")
    P("Unity 6 là phiên bản lớn kế tiếp sau dòng 2022 LTS, chính thức phát hành cuối năm "
      "2024. Phiên bản này bổ sung quy trình kết xuất đồ hoạ hợp nhất, công cụ tối ưu cho "
      "thiết bị di động và nhiều cải tiến về thời gian biên dịch. Đồ án sử dụng bản "
      "**Unity 6000.0.85f2**, tuy nhiên chỉ khai thác những tính năng ổn định nhất để bản "
      "build chạy được trên máy cấu hình trung bình.")
    P("Về mặt kiến trúc, Unity tổ chức scene theo mô hình **GameObject – Component**. "
      "Mỗi GameObject là một thực thể trong scene; hành vi và hình thức được gắn thêm "
      "dưới dạng component như Transform, MeshRenderer, Collider, AudioSource hay script "
      "C# tự viết. Cách tiếp cận thành phần (composition) này cho phép tái sử dụng logic "
      "và tránh cây kế thừa sâu.")
    P("Vòng đời của một script gắn trên GameObject do Unity điều khiển qua các hàm "
      "**Awake**, **Start**, **Update**, **FixedUpdate**, **OnEnable**, **OnDisable** và "
      "**OnDestroy**. Trong đồ án, các thành phần nhạy cảm với vật lý như di chuyển của "
      "người chơi được đặt trong FixedUpdate để tốc độ không phụ thuộc khung hình, còn "
      "việc chọn vật thể tương tác và cập nhật giao diện được đặt trong Update.")
    P("Một quyết định quan trọng của đồ án là **dựng toàn bộ căn phòng bằng script** thay "
      "vì sắp đặt thủ công trong Editor. Lớp RoomBuilder tạo tường, sàn, trần, cửa, bàn, "
      "tủ, kệ và các nguồn sáng từ những hình khối cơ bản, nhờ đó scene có thể tái tạo "
      "chính xác sau khi mở lại dự án và dễ so sánh giữa các lần chạy thử.")
    TBL(["Hạng mục", "Giá trị trong đồ án"],
        [["Engine", "Unity 6000.0.85f2 (Unity 6)"],
         ["Quy trình kết xuất", "Built-in Render Pipeline"],
         ["Ngôn ngữ lập trình", "C# (biên dịch bằng Roslyn)"],
         ["Nền tảng phát hành", "Windows x86_64"],
         ["Độ phân giải tham chiếu", "1600 × 900 (tỉ lệ 16:9)"],
         ["Giao diện", "uGUI — Canvas, RectTransform, Text, Image"],
         ["Kiểm thử", "Unity Test Framework (NUnit): 21 EditMode, 4 PlayMode"],
         ["Quản lý mã nguồn", "Git"]],
        [2600, 6471],
        title="Bảng 1.1: Thông số môi trường phát triển của đồ án",
        bold_first=True)

    H2("1.2. Ngôn ngữ C# và các công cụ hỗ trợ")
    P("C# là ngôn ngữ lập trình hướng đối tượng do Anders Hejlsberg thiết kế cho nền tảng "
      ".NET, ra mắt năm 2000. C# có kiểu tĩnh, thu gom rác tự động, hỗ trợ giao diện, "
      "sự kiện, biểu thức lambda và lập trình bất đồng bộ. Trong Unity, C# là ngôn ngữ "
      "chính thức duy nhất cho script gameplay.")
    P("Đồ án khai thác những đặc điểm sau của C#:")
    BUL("**Tính đóng gói:** các lớp luật chơi chỉ công bố thuộc tính chỉ đọc và phương "
        "thức cần thiết, giữ trạng thái bên trong không bị sửa từ bên ngoài.")
    BUL("**Kiểu liệt kê (enum):** dùng cho trạng thái phiên chơi (Playing, Escaped, "
        "LockedDown) và kết quả nhập mã (Accepted, Wrong, Incomplete, LockedOut), giúp "
        "mã nguồn đọc như ngôn ngữ tự nhiên.")
    BUL("**Sự kiện (event) và delegate:** giao diện đăng ký nhận sự kiện bấm phím thay "
        "vì gọi trực tiếp lẫn nhau, nhờ đó lớp UI không phụ thuộc ngược vào GameManager.")
    BUL("**StringBuilder:** dùng cho bộ đệm số của bàn phím để tránh cấp phát chuỗi mới "
        "mỗi lần người chơi bấm phím.")
    BUL("**Thuộc tính biểu thức (expression-bodied property):** rút gọn các truy vấn "
        "trạng thái như CodeLength hay IsEmpty.")
    P("Bên cạnh ngôn ngữ, đồ án sử dụng các công cụ sau:")
    TBL(["Công cụ", "Vai trò trong đồ án"],
        [["Unity Editor", "Dựng scene, thiết lập ánh sáng, build bản chạy Windows"],
         ["Roslyn", "Biên dịch mã C# sang assembly cho Unity"],
         ["uGUI", "HUD, biên bản, bàn phím số, màn hình gợi ý và màn kết"],
         ["Built-in Render Pipeline", "Kết xuất ánh sáng thời gian thực và bóng đổ"],
         ["Unity Test Framework", "Chạy 21 test EditMode và 4 test PlayMode"],
         ["Git", "Theo dõi phiên bản mã nguồn và scene"]],
        [2800, 6271],
        title="Bảng 1.2: Công cụ hỗ trợ và vai trò",
        bold_first=True)
    P("Một đặc điểm đáng chú ý là đồ án **không dùng tài nguyên âm thanh bên ngoài**. "
      "Lớp AudioDirector sinh sóng âm bằng code qua AudioClip.Create rồi phát bằng "
      "AudioSource. Cách làm này giữ dự án nhẹ, tránh vấn đề bản quyền và bảo đảm mọi "
      "âm thanh đều là sản phẩm của chính đồ án.")

    H2("1.3. Ưu và nhược điểm của công nghệ sử dụng")
    P("Mỗi lựa chọn công nghệ đều có đánh đổi. Bảng dưới tổng hợp những ưu và nhược điểm "
      "đã quan sát được trong quá trình làm đồ án.")
    TBL(["Công nghệ", "Ưu điểm", "Nhược điểm"],
        [["Unity 6",
          "Đa nền tảng; cộng đồng lớn; tài liệu phong phú; có sẵn công cụ test; build "
          "Windows một cú bấm.",
          "Bản cài nặng; thời gian import và build lâu; bản build chứa nhiều thư viện "
          "thừa nên dung lượng lớn."],
         ["C#",
          "An toàn kiểu; cú pháp rõ ràng; hỗ trợ kiểm thử đơn vị; dễ đọc và bảo trì.",
          "Có thu gom rác nên không phù hợp tính toán hiệu năng cực cao; phụ thuộc "
          "phiên bản .NET mà Unity hỗ trợ."],
         ["Built-in RP",
          "Nhẹ, ổn định, đủ cho một phòng kín; ít cấu hình.",
          "Không có chiếu sáng toàn cục thời gian thực đẹp như URP/HDRP; giới hạn số "
          "đèn ảnh hưởng đồng thời."],
         ["Dựng cảnh bằng script",
          "Tái lập được; dễ so sánh; không phụ thuộc thao tác tay trong Editor.",
          "Khó tinh chỉnh chi tiết mỹ thuật; mọi thay đổi phải sửa mã và chạy lại."]],
        [1500, 3785, 3786],
        title="Bảng 1.3: Ưu, nhược điểm của các công nghệ được chọn",
        size=19)
    P("Từ bảng trên, có thể thấy Unity 6 và C# phù hợp với quy mô đồ án: đủ mạnh để làm "
      "một game 3D hoàn chỉnh, nhưng không đòi hỏi đội ngũ đông hay thời gian sản xuất "
      "dài. Nhược điểm lớn nhất — dung lượng bản build — có thể chấp nhận được với một "
      "sản phẩm học tập phát hành trên máy tính.")

    H2("1.4. Game giải đố thoát phòng là gì?")
    P("**Game giải đố thoát phòng** (escape room game) là thể loại mà người chơi bị đặt "
      "vào một không gian đóng — một căn phòng, một toà nhà hay một khu thí nghiệm — và "
      "phải tìm manh mối, giải câu đố, mở các ổ khoá để thoát ra. Trò chơi thường không "
      "có chiến đấu; thử thách đến từ quan sát, liên kết thông tin và quản lý nguồn lực "
      "(thời gian, số lượt thử).")
    P("Thể loại này có hai nhánh song song. Ngoài đời thực, phòng escape xuất hiện ở Nhật "
      "Bản từ khoảng năm 2007 và nhanh chóng lan sang châu Á, châu Âu. Trên máy tính, "
      "dòng game “point-and-click” như Crimson Room (2004) của Toshimitsu Takagi đặt nền "
      "móng cho phong cách click để khám phá căn phòng và ghép vật phẩm.")
    P("Đặc trưng thiết kế của thể loại gồm:")
    BUL("**Không gian nhỏ, mật độ cao:** mỗi mét vuông đều có thể chứa thông tin; người "
        "chơi học được bố cục phòng trong vài chục giây đầu.")
    BUL("**Manh mối phân tầng:** thông tin không đưa hết một lúc mà mở dần theo tiến độ, "
        "buộc người chơi quay lại vật thể cũ với hiểu biết mới.")
    BUL("**Phản hồi tức thời:** mỗi thao tác đúng hay sai đều có âm thanh, ánh sáng hoặc "
        "chuyển động xác nhận, để người chơi không phải đoán xem mình có làm đúng không.")
    BUL("**Áp lực có kiểm soát:** giới hạn thời gian hoặc số lần thử tạo căng thẳng nhưng "
        "không được biến thành hình phạt bất ngờ.")
    P("Vòng lặp chơi cơ bản của thể loại có thể mô tả ngắn gọn: **quan sát → thu thập "
      "manh mối → suy luận → thử nghiệm → nhận phản hồi → điều chỉnh**. Chính vì vòng lặp "
      "này ngắn và rõ, thể loại rất phù hợp để vừa làm đồ án học tập vừa kiểm thử tự động "
      "từng bước.")
    P("Với quy mô một người làm, escape room còn có lợi thế về tài nguyên: một căn phòng "
      "dựng từ hình khối cơ bản, vài vật thể tương tác và một bảng màu nhất quán là đủ để "
      "tạo trải nghiệm hoàn chỉnh. Đây là lý do thể loại này được chọn thay vì các thể "
      "loại cần nhiều hoạt ảnh, bản đồ lớn hay trí tuệ nhân tạo phức tạp.")


# ---------------------------------------------------------------- chương 2
def NODE(main, sub=None, fill="EAF1F7", width=5400, bold=True):
    runs = [run(main, size=20, bold=bold)]
    if sub:
        runs.append("<w:r><w:br/></w:r>")
        runs.append(run(sub, size=18, color="404040"))
    side = (CONTENT_W - width) // 2
    bd = ('<w:pBdr>'
          '<w:top w:val="single" w:sz="6" w:space="4" w:color="7F7F7F"/>'
          '<w:left w:val="single" w:sz="6" w:space="4" w:color="7F7F7F"/>'
          '<w:bottom w:val="single" w:sz="6" w:space="4" w:color="7F7F7F"/>'
          '<w:right w:val="single" w:sz="6" w:space="4" w:color="7F7F7F"/>'
          '</w:pBdr>')
    BODY.append(para(runs, align="center", ind_left=side, ind_right=side,
                     before=40, after=40, line=260, shd=fill, borders=bd))


def ARROW(label=""):
    txt = "▼" + (("  " + label) if label else "")
    BODY.append(para([run(txt, size=18, color="595959")], align="center",
                     before=0, after=0, line=200))


def floor_plan():
    W = [700, 2100, 3471, 2100, 700]
    WALL = "C9C9C9"
    FLOOR = "FFFFFF"
    FURN = "EDEDED"
    CORR = "DCE6F1"
    OUT = "C9C9C9"

    def row(cells, h):
        return ('<w:tr><w:trPr><w:cantSplit/><w:trHeight w:val="%d" w:hRule="atLeast"/></w:trPr>'
                '%s</w:tr>' % (h, "".join(cells)))

    t = []
    tblpr = ('<w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/>'
             '<w:tblBorders>'
             '<w:top w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
             '<w:left w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
             '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
             '<w:right w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
             '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
             '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
             '</w:tblBorders><w:tblLayout w:type="fixed"/></w:tblPr>') % CONTENT_W
    grid = "<w:tblGrid>%s</w:tblGrid>" % "".join('<w:gridCol w:w="%d"/>' % w for w in W)

    t.append(row([cell("", W[0], fill=OUT), cell("", W[1], fill=OUT),
                  cell("HÀNH LANG THOÁT HIỂM\n1,9 × 3,4 m · trần 2,55 m · biển “LỐI RA” ở cuối",
                       W[2], fill=CORR, align="center", bold=True),
                  cell("", W[3], fill=OUT), cell("", W[4], fill=OUT)], 900))
    t.append(row([cell("", W[0], fill=OUT),
                  cell("TƯỜNG BẮC", W[1] + W[2] + W[3], fill=WALL, align="center",
                       bold=True, span=3),
                  cell("", W[4], fill=OUT)], 380))
    t.append(row([cell("", W[0], fill=OUT),
                  cell("TƯỜNG TÂY", W[1], fill=WALL, align="center", bold=True),
                  cell("CỬA PHÒNG 01\nx = 2,20 · z = 3,70 · cao 2,2 m · mở 102° trong 1,1 giây\n"
                       "BÀN PHÍM SỐ  x = 3,18 · y = 1,32 · z = 3,55",
                       W[2], fill=CORR, align="center", size=18),
                  cell("TƯỜNG ĐÔNG", W[3], fill=WALL, align="center", bold=True),
                  cell("", W[4], fill=OUT)], 760))
    t.append(row([cell("", W[0], fill=OUT),
                  cell("BÀN LÀM VIỆC\n2,0 × 0,8 m · mặt bàn 0,77 m\nBIÊN BẢN đặt tại z = −0,12\n"
                       "ĐÈN BÀN cao 1,14 m",
                       W[1], fill=FURN, align="center", size=18),
                  cell("SÀN PHÒNG 01\n9,4 × 7,4 m · cao 3,2 m\n\n"
                       "●  XUẤT PHÁT  (0; 0,02; −2,35)\nhướng nhìn về cửa bắc",
                       W[2], fill=FLOOR, align="center", size=18),
                  cell("KỆ HỒ SƠ  (4,33; −1,60)\nPOSTER     (4,575; 0,30)",
                       W[3], fill=FURN, align="center", size=18),
                  cell("", W[4], fill=OUT)], 1500))
    t.append(row([cell("", W[0], fill=OUT),
                  cell("TỦ HỒ SƠ\n(−2,80; −3,25)", W[1], fill=FURN, align="center", size=18),
                  cell("", W[2], fill=FLOOR),
                  cell("THÙNG HÀNG  (3,40; −2,90)\nCAMERA CCTV (4,35; 2,85)",
                       W[3], fill=FURN, align="center", size=18),
                  cell("", W[4], fill=OUT)], 900))
    t.append(row([cell("", W[0], fill=OUT),
                  cell("TƯỜNG NAM", W[1] + W[2] + W[3], fill=WALL, align="center",
                       bold=True, span=3),
                  cell("", W[4], fill=OUT)], 380))

    BODY.append("<w:tbl>%s%s%s</w:tbl>" % (tblpr, grid, "".join(t)))
    BODY.append(para([run("")], after=40, line=120))
    BODY.append(para([run("Ghi chú: sơ đồ vẽ theo tỉ lệ tương đối, đơn vị là mét; trục z hướng bắc "
                           "(về phía cửa), trục x hướng đông.", italic=True, size=20)],
                     align="center", after=160, line=240))


def chapter2():
    H1("CHƯƠNG 2. THIẾT KẾ GAME THE LAST ROOM")
    P("Chương này trình bày thiết kế của game: bối cảnh và mục tiêu chơi, các chức năng "
      "phía người chơi, kiến trúc hệ thống, luật chơi, và cuối cùng là thiết kế không gian "
      "cùng bốn màn chơi. Nội dung chương trả lời ba câu hỏi: người chơi làm gì, hệ thống "
      "phản ứng ra sao, và các màn chơi được tổ chức để giữ nhịp như thế nào.")

    H2("2.1. Giới thiệu game")
    P("**THE LAST ROOM** là game giải đố thoát phòng, góc nhìn thứ nhất, dành cho một "
      "người chơi và chạy ngoại tuyến trên Windows. Người chơi vào vai nhân viên trực ca "
      "đêm của một toà nhà hành chính. Một sự cố an ninh khiến toàn bộ khu vực bị phong "
      "toả; căn phòng trực ban số 01 bị khoá từ bên ngoài, hệ thống chỉ còn một bàn phím "
      "số gắn cạnh cửa phía bắc. Trên bàn làm việc có tờ biên bản bàn giao ca ghi lại mã "
      "mở cửa, nhưng tờ giấy đã ố vàng và bị đặt lẫn trong các vật dụng khác.")
    P("Mục tiêu của người chơi rất rõ: **đọc biên bản, tìm mã, mở cửa và đi tới cuối hành "
      "lang thoát hiểm**. Cửa mở chưa phải là kết thúc — người chơi còn phải bước qua "
      "ngưỡng cửa và đi vào vùng sáng có biển “LỐI RA” để hoàn tất. Điều kiện thua cũng "
      "được định nghĩa minh bạch: sau **ba lần nhập sai**, hệ thống an ninh phong toả "
      "vĩnh viễn căn phòng và màn chơi kết thúc ở trạng thái thất bại.")
    P("Một lượt chơi kéo dài khoảng 5 đến 8 phút. Con số này đến từ thiết kế có chủ đích: "
      "đủ ngắn để người chơi sẵn sàng chơi lại khi thất bại, đủ dài để việc tìm manh mối "
      "có ý nghĩa. Game không có chiến đấu, không có vật phẩm tiêu hao và không có yếu tố "
      "ngẫu nhiên trong lúc chơi — mọi kết quả đều đến từ thao tác của người chơi.")
    TBL(["Hạng mục", "Thông tin"],
        [["Tên game", "THE LAST ROOM"],
         ["Thể loại", "Giải đố thoát phòng (escape room), góc nhìn thứ nhất"],
         ["Số người chơi", "1"],
         ["Nền tảng", "Windows x86_64"],
         ["Engine và ngôn ngữ", "Unity 6000.0.85f2 · C#"],
         ["Thời lượng một lượt", "5 – 8 phút"],
         ["Chế độ", "Ngoại tuyến, không cần kết nối mạng"],
         ["Ngôn ngữ giao diện", "Tiếng Việt"],
         ["Thời điểm hoàn thiện bản build", "30/11/2026"]],
        [3000, 6071],
        title="Bảng 2.1: Thông tin dự án game THE LAST ROOM",
        bold_first=True)
    P("Ba nguyên tắc thiết kế được giữ xuyên suốt đồ án:")
    NUM("**Một phòng, một mục tiêu.** Mọi vật thể trong phòng đều phục vụ việc tìm mã "
        "hoặc tạo không khí; không có vật thể trang trí thuần tuý làm nhiễu thông tin.", 1)
    NUM("**Không có câu đố “đoán ý tác giả”.** Mọi manh mối cần thiết đều nằm trong phòng "
        "và có thể đọc lại; gợi ý trong game chỉ nhắc lại thông tin đã có, không đưa đáp án "
        "vô căn cứ.", 2)
    NUM("**Thất bại phải hiểu được.** Khi người chơi nhập sai, game nói rõ còn bao nhiêu "
        "lượt và vì sao lần nhập đó không được tính (nếu nhập thiếu số).", 3)

    H2("2.2. Phân tích chức năng phía người chơi")
    P("Toàn bộ chức năng của game nằm ở phía người chơi; không có máy chủ, không có tài "
      "khoản và không có dữ liệu gửi ra ngoài. Hệ thống được chia thành ba nhóm: nhóm "
      "điều khiển nhân vật, nhóm tương tác với thế giới và nhóm giao diện hỗ trợ.")
    P("**Nhóm điều khiển** gồm di chuyển, chạy nhanh và xoay nhìn. Nhân vật đi bộ với tốc "
      "độ 3,2 m/s và chạy 5,0 m/s khi giữ Shift; trọng lực đặt ở −18 m/s² để cảm giác rơi "
      "dứt khoát, không lơ lửng. Camera đặt ở độ cao mắt 1,62 m, góc nhìn 68° và khoảng cắt "
      "gần 0,03 m để người chơi có thể áp sát vật thể mà không bị cắt hình.")
    P("**Nhóm tương tác** xoay quanh một tâm ngắm ở giữa màn hình. Khi tâm ngắm trỏ vào "
      "vật thể trong tầm 3,2 m và không bị tường che, vật thể được làm nổi và một dòng "
      "nhắc hiện ở đáy màn hình. Người chơi nhấn E để kích hoạt. Điểm đáng chú ý là game "
      "**không dùng chuột trái để tương tác**; chuột chỉ dùng để xoay nhìn, còn mọi thao "
      "tác đều nằm trên bàn phím. Lựa chọn này giúp thao tác ổn định khi chơi trên máy "
      "tính xách tay không có chuột ngoài.")
    P("**Nhóm giao diện hỗ trợ** gồm HUD, biên bản, bàn phím số, màn hình gợi ý, menu tạm "
      "dừng và màn kết. Mỗi lớp phủ đều tạm dừng điều khiển nhân vật để người chơi không "
      "vừa đọc vừa đi lạc, và đều đóng được bằng Esc.")
    TBL(["STT", "Chức năng", "Mô tả", "Thành phần đảm nhận"],
        [["1", "Di chuyển", "WASD, giữ Shift để chạy; có trọng lực và va chạm tường",
          "PlayerController"],
         ["2", "Quan sát", "Chuột xoay camera, giới hạn góc nhìn dọc", "PlayerController"],
         ["3", "Tương tác", "Nhấn E khi tâm ngắm trỏ vào vật thể trong tầm",
          "PlayerInteractor"],
         ["4", "Đọc biên bản", "Mở lớp phủ hiển thị tờ giấy, Esc để đóng", "NoteView"],
         ["5", "Nhập mã", "Bốn chữ số, Enter xác nhận, Backspace xoá", "KeypadView, KeypadModel"],
         ["6", "Gợi ý", "Nhấn H, ba bậc cho mỗi giai đoạn", "HintView, HintBook"],
         ["7", "Tạm dừng", "Esc mở menu tiếp tục / thoát game", "PauseView"],
         ["8", "Chơi lại", "Nhấn R ở màn kết để đặt lại toàn bộ phiên", "GameManager"],
         ["9", "Thoát", "Thoát ứng dụng từ menu tạm dừng", "PauseView"]],
        [600, 1900, 4171, 2400],
        title="Bảng 2.2: Các chức năng phía người chơi",
        center_cols=(0,), size=19)
    TBL(["Phím", "Hành động"],
        [["W, A, S, D", "Di chuyển theo bốn hướng"],
         ["Shift (giữ)", "Chạy nhanh"],
         ["Chuột", "Xoay nhìn"],
         ["E", "Tương tác với vật thể đang được chọn"],
         ["0 – 9", "Nhập chữ số ở bàn phím cửa (dùng cả bàn số bên phải)"],
         ["Backspace", "Xoá chữ số vừa nhập"],
         ["Enter", "Xác nhận mã"],
         ["H", "Mở hoặc đóng màn hình gợi ý"],
         ["R", "Chơi lại từ màn kết"],
         ["Esc", "Đóng lớp phủ / mở menu tạm dừng"]],
        [2600, 6471],
        title="Bảng 2.3: Sơ đồ điều khiển",
        bold_first=True)

    H2("2.3. Thiết kế hệ thống game")
    H3("2.3.1. Kiến trúc phân lớp")
    P("Mã nguồn được chia thành năm thư mục theo trách nhiệm. Nguyên tắc quan trọng nhất "
      "là **lớp Core không tham chiếu UnityEngine**: toàn bộ luật chơi nằm trong các lớp "
      "C# thuần, nhờ đó có thể kiểm thử bằng NUnit mà không cần mở scene hay chạy game.")
    TBL(["Lớp (thư mục)", "Trách nhiệm", "Phụ thuộc"],
        [["Core", "Luật chơi, trạng thái phiên, bộ đệm bàn phím, thang gợi ý",
          "Không phụ thuộc Unity"],
         ["World", "Điều phối màn chơi, dựng cảnh, ánh sáng, âm thanh, cửa",
          "Core, Player, Interaction, UI"],
         ["Player", "Đọc bàn phím, di chuyển, chọn vật thể tương tác", "UnityEngine, Interaction"],
         ["Interaction", "Lớp cơ sở và các vật thể tương tác cụ thể", "UnityEngine"],
         ["UI", "HUD, biên bản, bàn phím, gợi ý, tạm dừng, màn kết", "Core, UnityEngine.UI"]],
        [1800, 4871, 2400],
        title="Bảng 2.4: Kiến trúc phân lớp của mã nguồn",
        bold_first=True)
    P("Cách chia này mang lại hai lợi ích. Thứ nhất, khi cần sửa luật — ví dụ đổi số lượt "
      "từ ba thành năm — chỉ phải sửa một hằng số trong GameRules mà không đụng tới giao "
      "diện. Thứ hai, các test EditMode chạy được trong vài giây vì không phải khởi tạo "
      "scene 3D.")
    H3("2.3.2. Máy trạng thái của màn chơi")
    P("GameManager giữ một biến trạng thái duy nhất và chỉ cho phép những chuyển đổi hợp "
      "lệ. Nhờ vậy, các tình huống như “bấm phím số khi đang đọc biên bản” hay “mở bàn "
      "phím lần hai khi cửa đã mở” đều bị chặn ngay từ đầu vào.")
    TBL(["Trạng thái", "Điều kiện vào", "Điều kiện ra"],
        [["Exploring", "Bắt đầu lượt chơi hoặc đóng mọi lớp phủ",
          "Tương tác với biên bản, bàn phím, hoặc nhấn Esc"],
         ["Note", "Nhấn E tại tờ biên bản",
          "Esc hoặc nút đóng → Exploring"],
         ["Keypad", "Nhấn E tại bàn phím khi cửa còn khoá",
          "Nhập đúng → mở cửa; sai ba lần → LockedDown; Esc → Exploring"],
         ["Escaped", "Chạm vùng thắng ở cuối hành lang sau khi cửa mở", "Chỉ chơi lại"],
         ["LockedDown", "Nhập sai lần thứ ba", "Chỉ chơi lại"],
         ["Paused", "Nhấn Esc khi đang Exploring", "Tiếp tục → Exploring; thoát → đóng game"]],
        [1700, 3500, 3871],
        title="Bảng 2.5: Các trạng thái và chuyển đổi của màn chơi",
        bold_first=True)
    H3("2.3.3. Luật chơi và cân bằng")
    P("Luật chơi được gói trong lớp GameSession và các hằng số của GameRules. Việc tách "
      "luật khỏi giao diện cho phép kiểm thử những tình huống khó tái hiện khi chơi tay, "
      "chẳng hạn nhập đủ ba lần sai liên tiếp hoặc nhập mã đúng sau khi đã dùng hết hai lượt.")
    TBL(["Tham số", "Giá trị", "Ghi chú"],
        [["Độ dài mã", "4 chữ số", "Bàn phím chỉ nhận chữ số 0–9"],
         ["Mã của màn 1", "4712", "In trên biên bản bàn giao ca"],
         ["Số lượt thử", "3", "Lượt dùng chung cho cả phiên chơi"],
         ["Không gian mã", "10 000 tổ hợp", "Từ 0000 đến 9999"],
         ["Xác suất đoán mò", "3 / 10 000 = 0,03%", "Nếu người chơi nhập ngẫu nhiên ba lần"],
         ["Nhập thiếu số", "Không trừ lượt", "Chỉ hiện thông báo “Nhập đủ bốn chữ số.”"],
         ["Tự mời gợi ý", "Sau 40 giây", "Chỉ nhắc, không tự mở bảng gợi ý"]],
        [2600, 2671, 3800],
        title="Bảng 2.6: Tham số luật chơi",
        bold_first=True)
    P("Con số 0,03% cho thấy người chơi gần như không thể qua màn bằng cách đoán mò; mọi "
      "lượt thắng đều phải dựa trên việc đọc biên bản. Đồng thời, việc **không trừ lượt "
      "khi nhập thiếu số** loại bỏ hình phạt vô lý — người chơi bấm nhầm ba số không bị "
      "coi là đã thử sai.")
    H3("2.3.4. Thiết kế phản hồi")
    P("Mỗi hành động quan trọng đều có ít nhất hai kênh phản hồi (hình ảnh và âm thanh) "
      "để người chơi không phải suy đoán. Bảng dưới liệt kê các cặp phản hồi chính.")
    TBL(["Sự kiện", "Phản hồi hình ảnh", "Phản hồi âm thanh"],
        [["Bấm phím số", "Ô số điền vào khung, viền sáng lên", "Tiếng bíp 900 Hz, 0,06 giây"],
         ["Nhập sai", "Dòng lỗi đỏ, số lượt giảm, các ô bị xoá", "Tiếng trầm 220 → 140 Hz, 0,32 giây"],
         ["Mở khoá", "Cửa xoay 102° trong 1,1 giây, HUD báo “Đã mở khóa”", "Chuông 620 → 1040 Hz, 0,36 giây"],
         ["Đọc biên bản", "Lớp phủ giấy ngà hiện lên", "Tiếng giấy 0,18 giây"],
         ["Phong toả", "Đèn chính còn 12%, đèn đỏ nhấp nháy", "Còi báo lặp, âm lượng 0,28"],
         ["Thắng", "Màn kết hiện thời gian và số lượt còn lại", "Chuông thắng"]],
        [1800, 4600, 2671],
        title="Bảng 2.7: Cặp phản hồi hình ảnh – âm thanh",
        bold_first=True, size=19)

    H2("2.4. Thiết kế màn chơi và lưu đồ xử lý")
    H3("2.4.1. Bố cục không gian Phòng 01")
    P("Phòng 01 có kích thước 9,4 × 7,4 m, trần cao 3,2 m. Phía bắc là cửa chính mở ra "
      "hành lang thoát hiểm dài 3,4 m, rộng 1,9 m. Cửa đặt tại x = 2,20 và z = 3,70, cao "
      "2,2 m, xoay 102° trong 1,1 giây. Bàn phím số gắn bên trái khung cửa tại "
      "x = 3,18; y = 1,32; z = 3,55.")
    P("Người chơi xuất phát ở (0; 0,02; −2,35), quay mặt về phía cửa bắc. Từ vị trí này, "
      "cả căn phòng nằm trong tầm nhìn: bàn làm việc ở góc tây, kệ hồ sơ và poster ở phía "
      "đông, tủ hồ sơ ở góc nam. Cách bố trí này để người chơi nhìn thấy mục tiêu cuối "
      "(cửa) ngay từ giây đầu, nhưng chưa biết cách mở.")
    floor_plan()
    caption("Hình 2.1: Sơ đồ mặt bằng Phòng 01 và hành lang thoát hiểm")
    TBL(["Hạng mục", "Giá trị"],
        [["Kích thước phòng", "9,4 × 7,4 m, cao 3,2 m"],
         ["Hành lang", "1,9 × 3,4 m, trần 2,55 m"],
         ["Cửa phía bắc", "x = 2,20; z = 3,70; cao 2,2 m; mở 102° trong 1,1 giây"],
         ["Bàn phím số", "x = 3,18; y = 1,32; z = 3,55"],
         ["Vị trí xuất phát", "(0; 0,02; −2,35), hướng về cửa bắc"],
         ["Bàn làm việc", "x = −3,98; z = −0,40; mặt bàn cao 0,77 m"],
         ["Biên bản", "Trên mặt bàn, z = −0,12"],
         ["Đèn bàn", "(−4,30; 0,55), cao 1,14 m"],
         ["Vật thể phụ", "Poster (4,575; 0,30); kệ (4,33; −1,60); tủ (−2,80; −3,25); "
                         "thùng (3,40; −2,90); CCTV (4,35; 2,85)"],
         ["Vùng thắng", "z = 6,25; kích thước 1,5 × 2 × 0,7 m"],
         ["Biển “LỐI RA”", "z = 6,84, cuối hành lang"]],
        [2600, 6471],
        title="Bảng 2.8: Thông số không gian của màn 1",
        bold_first=True)

    H3("2.4.2. Tổng quan bốn màn chơi")
    P("Game được thiết kế thành bốn màn nối tiếp, mỗi màn đưa vào một cơ chế mới nhưng "
      "không thay đổi bộ điều khiển. Ở thời điểm hiện tại, **chỉ màn 1 có trong bản build**; "
      "ba màn còn lại là thiết kế đề xuất, được ghi rõ trạng thái trong bảng để tránh nhầm "
      "lẫn với phần đã kiểm chứng.")
    TBL(["Màn", "Không gian", "Mục tiêu", "Cơ chế mới", "Trạng thái"],
        [["1", "Phòng trực ban", "Đọc biên bản, mở cửa bắc, thoát ra",
          "Tương tác + bàn phím số", "Đã có trong build"],
         ["2", "Phòng lưu trữ", "Khôi phục điện để mở thang máy",
          "Ba cầu chì, hộp điện, thứ tự thao tác", "Đề xuất"],
         ["3", "Hành lang giám sát", "Đi qua hành lang mà không bị camera phát hiện",
          "Camera quét, bóng tối, thời điểm di chuyển", "Đề xuất"],
         ["4", "Phòng điều khiển", "Mở cổng chính trong 180 giây",
          "Tổng hợp manh mối, đồng hồ đếm ngược", "Đề xuất"]],
        [650, 1900, 2750, 2100, 1671],
        title="Bảng 2.9: Tổng quan bốn màn chơi",
        center_cols=(0,), size=19)

    H3("2.4.3. Màn 1 — Phòng trực ban")
    P("Đây là màn mở đầu và cũng là màn duy nhất đã hoàn thiện. Màn chơi dạy người chơi "
      "ba thao tác cơ bản — đi lại, ngắm và nhấn E — rồi ngay lập tức áp dụng chúng vào "
      "một chuỗi tám bước có thưởng rõ ràng.")
    P("Chuỗi hành động lý tưởng của người chơi:")
    NUM("Đi về phía bàn làm việc ở góc tây, quan sát tờ giấy trên mặt bàn.", 1)
    NUM("Ngắm vào tờ biên bản và nhấn E để đọc.", 2)
    NUM("Đọc nội dung: mã mở cửa là **4712**, ghi kèm ghi chú “sai ba lần sẽ phong toả”.", 3)
    NUM("Đóng biên bản bằng Esc, đi về phía cửa bắc.", 4)
    NUM("Ngắm bàn phím số bên trái khung cửa, nhấn E để mở.", 5)
    NUM("Nhập lần lượt 4 – 7 – 1 – 2, quan sát bốn ô số đầy dần.", 6)
    NUM("Nhấn Enter; cửa xoay mở, đèn chuyển sang màu xanh, chuông mở khoá vang lên.", 7)
    NUM("Bước qua cửa, đi tới cuối hành lang và vào vùng sáng có biển “LỐI RA”.", 8)
    P("Nếu người chơi đi theo đường tối ưu, toàn bộ chuỗi mất khoảng 35 đến 60 giây; phần "
      "thời gian còn lại của lượt chơi dành cho việc khám phá và đọc các vật thể phụ. "
      "Những vật thể này không bắt buộc nhưng giúp thế giới có chiều sâu: poster treo "
      "tường, kệ hồ sơ, tủ tài liệu, thùng hàng và camera CCTV đều có mô tả riêng.")
    TBL(["Vật thể", "Vị trí", "Hành vi khi tương tác", "Vai trò"],
        [["Cửa phía bắc", "x = 2,20; z = 3,70", "Xoay mở khi mã đúng", "Lối thoát"],
         ["Bàn phím số", "x = 3,18; y = 1,32", "Mở lớp nhập mã", "Cơ chế khoá"],
         ["Biên bản", "Trên bàn, z = −0,12", "Mở lớp đọc giấy", "Manh mối chính"],
         ["Đèn bàn", "(−4,30; 0,55)", "Bật/tắt, nhấp nháy nhẹ", "Không khí"],
         ["Poster", "(4,575; 0,30)", "Hiện mô tả", "Trang trí có lời"],
         ["Kệ hồ sơ", "(4,33; −1,60)", "Hiện mô tả", "Trang trí có lời"],
         ["Tủ hồ sơ", "(−2,80; −3,25)", "Hiện mô tả", "Trang trí có lời"],
         ["Thùng hàng", "(3,40; −2,90)", "Hiện mô tả", "Trang trí có lời"],
         ["Camera CCTV", "(4,35; 2,85)", "Hiện mô tả", "Gợi không khí giám sát"],
         ["Biển “LỐI RA”", "z = 6,84", "Không tương tác", "Chỉ đường"],
         ["Vùng thắng", "z = 6,25", "Kích hoạt màn kết", "Điều kiện thắng"]],
        [2100, 2400, 2900, 1671],
        title="Bảng 2.10: Các vật thể trong màn 1",
        bold_first=True, size=19)

    H3("2.4.4. Màn 2 — Phòng lưu trữ (đề xuất)")
    P("Màn 2 mở rộng không gian sang phòng lưu trữ dưới tầng hầm. Cửa thang máy không mở "
      "vì mất điện; người chơi phải tìm ba cầu chì giấu ở ba vị trí khác nhau và lắp đúng "
      "thứ tự vào hộp điện. Cơ chế mới ở đây là **nhiều ổ khoá phụ thuộc nhau**: mỗi cầu "
      "chì chỉ có tác dụng khi cầu chì trước đã được lắp, nên người chơi buộc phải quay "
      "lại các ngăn kéo đã mở.")
    P("Manh mối chính là một phiếu xuất kho ghi thứ tự “AT–BF–CM”, tương ứng ba ngăn tủ. "
      "Nếu lắp sai thứ tự, cầu chì không cháy nhưng đèn báo nhấp nháy và người chơi phải "
      "tháo ra làm lại; màn chơi không phạt bằng lượt thử để giữ nhịp khám phá. Thời lượng "
      "mục tiêu 6 đến 9 phút, dài hơn màn 1 vì không gian rộng gấp đôi.")
    P("Về kỹ thuật, màn 2 dùng lại toàn bộ lớp tương tác hiện có; chỉ cần thêm một lớp "
      "trạng thái nhỏ theo dõi thứ tự cầu chì và một cờ “điện đã phục hồi” để mở khoá "
      "thang máy. Đây là lý do màn 2 được xếp ngay sau màn 1 trong lộ trình phát triển.")

    H3("2.4.5. Màn 3 — Hành lang giám sát (đề xuất)")
    P("Màn 3 bỏ không gian kín để chuyển sang hành lang dài có ba camera quét theo chu kỳ. "
      "Người chơi không có vũ khí và không thể phá camera; cách duy nhất là **di chuyển "
      "theo nhịp quét** và tận dụng các hốc tường để nấp. Cơ chế mới là yếu tố thời điểm: "
      "cùng một đoạn đường, đi sớm hai giây sẽ bị phát hiện, đi muộn hai giây sẽ an toàn.")
    P("Bị phát hiện một lần không kết thúc màn chơi ngay; đèn hành lang chuyển đỏ và người "
      "chơi bị đưa về đầu hành lang, đồng thời mất một lượt thử. Thiết kế này giữ áp lực "
      "nhưng tránh cảm giác bị trừng phạt quá nặng. Thời lượng mục tiêu 4 đến 6 phút.")

    H3("2.4.6. Màn 4 — Phòng điều khiển (đề xuất)")
    P("Màn cuối tập hợp ba loại câu đố đã học: đọc tài liệu, sắp thứ tự và canh thời điểm. "
      "Người chơi phải khởi động máy phát, nhập mã cổng và mở cổng chính trong **180 giây** "
      "kể từ lần tương tác đầu tiên. Đồng hồ đếm ngược chỉ hiện khi chuỗi thao tác bắt đầu, "
      "nhờ đó người chơi có thời gian chuẩn bị mà vẫn cảm nhận được sức ép ở đoạn kết.")
    P("Màn 4 cũng là nơi trả lời câu hỏi cốt truyện: ai đã phong toả toà nhà và vì sao "
      "nhân viên trực ca bị khoá lại. Kết thúc tốt và kết thúc thường được phân biệt bằng "
      "số lượt thử còn lại, tạo động lực chơi lại để giữ trọn ba lượt.")

    H3("2.4.7. Cân bằng độ khó")
    P("Bốn màn được thiết kế để tổng thời lượng một lượt chơi rơi vào khoảng 20 đến 30 "
      "phút, trong đó màn 1 đóng vai trò hướng dẫn. Bảng dưới tóm tắt các chỉ số cân bằng.")
    TBL(["Màn", "Thời gian mục tiêu", "Số bước chính", "Lượt thử", "Gợi ý", "Thất bại"],
        [["1", "5 – 8 phút", "8", "3", "9 bậc", "Sai ba lần"],
         ["2", "6 – 9 phút", "10", "Dùng chung", "9 bậc", "Không có, chỉ làm lại"],
         ["3", "4 – 6 phút", "6", "Dùng chung", "9 bậc", "Bị camera phát hiện"],
         ["4", "5 – 7 phút", "7", "Dùng chung", "9 bậc", "Hết 180 giây"]],
        [650, 2000, 1800, 1500, 1200, 1921],
        title="Bảng 2.11: Chỉ số cân bằng của bốn màn chơi",
        center_cols=(0, 3), size=19)
    P("Một nguyên tắc cân bằng được giữ ở cả bốn màn: **không có thất bại bất ngờ**. Mọi "
      "điều kiện thua đều được nói trước bằng lời thoại, biên bản hoặc chú thích trên "
      "giao diện. Người chơi thua vì đã biết mình đang mạo hiểm, không thua vì hệ thống "
      "giấu luật.")

    H3("2.4.8. Lưu đồ xử lý khi nhập mã")
    P("Lưu đồ dưới mô tả đường đi của một lần nhập mã, từ lúc mở bàn phím tới khi cửa mở "
      "hoặc căn phòng bị phong toả. Đây cũng chính là trình tự được kiểm thử trong các "
      "test PlayMode.")
    NODE("Mở bàn phím (E tại bàn phím)", "Chỉ khi cửa còn khoá và đang ở trạng thái Exploring")
    ARROW()
    NODE("Nhập chữ số 0 – 9 / Backspace", "Bộ đệm nhận tối đa 4 chữ số; phím thừa bị bỏ qua")
    ARROW()
    NODE("Đủ 4 chữ số?", "Không → thông báo “Nhập đủ bốn chữ số.”, không trừ lượt",
         fill="FFF2CC")
    ARROW("Có")
    NODE("So sánh với mã 4712 (Ordinal)")
    ARROW()
    NODE("Trùng mã?", "Có → mở cửa, phát chuông mở khoá · Không → trừ 1 lượt", fill="FFF2CC")
    ARROW()
    NODE("Còn lượt?", "Có → quay lại bước nhập · Không → phong toả, kết thúc thất bại",
         fill="FFF2CC")
    caption("Hình 2.2: Lưu đồ xử lý một lần nhập mã ở bàn phím cửa")

    H3("2.4.9. Lưu đồ thắng, thua và chơi lại")
    P("Trạng thái thắng không trùng với trạng thái mở cửa: người chơi phải thực sự bước "
      "vào vùng thắng ở cuối hành lang. Cách tách hai mốc này tạo ra khoảnh khắc “cửa mở” "
      "đáng nhớ, đồng thời buộc người chơi đi hết không gian đã dựng thay vì dừng lại "
      "ngay sau khi nhập đúng mã.")
    NODE("Đang chơi (Exploring)")
    ARROW()
    NODE("Cửa mở?", "Có → đi vào hành lang · Không → tiếp tục tìm manh mối", fill="FFF2CC")
    ARROW()
    NODE("Chạm vùng thắng z = 6,25", "Hiện màn kết: thời gian, số lượt còn lại")
    ARROW()
    NODE("Escaped", "Thắng — có thể nhấn R để chơi lại", fill="DFF0D8")
    BODY.append(para([run("Trong khi đó, nhánh thất bại:")], before=200, after=80))
    NODE("Nhập sai lần thứ ba", "GameManager gọi BeginLockdown, đèn chuyển đỏ, còi báo")
    ARROW()
    NODE("LockedDown", "Thua — nhấn R để đặt lại phiên chơi", fill="F8D7DA")
    caption("Hình 2.3: Lưu đồ thắng, thua và chơi lại")


# ---------------------------------------------------------------- chương 3
GAME_SESSION = '''public CodeResult SubmitCode(string input)
{
    if (State != SessionState.Playing)
    {
        return CodeResult.LockedOut;
    }

    if (DoorUnlocked)
    {
        return CodeResult.Accepted;
    }

    if (string.IsNullOrEmpty(input) || input.Length != code.Length)
    {
        return CodeResult.Incomplete;
    }

    if (string.Equals(input, code, StringComparison.Ordinal))
    {
        DoorUnlocked = true;
        return CodeResult.Accepted;
    }

    AttemptsRemaining--;
    if (AttemptsRemaining <= 0)
    {
        AttemptsRemaining = 0;
        State = SessionState.LockedDown;
        return CodeResult.LockedOut;
    }

    return CodeResult.Wrong;
}'''

KEYPAD = '''public sealed class KeypadModel
{
    private readonly StringBuilder buffer = new StringBuilder();

    public KeypadModel(int maxDigits)
    {
        if (maxDigits < 1)
        {
            throw new System.ArgumentOutOfRangeException(nameof(maxDigits));
        }

        MaxDigits = maxDigits;
    }

    public int MaxDigits { get; }
    public string Value => buffer.ToString();
    public bool IsFull => buffer.Length >= MaxDigits;
    public bool IsEmpty => buffer.Length == 0;

    public bool Append(char digit)
    {
        if (!char.IsDigit(digit) || IsFull)
        {
            return false;
        }

        buffer.Append(digit);
        return true;
    }

    public bool Append(int digit)
    {
        return digit >= 0 && digit <= 9 && Append((char)('0' + digit));
    }

    public bool Delete()
    {
        if (IsEmpty)
        {
            return false;
        }

        buffer.Length--;
        return true;
    }

    public void Clear()
    {
        buffer.Length = 0;
    }
}'''

INTERACTOR = '''public void Refresh(bool force = false)
{
    if (!force && Time.frameCount == refreshedFrame)
    {
        return;
    }

    refreshedFrame = Time.frameCount;
    Current = null;

    if (!isActiveAndEnabled || view == null)
    {
        return;
    }

    Vector3 origin = view.position;
    Vector3 forward = view.forward;

    float bestScore = float.MaxValue;
    InteractableBase best = null;
    Vector3 bestPoint = Vector3.zero;
    float bestDistance = 0f;

    if (Physics.Raycast(origin, forward, out RaycastHit centreHit, reach, mask,
            QueryTriggerInteraction.Ignore))
    {
        var direct = centreHit.collider.GetComponentInParent<InteractableBase>();
        if (direct != null && direct.IsAvailable)
        {
            best = direct;
            bestPoint = centreHit.point;
            bestDistance = centreHit.distance;
            bestScore = -1f;
        }
    }

    IReadOnlyList<InteractableBase> all = InteractableBase.All;
    for (int i = 0; i < all.Count; i++)
    {
        InteractableBase candidate = all[i];
        if (!candidate.IsAvailable)
        {
            continue;
        }

        Bounds bounds = candidate.FocusBounds;
        float along = Vector3.Dot(bounds.center - origin, forward);
        float extent = bounds.extents.magnitude;
        if (along < -extent || along > reach + extent)
        {
            continue;
        }

        Vector3 onRay = origin + forward * Mathf.Clamp(along, 0f, reach);
        Vector3 closest = bounds.ClosestPoint(onRay);
        float offset = Vector3.Distance(closest, onRay);
        float distance = Vector3.Distance(origin, closest);
        if (distance > reach)
        {
            continue;
        }

        float tolerance = Mathf.Lerp(nearForgiveness, farForgiveness, distance / reach);
        if (offset > tolerance)
        {
            continue;
        }

        if (!HasLineOfSight(origin, closest, candidate))
        {
            continue;
        }

        float score = offset / tolerance;
        if (score < bestScore)
        {
            bestScore = score;
            best = candidate;
            bestPoint = closest;
            bestDistance = distance;
        }
    }

    if (best == null)
    {
        return;
    }

    Current = best;
    FocusPoint = bestPoint;
    FocusDistance = bestDistance;
}'''

SUBMIT = '''public void SubmitCode()
{
    if (phase != Phase.Keypad)
    {
        return;
    }

    CodeResult result = Session.SubmitCode(keypad.Value);

    switch (result)
    {
        case CodeResult.Accepted:
            GrantAccess();
            break;

        case CodeResult.Wrong:
            keypad.Clear();
            ui.Keypad.SetEntry(string.Empty);
            ui.Keypad.SetAttempts(Session.AttemptsRemaining, Session.MaxAttempts);
            ui.Keypad.ShowError("Mã sai. Còn " + Session.AttemptsRemaining + "/" +
                                Session.MaxAttempts + " lượt thử.");
            ui.Hud.SetAttempts(Session.AttemptsRemaining, Session.MaxAttempts);
            sound.PlayError();
            break;

        case CodeResult.Incomplete:
            ui.Keypad.ShowError("Nhập đủ bốn chữ số.");
            break;

        case CodeResult.LockedOut:
            ui.Keypad.Hide();
            BeginLockdown("Ba lần nhập sai. Hệ thống an ninh đang phong tỏa căn phòng.");
            break;
    }
}'''

HINT = '''public static string Text(HintStage stage, int level)
{
    int step = Math.Max(1, Math.Min(MaxLevel, level));

    switch (stage)
    {
        case HintStage.FindMemo:
            return step == 1
                ? "Phòng trực nào cũng để lại giấy tờ. Nhìn quanh chỗ bàn làm việc ở góc tây."
                : step == 2
                    ? "Trên mặt bàn có một tờ biên bản đã ố vàng. Đi tới sát bàn và nhìn xuống."
                    : "Ngắm vào tờ giấy trên bàn rồi nhấn E để đọc. Mã cửa nằm trong đó.";

        case HintStage.EnterCode:
            return step == 1
                ? "Cửa thoát hiểm khoá bằng bàn phím số gắn trên tường phía bắc."
                : step == 2
                    ? "Bàn phím nằm bên trái khung cửa. Mã gồm bốn chữ số, đúng như biên bản ghi."
                    : "Nhập 4 7 1 2 rồi nhấn Enter. Sai ba lần, căn phòng sẽ bị phong toả.";

        default:
            return step == 1
                ? "Cửa đã mở. Hành lang thoát hiểm nằm ngay sau khung cửa."
                : step == 2
                    ? "Bước qua cửa phía bắc và đi thẳng tới cuối hành lang."
                    : "Đi vào vùng sáng có chữ "LỐI RA" ở cuối hành lang để kết thúc.";
    }
}'''


def chapter3():
    H1("CHƯƠNG 3. CHƯƠNG TRÌNH GAME")
    P("Chương này trình bày phần cài đặt: năm đoạn mã tiêu biểu đại diện cho luật chơi, "
      "bộ đệm bàn phím, chọn vật thể tương tác, điều phối màn chơi và gợi ý; sau đó là "
      "bảy ảnh chụp giao diện kèm mô tả thiết kế. Mã nguồn đầy đủ nằm trong thư mục "
      "Assets/_Project/Scripts của dự án.")

    H2("3.1. Một số đoạn code trong chương trình")
    H3("3.1.1. Lớp GameSession — luật chơi tách khỏi Unity")
    P("GameSession là trái tim của luật chơi. Lớp này không tham chiếu bất kỳ kiểu dữ liệu "
      "nào của UnityEngine, nên có thể khởi tạo và kiểm thử trong môi trường EditMode chỉ "
      "với vài dòng lệnh. Phương thức SubmitCode xử lý tuần tự bốn trường hợp: phiên đã "
      "kết thúc, cửa đã mở, dữ liệu nhập không hợp lệ và mã đúng hoặc sai.")
    CODE("GameSession.cs — Assets/_Project/Scripts/Core", GAME_SESSION)
    P("Điểm đáng chú ý là thứ tự kiểm tra. Nếu người chơi nhập thiếu số, hàm trả về "
      "CodeResult.Incomplete **trước khi** trừ lượt; nhờ vậy thao tác bấm nhầm không bị "
      "phạt. Khi số lượt về 0, trạng thái chuyển ngay sang LockedDown và mọi lần nhập sau "
      "đó đều trả về LockedOut, kể cả khi người chơi đã biết mã đúng.")

    H3("3.1.2. Lớp KeypadModel — bộ đệm bàn phím")
    P("Bàn phím số cần một bộ đệm nhỏ, giới hạn bốn ký tự và chỉ nhận chữ số. Thay vì lưu "
      "chuỗi và cộng chuỗi mỗi lần bấm, lớp dùng StringBuilder để tránh cấp phát bộ nhớ "
      "không cần thiết. Hai hàm Append có cùng tên nhưng nhận tham số khác kiểu, minh hoạ "
      "tính nạp chồng (overload) của C#.")
    CODE("KeypadModel.cs — Assets/_Project/Scripts/Core", KEYPAD)
    P("Lớp không có phương thức nào phụ thuộc giao diện. Nhờ đó, bộ đệm có thể được kiểm "
      "thử độc lập: nhập quá bốn số, xoá khi rỗng, xoá liên tiếp, hay nhập ký tự không "
      "phải chữ số đều có kết quả xác định trước.")

    H3("3.1.3. PlayerInteractor — chọn vật thể tương tác")
    P("Đây là đoạn mã quan trọng nhất về mặt trải nghiệm. Nếu chỉ dùng một tia raycast "
      "hẹp, người chơi sẽ phải ngắm chính xác từng pixel và cảm giác điều khiển trở nên "
      "nặng nề. Lớp PlayerInteractor vì vậy kết hợp hai bước: ưu tiên vật thể nằm đúng "
      "trên tia trực tiếp, sau đó xét các vật thể lân cận theo độ lệch so với tia.")
    CODE("PlayerInteractor.cs — Assets/_Project/Scripts/Player", INTERACTOR)
    P("Công thức cốt lõi là **score = offset / tolerance**, trong đó tolerance giảm dần "
      "theo khoảng cách: gần thì dễ chọn (0,1 m), xa thì chặt hơn (0,45 m). Vật thể trúng "
      "tia trực tiếp nhận điểm −1 nên luôn thắng. Cuối cùng, hàm HasLineOfSight loại bỏ "
      "những vật thể bị tường che, tránh trường hợp người chơi tương tác xuyên tường.")

    H3("3.1.4. GameManager.SubmitCode — nối luật chơi với giao diện")
    P("GameManager là lớp điều phối, giữ tham chiếu tới phiên chơi, giao diện và âm thanh. "
      "Phương thức SubmitCode dưới đây cho thấy cách lớp này dịch kết quả của luật chơi "
      "thành phản hồi cụ thể: cập nhật số lượt, hiện thông báo, phát âm thanh hoặc kích "
      "hoạt phong toả.")
    CODE("GameManager.cs — Assets/_Project/Scripts/World", SUBMIT)
    P("Cấu trúc switch tách bốn nhánh rõ ràng giúp việc bổ sung kết quả mới (ví dụ mã hết "
      "hạn theo thời gian) chỉ cần thêm một case, không phải sửa các nhánh còn lại. Đây là "
      "lợi ích trực tiếp của việc dùng enum thay vì chuỗi hoặc số nguyên trần.")

    H3("3.1.5. HintBook — thang gợi ý ba bậc")
    P("Gợi ý trong game không đưa đáp án ngay. Mỗi giai đoạn có ba bậc: bậc 1 định hướng "
      "khu vực, bậc 2 chỉ đúng vật thể, bậc 3 nói rõ thao tác cần làm. Người chơi tự quyết "
      "định dừng ở bậc nào, nhờ đó vẫn giữ được cảm giác tự giải câu đố.")
    CODE("HintBook.cs — Assets/_Project/Scripts/Core", HINT, size=16)
    P("Ba giai đoạn FindMemo, EnterCode và Exit tương ứng ba bước của màn 1. GameManager "
      "tự xác định giai đoạn dựa trên trạng thái vật thể, nên gợi ý luôn khớp với những gì "
      "người chơi đang nhìn thấy.")

    H2("3.2. Giao diện chương trình")
    P("Giao diện được dựng hoàn toàn bằng uGUI trong mã nguồn, không dùng prefab. Toàn bộ "
      "màu sắc tập trung trong lớp tĩnh UiTheme gồm mười bốn màu, còn cỡ chữ được đặt trực "
      "tiếp theo từng thành phần với thang bậc từ 13 đến 70 px. Nhờ vậy, việc đổi phong "
      "cách chỉ cần sửa một chỗ. Bảng dưới liệt kê các màu chính và tỉ lệ tương phản đã "
      "kiểm tra theo WCAG 2.2.")
    TBL(["Tên", "Mã màu", "Dùng cho", "Tương phản"],
        [["Bg", "#0B0F12", "Nền tối của toàn bộ giao diện", "—"],
         ["Surface", "#151C22", "Panel, thanh HUD", "14,73 : 1 với Text"],
         ["Text", "#E9EEF3", "Chữ chính", "16,48 : 1 với Bg"],
         ["Muted", "#93A1AE", "Chữ phụ, nhãn", "7,28 : 1 với Bg"],
         ["Accent", "#5BE0CF", "Nhấn, tiêu đề, viền sáng", "11,92 : 1 với Bg"],
         ["Danger", "#FF6B5E", "Lỗi, phong toả", "6,89 : 1 với Bg"],
         ["Paper", "#E9E2D0", "Nền tờ biên bản", "12,60 : 1 với chữ mực"],
         ["PaperStamp", "#A33B32", "Dấu đỏ trên biên bản", "5,03 : 1 với Paper"]],
        [1900, 1700, 3871, 1600],
        title="Bảng 3.1: Bảng màu và tỉ lệ tương phản của giao diện",
        bold_first=True, size=19)
    P("Tất cả cặp màu chữ trên nền đều đạt mức AA (tối thiểu 4,5 : 1). Đây là yêu cầu bắt "
      "buộc vì giao diện dùng nền tối, nếu chọn màu nhấn quá sáng hoặc chữ xám quá đậm thì "
      "người chơi sẽ khó đọc trong phòng thiếu sáng.")

    H3("3.2.1. HUD trong lúc chơi")
    FIGURE("01-room.png", "Hình 3.1: HUD khi người chơi ở giữa phòng — mục tiêu, số lượt và tâm ngắm")
    P("HUD giữ ba thông tin thiết yếu ở ba góc: mục tiêu hiện tại ở góc trên trái, số lượt "
      "thử ở góc trên phải và dòng nhắc tương tác ở đáy màn hình. Thanh nhấn phía trên cao "
      "4 px, chữ mục tiêu 27 px đậm, đồng hồ 17 px và nhãn lượt 13 px. Tâm ngắm chỉ là một "
      "chấm 6 px, đủ nhỏ để không che vật thể nhưng đủ rõ để định vị.")
    P("Khi người chơi ngắm vào vật thể tương tác, một panel rộng 640 × 60 px hiện ở đáy với "
      "phím E dạng ô vuông 36 × 36 px và mô tả 22 px. Panel này biến mất ngay khi rời tâm "
      "ngắm, không cần người chơi bấm gì.")

    H3("3.2.2. Lớp phủ đọc biên bản")
    FIGURE("02-note.png", "Hình 3.2: Lớp phủ biên bản bàn giao ca với mã cửa được đóng khung")
    P("Biên bản được trình bày như một tờ giấy ngà đặt trên nền tối, có lề, có dấu đỏ và "
      "dòng ký tên. Tiêu đề dùng cỡ 32 px, các ô số 40 px, phụ đề 17 px và phần chân 14 px. "
      "Mã 4712 được đặt trong một khung riêng để mắt người chơi bắt được ngay, nhưng vẫn "
      "nằm trong ngữ cảnh văn bản nên không mất tính khám phá.")

    H3("3.2.3. Bàn phím nhập mã")
    FIGURE("03-keypad.png", "Hình 3.3: Lớp phủ bàn phím số với bốn ô nhập và số lượt còn lại")
    P("Bàn phím gồm mười phím số, phím xoá và phím xác nhận. Bốn ô nhập phía trên thể hiện "
      "từng chữ số đã gõ, giúp người chơi phát hiện lỗi trước khi nhấn Enter. Số lượt còn "
      "lại vừa hiện bằng dòng chữ “Còn 3/3 lượt thử”, vừa hiện bằng ba pip nhỏ 28 × 8 px — "
      "cách hiển thị kép này giúp người chơi nhận ra mình đã mất lượt ngay cả khi không "
      "đọc kỹ dòng chữ.")

    H3("3.2.4. Màn hình gợi ý")
    FIGURE("08-hint.png", "Hình 3.4: Màn hình gợi ý ba bậc theo giai đoạn hiện tại")
    P("Màn hình gợi ý mở bằng phím H và không tạm dừng đồng hồ. Tiêu đề ghi rõ bước hiện "
      "tại (Tìm manh mối, Mở cửa phía bắc, Ra khỏi phòng) và ba nút tương ứng ba bậc. "
      "Người chơi có thể đóng lại bất cứ lúc nào mà không bị phạt.")

    H3("3.2.5. Khoảnh khắc cửa mở")
    FIGURE("04-door.png", "Hình 3.5: Cửa phía bắc mở ra hành lang thoát hiểm sau khi nhập đúng mã")
    P("Khi mã đúng, cửa xoay 102° trong 1,1 giây, chuông mở khoá vang lên và mục tiêu trên "
      "HUD đổi thành “BƯỚC QUA CỬA PHÍA BẮC”. Đây là phần thưởng thị giác lớn nhất của màn 1: "
      "từ hành lang tràn vào, tạo đường dẫn mắt thẳng tới lối ra. Hiệu ứng được giữ ngắn "
      "để người chơi vẫn kịp bước qua trước khi cảm giác hồi hộp tan đi.")

    H3("3.2.6. Màn kết khi thắng")
    FIGURE("05-win.png", "Hình 3.6: Màn kết hiển thị thời gian hoàn thành và số lượt còn lại")
    P("Màn kết dùng tiêu đề 70 px, phía dưới là thời gian hoàn thành và số lượt còn lại. "
      "Hai chỉ số này vừa là phần thưởng, vừa là lời mời chơi lại để cải thiện thành tích. "
      "Dòng “Nhấn R để chơi lại” đặt ở cuối, cỡ chữ nhỏ hơn, tránh tranh sự chú ý với "
      "kết quả chính.")

    H3("3.2.7. Trạng thái phong toả")
    FIGURE("06-lockdown.png", "Hình 3.7: Trạng thái phong toả sau ba lần nhập sai")
    P("Phong toả là trạng thái thất bại có chủ đích của game. Đèn chính giảm còn 12% công "
      "suất, đèn đỏ dao động theo hàm sin với tần số 9 rad/s và cường độ từ 0,5 đến 2,7. "
      "Còi báo phát lặp ở âm lượng 0,28. Màu đỏ, nhịp đèn và âm thanh cùng truyền đi một "
      "thông điệp: căn phòng đã bị khoá, người chơi chỉ còn cách chơi lại từ đầu.")


def conclusion():
    H1("KẾT LUẬN")
    H2("1. Kết luận chung")
    P("Đồ án đã hoàn thành một game giải đố thoát phòng chơi được từ đầu tới cuối trên "
      "Windows: người chơi di chuyển trong phòng 3D, đọc biên bản, nhập mã trên bàn phím "
      "số, mở cửa và đi tới lối ra. Game có đầy đủ bốn trạng thái kết thúc — đang chơi, "
      "thắng, thua và tạm dừng — cùng khả năng chơi lại ngay từ màn kết.")
    P("Về mặt kỹ thuật, đồ án đạt được ba mục tiêu đặt ra ban đầu. Thứ nhất, luật chơi được "
      "tách hoàn toàn khỏi Unity nên kiểm thử được tự động: **21 test EditMode và 4 test "
      "PlayMode đều đạt** ở lần chạy ngày 30/11/2026. Thứ hai, hiệu năng ổn định: đo trên "
      "bản build Windows ở độ phân giải 1600 × 900 trong 10 giây cho **60,0 FPS trung bình, "
      "thấp nhất 59,8 FPS** (lần đo ngày 01/12/2026). Thứ ba, bản build gọn và độc lập, "
      "dung lượng 90.318.262 byte, không cần cài thêm thư viện.")
    P("Về mặt thiết kế, sản phẩm giữ được vòng lặp cốt lõi của thể loại trong thời lượng "
      "ngắn: quan sát, đọc manh mối, thử mã và nhận phản hồi tức thời. Ba nguyên tắc — một "
      "phòng một mục tiêu, không có câu đố đoán ý, thất bại phải hiểu được — được thể hiện "
      "xuyên suốt trong luật chơi và giao diện.")
    H2("2. Bản thân")
    P("Quá trình làm đồ án giúp em hiểu rõ hơn khoảng cách giữa một đoạn code chạy được và "
      "một sản phẩm chơi được. Ba bài học lớn nhất:")
    NUM("**Tách trạng thái khỏi hiển thị.** Khi luật chơi nằm trong lớp C# thuần, việc "
        "kiểm thử trở nên nhanh và đáng tin; lỗi logic được phát hiện trước khi mở scene.", 1)
    NUM("**Thiết kế phản hồi quan trọng như thiết kế câu đố.** Một câu đố hay nhưng thiếu "
        "âm thanh và chuyển động xác nhận sẽ khiến người chơi nghĩ rằng game bị lỗi.", 2)
    NUM("**Đo lường thay vì cảm nhận.** Việc đo FPS và chạy test tự động giúp phát hiện "
        "vấn đề mà khi chơi tay khó thấy, đặc biệt là các trường hợp biên như nhập thiếu "
        "số hoặc chơi lại sau khi thua.", 3)
    P("Bên cạnh kiến thức chuyên môn, em cũng học được cách chia nhỏ công việc, đặt mốc "
      "kiểm tra và giữ cho phạm vi đồ án không phình ra ngoài khả năng hoàn thành.")
    H2("3. Hướng phát triển")
    P("Trong thời gian tới, sản phẩm có thể được mở rộng theo bốn hướng:")
    BUL("**Hoàn thiện ba màn còn lại.** Màn 2 (phòng lưu trữ), màn 3 (hành lang giám sát) "
        "và màn 4 (phòng điều khiển) đã có thiết kế chi tiết trong Chương 2 nhưng chưa "
        "được cài đặt. Việc dùng lại lớp tương tác hiện có giúp thời gian triển khai ngắn.")
    BUL("**Lưu tiến độ và thành tích.** Thêm lưu thời gian tốt nhất, số lượt còn lại và "
        "trạng thái đã hoàn thành từng màn, để người chơi có lý do quay lại.")
    BUL("**Mở rộng nền tảng.** Chuyển sang URP để có ánh sáng đẹp hơn, bổ sung điều khiển "
        "cảm ứng và build cho Android; đồng thời thêm đa ngôn ngữ Việt – Anh.")
    BUL("**Kiểm thử với người chơi thật.** Tổ chức vài buổi chơi thử để đo thời gian hoàn "
        "thành, tỉ lệ dùng gợi ý và điểm kẹt, từ đó cân chỉnh độ khó của từng màn.")
    P("Với những hướng trên, THE LAST ROOM có thể phát triển từ một đồ án học tập thành "
      "một sản phẩm nhỏ hoàn chỉnh, đủ để phát hành trên các nền tảng phân phối game độc "
      "lập.", after=200)


def references():
    H1("TÀI LIỆU THAM KHẢO")
    items = [
        "Unity Technologies, <i>Unity 6 Manual</i>, https://docs.unity3d.com/6000.0/Documentation/Manual/",
        "Microsoft, <i>C# documentation</i>, https://learn.microsoft.com/dotnet/csharp/",
        "Unity Technologies, <i>Unity Test Framework Manual</i>, "
        "https://docs.unity3d.com/Packages/com.unity.test-framework@1.4/manual/index.html",
        "Unity Technologies, <i>Lighting overview</i>, "
        "https://docs.unity3d.com/6000.0/Documentation/Manual/LightingOverview.html",
        "Robert Nystrom, <i>Game Programming Patterns</i>, Genever Benning, 2014. "
        "https://gameprogrammingpatterns.com/",
        "Jesse Schell, <i>The Art of Game Design: A Book of Lenses</i>, 3rd edition, CRC Press, 2019.",
        "W3C, <i>Web Content Accessibility Guidelines (WCAG) 2.2</i>, https://www.w3.org/TR/WCAG22/",
        "Microsoft, <i>.NET API browser</i>, https://learn.microsoft.com/dotnet/api/",
    ]
    for i, it in enumerate(items, 1):
        runs = [run("[%d]" % i), tab_run()]
        for part in re.split(r"(<i>.+?</i>)", it):
            if not part:
                continue
            if part.startswith("<i>"):
                runs.append(run(part[3:-4], italic=True))
            else:
                runs.append(run(part))
        BODY.append(para(runs, ind_left=567, ind_hang=567,
                         tabs='<w:tabs><w:tab w:val="left" w:pos="567"/></w:tabs>',
                         after=100, line=300, align="left"))


# ---------------------------------------------------------------- đóng gói
def save():
    body = "".join(BODY)
    sect = ('<w:sectPr>'
            '<w:footerReference w:type="default" r:id="rId3"/>'
            '<w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1701" '
            'w:header="720" w:footer="720" w:gutter="0"/>'
            '<w:pgNumType w:start="0"/>'
            '<w:cols w:space="720"/><w:titlePg/>'
            '<w:docGrid w:linePitch="360"/></w:sectPr>')
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
           'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
           'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
           'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
           'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           '<w:body>%s%s</w:body></w:document>' % (body, sect))

    rels = ['<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>',
            '<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>']
    for rid, target, _src in IMAGES:
        rels.append('<Relationship Id="%s" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/%s"/>'
                    % (rid, target))
    doc_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '%s</Relationships>' % "".join(rels))

    ctypes = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/>'
              '<Default Extension="png" ContentType="image/png"/>'
              '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
              '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
              '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
              '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
              '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
              '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
              '</Types>')

    root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                 '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                 '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
                 '</Relationships>')

    now = datetime.datetime(2026, 12, 1, 9, 0, 0)
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<dc:title>Báo cáo đồ án — Game THE LAST ROOM</dc:title>'
            '<dc:creator>Phạm Văn Chinh</dc:creator>'
            '<cp:lastModifiedBy>Phạm Văn Chinh</cp:lastModifiedBy>'
            '<dcterms:created xsi:type="dcterms:W3CDTF">%s</dcterms:created>'
            '<dcterms:modified xsi:type="dcterms:W3CDTF">%s</dcterms:modified>'
            '</cp:coreProperties>' % (stamp, stamp))

    app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
           'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
           '<Application>Microsoft Office Word</Application><DocSecurity>0</DocSecurity>'
           '<Pages>1</Pages><Words>0</Words><Characters>0</Characters>'
           '</Properties>')

    def add(z, name, data):
        info = zipfile.ZipInfo(name, date_time=(2026, 12, 1, 9, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data.encode("utf-8") if isinstance(data, str) else data)

    if os.path.exists(OUT):
        os.remove(OUT)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        add(z, "[Content_Types].xml", ctypes)
        add(z, "_rels/.rels", root_rels)
        add(z, "word/document.xml", doc)
        add(z, "word/_rels/document.xml.rels", doc_rels)
        add(z, "word/styles.xml", STYLES)
        add(z, "word/settings.xml", SETTINGS)
        add(z, "word/footer1.xml", FOOTER)
        add(z, "docProps/core.xml", core)
        add(z, "docProps/app.xml", app)
        for _rid, target, src in IMAGES:
            src_path = src if os.path.isabs(src) else os.path.join(IMG_DIR, src)
            with open(src_path, "rb") as f:
                add(z, "word/media/" + target, f.read())
    print("Đã ghi:", OUT)
    print("Số ảnh:", len(IMAGES), "| Kích thước:", os.path.getsize(OUT), "byte")


if __name__ == "__main__":
    cover()
    BODY.append(para([run("")], after=0, line=240, page_break=True))
    BODY.append(para([run("MỤC LỤC", bold=True)], align="center",
                     before=0, after=240, line=360))
    TOC()
    preface()
    chapter1()
    chapter2()
    chapter3()
    conclusion()
    references()
    save()
