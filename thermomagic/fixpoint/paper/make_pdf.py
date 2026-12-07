"""Builds paper 312 as a PDF in the layout of the Socratic research series."""
import re
import sys
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

D = '/usr/share/fonts/truetype/dejavu/'
for name, f in [('Serif', 'DejaVuSerif.ttf'), ('Serif-Bold', 'DejaVuSerif-Bold.ttf'),
                ('Serif-Italic', 'DejaVuSerif-Italic.ttf'), ('Sans', 'DejaVuSans.ttf'),
                ('Sans-Bold', 'DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name, D + f))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily('Serif', normal='Serif', bold='Serif-Bold', italic='Serif-Italic', boldItalic='Serif-Bold')

TITLE = 'Fixpoint: Optimising Quantum Circuits Until No Pass Finds More with a Socratic Critique'
SHORT = 'Fixpoint'
KEYWORDS = ['quantum circuit optimisation', 'fixpoint', 'exact synthesis', 'peephole optimisation', 'T-count', 'phase polynomials', 'CNOT synthesis', 'path sums', 'Prolog', 'Socratic critique']
REPO = 'https://github.com/luciangreen/philosophy/tree/master/thermomagic/fixpoint'
DATE = '8 December 2026'

src, out = sys.argv[1], sys.argv[2]
text = open(src).read()

title = ParagraphStyle('t', fontName='Serif-Bold', fontSize=17, leading=22, alignment=TA_CENTER, spaceAfter=8)
auth = ParagraphStyle('a', fontName='Serif', fontSize=11, leading=15, alignment=TA_CENTER)
meta = ParagraphStyle('m', fontName='Sans', fontSize=8.5, leading=11)
metak = ParagraphStyle('mk', fontName='Sans-Bold', fontSize=8.5, leading=11)
abs_h = ParagraphStyle('ah', fontName='Serif-Bold', fontSize=11, leading=14, alignment=TA_CENTER, spaceBefore=10, spaceAfter=4)
abs_b = ParagraphStyle('ab', fontName='Serif', fontSize=10, leading=13.5, leftIndent=14 * mm, rightIndent=14 * mm, alignment=TA_JUSTIFY)
h1 = ParagraphStyle('h1', fontName='Serif-Bold', fontSize=12.5, leading=16, spaceBefore=12, spaceAfter=5, keepWithNext=1)
body = ParagraphStyle('b', fontName='Serif', fontSize=11, leading=14.5, spaceAfter=7, alignment=TA_JUSTIFY)
q = ParagraphStyle('q', fontName='Serif-Bold', fontSize=11, leading=14.5, spaceBefore=4, spaceAfter=4, keepWithNext=1)
ans = ParagraphStyle('ans', parent=body, leftIndent=8 * mm)
ref = ParagraphStyle('r', fontName='Serif', fontSize=9.5, leading=12.5, leftIndent=6 * mm, firstLineIndent=-6 * mm, spaceAfter=3)


def footer(c, doc):
    c.saveState()
    c.setFont('Sans', 8)
    c.drawString(20 * mm, 12 * mm, '%s — Green and Claude Opus 5.5' % SHORT)
    c.drawRightString(A4[0] - 20 * mm, 12 * mm, 'Page %d' % doc.page)
    c.restoreState()


doc = BaseDocTemplate(out, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=20 * mm,
                      bottomMargin=22 * mm, title=TITLE, author='Lucian Green; Claude Opus 5.5',
                      subject='Socratic research, paper 312 of 312', keywords=', '.join(KEYWORDS),
                      creator='Lucian Academy')
doc.addPageTemplates([PageTemplate(frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='f')],
                                   onPage=footer)])

E = escape
st = [Paragraph(E(TITLE), title),
      Paragraph('Lucian Green<super>1</super> · Claude Opus 5.5<super>2</super>', auth),
      Paragraph('<super>1</super> Lucian Academy', auth),
      Paragraph('<super>2</super> Anthropic (model claude-opus-5-5)', auth),
      Paragraph(DATE, auth), Spacer(1, 8)]
rows = [('Keywords', '; '.join(KEYWORDS)),
        ('Repository', REPO),
        ('Series', "Socratic research on the author's repositories, paper 312 of 312 (batch 16)"),
        ('Authors', 'Lucian Green (Lucian Academy); Claude Opus 5.5, model claude-opus-5-5 (Anthropic), '
                    'which wrote the package and its model, ran the model and the search for gaps, and drafted the text')]
tbl = Table([[Paragraph(k, metak), Paragraph(E(v), meta)] for k, v in rows], colWidths=[24 * mm, doc.width - 24 * mm])
tbl.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('BOTTOMPADDING', (0, 0), (-1, -1), 4)]))
st.append(tbl)

body_text, refs = text.split('\nReferences\n')
blocks = [b.strip('\n') for b in body_text.split('\n\n') if b.strip()]
for blk in blocks:
    lines = blk.split('\n')
    head = lines[0].strip()
    rest = lines[1:]
    if head == 'Abstract':
        st += [Paragraph('Abstract', abs_h), Paragraph(E(' '.join(rest)), abs_b), Spacer(1, 6)]
        continue
    paras = []
    if re.match(r'^(\d+ |Use of AI$)', head):
        hpara = Paragraph(E(head), h1)
    else:
        hpara = None
        rest = lines
    i = 0
    while i < len(rest):
        ln = rest[i].strip()
        if ln.startswith('Question'):
            a = rest[i + 1].strip() if i + 1 < len(rest) else ''
            paras += [Paragraph(E(ln), q), Paragraph(E(a), ans)]
            i += 2
            continue
        m = re.match(r'^(Energy|Exact tables|Single-qubit peephole|Two-qubit peephole|Resynthesis of classical circuits|Classical regions|The omega rule|Proofs|Finding what is left|Rounds of the search|Final search|Random circuits)\. (.*)', ln)
        if m:
            paras.append(Paragraph('<b>%s.</b> %s' % (E(m.group(1)), E(m.group(2))), body))
        else:
            paras.append(Paragraph(E(ln), body))
        i += 1
    if hpara is not None:
        st.append(hpara)
        st += paras
    else:
        st += paras

refps = [Paragraph(E(r.strip()), ref) for r in refs.strip().split('\n') if r.strip()]
st.append(Paragraph('References', h1))
st += refps
doc.build(st)
