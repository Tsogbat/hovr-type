"""Structural tests for Bichig. These tests cannot assess language correctness."""
from functools import lru_cache
from itertools import product
import json
import string
import unicodedata
from io import BytesIO

from fontTools.ttLib import TTFont
from fontTools.pens.areaPen import AreaPen
import pathops
import uharfbuzz as hb

from build import FONTS, BASE, STYLES
from brush import draw

WORDS = ('ᠮᠣᠩᠭᠣᠯ', 'ᠪᠢᠴᠢᠭ᠌', 'ᠮᠥᠩᠬᠡ', 'ᠬᠥᠬᠡ', 'ᠲᠩᠷᠢ', 'ᠰᠠᠷ᠎ᠠ',
         'ᠬᠡᠯᠡ', 'ᠤᠯᠠᠭᠠᠨᠪᠠᠭᠠᠲᠤᠷ', 'ᠰᠠᠶᠢᠨ', 'ᠪᠠᠶᠢᠨ᠎ᠠ',
         'ᠮᠣᠩᠭᠣᠯ\u202fᠤᠨ', 'ᠠ\u200d', '\u200dᠠ', 'ᠠ\u200cᠠ')
FVS = tuple('ᠠᠭ'+chr(c)+'ᠠ' for c in [0x180b,0x180c,0x180d,0x180f])
LETTERS = tuple(chr(i) for i in range(0x1820,0x1843))
PAIRS = [''.join(p) for p in product(LETTERS, repeat=2)]
SAMPLES = [*WORDS,*FVS,*LETTERS,*PAIRS,*['ᠠ'+p+'ᠠ' for p in PAIRS]]
NATIVE = {i for a,b in ((0x1800,0x18af),(0x11660,0x1167f))
          for i in range(a,b+1) if unicodedata.category(chr(i))!='Cn'}
ref = TTFont(BASE)
reference=hb.Font(hb.Face(BASE.read_bytes()))

def shape(f,engine,s):
    b=hb.Buffer()
    b.add_str(s)
    b.script='Mong'
    b.language='mn'
    b.direction='ltr'
    hb.shape(engine,b)
    assert all(g.codepoint for g in b.glyph_infos), s
    return tuple((f.getGlyphName(g.codepoint),v.x_advance)
                 for g,v in zip(b.glyph_infos,b.glyph_positions))

def count_ligatures(f):
    return len({rule.LigGlyph for lookup in f['GSUB'].table.LookupList.Lookup
                for sub in lookup.SubTable for rules in getattr(sub,'ligatures',{}).values()
                for rule in rules})

expected={s:shape(ref,reference,s) for s in SAMPLES}
def test_glyphs(f):
    gs=f.getGlyphSet()
    @lru_cache(None)
    def path(name,x=0):
        p=pathops.Path()
        gs[name].draw(p.getPen(gs))
        return p.transform(1,0,0,1,x,0)
    return path
source=test_glyphs(ref)
def islands(p):
    p=pathops.simplify(p,clockwise=True)
    ink=holes=0
    for contour in p.contours:
        area=AreaPen(None)
        contour.draw(area)
        if area.value<-80:ink+=1
        elif area.value>80:holes+=1
    return ink,holes

def check(file):
    print(file,flush=True)
    f=TTFont(file,recalcTimestamp=False)
    cmap=f.getBestCmap()
    assert NATIVE<=cmap.keys(),sorted(NATIVE-cmap.keys())
    assert not (set(map(ord,string.ascii_letters+string.digits)) & cmap.keys())
    assert not any(0x400<=n<=0x52f for n in cmap)
    assert all(ord(s) in cmap for s in string.punctuation+'₮')
    assert count_ligatures(f)==1548
    assert len(f.getGlyphOrder())==3283 and len(cmap)==272
    assert f['name'].getDebugName(16)=='Bichig'
    assert {'init','medi','fina','isol','rclt','vert'} <= {
        feat.FeatureTag for feat in f['GSUB'].table.FeatureList.FeatureRecord}
    a=f['OS/2']
    assert f['head'].yMax<=a.usWinAscent and -f['head'].yMin<=a.usWinDescent
    if 'fvar' in f:
        axis=f['fvar'].axes[0]
        assert (axis.axisTag,axis.minValue,axis.defaultValue,axis.maxValue)==('wght',100,400,900)
        assert [ins.coordinates['wght'] for ins in f['fvar'].instances]==list(STYLES)
    else:assert STYLES[a.usWeightClass]==file.stem.split('-')[1]
    if f.flavor:
        f.flavor=None; sfnt=BytesIO(); f.save(sfnt)
        data=sfnt.getvalue()
    else:data=file.read_bytes()
    engine=hb.Font(hb.Face(data))
    p=test_glyphs(f)
    rebuilt=0
    for g in f.getGlyphOrder():
        if f['glyf'][g].isComposite() or g not in ref['glyf']:continue
        if draw(g,f['hmtx'][g][0],1) is not None:
            assert islands(p(g))==islands(source(g)),g
            rebuilt+=1
    assert rebuilt==277
    for i,s in enumerate(FVS,1):
        assert (f'fvs{i}.valid',0) in shape(f,engine,s)
    for cp in list(range(0x1810,0x181a))+list(range(0x1800,0x180b))+[0x20ae]:
        assert f['glyf'][cmap[cp]].numberOfContours
    edges=set()
    for s in SAMPLES:
        run=shape(f,engine,s)
        assert run==expected[s],(s,run,expected[s])
        if 'ᡁ' in s or 'ᡂ' in s or s in WORDS or s in FVS:continue
        run=[item for item in run if item[1]]
        edges.update((x,y,d) for (x,d),(y,_) in zip(run,run[1:]))
    for x,y,d in sorted(edges):
        overlap=pathops.op(p(x,-d),p(y),pathops.PathOp.INTERSECTION)
        assert len(overlap)>0,(x,y)
    return dict(file=file.name,shaping_samples=len(SAMPLES),distinct_joins=len(edges),
                redrawn_components_checked=rebuilt,ligature_outputs=count_ligatures(f),
                characters=len(cmap),glyphs=len(f.getGlyphOrder()))

if __name__=='__main__':
    tested=[check(file) for file in sorted(FONTS.glob('Bichig*'))]
    assert len(tested)==11
    with open('proof/report.json','w') as out:
        json.dump(dict(status='Private proof, fluent review outstanding',files=tested),out,indent=2)
        out.write('\n')
