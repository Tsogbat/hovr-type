"""Audit catalogue output and pack the seven studies for private review."""
from catalogue import ROOT,rows,index,files
from PIL import Image
from fontTools.ttLib import TTFont
from zipfile import ZipFile,ZIP_DEFLATED
from hashlib import sha256
from pathlib import Path
import json,string
import uharfbuzz as hb

OUT=ROOT/'campaigns'/'out'
NEW={'rekha','ritsa','bichig','relay','datum','folio','kitblock'}
SCRIPT='АБВГДЕЁЖЗИЙКЛМНОӨПРСТУҮФХЦЧШЩЪЫЬЭЮЯ'
TRAD='᠐᠑᠒᠓᠔᠕᠖᠗᠘᠙'
def audit():
    assert index() in (ROOT/'README.md').read_text()
    names=set()
    report=[]
    seen=set()
    for r in rows:
        n=r['id'].split()[-1]
        folder=OUT/(n+'-'+r['slug'])
        for page in range(1,6):
            p=folder/f'{page:02}.png'
            with Image.open(p) as im:
                assert im.size==(1080,1350)
                im.verify()
            key=sha256(p.read_bytes()).hexdigest()
            assert key not in seen
            seen.add(key)
        assert (folder/'alt.txt').read_text().count(r['id'])==5
        assert r['id'] in (folder/'caption.txt').read_text()
        entry={**r,'cuts':[]}
        isnew=r['slug'] in NEW
        mong=r['slug']=='bichig'
        base=ROOT/Path(r['source']).parts[0]
        if isnew and not mong:
            reportdata=json.loads((base/'tests.json').read_text())
            hashes={s['file']:s['sha256'] for s in reportdata['cuts']}
        for p in files(r):
            data=p.read_bytes()
            f=TTFont(p,checkChecksums=2)
            ps=f['name'].getDebugName(6)
            assert ps and ps not in names,ps
            names.add(ps)
            cmap=f.getBestCmap()
            text=TRAD+'ᠮᠣᠩᠭᠣᠯᠪᠢᠴᠢᠭ' if mong else SCRIPT+SCRIPT.lower()+string.ascii_letters+string.digits
            if isnew:text+=string.punctuation+'₮'
            assert all(ord(c) in cmap for c in text),p
            if mong:assert not set(map(ord,string.ascii_letters+SCRIPT+string.digits))&cmap.keys()
            h=hb.Font(hb.Face(data))
            def shape(word,flags):
                buf=hb.Buffer()
                buf.add_str(word)
                buf.guess_segment_properties()
                if mong:buf.script='Mong';buf.language='mn';buf.direction='ltr'
                hb.shape(h,buf,flags)
                ids=[g.codepoint for g in buf.glyph_infos]
                assert ids and min(ids)>0,(p,word)
                return ids
            shape(text,{})
            digest=sha256(data).hexdigest()
            if isnew and not mong:
                assert hashes[p.name]==digest
                for tag in ('liga','dlig'):
                    for lig in reportdata[tag]:
                        assert len(shape(lig,{tag:True}))==1,(p,lig)
                        assert len(shape(lig,{'liga':False,'dlig':False}))==len(lig),(p,lig)
            entry['cuts'].append(dict(file=p.name,postscript=ps,characters=len(cmap),glyphs=len(f.getGlyphOrder()),
                                      weight=f['OS/2'].usWeightClass,italic=bool(f['head'].macStyle&2),sha256=digest))
        if isnew:
            assert {g['weight'] for g in entry['cuts']}==set(range(100,1000,100))
            if r['slug'] in ('relay','datum','folio'):
                assert {g['weight'] for g in entry['cuts'] if g['italic']}==set(range(100,1000,100))
        report.append(entry)
    result={'scope':'Private proof review','primaryStaticCuts':len(names),'carousels':len(rows),'slides':len(seen),'families':report}
    (OUT/'report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(len(names),'primary cuts,',len(seen),'unique slides, all checks passed')

def pack():
    with ZipFile(OUT/'hovr.type-010-016-proof.zip','w',compression=ZIP_DEFLATED) as z:
        z.write(ROOT/'catalogue.json','catalogue.json')
        z.writestr('READ ME.txt','hovr.type   /   010–016   /   private design proofs\n\nEach family has nine static weights, 100 to 900. Relay, Datum and Folio also include italics. Bichig is traditional Mongolian only. Install either its nine static cuts or the separate variable font. Use a vertical layout with shaping enabled.\n\nThese are review copies. Check language, spacing, names and print before release. See the included licences.\n')
        for r in rows:
            if r['slug'] not in NEW:continue
            target=r['id'][-3:]+' '+r['name']+'/'
            base=ROOT/r['slug']
            for p in files(r):z.write(p,target+'Static/'+p.name)
            z.write(base/'OFL.txt',target+'OFL.txt')
            if (base/'upstream/OFL.txt').exists():z.write(base/'upstream/OFL.txt',target+'Upstream-OFL.txt')
            if r['slug']=='bichig':
                z.write(base/'fonts/Bichig[wght].ttf',target+'Variable/Bichig[wght].ttf')
                z.write(base/'proof/report.json',target+'shaping.json')
            else:z.write(base/'tests.json',target+'tests.json')
    with ZipFile(OUT/'hovr.type-010-016-proof.zip') as z:
        assert z.testzip() is None
        assert len([s for s in z.namelist() if '/Static/' in s])==90
    covers=[]
    for r in rows:
        with Image.open(OUT/(r['id'][-3:]+'-'+r['slug'])/'01.png') as im:
            covers.append(im.copy())
    covers[0].save(OUT/'hovr.type-posters.pdf',save_all=True,append_images=covers[1:],resolution=144,
                   quality=95,subsampling=0,title='hovr.type   /   Catalogue proofs',author='hovr.type')
    print('Desktop pack and cover book ready')

if __name__=='__main__':
    audit()
    pack()
