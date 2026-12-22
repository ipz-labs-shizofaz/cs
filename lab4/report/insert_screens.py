# Replaces the [ПЛЕЙСХОЛДЕР] paragraphs in the report with Eucalyptus screenshots from ../assets/results/<folder>.
# Images lower than 200 px are treated as the «Показатели системы» window, the rest as timeline pieces (in name order).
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
    ('dataflow, p = 2, 2 банки', 'df/p2-b2', 'Розклад і показники системи (Dataflow, P = 2, 2 банки):'),
    ('dataflow, p = 3, 3 банки', 'df/p3-b3', 'Розклад і показники системи (Dataflow, P = 3, 3 банки):'),
    ('dataflow, p = 3, 1 банк', 'df/p3-b1', 'Розклад і показники системи (Dataflow, P = 3, 1 банк):'),
    ('dataflow, p = 4, 4 банки', 'df/p4-b4', 'Розклад і показники системи (Dataflow, P = 4, 4 банки):'),
    ('vliw, p = 2, 2 банки', 'vliw/p2-b2', 'Розклад і показники системи (VLIW, P = 2, 2 банки):'),
    ('vliw, p = 2, 1 банк', 'vliw/p2-b1', 'Розклад і показники системи (VLIW, P = 2, 1 банк):'),
    ('vliw, p = 3, 3 банки', 'vliw/p3-b3', 'Розклад і показники системи (VLIW, P = 3, 3 банки):'),
    ('vliw, p = 4, 4 банки', 'vliw/p4-b4', 'Розклад і показники системи (VLIW, P = 4, 4 банки):'),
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
    files = sorted(x for x in os.listdir(os.path.join(RES, folder)) if x.lower().endswith('.png'))
    if not files:
        print('SKIP (folder is empty):', folder); continue
    paths = [os.path.join(RES, folder, f) for f in files]
    sizes = [Image.open(x).size for x in paths]
    metrics = [x for x, s in zip(paths, sizes) if s[1] < 200]       # «Показатели системы» window
    parts = [(x, s) for x, s in zip(paths, sizes) if s[1] >= 200]  # timeline pieces, in time order

    anchor = p._p
    anchor.addprevious(intro_par(intro))
    # timeline pieces and the metrics window side by side in one borderless row
    MW = 2.4  # metrics window width, inches
    tbl = d.add_table(rows=1, cols=len(parts) + len(metrics))
    no_borders(tbl)
    items = [(x, w * SCALE, 'top') for x, (w, h) in parts] + [(x, MW, 'center') for x in metrics]
    for cell, (x, width, valign) in zip(tbl.rows[0].cells, items):
        cell.width = Inches(width + 0.15)
        cp = cell.paragraphs[0]; cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.paragraph_format.space_after = 0
        cp.add_run().add_picture(x, width=Inches(width))
        cell._tc.tcPr.append(etree.fromstring(f'<w:vAlign xmlns:w="{W}" w:val="{valign}"/>'))
    anchor.addprevious(tbl._tbl)
    anchor.getparent().remove(anchor)
    done.append(folder)

d.save(out)
print('inserted:', done)
print('saved', out)
