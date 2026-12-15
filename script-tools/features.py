"""Marks, punctuation, case accents and common numerical styles."""
from pathlib import Path
from math import cos,sin,pi
from shapely.affinity import rotate
from unicodedata import normalize,category
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union as union
from ink import transform

STUDIO=Path(__file__).resolve().parents[1]/'novelette'/'sources'
FRACTIONS={'¼':'14','½':'12','¾':'34','⅐':'17','⅑':'19','⅒':'110','⅓':'13','⅔':'23',
           '⅕':'15','⅖':'25','⅗':'35','⅘':'45','⅙':'16','⅚':'56','⅛':'18','⅜':'38','⅝':'58','⅞':'78','↉':'03'}
MARKS = [0x300,0x301,0x302,0x303,0x304,0x306,0x307,0x308,0x30a,0x30b,0x30c,0x312,0x323,0x326,0x327,0x328,0x331]

def rows(file):
    for row in (STUDIO/file).read_text().splitlines():
        if row and not row.startswith('# '):
            if row.startswith('|pipe|'): row='pipe'+row[5:]
            yield row.split('|')

def render(font,paths,weight):
    pieces=[]
    for path in paths:
        if path.startswith('M'):
            scale=1
        else:
            pressure,path=path.split(maxsplit=1)
            scale=float(pressure)
        pieces.append(font.line(path,weight*scale))
    return union(pieces)

