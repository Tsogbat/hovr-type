"""Build desktop and web fonts, and an editable UFO, from draw.py.

Python dependencies: fonttools, skia-pathops, brotli.
"""
from pathlib import Path
from types import SimpleNamespace
import pathops
from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.pointPen import SegmentToPointPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.qu2cuPen import Qu2CuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.ufoLib import UFOWriter
from draw import glyphs, bearings, place, cut, rect, base_for
from symbols import SYMBOLS, FRACTIONS, create_symbols

ROOT=Path(__file__).resolve().parents[1]
COPYRIGHT='Copyright 2026 The Hovr Selvedge Project Authors (https://github.com/Tsogbat/hovr-type)'
LICENSE='This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'
FAMILY='Hovr Selvedge'
STYLE='Regular'
PS='HovrSelvedge-Regular'

def name(ch):
    return UV2AGL.get(ord(ch),f'uni{ord(ch):04X}')

def collect(italic=False, bold=False):
    forms=glyphs
    metrics=dict(bearings)
    x_scale, shear, offset=1, 0, 0
    if italic:
        from italic import forms, bearings as italic_metrics, SHEAR, WIDTH
        metrics=dict(italic_metrics)
        metrics.update({'f':(-59,-33), 'j':(-75,10), 'ﬁ':(-55,6), 'ﬂ':(-55,6),
                        'ﬀ':(-59,-33), 'ﬃ':(-55,6), 'ﬄ':(-55,6)})
        x_scale, shear, offset=WIDTH, SHEAR, -212*SHEAR
    if bold:
        from bold import bold_masters
        forms=bold_masters(forms,italic)
    missing=cut(rect(39,0,443,690),rect(80,38,402,652))
    space=(202 if italic else 228)+(12 if bold else 0)
    names={'.notdef':(missing,482,None),'space':(pathops.Path(),space,' '),
           'uni00A0':(pathops.Path(),space,'\u00A0')}
    for char,shape in forms.items():
        left,right=metrics[char]
        origin=forms[base_for.get(char,char)].bounds
        shift=(left-origin[0])*x_scale+offset
        width=round((left+origin[2]-origin[0]+right)*x_scale)
        names[name(char)]=(shape.transform(x_scale,0,shear,1,shift,0),width,char)
    letters={ch:shape for shape,_,ch in names.values() if ch}
    for char,shape in create_symbols(letters,bold).items():
        left,_,right,_=shape.bounds
        margin=29
        names[name(char)]=(place(shape,x=margin-left),round(right-left+2*margin),char)
    return names


