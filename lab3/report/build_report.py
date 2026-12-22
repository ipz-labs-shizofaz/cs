# Builds lab3.docx from lab2.docx (title page + formatting reused).
# usage: python build_report.py   (run from any directory)
import copy, os, re
from xml.sax.saxutils import escape
import docx
from docx.shared import Cm
from lxml import etree

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'lab2.docx')
import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'lab3', 'lab3.docx')
GRAPH = os.path.join(ROOT, 'lab3', 'assets', 'lab3_1_transformed_graph.png')

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
NS = f'xmlns:w="{W}" xmlns:m="{M}"'

d = docx.Document(SRC)
body = d.element.body
els = list(body.iterchildren())
sectPr = els[-1]
# keep title page (elements 0..33), drop the rest of lab2
for el in els[34:-1]:
    body.remove(el)
for p in d.paragraphs[:34]:
    if p.text.strip() == 'ЛАБОРАТОРНА РОБОТА №2':
        p.runs[-1].text = p.runs[-1].text.replace('2', '3')
d.core_properties.title = 'Лабораторна робота №3'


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

# =====================================================================
H('Завдання:')
P('Варіант: 5')
P('Арифметичний вираз: ', Mx(r('A+B+C/D+G×') + par(r('K/L+M+N'))), '.')
P('Коефіцієнти: α = 2, β = 5.')
P('Кількість шарів: 2 та 4; кількість банків пам’яті: 1 та рівна кількості шарів.')

# ---------------------------------------------------------------------
H('Побудова графа задачі:')
P('За звичайними правилами пріоритету вираз має вигляд:')
MP(par(r('A+B')) + r('+C/D+G×') + par(par(r('K/L')) + r('+M+N')))
P('Ширина такого графа 3 (A+B, C/D, K/L), тому, як і в ЛР2, застосуємо асоціативність додавання ',
  Mx(r('K/L+M+N=K/L+') + par(r('M+N'))), ':')
MP(par(r('A+B')) + r('+C/D+G×') + par(r('K/L+') + par(r('M+N'))))
T(['№', 'Операція', 'Тип', 'Залежить від'],
  [['1', 'C/D', '/', '–'], ['2', 'K/L', '/', '–'], ['3', 'A+B', '+', '–'], ['4', 'M+N', '+', '–'],
   ['5', 't3 + t1', '+', '1, 3'], ['6', 't2 + t4', '+', '2, 4'], ['7', 'G × t6', '×', '6'], ['8', 't5 + t7', '+', '5, 7']],
  [700, 2000, 900, 1700])
P('Граф має наступний вигляд (ширина 4):', keep=True)
pg = d.add_paragraph(); pg.alignment = 1
pg.add_run().add_picture(GRAPH, width=Cm(7.5))

H('Ваги вершин:')
P('Вага вершини – час виконання операції в одному шарі; для 2 шарів усі ваги подвоєно, тож повний час '
  'операції P·w не змінюється:')
T(['Операція', 'Кількість', 'w, 4 шари', 'w, 2 шари', 'P·w'],
  [['+', '5', '1', '2', '4'], ['×', '1', '2', '4', '8'], ['/', '2', '5', '10', '20'],
   [B('Разом'), B('8'), B('17'), B('34'), B('68')]],
  [1500, 1300, 1500, 1500, 1300])
PH('Скріншот: граф задачі в Eucalyptus (дерево задач з вагами для 4 шарів)')

# ---------------------------------------------------------------------
H('Досліди в Eucalyptus:')
P('Досліджено динамічний і статичний конвеєр з 2 і 4 шарами, з 1 банком пам’яті та з кількістю банків, '
  'рівною кількості шарів. Для кожної конфігурації знайдено розклад з мінімальним часом.')
P('Прискорення та ефективність:')
MP(r('S=') + f(T1, TP) + r(',     E=') + f(r('S'), r('P')))
P('де ', Mx(T1 + r('=70')), ' тактів – час на одному процесорі за Eucalyptus, ', Mx(TP),
  ' – час на конвеєрі з P шарами.')
P('Нижня межа часу – критичний шлях K/L → t2 + t4 → G × t6 → t5 + t7: кожна операція проходить усі шари, '
  'плюс по 2 такти на запис і читання між операціями:')
MP(sub(r('T'), t('кр')) + r('=1+20+2+4+2+8+2+4+1=44'))
P('Повний час операції P·w однаковий для 2 і 4 шарів, тому ця межа не залежить від кількості шарів.')

H2('Конвеєр з динамічною реконфігурацією')
T(['Шарів', 'Банків', 'T, тактів', 'S', 'E'],
  [['2', '1', '54', '1.30', '0.65'], ['2', '2', '54', '1.30', '0.65'],
   ['4', '1', '48', '1.46', '0.37'], ['4', '4', '48', '1.46', '0.37']],
  [1300, 1300, 1600, 1300, 1300])
P('Кількість банків не впливає: в оптимальних розкладах читання і запис не збігаються в часі. Eucalyptus '
  'рахує E від округленого S, точне значення для 4 шарів – 0,36.')
PH('Скріншот: динамічний конвеєр, 4 шари, 1 банк (T = 48)')
P('Такт конвеєра змінний: його тривалість задає найдовша операція в конвеєрі. Поки в ньому ділення, такт '
  'дорівнює 5, і додавання M+N та A+B простоюють у шарах. Після ділень залишається ланцюжок залежних операцій '
  '6 → 7 → 8, які проходять конвеєр по одній. Відносно межі 44 такти втрачено 4: 1 такт на вхід M+N перед K/L '
  'і 3 такти, поки t2 + t4 чекає кінця такту ділення C/D.')