def symbols(font,name,skew):
    for c,width,*paths in rows('symbols.txt'):
        if c=='pipe': c='|'
        if c in font.letter or not paths[0]: continue
        factor=.61+.23*(1-font.ink)
        if c in '№‰£@%€₮₺₽₸₴₩₹¥§=≠®°""“”„¶′″¨': factor*=.78
        shape=skew(render(font,paths,factor),-.12)
        font.center(c,shape,pad=52)
    for c,source in {
        '.':'D0 60',':':'D0 60 D0 338','…':'D0 60 D196 60 D392 60','·':'D0 262',
        '!':'S40 633 L40 200 D33 55','¡':'D40 445 S33 -140 L40 298',
        '₮':'M0 620 L480 650 M242 635 L208 31 M82 331 L372 411 M69 180 L358 260',
        '⁄':'M41 0 L360 662',
        '₿':'M90 601 L90 64 M90 601 C448 661 463 318 124 331 C472 371 487 11 89 64 M137 613 L137 732 M277 613 L277 732 M137 55 L137 -40 M277 55 L277 -40',
        '∫':'M331 668 C120 836 261 -303 17 -137',
        '∑':'M441 618 L6 618 L287 303 L6 36 L447 36',
        '∏':'M0 634 L481 634 M73 634 L73 35 M404 634 L404 35',
        '∆':'M2 44 L422 44 L212 622 L2 44',
        '∇':'M2 641 L422 641 L212 44 L2 641',
        '∂':'M54 617 C333 818 534 43 175 39 C-87 39 25 542 351 338',
        '↕':'M213 610 L213 45 M34 466 L213 610 L392 466 M34 194 L213 45 L392 194',
        '∈':'M385 535 C-82 634 -88 -27 385 74 M32 302 L385 302',
        '∼':'M0 244 C120 478 280 85 419 350',
        '∪':'M23 533 L23 222 C23 -18 379 -18 379 222 L379 533',
        '∩':'M23 44 L23 330 C23 598 379 598 379 330 L379 44',
        '∧':'M4 63 L201 513 L397 63','∨':'M4 513 L201 63 L397 513',
        '∅':'M25 25 L444 635 M236 580 C-45 580 -45 80 236 80 C517 80 517 580 236 580',
        '†':'M212 686 L212 10 M24 445 L407 445',
        'π':'M12 458 L411 475 M125 469 C112 284 150 85 37 38 M301 469 C287 237 268 11 418 71',
    }.items():
        font.center(c,font.body(source,thick=.84),pad=56)
    for angle,ch in enumerate("↗↖↙↘"):
        arrow=font.body('M-204 -204 L204 204 M2 204 L204 204 L204 2',thick=.80)
        font.center(ch,transform(rotate(arrow,90*angle,origin=(0,0)),dy=324))
    for pair,shape in [
        ('○●',Point(0,310).buffer(282)),
        ('□■',Polygon([(-260,48),(260,48),(260,568),(-260,568)])),
        ('△▲',Polygon([(-309,65),(309,65),(0,607)])),
        ('▷▶',Polygon([(-233,32),(-233,605),(295,316)])),
        ('◊♦',Polygon([(0,-18),(-228,319),(0,658),(228,319)])),
        ('☆★',Polygon([(r*cos(i*pi/5+pi/2),311+r*sin(i*pi/5+pi/2)) for i in range(10)
                         for r in [323 if i%2==0 else 148]]))]:
        font.center(pair[0],shape.difference(shape.buffer(-font.nib*.86,join_style='mitre')))
        font.center(pair[1],shape)
    from ink import paths
    heart=Polygon(next(paths('M260 47 C204 111 -16 254 0 438 C11 572 174 657 260 481 C349 665 520 579 520 434 C520 278 310 104 260 47')))
    font.center('♥',heart)
    font.center('♡',heart.difference(heart.buffer(-font.nib*.86)))
    for ch,src in {'\u00ad':'‐','‑':'‐','∙':'·','ʼ':'’','∕':'⁄','µ':'u'}.items():
        font.letter[ch]=font.letter[src]
    for ch,width in {' ':275,'\u00a0':275,'\u2000':500,'\u2001':1000,'\u2002':500,'\u2003':1000,
                    '\u2004':333,'\u2005':250,'\u2006':167,'\u2007':font.letter['0'][1],'\u2008':180,
                    '\u2009':158,'\u200a':84,'\u202f':158,'\u200b':0,'\u200c':0,'\u200d':0,
                    '\u2060':0,'\u200e':0,'\u200f':0,'\ufeff':0}.items():
        font.letter[ch]=(Polygon(),width)
    for char,base in (('©','C'),('®','R'),('Ⓟ','P')):
        main=Point(0,335).buffer(351).difference(Point(0,335).buffer(352-font.nib))
        piece,width=font.letter[base]
        font.center(char,union([main,transform(piece,.56,.56,-width*.28,145)]))
    for char,seq in [('™','TM'),('℠','SM')]:
        a,width=font.letter[seq[0]]
        b=font.letter[seq[1]][0]
        font.center(char,transform(union([a,transform(b,dx=width)]),.48,.48,dy=340))
    for c,src in [('ª','a'),('º','o')]:
        shape,width=font.letter[src]
        font.center(c,union([transform(shape,.63,.63,dy=340),font.line(f'M0 297 L{width*.63} 297',.6)]))
    font.center('µ',font.letter['u'][0].union(font.line('M104 174 L78 -145',.83)))
    for tag,digits,dy in [('sups','⁰¹²³⁴⁵⁶⁷⁸⁹',330),('subs','₀₁₂₃₄₅₆₇₈₉',-109)]:
        rules=[]
        for n,symbol in enumerate(digits):
            p,width=font.letter[str(n)]
            font.letter[symbol]=transform(p,.54,.54,dy=dy),round(width*.54)
            rules.append(f'sub {name(str(n))} by {name(symbol)};')
        font.feature(tag,rules)
    rules=[]
    for symbol,digits in FRACTIONS.items():
        items=[transform(font.letter[digits[0]][0],.53,.53,dy=325),
               transform(font.letter['⁄'][0],.77,.98,dx=164)]
        for i,digit in enumerate(digits[1:]):
            items.append(transform(font.letter[digit][0],.53,.53,dx=405+295*i))
        font.center(symbol,union(items))
        for divider in '/⁄':
            seq=digits[:1]+divider+digits[1:]
            rules.append(f'sub {" ".join(map(name,seq))} by {name(symbol)};')
    font.feature('frac',rules)
    # Tabular by default. Proportional forms return each figure to optical side bearings.
    for c in '0123456789':
        font.center(c+'p',font.letter[c][0],pad=42)
    font.feature('pnum',[f'sub {name(c)} by {name(c+"p")};' for c in '0123456789'])