def feature_source(italic=False):
    pairs={}
    def kern(left,right,value):
        for a in left:
            for b in right:
                pairs[a,b]=value
    kern('AА','VУ',-59); kern('AА','WTТ',-41); kern('AА','YҮ',-66)
    kern('VУ','AА',-59); kern('W','AА',-41); kern('TТ','AА',-47); kern('YҮ','AА',-68)
    kern('FГ','AА',-43); kern('PР','AА',-57); kern('L','TТVУ',-60); kern('L','YҮ',-75); kern('L','W',-42)
    kern('AА','CGOQСОӨ',-18); kern('CGOQDСОӨ','AА',-15); kern('CGOQDСОӨ','TTVWYҮ',-20)
    kern('KК','CGOQСОӨ',-23)
    kern('TТ','acegmnoqrsuvwxyzаеопсхөү',-42); kern('TТ','aеeoоөа',-59)
    kern('VУ','acegnoqrsuyаеопсө',-37); kern('W','acegnoqrsuyаеопсө',-27)
    kern('YҮ','acegnoqrsuyаеопсө',-60); kern('FГ','acegoqrаеосө',-28)
    kern('PР','aа',-24); kern('TТVУYҮ','.,',-67); kern('FPГР','.,',-72)
    kern('vwyу','.,',-42); kern('r','.,',-48)
    kern('f','acegoqаеосө',-45); kern('f','rnmil',-23); kern('f','t',-18)
    kern('r','acegoqаеосө',-15); kern('r','t',6)
    kern('oосөеe','vwyу',-17); kern('vwyу','oсөаоеacegq',-17)
    kern('r','vwy',5); kern('v','r',-5); kern('s','t',-8); kern('t','s',-6)
    kern('ЛД','ТҮУ',-28); kern('Г','дл',-46); kern('ГТ','ая',-43); kern('У','дл',-41)
    kern('Р','ДЛ',-39); kern('Ф','А',-20); kern('А','Ч',-34)
    kern('7','.,',-44); kern('1','1',-15)
    if italic:
        kern('h','ao',-13)
        kern('oоө','f',-13)
        kern('v','r',14)
        kern('oоө','v',-27)
        kern('aа','u',-12)
        kern('t','s',0)
        kern('h','i',-8)
        kern('s','h',-6)
        kern('r','.,',-34)
        kern('f','rnmil',-8)
        kern('f','acegoqаеосө',-16)
    # Extend Latin kerning to each precomposed base variant.
    variants={}
    for accented,base in base_for.items():
        variants.setdefault(base,[]).append(accented)
    rows=['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'languagesystem cyrl dflt;',
          'feature liga {', '  sub f f i by uniFB03;', '  sub f f l by uniFB04;',
          '  sub f f by uniFB00;', '  sub f i by uniFB01;', '  sub f l by uniFB02;',
          '} liga;', 'feature kern {']
    for (left,right),value in sorted(pairs.items()):
        left_names=' '.join(name(ch) for ch in [left]+variants.get(left,[]))
        right_names=' '.join(name(ch) for ch in [right]+variants.get(right,[]))
        rows.append(f'  pos [{left_names}] [{right_names}] {value};')
    rows.append('} kern;')
    # Symbol strings are opt-in. Keep substitutions out of longer numeric runs.
    rows.append('@fractionContext = [zero one two three four five six seven eight nine slash];')
    for sequence, char in FRACTIONS.items():
        inputs=' '.join(name(c) for c in sequence)
        rows.append(f'lookup Frac{ord(char)} {{ sub {inputs} by {name(char)}; }} Frac{ord(char)};')
    rows.append('feature dlig {')
    for sequence,char in SYMBOLS.items():
        inputs=' '.join(name(c) for c in sequence)
        rows.append(f'  sub {inputs} by {name(char)};')
    rows.append('  subtable;')
    for sequence,char in FRACTIONS.items():
        left,slash,right=(name(c) for c in sequence)
        rows += [f"  ignore sub @fractionContext {left}' {slash}' {right}';",
                 f"  ignore sub {left}' {slash}' {right}' @fractionContext;",
                 f"  sub {left}' lookup Frac{ord(char)} {slash}' {right}';"]
    rows.append('} dlig;')
    return '\n'.join(rows+[''])


