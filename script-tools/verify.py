"""Verify all shipped web and desktop styles and exercise OpenType using hb-shape."""

from pathlib import Path
from subprocess import check_output
import json
import hashlib
from fontTools.ttLib import TTFont
from build import STANDARD, SPECIAL, WEIGHTS, MONGOL, name
from features import FRACTIONS

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = set(range(32,127)) | set(range(160,384)) | set(range(0x400,0x460))
EXPECTED.update(map(ord,MONGOL+MONGOL.lower()+'↖↗↘↙π◊○●□■△▲▶★♥₮₽₩₺₹₴₸₿€№™—’‘“”†‡→←↔≤≥≠∞×÷½⅞₉⁸'))
EXPECTED.update(range(0xfb00,0xfb07))

def shape(path,text,flags):
    return json.loads(check_output(['hb-shape','--output-format=json',str(path),text,'--features='+flags]))

def verify(path,family,weight):
    font=TTFont(path,checkChecksums=2)
    assert font.getGlyphOrder()[0]=='.notdef'
    cmap=font.getBestCmap()
    assert EXPECTED <= cmap.keys(), (path,sorted(EXPECTED-cmap.keys()))
    assert font['name'].getDebugName(16)==family
    assert font['name'].getDebugName(17)==WEIGHTS[weight]
    assert font['OS/2'].usWeightClass==weight
    assert font['head'].yMax<=font['OS/2'].usWinAscent
    assert -font['head'].yMin<=font['OS/2'].usWinDescent
    assert font['head'].macStyle==int(weight==700)
    assert all(font['glyf'][cmap[c]].numberOfContours>0 for c in EXPECTED-{32,160})
    assert len({font['hmtx'][cmap[ord(n)]][0] for n in '0123456789'})==1
    if family=='Rekha':
        # Every base stroke has to meet its neck, even in Thin. The only
        # separate ink components here are pen marks and the second stem of ы.
        for c in MONGOL+MONGOL.lower()+'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz':
            g=font['glyf'][cmap[ord(c)]]
            start=0
            bodies=0
            for end in g.endPtsOfContours:
                points=g.coordinates[start:end+1]
                start=end+1
                area=sum(x*v-y*u for (x,y),(u,v) in zip(points,points[1:]+points[:1]))
                bodies+=area<0
            expected=3 if c in 'Ёё' else 2 if c in 'ЙйЫыij' else 1
            assert bodies==expected,(path,c,bodies)
            advance=font['hmtx'][cmap[ord(c)]][0]
            assert 0<g.xMin<g.xMax<advance,(path,c)
    for c,d in ('ОӨ','оө','УҮ','уү','ИЙ','ий','ЁЕ','ёе'):
        assert font['glyf'][cmap[ord(c)]].coordinates!=font['glyf'][cmap[ord(d)]].coordinates
    for table,features in [('GSUB',{'ccmp','dlig','frac','liga','pnum','subs','sups'}),('GPOS',{'kern','mark','mkmk'})]:
        assert features<={f.FeatureTag for f in font[table].table.FeatureList.FeatureRecord}
    assert font['GDEF'].table.LigCaretList.LigGlyphCount==len(STANDARD+SPECIAL)
    return cmap,font.getGlyphOrder(),font['hmtx'].metrics

def test_layout(path):
    for group,flag in [(STANDARD,'liga'),(SPECIAL,'dlig')]:
        actual=shape(path,' '.join(group),flag)
        assert [item['g'] for item in actual if item['g']!='space']==[name(w) for w in group], path
        for item in shape(path,' '.join(group),'-liga,-dlig'):
            assert item['g'] not in {name(w) for w in group}
    fractions=' '.join(digits[0]+'/'+digits[1:] for digits in FRACTIONS.values())
    assert [i['g'] for i in shape(path,fractions,'frac') if i['g']!='space']==list(map(name,FRACTIONS))
    assert all(i['g']!='.notdef' for i in shape(path,'Өглөөний үүл Ёж 046.75₮ fj ff ¼','liga'))
    assert shape(path,'AV','kern')[0]['ax'] < shape(path,'AV','-kern')[0]['ax']
    assert [i['g'] for i in shape(path,'123','sups')]==list(map(name,'¹²³'))
    assert [i['g'] for i in shape(path,'123','subs')]==list(map(name,'₁₂₃'))
    assert len({i['ax'] for i in shape(path,'0123456789','pnum')})>1
    dotted=shape(path,'x\u0306\u0300','mark,mkmk')
    assert len(dotted)==3 and dotted[2]['dy']>dotted[1]['dy']>0

def reports(families):
    for family in families:
        masses=[]
        report={'family':family,'scriptCheck':''.join(map(chr,sorted(EXPECTED))),
                'liga':STANDARD,'dlig':SPECIAL,'cuts':[]}
        css=[]
        for weight,style in WEIGHTS.items():
            path=ROOT/family.lower().replace(' ','-')/'fonts'/f"{family.replace(' ', '')}-{style}.ttf"
            desktop=verify(path,family,weight)
            web=verify(path.with_suffix('.woff2'),family,weight)
            assert desktop==web,path
            test_layout(path)
            webpath=path.with_suffix('.woff2')
            report['cuts'].append({
                'file':path.name, 'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                'web':webpath.name,'webSha256':hashlib.sha256(webpath.read_bytes()).hexdigest(),
                'glyphs':len(desktop[1]),'codepoints':len(desktop[0]),
                'weight':weight,'italic':False})
            css.append(f"""@font-face {{
  font-family: '{family}';
  src: url('fonts/{webpath.name}') format('woff2');
  font-weight: {weight};
  font-style: normal;
  font-display: swap;
}}
""")
            # The upper O grows with the nine independently expanded strokes.
            from fontTools.pens.areaPen import AreaPen
            glyphs=TTFont(path).getGlyphSet()
            pen=AreaPen(glyphs)
            glyphs['O'].draw(pen)
            masses.append(round(abs(pen.value)))
            print(f'{family} {style}  {len(desktop[0])} characters  {len(desktop[1])} glyphs  {len(STANDARD+SPECIAL)} ligatures')
        assert all(a<b for a,b in zip(masses,masses[1:])), masses
        print(f'{family} O ink areas  {masses}')
        folder=ROOT/family.lower().replace(' ','-')
        (folder/'tests.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        (folder/'fonts.css').write_text('\n'.join(css))

if __name__=='__main__':
    reports(('Rekha','Ritsa'))
