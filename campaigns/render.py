"""Build 16 independent poster editions. The only shared layer is the export."""
from pathlib import Path
import sys
from PIL import Image,features
from art import CAPTIONS
from catalogue import ROOT,rows

HERE=Path(__file__).resolve().parent
OUT=HERE/'out'

def directory(row):
    return OUT/(row['id'][-3:]+'-'+row['slug'])

def render(i):
    if i in (1,6,7,8):import pixels as artist
    elif i in (3,4,13,14):import press as artist
    elif i in (5,9):import editions as artist
    else:import atelier as artist
    row=rows[i-1]
    folder=directory(row)
    folder.mkdir(exist_ok=True,parents=True)
    alt=[]
    def save(img,description):
        assert img.size==(1080,1350) and img.mode=='RGB' and description
        alt.append(f"{len(alt)+1:02}   {row['id']} · {row['name']}. {description}")
        img.save(folder/f'{len(alt):02}.png',compress_level=2)
    artist.render(i,save)
    assert len(alt)==5,(i,len(alt))
    if row['slug']=='rekha':
        (ROOT/'rekha/proof/Poster.png').write_bytes((folder/'01.png').read_bytes())
    (folder/'caption.txt').write_text(f"hovr.type   {row['id']}\n{row['name']}\n\n{CAPTIONS[i-1]}\n\nSIL Open Font License 1.1\n")
    (folder/'alt.txt').write_text('\n\n'.join(alt)+'\n')
    print(row['id'],row['name'],flush=True)

def sheet():
    dirs=[directory(r) for r in rows]
    for j in range(1+(len(dirs)+3)//4):
        if j==0:
            paths=[d/'01.png' for d in dirs]
            file=OUT/'covers.jpg'
        else:
            paths=[d/f'{k:02}.png' for d in dirs[4*j-4:4*j] for k in range(1,6)]
            file=OUT/f'sheet-{j}.jpg'
        if not all(p.exists() for p in paths):continue
        cols=4 if not j else 5
        w,h=(400,500) if not j else (320,400)
        result=Image.new('RGB',(cols*(w+10)+10,((len(paths)+cols-1)//cols)*(h+10)+10),'#171619')
        for n,p in enumerate(paths):
            with Image.open(p) as im:
                result.paste(im.resize((w,h),Image.Resampling.LANCZOS),(10+(w+10)*(n%cols),10+(h+10)*(n//cols)))
        result.save(file,quality=94)
        if not j:(HERE/'covers.jpg').write_bytes(file.read_bytes())

if __name__=='__main__':
    assert features.check('raqm')
    for number in [int(s) for s in sys.argv[1:]] or range(1,len(rows)+1):render(number)
    sheet()
