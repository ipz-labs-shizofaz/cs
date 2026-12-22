# Builds lab4.docx from lab3.docx (title page + formatting reused).
# usage: python build_report.py   (run from any directory)
import copy, os, re
from xml.sax.saxutils import escape
import docx
from docx.shared import Cm
from lxml import etree

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'lab3.docx')
import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'lab4', 'lab4.docx')
GRAPH = os.path.join(ROOT, 'lab4', 'assets', 'lab4_1_transformed_graph.png')
EUGRAPH = os.path.join(ROOT, 'lab4', 'assets', 'lab4_2_eucalyptus_graph.png')

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
NS = f'xmlns:w="{W}" xmlns:m="{M}"'

d = docx.Document(SRC)
body = d.element.body
els = list(body.iterchildren())
sectPr = els[-1]
# keep title page (elements 0..33), drop the rest of lab3
for el in els[34:-1]:
    body.remove(el)
for p in d.paragraphs[:34]:
    if p.text.strip() == 'ЛАБОРАТОРНА РОБОТА №3':
        p.runs[-1].text = p.runs[-1].text.replace('3', '4')
d.core_properties.title = 'Лабораторна робота №4'


def put(xml):
    el = etree.fromstring(xml)
    body.insert(len(body) - 1, el)
    return el


# ---------- text runs ----------
def rpr(b=False, i=False, sz=24, hl=None):
    return ('<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
            + ('<w:b/><w:bCs/>' if b else '') + ('<w:i/><w:iCs/>' if i else '')
            + (f'<w:highlight w:val="{hl}"/>' if hl else '')
            + f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>')


class B(str): pass
class I(str): pass
class Mx(str): pass   # inline OMML (content of m:oMath)


def runs(parts, sz=24):
    out = []
    for p in parts:
        if isinstance(p, Mx):
            out.append(f'<m:oMath>{p}</m:oMath>')
        elif p == '\t':
            out.append(f'<w:r>{rpr(sz=sz)}<w:tab/></w:r>')
        else:
            out.append(f'<w:r>{rpr(b=isinstance(p, B), i=isinstance(p, I), sz=sz)}'
                       f'<w:t xml:space="preserve">{escape(str(p))}</w:t></w:r>')
    return ''.join(out)


def ppr(jc=None, before=None, after=None, keep=False, num=None, tabs=True, pagebreak=False):
    s = '<w:pPr>'
    if keep: s += '<w:keepNext/>'
    if pagebreak: s += '<w:pageBreakBefore/>'
    if num: s += f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num}"/></w:numPr>'
    if tabs and not num: s += '<w:tabs><w:tab w:val="left" w:pos="709"/></w:tabs>'
    if before is not None or after is not None:
        s += '<w:spacing' + (f' w:before="{before}"' if before is not None else '') + \
             (f' w:after="{after}"' if after is not None else '') + '/>'
    if jc: s += f'<w:jc w:val="{jc}"/>'
    s += rpr() + '</w:pPr>'
    return s


def P(*parts, indent=True, jc='both', **kw):
    if indent: parts = ('\t',) + parts
    return put(f'<w:p {NS}>{ppr(jc=jc, **kw)}{runs(parts)}</w:p>')


def H(text, pagebreak=False):
    return put(f'<w:p {NS}>{ppr(keep=True, before=200, after=80, pagebreak=pagebreak)}'
               f'<w:r>{rpr(b=True, sz=28)}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')


def H2(text):
    return put(f'<w:p {NS}>{ppr(keep=True, before=120, after=60)}'
               f'<w:r>{rpr(b=True, i=True)}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')


def MP(omml):  # display equation
    return put(f'<w:p {NS}>{ppr(jc="center", before=120, after=120)}<m:oMathPara><m:oMath>{omml}</m:oMath></m:oMathPara></w:p>')


def PH(text):  # placeholder for user input
    return put(f'<w:p {NS}><w:pPr><w:pBdr><w:top w:val="dashed" w:sz="6" w:space="4" w:color="808080"/>'
               f'<w:left w:val="dashed" w:sz="6" w:space="4" w:color="808080"/><w:bottom w:val="dashed" w:sz="6" w:space="4" w:color="808080"/>'
               f'<w:right w:val="dashed" w:sz="6" w:space="4" w:color="808080"/></w:pBdr><w:spacing w:before="240" w:after="240"/>'
               f'<w:jc w:val="center"/>{rpr()}</w:pPr>'
               f'<w:r>{rpr(b=True, hl="yellow")}<w:t xml:space="preserve">[ПЛЕЙСХОЛДЕР] {escape(text)}</w:t></w:r></w:p>')