def build(italic=False,bold=False):
    style = ('Bold Italic' if italic else 'Bold') if bold else ('Italic' if italic else STYLE)
    ps_name = 'HovrSelvedge-'+style.replace(' ','')
    version = '0.300'
    minor = 300
    weight = 700 if bold else 400
    style_bits = (1 if italic else 0) + (32 if bold else 0)
    angle = -14 if italic else 0
    out=ROOT/'fonts'
    out.mkdir(exist_ok=True)
    names=collect(italic,bold)
    fb=FontBuilder(1000,isTTF=False)
    fb.setupGlyphOrder(list(names))
    fb.setupCharacterMap({ord(ch):key for key,(_,_,ch) in names.items() if ch})
    charstrings={}
    metrics={}
    for key,(shape,width,_) in names.items():
        pen=T2CharStringPen(width,None)
        shape.draw(Qu2CuPen(pen,.25,all_cubic=True))
        charstrings[key]=pen.getCharString()
        metrics[key]=(width,round(shape.bounds[0]) if len(shape) else 0)
    fb.setupCFF(ps_name,{'FullName':FAMILY+' '+style,'FamilyName':FAMILY,'Weight':'Bold' if bold else 'Regular','ItalicAngle':angle,
                    'version':version,'Notice':COPYRIGHT,'Copyright':COPYRIGHT},charstrings,
                {'BlueValues':([-10,0,454,465,694,705,749,759] if italic else [-11,0,473,485,694,705,728,743]),'StdHW':(30 if italic else 40) if bold else (16 if italic else 26),'StdVW':(127 if italic else 152) if bold else (72 if italic else 96)})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=925,descent=-245,lineGap=0,caretSlopeRise=1000 if italic else 1,caretSlopeRun=249 if italic else 0)
    fb.setupNameTable({'familyName':FAMILY,'styleName':style,'psName':ps_name,'version':'Version '+version,
                       'fullName':FAMILY+' '+style,'uniqueFontIdentifier':f'hovr.type: {FAMILY} {style}: {version}',
                       'manufacturer':'hovr.type','vendorURL':'https://github.com/Tsogbat/hovr-type','copyright':COPYRIGHT,
                       'description':'An original display serif for Latin and Mongolian Cyrillic.',
                       'licenseDescription':LICENSE,'licenseInfoURL':'https://openfontlicense.org'})
    fb.setupOS2(sTypoAscender=925,sTypoDescender=-245,sTypoLineGap=0,
                usWinAscent=925,usWinDescent=245,usWeightClass=weight,fsSelection=0x80 | (style_bits or 64),
                version=4,sxHeight=454 if italic else 473,sCapHeight=694,fsType=0)
    fb.setupPost(italicAngle=angle,underlinePosition=-116,underlineThickness=33)
    fb.setupMaxp()
    fb.font['head'].fontRevision=float(version)
    fb.font['head'].macStyle=(2 if italic else 0) | (1 if bold else 0)
    features=feature_source(italic)
    addOpenTypeFeaturesFromString(fb.font,features)
    fb.save(out/(ps_name+'.otf'))
    fb.font.flavor='woff2'
    fb.save(out/(ps_name+'.woff2'))
    ufo_name = FAMILY+(' '+style if style!='Regular' else '')+'.ufo'
    with UFOWriter(ROOT/'source'/ufo_name,formatVersion=3) as writer:
        writer.writeInfo(SimpleNamespace(familyName=FAMILY,styleName=style,italicAngle=angle,unitsPerEm=1000,ascender=751 if italic else 733,
                                         descender=-202 if italic else -194,xHeight=454 if italic else 473,capHeight=694,versionMajor=0,versionMinor=minor,
                                         styleMapFamilyName=FAMILY,styleMapStyleName=style.lower(),openTypeOS2WeightClass=weight,
                                         openTypeHheaCaretSlopeRise=1000 if italic else 1,openTypeHheaCaretSlopeRun=249 if italic else 0,
                                         openTypeHheaAscender=925,openTypeHheaDescender=-245,openTypeHheaLineGap=0,
                                         openTypeOS2TypoAscender=925,openTypeOS2TypoDescender=-245,
                                         openTypeOS2TypoLineGap=0,openTypeOS2WinAscent=925,openTypeOS2WinDescent=245))
        writer.writeLib({'public.glyphOrder':list(names)})
        writer.writeFeatures(features)
        glyphset=writer.getGlyphSet()
        for key,(shape,width,ch) in names.items():
            recording=RecordingPen()
            shape.draw(Qu2CuPen(recording,.25,all_cubic=True))
            def points(pen,outline=recording):
                outline.replay(RoundingPen(SegmentToPointPen(pen)))
            glyphset.writeGlyph(key,SimpleNamespace(width=width,unicodes=[ord(ch)] if ch else []),points)
        glyphset.writeContents()
        writer.writeLayerContents()

def package(version='0.300'):
    """Zip the desktop OTFs, web WOFF2s, licence and read-me for a release."""
    from zipfile import ZIP_DEFLATED, ZipFile
    target=ROOT/f'Hovr-Selvedge-{version}.zip'
    with ZipFile(target,'w',compression=ZIP_DEFLATED) as bundle:
        for font in sorted((ROOT/'fonts').glob('*.otf')):
            bundle.write(font,'Desktop/'+font.name)
        for font in sorted((ROOT/'fonts').glob('*.woff2')):
            bundle.write(font,'Web/'+font.name)
        for doc in ('OFL.txt','README.md'):
            bundle.write(ROOT/doc,doc)
    return target

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--italic',action='store_true')
    parser.add_argument('--bold',action='store_true')
    parser.add_argument('--family',action='store_true',help='Build all four static styles.')
    args=parser.parse_args()
    if args.family:
        for bold_style in (False,True):
            for italic_style in (False,True):
                build(italic_style,bold_style)
        print(package())
    else:
        build(args.italic,args.bold)
