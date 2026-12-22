# Minimal javap -c replacement: prints methods and bytecode with resolved constants.
# usage: python disasm.py <jar> <class/internal/Name> [...]
import sys, struct, zipfile

OP = {}
def d(code, name, n=0): OP[code] = (name, n)
names0 = """nop aconst_null iconst_m1 iconst_0 iconst_1 iconst_2 iconst_3 iconst_4 iconst_5 lconst_0 lconst_1
fconst_0 fconst_1 fconst_2 dconst_0 dconst_1""".split()
for i, n in enumerate(names0): d(i, n)
d(0x10, 'bipush', 1); d(0x11, 'sipush', 2); d(0x12, 'ldc', 1); d(0x13, 'ldc_w', 2); d(0x14, 'ldc2_w', 2)
for i, n in enumerate("iload lload fload dload aload".split()): d(0x15 + i, n, 1)
for i, n in enumerate([f"{t}load_{k}" for t in "ilfda" for k in range(4)]): d(0x1a + i, n)
for i, n in enumerate("iaload laload faload daload aaload baload caload saload".split()): d(0x2e + i, n)
for i, n in enumerate("istore lstore fstore dstore astore".split()): d(0x36 + i, n, 1)
for i, n in enumerate([f"{t}store_{k}" for t in "ilfda" for k in range(4)]): d(0x3b + i, n)
for i, n in enumerate("iastore lastore fastore dastore aastore bastore castore sastore pop pop2 dup dup_x1 dup_x2 dup2 dup2_x1 dup2_x2 swap".split()): d(0x4f + i, n)
ar = "iadd ladd fadd dadd isub lsub fsub dsub imul lmul fmul dmul idiv ldiv fdiv ddiv irem lrem frem drem ineg lneg fneg dneg ishl lshl ishr lshr iushr lushr iand land ior lor ixor lxor".split()
for i, n in enumerate(ar): d(0x60 + i, n)
d(0x84, 'iinc', 2)
for i, n in enumerate("i2l i2f i2d l2i l2f l2d f2i f2l f2d d2i d2l d2f i2b i2c i2s lcmp fcmpl fcmpg dcmpl dcmpg".split()): d(0x85 + i, n)
for i, n in enumerate("ifeq ifne iflt ifge ifgt ifle if_icmpeq if_icmpne if_icmplt if_icmpge if_icmpgt if_icmple if_acmpeq if_acmpne goto jsr".split()): d(0x99 + i, n, 'br')
d(0xa9, 'ret', 1)
for i, n in enumerate("ireturn lreturn freturn dreturn areturn return".split()): d(0xac + i, n)
for i, n in enumerate("getstatic putstatic getfield putfield invokevirtual invokespecial invokestatic".split()): d(0xb2 + i, n, 2)
d(0xb9, 'invokeinterface', 4); d(0xbb, 'new', 2); d(0xbc, 'newarray', 1); d(0xbd, 'anewarray', 2)
d(0xbe, 'arraylength'); d(0xbf, 'athrow'); d(0xc0, 'checkcast', 2); d(0xc1, 'instanceof', 2)
d(0xc2, 'monitorenter'); d(0xc3, 'monitorexit'); d(0xc5, 'multianewarray', 3)
d(0xc6, 'ifnull', 'br'); d(0xc7, 'ifnonnull', 'br')