def accents(font,name):
    marks={}
    for code,*paths in rows('marks.txt'):
        n=int(code,16)
        if n not in MARKS: continue
        ink=render(font,paths,.55+.27*(1-font.ink))
        if n==0x308:
            ink=transform(union([font.stamp(-108,135),font.stamp(108,135)]),.69,.69)
        if n==0x307: ink=transform(font.stamp(0,135),.69,.69)
        if n==0x306: ink=font.line('M-127 142 C-97 19 89 17 127 142',.67)
        if n in (0x327,0x328): dy=0
        elif n<0x320: dy=30-ink.bounds[1]
        else: dy=-22-ink.bounds[3]
        ink=transform(ink,dy=dy)
        marks[chr(n)]=ink
        font.letter[chr(n)]=ink,0
    for n in [*range(0xc0,0x180),*range(0x400,0x460),0x218,0x219,0x21a,0x21b]:
        c=chr(n)
        if c in font.letter or not category(c).startswith('L'): continue
        base,*codes=normalize('NFD',c)
        if base not in font.letter or len(codes)!=1 or codes[0] not in marks: continue
        if c in 'ĢĶķĻļŅņŖŗ': codes=['\u0326']
        if c=='ģ': codes=['\u0312']
        if ord(codes[0])<0x320: base={'i':'ı','j':'ȷ','і':'ı','ј':'ȷ'}.get(base,base)
        shape,advance=font.letter[base]
        x=advance*.50
        y=shape.bounds[3] if ord(codes[0])<0x320 else shape.bounds[1]
        font.letter[c]=shape.union(transform(marks[codes[0]],dx=x,dy=y)),advance

    above=' '.join(name(c) for c in marks if ord(c)<0x320)
    font.features.append('@UpperMarks = ['+above+'];')
    font.feature('ccmp',["sub [i j uni0456 uni0458]' @UpperMarks by [dotlessi uni0237 dotlessi uni0237];"])
    for c in marks:
        group='Top' if ord(c)<0x320 else 'Bottom'
        font.features.append(f'markClass {name(c)} <anchor 0 0> @{group};')

    def anchors(c,x=0):
        shape,advance=font.letter[c]
        mx=round(x+advance*.5)
        return f'<anchor {mx} {round(shape.bounds[3])}> mark @Top <anchor {mx} {round(shape.bounds[1])}> mark @Bottom'
    rules=[f'pos base {name(c)} {anchors(c)};' for c in font.letter if len(c)==1 and c.isalpha()]
    for word,carets in font.caret.items():
        rules.append('pos ligature '+name(word)+' '+' ligComponent '.join(anchors(c,x) for c,x in zip(word,[0,*carets]))+';')
    font.feature('mark',rules)
    rules=[]
    for c,piece in marks.items():
        group='Top' if ord(c)<0x320 else 'Bottom'
        dy=piece.bounds[3] if ord(c)<0x320 else piece.bounds[1]
        rules.append(f'pos mark {name(c)} <anchor 0 {round(dy)}> mark @{group};')
    font.feature('mkmk',rules)
    font.features+=['table GDEF {']
    for word,xs in font.caret.items():
        font.features.append(f'LigatureCaretByPos {name(word)} {" ".join(map(str,xs))};')
    font.features+=['} GDEF;']

def spacing(font,name):
    pairs={
      'TТГ':('aeouаеоөүу','.,'), 'VWYҮУ':('AaАаоеөәeou','.,'),
      'AА':('VWYҮУТT',''), 'PРF':('AАаa','.,'),
      'L':('VYWT',''), 'КK':('OОӨоeоө',''),
      'ТT':('AА',''), 'r':('aoаеө','.,'), 'АAЛ':('V',''),
      'ГТ':('алд',''), 'VYW':('OӨО',''), 'Ф':('А','.,')
    }
    result={}
    for group,(near,dots) in pairs.items():
        for a in group:
            for b in near+dots:
                if b not in font.letter: continue
                value=(-53 if b in dots else -38) if font.ritsa else (-29 if b in dots else -18)
                result[(a,b)]=round(value*(1-.28*font.ink))
    font.feature('kern',[f'pos {name(a)} {name(b)} {v};' for (a,b),v in result.items()])