# ---------- lists ----------
numbering = d.part.numbering_part.element
_next_num = [100]


def new_list(abstract):
    n = _next_num[0]; _next_num[0] += 1
    numbering.append(etree.fromstring(
        f'<w:num {NS} w:numId="{n}"><w:abstractNumId w:val="{abstract}"/>'
        f'<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>'))
    return n


def LI(num, *parts):
    return put(f'<w:p {NS}>{ppr(jc="both", after=80, num=num)}{runs(parts)}</w:p>')


def OL(items):
    n = new_list(5)
    for it in items: LI(n, *(it if isinstance(it, tuple) else (it,)))


def UL(items):
    n = new_list(2)
    for it in items: LI(n, *(it if isinstance(it, tuple) else (it,)))


# ---------- tables ----------
def cell(content, w, header=False):
    shd = '<w:shd w:val="clear" w:color="auto" w:fill="D9D9D9"/>' if header else ''
    parts = content if isinstance(content, (list, tuple)) else [content]
    parts = [p if isinstance(p, (Mx, B, I)) else str(p) for p in parts]
    return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}<w:vAlign w:val="center"/></w:tcPr>'
            f'<w:p>{ppr(jc="center", before=0, after=0, tabs=False)}{runs(parts)}</w:p></w:tc>')


def T(header, rows, widths):
    grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    xml = (f'<w:tbl {NS}><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="{sum(widths)}" w:type="dxa"/>'
           f'<w:jc w:val="center"/><w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
           f'<w:tblGrid>{grid}</w:tblGrid>')
    xml += '<w:tr><w:trPr><w:tblHeader/><w:jc w:val="center"/></w:trPr>' + ''.join(cell(h, w, True) for h, w in zip(header, widths)) + '</w:tr>'
    for r in rows:
        xml += '<w:tr><w:trPr><w:jc w:val="center"/></w:trPr>' + ''.join(cell(c, w) for c, w in zip(r, widths)) + '</w:tr>'
    xml += '</w:tbl>'
    put(xml)
    put(f'<w:p {NS}>{ppr(before=0, after=0)}</w:p>')  # spacer after table


# ---------- OMML builders ----------
MRPR = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>'
CTRL = f'<m:ctrlPr>{MRPR}</m:ctrlPr>'


def r(t, plain=False):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ''
    return f'<m:r>{sty}{MRPR}<m:t xml:space="preserve">{escape(t)}</m:t></m:r>'


def t(s):  # plain (upright) text
    return r(s, plain=True)


def f(num, den):
    return f'<m:f><m:fPr>{CTRL}</m:fPr><m:num>{num}</m:num><m:den>{den}</m:den></m:f>'


def sub(base, s):
    return f'<m:sSub><m:sSubPr>{CTRL}</m:sSubPr><m:e>{base}</m:e><m:sub>{s}</m:sub></m:sSub>'


def par(inner):
    return f'<m:d><m:dPr>{CTRL}</m:dPr><m:e>{inner}</m:e></m:d>'


def nary(op, body_):  # sum without limits
    return (f'<m:nary><m:naryPr><m:chr m:val="{op}"/><m:subHide m:val="1"/><m:supHide m:val="1"/>{CTRL}</m:naryPr>'
            f'<m:sub/><m:sup/><m:e>{body_}</m:e></m:nary>')


T1 = sub(r('T'), t('1'))
TP = sub(r('T'), r('P'))
w_ = r('w')


def IMG(path, width_cm):
    pg = d.add_paragraph(); pg.alignment = 1
    pg.add_run().add_picture(path, width=Cm(width_cm))


# =====================================================================
H('Завдання:')
P('Варіант: 5')
P('Арифметичний вираз: ', Mx(r('A+B+C/D+G×') + par(r('K/L+M+N'))), '.')
P('Коефіцієнти: α = 2, β = 5.')
P('Кількість процесорів: від 2 до ширини графа; кількість банків пам’яті: 1 та рівна кількості процесорів.')

