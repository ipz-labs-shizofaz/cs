# Replaces the [ПЛЕЙСХОЛДЕР] paragraphs in the user's edited report with Eucalyptus screenshots.
# usage: python insert_screens.py <src.docx> <out.docx>
import os, shutil, sys, tempfile
import docx
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from lxml import etree
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
RES = os.path.join(ROOT, 'assets', 'results')
src, out = sys.argv[1], sys.argv[2]

# placeholder text fragment -> (folder, intro line)
MAP = [
    ('динамічний конвеєр, 4 шари', 'dynamic/4layers-4banks', 'Розклад і показники системи (динамічний конвеєр, 4 шари):'),
    ('динамічний конвеєр, 2 шари', 'dynamic/2layers-1bank', 'Розклад і показники системи (динамічний конвеєр, 2 шари):'),
    ('статичний конвеєр, 4 шари', 'static/4layers-4banks', 'Розклад і показники системи (статичний конвеєр, 4 шари, розподілена пам’ять):'),
    ('статичний конвеєр, 2 шари', 'static/2layers-1bank', 'Розклад і показники системи (статичний конвеєр, 2 шари):'),
]
SCALE = 0.0056  # inches per screenshot pixel, same for all timelines

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q = lambda t: '{%s}%s' % (W, t)

tmp = os.path.join(tempfile.mkdtemp(), 'src.docx')
shutil.copy(src, tmp)  # works even while the source is open in Word
d = docx.Document(tmp)
body = d.element.body


def rpr_xml():
    return ('<w:rPr xmlns:w="%s"><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
            'w:cs="Times New Roman"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>' % W)


def intro_par(text):
    return etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:keepNext/><w:tabs><w:tab w:val="left" w:pos="709"/></w:tabs>'
        f'<w:spacing w:before="120" w:after="120"/><w:jc w:val="both"/>{rpr_xml()}</w:pPr>'
        f'<w:r>{rpr_xml()}<w:tab/></w:r><w:r>{rpr_xml()}<w:t xml:space="preserve">{text}</w:t></w:r></w:p>')


def no_borders(tbl):
    tblPr = tbl._tbl.tblPr
    tblPr.append(etree.fromstring(
        f'<w:tblBorders xmlns:w="{W}"><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
        f'<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'))
    tblPr.append(etree.fromstring(f'<w:jc xmlns:w="{W}" w:val="center"/>'))


placeholders = [p for p in d.paragraphs if 'ПЛЕЙСХОЛДЕР' in p.text]
done = []
for p in placeholders:
    low = p.text.lower()
    match = next((m for m in MAP if m[0] in low), None)
    if not match:
        print('SKIP (no screenshots for):', p.text); continue
    _, folder, intro = match
    files = sorted(os.listdir(os.path.join(RES, folder)))
    paths = [os.path.join(RES, folder, f) for f in files]
    sizes = [Image.open(x).size for x in paths]
    metrics = [x for x, s in zip(paths, sizes) if s[1] < 200]       # «Показатели системы» window
    parts = [(x, s) for x, s in zip(paths, sizes) if s[1] >= 200]  # timeline pieces, in time order

    anchor = p._p
    anchor.addprevious(intro_par(intro))
    tbl = d.add_table(rows=1, cols=len(parts))
    no_borders(tbl)
    for cell, (x, (w, h)) in zip(tbl.rows[0].cells, parts):
        cell.width = Inches(w * SCALE + 0.1)
        cp = cell.paragraphs[0]; cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.paragraph_format.space_after = 0
        cp.add_run().add_picture(x, width=Inches(w * SCALE))
        cell._tc.tcPr.append(etree.fromstring(f'<w:vAlign xmlns:w="{W}" w:val="top"/>'))
    anchor.addprevious(tbl._tbl)
    for x in metrics:
        mp = d.add_paragraph(); mp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        mp.paragraph_format.space_before = Inches(0.08)
        mp.add_run().add_picture(x, width=Inches(2.6))
        anchor.addprevious(mp._p)
    anchor.getparent().remove(anchor)
    done.append(folder)

d.save(out)
print('inserted:', done)
print('saved', out)
