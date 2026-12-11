# -*- coding: utf-8 -*-
"""A4 连续流版手册：视觉语言对齐独立评论文章，保留封面与四篇分组目录。"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from lxml import html
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, PageBreak, Table, TableStyle, KeepTogether,
                                NextPageTemplate, Flowable, HRFlowable,
                                Image as RLImage)
from reportlab.lib.utils import ImageReader
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics import renderPDF

for alias, file in [('Song', 'simsun.ttc'), ('Sans', 'Deng.ttf'), ('Bold', 'Dengb.ttf'),
                    ('Hei', 'simhei.ttf')]:
    pdfmetrics.registerFont(TTFont(alias, 'C:/Windows/Fonts/' + file))

SCUT_BLUE = '#014099'
INK = '#243246'
MUTED = '#53677f'
ACCENT = '#2463a5'
LINE = '#c9d8eb'
QUOTE_BG = '#eef4fb'
HEAD_BG = '#eaf1fa'
BAR = '#2874bb'

SRC = Path(__file__).resolve().parents[1]
(SRC / '.build').mkdir(exist_ok=True)
OUT = SRC / 'docs/handbook.pdf'

root = html.fromstring((SRC / 'docs/index.html').read_text(encoding='utf-8-sig'))
sections = root.xpath('//section')
nav = root.find('.//nav')

# ---------- 样式 ----------
preface_title = ParagraphStyle('pt', fontName='Hei', fontSize=19, leading=26,
                               textColor=HexColor(SCUT_BLUE), spaceAfter=10)
article_title = ParagraphStyle('at', fontName='Hei', fontSize=21, leading=30,
                               textColor=HexColor(SCUT_BLUE), spaceAfter=8)
article_meta = ParagraphStyle('am', fontName='Sans', fontSize=9.5, leading=14,
                              textColor=HexColor(MUTED), spaceAfter=6)
article_h2 = ParagraphStyle('ah', fontName='Bold', fontSize=13.5, leading=19,
                            textColor=HexColor(SCUT_BLUE), spaceBefore=15, spaceAfter=3, keepWithNext=1)
toc_title = ParagraphStyle('tt', fontName='Hei', fontSize=20, leading=28,
                           textColor=HexColor(SCUT_BLUE), spaceAfter=6)
sec_h2 = ParagraphStyle('h2', fontName='Hei', fontSize=18, leading=25,
                        textColor=HexColor(SCUT_BLUE), spaceBefore=20, spaceAfter=8,
                        keepWithNext=1)
contribute_title = ParagraphStyle('ct2', fontName='Hei', fontSize=20, leading=28,
                                  textColor=HexColor(SCUT_BLUE), spaceAfter=10)
part_eyebrow = ParagraphStyle('eb', fontName='Bold', fontSize=11.5, leading=16,
                              textColor=HexColor(ACCENT), spaceBefore=14, spaceAfter=2, keepWithNext=1)
h3 = ParagraphStyle('h3', fontName='Bold', fontSize=13.5, leading=19,
                    textColor=HexColor(SCUT_BLUE), spaceBefore=9, spaceAfter=3, keepWithNext=1)
body = ParagraphStyle('body', fontName='Song', fontSize=11.5, leading=19.5,
                      textColor=HexColor(INK), firstLineIndent=23, rightIndent=6, wordWrap='CJK', spaceAfter=5)
cite_style = ParagraphStyle('cite', fontName='Sans', fontSize=8.6, leading=13,
                            textColor=HexColor(SCUT_BLUE), spaceBefore=4, spaceAfter=6,
                            wordWrap='CJK')
res_style = ParagraphStyle('res', fontName='Sans', fontSize=9.5, leading=15,
                           textColor=HexColor(MUTED), spaceAfter=6)
quote_style = ParagraphStyle('q', fontName='Song', fontSize=11, leading=18,
                             textColor=HexColor(SCUT_BLUE), wordWrap='CJK')
qlist_item = ParagraphStyle('qi', fontName='Song', fontSize=10.5, leading=16,
                            textColor=HexColor(INK), leftIndent=24, firstLineIndent=-24,
                            spaceAfter=1.5, wordWrap='CJK')
qgroup = ParagraphStyle('qg', fontName='Bold', fontSize=12, leading=17,
                        textColor=HexColor(ACCENT), spaceBefore=9, spaceAfter=3,
                        keepWithNext=1)
toc_part = ParagraphStyle('tcp', fontName='Bold', fontSize=12.5, leading=17,
                          textColor=HexColor(SCUT_BLUE))
toc_question = ParagraphStyle('tcq', fontName='Sans', fontSize=9, leading=13,
                              textColor=HexColor(MUTED))
toc_item = ParagraphStyle('tci', fontName='Song', fontSize=10.3, leading=15,
                          textColor=HexColor(INK))
toc_num = ParagraphStyle('tcn', fontName='Sans', fontSize=10, leading=15,
                         textColor=HexColor(SCUT_BLUE))
toc_scope = ParagraphStyle('tcs', fontName='Bold', fontSize=10.5, leading=15,
                           textColor=HexColor(ACCENT))

# ---------- 目录页码回填 ----------
PAGE_HOLDER = {}


class TocPageNum(Flowable):
    def __init__(self, key):
        super().__init__()
        self.key = key
        self.width = 32
        self.height = 15

    def wrap(self, availWidth, availHeight):
        return (32, 15)

    def draw(self):
        page = PAGE_HOLDER.get(self.key)
        if page:
            self.canv.setFont('Sans', 10)
            self.canv.setFillColor(HexColor(SCUT_BLUE))
            self.canv.drawRightString(32, 2, str(page))


class SectionTitle(Paragraph):
    def __init__(self, text, anchor):
        self.anchor_id = anchor
        super().__init__('<a name="%s"/>' % anchor + text, sec_h2)


class HandbookDoc(BaseDocTemplate):
    def afterFlowable(self, flowable):
        anchor = getattr(flowable, 'anchor_id', None)
        if anchor:
            PAGE_HOLDER[anchor] = self.page


# ---------- 特殊元素 ----------
def quote_block(el):
    p = Paragraph(escape(el.text_content()), quote_style)
    t = Table([[p]], colWidths=[483])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), HexColor(QUOTE_BG)),
        ('LINEBEFORE', (0, 0), (0, -1), 2.2, HexColor(ACCENT)),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    return t


def ai_plans_table(el):
    rows = []
    head_tr = el.xpath('./thead/tr')
    for tr in el.xpath('./thead/tr|./tbody/tr'):
        cells = []
        is_head = tr in head_tr
        for cell in tr:
            text = '<br/>'.join(escape(t) for t in cell.itertext())
            if is_head:
                st = ParagraphStyle('th', parent=toc_num, fontName='Bold',
                                    fontSize=10.5, textColor=HexColor(SCUT_BLUE))
            elif cell.tag == 'th':
                st = ParagraphStyle('rh', parent=toc_num, fontName='Bold',
                                    fontSize=10.5, textColor=HexColor(INK))
            else:
                st = ParagraphStyle('td', parent=toc_num, fontName='Song',
                                    fontSize=10.2, leading=15.5, textColor=HexColor(INK))
            cells.append(Paragraph(text, st))
        rows.append(cells)
    t = Table(rows, colWidths=[78, 282, 123], hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor(HEAD_BG)),
        ('LINEBELOW', (0, 0), (-1, -1), 0.55, HexColor(LINE)),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 7),
    ]))
    return t


def enrollment_drawing(el):
    caption = el.findtext('figcaption')
    data = []
    for div in el.findall('div'):
        year = div.text.strip()
        i = div.find('i')
        m = re.search(r'width:([\d.]+)%', i.get('style', ''))
        pct = float(m.group(1)) / 100
        data.append((year, pct, i.tail.strip()))
    d = Drawing(440, 82)
    d.add(String(0, 70, escape(caption), fontName='Bold', fontSize=10.5, fillColor=HexColor(SCUT_BLUE)))
    maxbar = 300
    for idx, (year, pct, value) in enumerate(data):
        y = 40 - idx * 24
        barw = maxbar * pct
        d.add(String(2, y + 3, year, fontName='Sans', fontSize=10, fillColor=HexColor(INK)))
        d.add(Rect(42, y, barw, 13, fillColor=HexColor(BAR), strokeColor=HexColor(BAR)))
        d.add(String(42 + barw + 6, y + 3, value, fontName='Sans', fontSize=10,
                     fillColor=HexColor(INK)))
    return d


def citations_para(el):
    parts = []
    for a in el.findall('a'):
        parts.append('<a href="%s"><font color="%s">%s</font></a>'
                     % (a.get('href'), SCUT_BLUE, escape(a.text_content())))
    return Paragraph('　'.join(parts), cite_style)


def append_citation(story, el):
    cite = citations_para(el)
    if story and isinstance(story[-1], Paragraph):
        story[-1].keepWithNext = 1
    story.append(cite)


def chart_figure(el):
    img_el = el.find('img')
    img_path = str(SRC / 'docs' / img_el.get('src'))
    iw, ih = ImageReader(img_path).getSize()
    target_w = 420
    target_h = target_w * ih / iw
    cap_style = ParagraphStyle('cap', fontName='Sans', fontSize=8.8, leading=12.5,
                               textColor=HexColor(MUTED), alignment=1,
                               spaceBefore=3, spaceAfter=6, wordWrap='CJK')
    items = [Spacer(1, 2), RLImage(img_path, width=target_w, height=target_h)]
    cap = el.findtext('figcaption')
    if cap:
        items.append(Paragraph(escape(cap), cap_style))
    return KeepTogether(items)


def section_rule():
    rule = HRFlowable(width='100%', thickness=0.6, color=HexColor(LINE),
                      spaceBefore=12, spaceAfter=2, lineCap='round')
    rule.keepWithNext = 1
    return rule


# ---------- 封面 / 页眉页脚 ----------
def cover_page(canv, doc):
    W, H = A4
    canv.setFillColor(HexColor('#014099'))
    canv.rect(0, 0, W, H, fill=1, stroke=0)
    canv.setFillColor(HexColor('#dceaff'))
    canv.setFont('Bold', 13)
    canv.drawString(56, H - 96, '华工说明书')
    canv.setFillColor(HexColor('#ffffff'))
    canv.setFont('Song', 34)
    canv.drawString(56, H - 200, '华南理工大学')
    canv.setFont('Bold', 50)
    canv.drawString(56, H - 278, '学生生存手册')
    canv.setFillColor(HexColor('#dceaff'))
    canv.setFont('Sans', 14)
    canv.drawString(56, H - 330, '一位团支书、学委的本科生活经验')
    # 装饰条纹
    canv.saveState()
    canv.setStrokeColor(HexColor('#75a8df'))
    canv.setLineWidth(0.7)
    for i in range(13):
        start = 56 + i * 11
        p = canv.beginPath()
        p.moveTo(start, 150)
        p.lineTo(start + 42, 150)
        for j in range(4):
            p.lineTo(start + 42 + j * 32, 172 + j * 22)
            p.lineTo(start + 74 + j * 32, 172 + j * 22)
        canv.drawPath(p)
    canv.restoreState()
    canv.setFillColor(HexColor('#dceaff'))
    canv.setFont('Sans', 11)
    canv.drawString(56, 60, '学生经验版')
    canv.drawRightString(W - 56, 60, '2026 年 12 月')


def content_page(canv, doc):
    W, H = A4
    canv.saveState()
    canv.setFillColor(HexColor(MUTED))
    canv.setFont('Sans', 8.6)
    canv.drawString(56, H - 38, '华南理工大学学生生存手册')
    canv.setStrokeColor(HexColor(LINE))
    canv.setLineWidth(0.55)
    canv.line(56, H - 46, W - 56, H - 46)
    canv.setFont('Sans', 9)
    canv.drawCentredString(W / 2, 26, '第 %d 页' % doc.page)
    canv.restoreState()


# ---------- 开篇评论文章 ----------
ARTICLE = []
for element in root.get_element_by_id('graduate-commentary'):
    kind = 'title' if element.tag == 'h2' else 'h2' if element.tag == 'h3' else 'meta' if element.get('class') == 'article-meta' else 'p'
    ARTICLE.append((kind, element.text_content()))


# ---------- 渲染前言类文章（三十问 / 高三）----------
def render_preface_article(art):
    story.append(Paragraph(escape(art.findtext('h2')), preface_title))
    qn = 0
    for el in art:
        if el.tag == 'h2':
            continue
        if el.tag == 'h3':
            story.append(Paragraph(escape(el.text_content()), article_h2))
        elif el.tag == 'p':
            if el.get('class') == 'citations':
                append_citation(story, el)
            else:
                story.append(Paragraph(escape(el.text_content()), body))
        elif el.tag == 'div' and 'thirty-q' in el.get('class', ''):
            for sub in el:
                if sub.tag == 'h4':
                    story.append(Paragraph(escape(sub.text_content()), qgroup))
                elif sub.tag == 'ol':
                    for li in sub.findall('li'):
                        qn += 1
                        story.append(Paragraph('%d.　%s' % (qn, escape(li.text_content())), qlist_item))
        elif el.tag == 'ol':
            for li in el.findall('li'):
                qn += 1
                story.append(Paragraph('%d.　%s' % (qn, escape(li.text_content())), qlist_item))


# ---------- 组装 story ----------
story = [NextPageTemplate('content'), Spacer(1, 1), PageBreak()]

# 1. 本科生三十问（最前）
render_preface_article(root.get_element_by_id('thirty'))
story.append(PageBreak())

# 2. 前言：我以为大学也像高三
render_preface_article(root.get_element_by_id('preface'))
story.append(PageBreak())

# 3. 开篇评论：日本硕博扩招
for kind, text in ARTICLE:
    if kind == 'title':
        story.append(Paragraph(text, article_title))
    elif kind == 'meta':
        story.append(Paragraph(text, article_meta))
        story.append(Spacer(1, 6))
    elif kind == 'h2':
        story.append(Paragraph(text, article_h2))
    else:
        story.append(Paragraph(text, body))
story.append(PageBreak())

# 目录
motto = nav.find('.//a[@class="motto-source"]')
story.append(Paragraph('目录', toc_title))
story.append(Paragraph(escape(motto.text_content()), res_style))
toc_rows = []
for part in nav.xpath('.//div[@data-part]'):
    toc_rows.append([Paragraph(part.findtext('h3'), toc_part), ''])
    toc_rows.append([Paragraph(part.findtext('p'), toc_question), ''])
    for li in part.xpath('./ul/li'):
        a = li.find('a')
        anchor = a.get('href').lstrip('#')
        link = '<a href="#%s">%s</a>' % (anchor, escape(a.text_content()))
        toc_rows.append([Paragraph(link, toc_item), TocPageNum(anchor)])
    scope = part.find('.//div[@class="toc-scope"]')
    if scope is not None:
        toc_rows.append([Paragraph('机汽学院实例', toc_scope), ''])
        for li in scope.xpath('.//ul/li'):
            a = li.find('a')
            anchor = a.get('href').lstrip('#')
            link = '<a href="#%s">%s</a>' % (anchor, escape(a.text_content()))
            toc_rows.append([Paragraph(link, toc_item), TocPageNum(anchor)])
toc_table = Table(toc_rows, colWidths=[447, 36], hAlign='LEFT')
toc_table.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('TOPPADDING', (0, 0), (-1, -1), 3),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ('LEFTPADDING', (0, 0), (-1, -1), 2),
]))
story.append(toc_table)
story.append(PageBreak())

# 正文
last_part = None
for idx, sec in enumerate(sections):
    if sec.get('class') == 'contribute':
        story.append(PageBreak())
        story.append(Paragraph(escape(sec.findtext('h2')), contribute_title))
        for el in sec:
            if el.tag == 'h2':
                continue
            if el.tag == 'h3':
                story.append(Paragraph(escape(el.text_content()), h3))
            elif el.tag == 'p':
                story.append(Paragraph(escape(el.text_content()), body))
        continue
    if idx > 0:
        story.append(section_rule())
    part = sec.get('data-part')
    if part != last_part:
        small = sec.findtext('small')
        story.append(Paragraph(escape(small), part_eyebrow))
        last_part = part
    anchor = sec.get('id')
    story.append(SectionTitle(escape(sec.findtext('h2')), anchor))
    for el in sec:
        if el.tag in ('h2', 'small'):
            continue
        cls = el.get('class', '')
        if el.tag == 'h3':
            story.append(Paragraph(escape(el.text_content()), h3))
        elif el.tag == 'blockquote':
            story.append(quote_block(el))
        elif el.tag == 'table' and 'ai-plans' in cls:
            story.append(ai_plans_table(el))
        elif el.tag == 'figure' and 'enrollment' in cls:
            story.append(Spacer(1, 6))
            story.append(enrollment_drawing(el))
            story.append(Spacer(1, 6))
        elif el.tag == 'figure' and 'chart' in cls:
            story.append(chart_figure(el))
        elif el.tag == 'p' and 'citations' in cls:
            append_citation(story, el)
        elif el.tag == 'p' and 'resources' in cls:
            titles = el.text_content()
            story.append(Paragraph('资料导航收录' + escape(titles) + '。', res_style))
        elif el.tag == 'p':
            story.append(Paragraph(escape(el.text_content()), body))

# ---------- 文档 ----------
import copy


def make_doc(path):
    f = Frame(56, 46, A4[0] - 112, A4[1] - 104, id='f', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    d = HandbookDoc(str(path), pagesize=A4, leftMargin=56, rightMargin=56,
                    topMargin=58, bottomMargin=46, title='华南理工大学学生生存手册',
                    author='华工学生经验整理')
    d.addPageTemplates([
        PageTemplate(id='cover', frames=[f], onPage=cover_page),
        PageTemplate(id='content', frames=[f], onPage=content_page),
    ])
    return d


tmp_pdf = SRC / '.build/toc-pass.pdf'
make_doc(tmp_pdf).build(copy.deepcopy(story))      # 第一遍：填充页码
make_doc(OUT).build(copy.deepcopy(story))          # 第二遍：回填页码出成品
tmp_pdf.unlink(missing_ok=True)
import json
(SRC / '.build/section-pages.json').write_text(json.dumps(PAGE_HOLDER, ensure_ascii=False, indent=2), encoding='utf-8')
print('written:', OUT.name, OUT.stat().st_size)