# ---------------------------------------------------------------------
H('Побудова графа задачі:')
P('За звичайними правилами пріоритету вираз має вигляд:')
MP(par(r('A+B')) + r('+C/D+G×') + par(par(r('K/L')) + r('+M+N')))
P('Ширина такого графа дорівнює 3 (A+B, C/D, K/L), тому застосуємо асоціативність додавання ',
  Mx(r('K/L+M+N=K/L+') + par(r('M+N'))), ':')
MP(par(r('A+B')) + r('+C/D+G×') + par(r('K/L+') + par(r('M+N'))))
T(['№', 'Операція', 'Тип', 'Залежить від'],
  [['1', 'C/D', '/', '-'], ['2', 'K/L', '/', '-'], ['3', 'A+B', '+', '-'], ['4', 'M+N', '+', '-'],
   ['5', 't3 + t1', '+', '1, 3'], ['6', 't2 + t4', '+', '2, 4'], ['7', 'G × t6', '×', '6'], ['8', 't5 + t7', '+', '5, 7']],
  [700, 2000, 900, 1700])
P('Граф має наступний вигляд (ширина 4):', keep=True)
IMG(GRAPH, 7.5)

# ---------------------------------------------------------------------
H('Час виконання операцій:')
P('Тривалість операцій при ', Mx(sub(r('t'), t('+')) + r('=1')), ' такт:')
MP(sub(r('t'), t('×')) + r('=α·') + sub(r('t'), t('+')) + r('=2,     ') +
   sub(r('t'), t('/')) + r('=β·') + sub(r('t'), t('+')) + r('=5'))
T(['Операція', 'Кількість', 'τ0, тактів', 'Разом, тактів'],
  [['+', '5', '1', '5'], ['×', '1', '2', '2'], ['/', '2', '5', '10'],
   [B('Разом'), B('8'), '', B('17')]],
  [1700, 1500, 1700, 1700])
P('Граф задачі в Eucalyptus:', keep=True)
IMG(EUGRAPH, 11)
P('Крім обчислень Eucalyptus враховує звернення до спільної пам’яті: кожна вхідна операція читає дані '
  '1 такт, кожна операція записує результат 1 такт. Тому час на одному процесорі:')
MP(T1 + r('=4+17+8=29'))
P('Прискорення та ефективність:')
MP(r('S=') + f(T1, TP) + r(',     E=') + f(r('S'), r('P')))
P('Нижню межу часу задає критичний шлях K/L, t2 + t4, G × t6, t5 + t7: обчислення плюс читання операндів '
  'і запис результатів. Результат, отриманий на тому самому ПЕ, повторно не читається, тому множення '
  'виконується без читання:')
MP(sub(r('T'), t('min')) + r('=1+5+1+1+1+1+2+1+1+1+1=16'))
P('Отже, ', Mx(sub(r('S'), t('max')) + r('=29/16≈1.81')), ' за будь-якої кількості процесорів.')

# ---------------------------------------------------------------------
H('Призначення операцій у системі Dataflow:')
P('Досліджено P = 2, 3, 4 з 1 банком пам’яті та з P банками, для кожної конфігурації знайдено розклад з '
  'мінімальним часом (результати в таблиці нижче). Наведено оптимальний розклад і розклад з одним банком.')
PH('Скріншот: Dataflow, P = 3, 3 банки (T = 16)')
P('ПЕ2 виконує ланцюжок K/L, t2 + t4, G × t6 без читання проміжних результатів, а ПЕ3 рахує M+N одночасно '
  'з діленнями, тому t2 + t4 починається одразу після запису K/L. Час дорівнює нижній межі 16 тактів.')
PH('Скріншот: Dataflow, P = 3, 1 банк (T = 17)')
P('Один банк виконує одне звернення за такт: читання вхідних даних іде в тактах 1-4 по черзі, а в такті 13 '
  'запис t5 затримує запис t7. Втрачено 1 такт.')

# ---------------------------------------------------------------------
H('Призначення операцій у системі VLIW:')
P('Досліджено ті самі конфігурації. Операції командного слова починаються одночасно, а наступне слово '
  'починається лише після завершення всіх операцій поточного.')