PH('Скріншот: динамічний конвеєр, 2 шари, 1 банк (T = 54)')
P('При 2 шарах такт ділення вдвічі довший (10 тактів), тому очікування більше: втрати становлять 10 тактів.')

H2('Конвеєр зі статичною реконфігурацією')
T(['Шарів', 'Банків', 'T, тактів', 'S', 'E'],
  [['2', '1', '58', '1.21', '0.61'], ['2', '2', '58', '1.21', '0.61'],
   ['4', '1', '53', '1.32', '0.33'], ['4', '4', '52', '1.35', '0.34']],
  [1300, 1300, 1600, 1300, 1300])
P('Точне значення E для 2 шарів – 0,60.')
PH('Скріншот: статичний конвеєр, 4 шари, 4 банки (T = 52)')
P('Операції йдуть групами одного типу: [+ +] → [/ /] → [+ +] → [×] → [+]. Перед кожною зміною типу конвеєр '
  'має повністю звільнитися, і шари простоюють. Через це K/L входить лише на такті 7 (+5 тактів), а t2 + t4 '
  'чекає виходу C/D (+3). З одним банком запис A+B і читання K/L потрапляють на один такт, що заборонено, '
  'тому T = 53.')
PH('Скріншот: статичний конвеєр, 2 шари, 1 банк (T = 58)')
P('При 2 шарах групи довші, і очікування між ними більше: T = 58.')

# ---------------------------------------------------------------------
H('Оптимальна кількість шарів:')
T(['Конвеєр', 'Шарів', 'Банків', 'T', 'S', 'E'],
  [['динамічний', '2', '1 / 2', '54', '1.30', '0.65'],
   ['динамічний', '4', '1 / 4', B('48'), B('1.46'), '0.37'],
   ['статичний', '2', '1 / 2', '58', '1.21', '0.61'],
   ['статичний', '4', '1', '53', '1.32', '0.33'],
   ['статичний', '4', '4', B('52'), B('1.35'), '0.34']],
  [1700, 1000, 1100, 900, 1000, 1000])
P('За мінімальним часом оптимально 4 шари: для динамічного конвеєра достатньо 1 банку (T = 48), для '
  'статичного потрібні 4 банки (T = 52). Проте час зменшується лише на 10–11 %, а ефективність падає майже '
  'вдвічі, тож за ефективністю кращі 2 шари. Більше шарів не допоможе: час не може бути меншим за 44 такти.')

# ---------------------------------------------------------------------
H('Порівняння конвеєрів різного типу реконфігурації:')
T(['Шарів', 'T, динамічний', 'T, статичний', 'E, динамічний', 'E, статичний'],
  [['2', '54', '58', '0.65', '0.61'],
   ['4', '48', '52 / 53', '0.37', '0.34 / 0.33']],
  [1000, 1800, 1800, 1800, 1800])
P('Динамічний конвеєр швидший на 4 такти (7–9 %). Статичний втрачає час на спорожнення конвеєра перед кожною '
  'зміною типу операції, динамічний – на те, що короткі операції чекають довгих через змінний такт. Різниця '
  'невелика, бо більшу частину часу (44 такти) задає критичний шлях, однаковий для обох.')

# ---------------------------------------------------------------------
H('Висновки:')
P('Найкращий результат дав динамічний конвеєр з 4 шарами: T = 48, S = 1,46, E = 0,36. Статичний з 4 шарами '
  'і 4 банками: T = 52, S = 1,35, E = 0,34. З 2 шарами час більший (54 і 58 тактів), але ефективність вища '
  '(0,65 і 0,60).')
P('Шари використовуються неефективно (кожен шар 4-шарового конвеєра працює 17 тактів із 48–52) через:')
OL([
    (B('Залежності. '), 'Операція входить у конвеєр лише після запису результату попередника, тому кінець '
     'графа виконується по одній операції.'),
    (B('Критичний шлях. '), 'Повний час операції не залежить від кількості шарів, тому T ≥ 44 такти.'),
    (B('Різна тривалість операцій. '), 'У динамічному конвеєрі короткі операції чекають ділень, у статичному '
     'конвеєр спорожнюється при зміні типу операції.'),
    (B('Заповнення конвеєра. '), 'У задачі лише 8 операцій, тому конвеєр мало часу працює заповненим.'),
    (B('Обмін з пам’яттю. '), 'Кожна залежність додає 2 такти (запис і читання), а один банк забороняє '
     'читати й писати в одному такті.'),
])
P('Прискорення нелінійне: подвоєння кількості шарів збільшує його лише в 1,12 раза. Додаткові шари '
  'прискорюють тільки початок графа, де є незалежні операції, а ланцюжок на критичному шляху виконується '
  'однаково довго (закон Амдала).')
P('Отже, конвеєр ефективний для довгих потоків незалежних операцій, а для короткого виразу із залежностями '
  'його прискорення обмежене критичним шляхом.')

# ---------- drop lab2 images that are no longer referenced ----------
used = set(re.findall(r'r:embed="([^"]+)"', etree.tostring(body).decode()))
for rid, rel in list(d.part.rels.items()):
    if rel.reltype.endswith('/image') and rid not in used:
        d.part.drop_rel(rid)

d.save(OUT)
print('saved', OUT)