def parse(data):
    p = 10
    cnt = struct.unpack('>H', data[8:10])[0]
    cp = [None] * cnt
    i = 1
    while i < cnt:
        t = data[p]
        if t == 1:
            l = struct.unpack('>H', data[p+1:p+3])[0]; cp[i] = ('utf', data[p+3:p+3+l].decode('utf-8', 'replace')); p += 3 + l
        elif t in (3, 4):
            cp[i] = ('int' if t == 3 else 'float', struct.unpack('>i' if t == 3 else '>f', data[p+1:p+5])[0]); p += 5
        elif t in (5, 6):
            cp[i] = ('long' if t == 5 else 'double', struct.unpack('>q' if t == 5 else '>d', data[p+1:p+9])[0]); p += 9; i += 1
        elif t in (7, 8, 16):
            cp[i] = ({7: 'class', 8: 'string', 16: 'mtype'}[t], struct.unpack('>H', data[p+1:p+3])[0]); p += 3
        elif t in (9, 10, 11, 12, 18):
            a, b = struct.unpack('>HH', data[p+1:p+5]); cp[i] = ({9: 'f', 10: 'm', 11: 'im', 12: 'nt', 18: 'indy'}[t], a, b); p += 5
        elif t == 15:
            cp[i] = ('mh',); p += 4
        else:
            raise Exception('cp tag %d' % t)
        i += 1
    def s(k):
        e = cp[k]
        if e is None: return '?'
        if e[0] == 'utf': return e[1]
        if e[0] in ('int', 'float', 'long', 'double'): return repr(e[1])
        if e[0] == 'class': return s(e[1]).split('/')[-1]
        if e[0] == 'string': return '"' + s(e[1]) + '"'
        if e[0] in ('f', 'm', 'im'): return s(e[1]) + '.' + s(e[2])
        if e[0] == 'nt': return s(e[1])
        return str(e)
    p += 6
    ic = struct.unpack('>H', data[p:p+2])[0]; p += 2 + 2 * ic
    out = []
    def attrs(p):
        n = struct.unpack('>H', data[p:p+2])[0]; p += 2; res = []
        for _ in range(n):
            ni, l = struct.unpack('>HI', data[p:p+6]); res.append((s(ni), data[p+6:p+6+l])); p += 6 + l
        return p, res
    fc = struct.unpack('>H', data[p:p+2])[0]; p += 2
    for _ in range(fc):
        acc, ni, di = struct.unpack('>HHH', data[p:p+6]); p += 6
        p, _a = attrs(p); out.append('field ' + s(ni) + ' ' + s(di))
    mc = struct.unpack('>H', data[p:p+2])[0]; p += 2
    for _ in range(mc):
        acc, ni, di = struct.unpack('>HHH', data[p:p+6]); p += 6
        p, at = attrs(p)
        out.append('\nmethod ' + s(ni) + s(di))
        for an, ad in at:
            if an != 'Code': continue
            cl = struct.unpack('>I', ad[4:8])[0]; code = ad[8:8+cl]
            pc = 0
            while pc < len(code):
                op = code[pc]
                if op == 0xaa or op == 0xab:
                    start = pc; pc += 1
                    while pc % 4: pc += 1
                    dflt = struct.unpack('>i', code[pc:pc+4])[0]; pc += 4
                    if op == 0xaa:
                        lo, hi = struct.unpack('>ii', code[pc:pc+8]); pc += 8
                        offs = [struct.unpack('>i', code[pc+4*k:pc+4*k+4])[0] for k in range(hi - lo + 1)]; pc += 4 * (hi - lo + 1)
                        out.append(f'  {start:4d} tableswitch {lo}..{hi} -> ' + ','.join(str(start+o) for o in offs) + f' default {start+dflt}')
                    else:
                        np_ = struct.unpack('>i', code[pc:pc+4])[0]; pc += 4; pairs = []
                        for k in range(np_):
                            m, o = struct.unpack('>ii', code[pc:pc+8]); pc += 8; pairs.append(f'{m}:{start+o}')
                        out.append(f'  {start:4d} lookupswitch ' + ','.join(pairs) + f' default {start+dflt}')
                    continue
                if op == 0xc4:  # wide
                    op2 = code[pc+1]
                    n = 4 if op2 != 0x84 else 6
                    out.append(f'  {pc:4d} wide {OP.get(op2, ("?",))[0]} ' + code[pc+2:pc+n].hex()); pc += n; continue
                name, n = OP.get(op, ('op%02x' % op, 0))
                arg = ''
                if n == 'br':
                    arg = str(pc + struct.unpack('>h', code[pc+1:pc+3])[0]); n = 2
                elif name in ('ldc',):
                    arg = s(code[pc+1])
                elif n >= 2 and name not in ('sipush', 'iinc'):
                    arg = s(struct.unpack('>H', code[pc+1:pc+3])[0])
                elif name == 'sipush':
                    arg = str(struct.unpack('>h', code[pc+1:pc+3])[0])
                elif name == 'bipush':
                    arg = str(struct.unpack('>b', code[pc+1:pc+2])[0])
                elif name == 'iinc':
                    arg = f'{code[pc+1]} {struct.unpack(">b", code[pc+2:pc+3])[0]}'
                elif n == 1:
                    arg = str(code[pc+1])
                out.append(f'  {pc:4d} {name} {arg}')
                pc += 1 + n
    return '\n'.join(out)

jar = zipfile.ZipFile(sys.argv[1])
for cn in sys.argv[2:]:
    print('######## ' + cn)
    print(parse(jar.read(cn + '.class')))