PH('Скріншот: VLIW, P = 3, 3 банки (T = 16)')
T(['Слово', 'Такти', 'ПЕ1', 'ПЕ2', 'ПЕ3'],
  [['1', '1-7', 'C/D', 'K/L', 'M+N'], ['2', '8-10', 'A+B', 't2 + t4', '-'],
   ['3', '11-13', 't3 + t1', 'G × t6', '-'], ['4', '14-16', 't5 + t7', '-', '-']],
  [1000, 1200, 1800, 1800, 1800])
P('Розклад збігається з оптимальним розкладом Dataflow. Тривалість слова задає найдовша операція: ПЕ3 після '
  'M+N простоює до кінця ділень, ПЕ1 у такті 13 чекає завершення множення.')
PH('Скріншот: VLIW, P = 2, 1 банк (T = 20)')
P('З одним банком ПЕ2 читає дані на такт пізніше за ПЕ1, і через синхронізацію на це чекає все наступне '
  'слово. Затримка повторюється у двох словах, тому T = 20 замість 18.')

# ---------------------------------------------------------------------
H('Час виконання, прискорення та ефективність:')
R = [['-', '1', '1', '29', '1.00', '1.00'],
     ['Dataflow', '2', '1', '18', '1.61', '0.81'], ['Dataflow', '2', '2', '18', '1.61', '0.81'],
     ['Dataflow', '3', '1', '17', '1.71', '0.57'], ['Dataflow', '3', '3', B('16'), B('1.81'), B('0.60')],
     ['Dataflow', '4', '1', '17', '1.71', '0.43'], ['Dataflow', '4', '4', '16', '1.81', '0.45'],
     ['VLIW', '2', '1', '20', '1.45', '0.73'], ['VLIW', '2', '2', '18', '1.61', '0.81'],
     ['VLIW', '3', '1', '18', '1.61', '0.54'], ['VLIW', '3', '3', B('16'), B('1.81'), B('0.60')],
     ['VLIW', '4', '1', '18', '1.61', '0.40'], ['VLIW', '4', '4', '16', '1.81', '0.45']]
T(['Система', 'P', 'Банків', 'T, тактів', 'S', 'E'], R, [1700, 800, 1100, 1300, 1100, 1100])
P('Значення S і E збігаються з показниками Eucalyptus.')

# ---------------------------------------------------------------------
H('Вибір оптимальної кількості процесорів:')
P('За мінімальним часом оптимально P = 3 з 3 банками для обох систем: T = 16, S = 1,81, E = 0,60. Подальше '
  'збільшення P не зменшує час, бо 16 тактів є нижньою межею, а ефективність падає до 0,45.')
P('За ефективністю кращим є P = 2 (E = 0,81 при T = 18): третій процесор скорочує час лише на 2 такти '
  '(11 %), виконуючи одне додавання.')
P('Кількість банків для Dataflow впливає на 1 такт (P = 3, 4), для VLIW на 2 такти (P = 2, 3, 4).')

# ---------------------------------------------------------------------
H('Висновки:')
P('Найкращий результат обидві системи дали при P = 3 і 3 банках: T = 16, S = 1,81, E = 0,60. З P банками '
  'Dataflow і VLIW мають однаковий час, з одним банком VLIW повільніший на 1-2 такти, бо затримку одного ПЕ '
  'чекає все командне слово.')
P('Процесори використовуються неефективно (ПЕ1 і ПЕ2 обчислюють по 8 тактів із 16, ПЕ3 лише 1) через:')
OL([
    'Звуження графа: після першого ярусу залишаються яруси з 2 і 1 операції.',
    'Різну тривалість операцій: ПЕ3 виконує M+N за 1 такт, поки ділення тривають 5.',
    'Обмін через спільну пам’ять: на критичному шляху 7 тактів із 16 займають читання і запис.',
    'Синхронність VLIW: коротші операції слова чекають найдовшу.',
])
P('Прискорення нелінійне: 3-й процесор зменшує час лише з 18 до 16 тактів, 4-й нічого не дає, бо S обмежене '
  'критичним шляхом (не більше 1,81).')

# ---------- drop lab3 images that are no longer referenced ----------
used = set(re.findall(r'r:embed="([^"]+)"', etree.tostring(body).decode()))
for rid, rel in list(d.part.rels.items()):
    if rel.reltype.endswith('/image') and rid not in used:
        d.part.drop_rel(rid)

d.save(OUT)
print('saved', OUT)
