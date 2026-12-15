"""Check family identities and refresh the generated index in the repository."""
import json,sys
from pathlib import Path
from fontTools.ttLib import TTFont

ROOT=Path(__file__).resolve().parents[1]
catalogue=json.loads((ROOT/'catalogue.json').read_text())
rows=catalogue['families']

def files(r):
    p=ROOT/r['source']
    return sorted(p.parent.glob(p.name.replace('-Regular','-*')))

def index():
    assert catalogue['brand']=='hovr.type'
    assert rows[0]['name']=='Toos'
    for key in ('name','slug','id','source'):
        assert len(set(r[key] for r in rows))==len(rows),key
    lines=['<!-- catalogue -->','| Catalogue | Typeface | Build | Static cuts | Status |','|---|---|---|---:|---|']
    for n,r in enumerate(rows,1):
        assert r['id']==f'hovr / {n:03}',r
        assert r['status'] in {'proof','preview','released','retired'}
        base=Path(r['source']).parts[0]
        assert (ROOT/base/'OFL.txt').is_file()
        font=TTFont(ROOT/r['source'])
        assert font['name'].getBestFamilyName() in (r['name'],'Hovr '+r['name'])
        version=font['name'].getDebugName(5).split()[1]
        lines.append(f"| {r['id']} | [{r['name']}]({base}/) | {version} | {len(files(r))} | {r['status']} |")
    lines.append('<!-- /catalogue -->')
    return '\n'.join(lines)

if __name__=='__main__':
    doc=ROOT/'README.md'
    old=doc.read_text()
    new=old[:old.index('<!-- catalogue -->')]+index()+old[old.index('<!-- /catalogue -->')+len('<!-- /catalogue -->'):]
    if '--write' in sys.argv:doc.write_text(new)
    else:assert new==old,'Run python campaigns/catalogue.py --write to update the table'
    print(len(rows),'family records verified')
