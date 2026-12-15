"""Exercise every shipped cut through HarfBuzz, then report exact coverage."""
from pathlib import Path
import hashlib,json,string,sys
from fontTools.ttLib import TTFont
import uharfbuzz as hb
from build import ROOT,WEIGHTS,FACES
from extras import BASE,EXTRA
MN='АБВГДЕЁЖЗИЙКЛМНОӨПРСТУҮФХЦЧШЩЪЫЬЭЮЯ'
SIGNS='←↑→↓↔↕↖↗↘↙®©™₮$€£¥&*@%#∞≈≥≤±÷×−≠№‰…•¶§‡†°¼½¾$¢€£¥₽₩₹™²³√∫∑∆∏π•◊○●□■△▲▶★♥“”„«»‘’–—'
TEXT=MN+MN.lower()+string.ascii_letters+string.digits+string.punctuation+SIGNS+'ﬀﬁﬂﬃﬄﬆ'
def check(path,d,weight,italic):
    data=path.read_bytes()
    f=TTFont(path,checkChecksums=2)
    assert f['OS/2'].usWeightClass==weight,path
    assert bool(f['head'].macStyle&2)==italic,path
    assert f['name'].getBestFamilyName()=='Hovr '+d.title()
    assert 'fvar' not in f
    cmap=f.getBestCmap()
    assert not (missing:=''.join(c for c in TEXT if ord(c) not in cmap)),(path,missing)
    for c in TEXT:
        n=cmap[ord(c)];g=f['glyf'][n]
        assert g.numberOfContours and g.xMin<g.xMax and g.yMin<g.yMax and f['hmtx'][n][0]>0,(path,c,n)
    font=hb.Font(hb.Face(data))
    def shape(s,features=None):
        buf=hb.Buffer()
        buf.add_str(s);buf.guess_segment_properties()
        if buf.script=='Cyrl':buf.language='mn'
        hb.shape(font,buf,features)
        gids=[i.codepoint for i in buf.glyph_infos]
        assert gids and min(gids)>0,(path,s)
        return gids,sum(p.x_advance for p in buf.glyph_positions)
    for text in BASE+EXTRA:
        out,advance=shape(text,{} if text in BASE else {'dlig':True})
        assert len(out)==1 and advance>0,(path,text,out)
        assert len(shape(text,{'liga':False,'dlig':False})[0])==len(text),(path,text)
    for pair in ('ӨО','ҮУ','өо','үу'):
        assert len(set(shape(pair)[0]))==2,(path,pair)
    assert any(shape(pair)[1]!=shape(pair,{'kern':False})[1] for pair in ['AV','To','Ta','WA']),(path,'kerning')
    shape(MN+MN.lower());shape('Өвлийн өглөө үүр цайв.');shape(TEXT)
    return {'file':path.name,'sha256':hashlib.sha256(data).hexdigest(),'glyphs':len(f.getGlyphOrder()),'codepoints':len(cmap),'weight':weight,'italic':italic}
def main():
    for d in sys.argv[1:] or FACES:
        rows=[]
        for w,name in enumerate(WEIGHTS,1):
            for i in (False,True):
                suffix=('Italic' if name=='Regular' else name+'Italic') if i else name
                path=ROOT/d/'fonts'/(d.title()+'-'+suffix+'.ttf')
                rows.append(check(path,d,w*100,i))
        report={'family':'Hovr '+d.title(),'scriptCheck':TEXT,'liga':BASE,'dlig':EXTRA,'cuts':rows}
        (ROOT/d/'tests.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        print(d,len(rows),'styles verified',min(r['codepoints'] for r in rows),'or more code points')
if __name__=='__main__':main()
