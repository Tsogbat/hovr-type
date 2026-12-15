"""Compile Bichig. Run from this directory. Requires Python 3.11+."""
from pathlib import Path
from hashlib import sha256
from math import hypot
import unicodedata as ud
from io import BytesIO
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools import varLib
from fontTools.otlLib.builder import buildStatTable
from brush import draw, flow

BASE=Path("upstream/NotoSansMongolian-Regular.ttf")
FONTS=Path("fonts")
STYLES={100:"Thin",200:"ExtraLight",300:"Light",400:"Regular",500:"Medium",
        600:"SemiBold",700:"Bold",800:"ExtraBold",900:"Black"}
OWNERS=("Copyright 2023 The Noto Project Authors (https://github.com/notofonts/mongolian)\n"
        "Copyright 2026 The hovr.type Project Authors (https://github.com/Tsogbat/hovr-type)")
def prepare():
    assert sha256(BASE.read_bytes()).hexdigest()=="caea465b44ff4a2c0ab7bc4a2da4abcb1cf10658d70c5e49f08c9e07ae589c3a"
    f=TTFont(BASE,recalcTimestamp=False)
    keep=[i for i in f.getBestCmap() if 0x1800<=i<=0x18af or 0x11660<=i<=0x1167f
          or i in [0x200c,0x200d] or ud.category(chr(i))[0] in "PSZ"]
    opts=subset.Options()
    opts.layout_features=["*"]
    opts.notdef_outline=True
    opts.glyph_names=True
    opts.hinting=False
    opts.name_IDs=["*"]
    sub=subset.Subsetter(options=opts)
    sub.populate(unicodes=keep)
    sub.subset(f)
    for tag in ('gasp','fpgm','prep','cvt '):
        if tag in f:del f[tag]
    f['glyf']['uni20AE']=draw('uni20AE',720,1)
    f['hmtx']['uni20AE']=(720,0)
    for c in f['cmap'].tables:
        if c.isUnicode() and c.format in (4,12):c.cmap[0x20AE]='uni20AE'
    data=BytesIO();f.save(data)
    return data.getvalue()

def redraw(g,s,adv):
    # For ancillary marks, symbols and less common forms, preserve the source
    # contour structure, modulate the nib on the normal and bend into the hand.
    result=[]; k=0
    for last in g.endPtsOfContours:
        contour=list(g.coordinates[k:last+1]);k=last+1
        for i,(x,y) in enumerate(contour):
            a,b=contour[i-1];c,d=contour[(i+1)%len(contour)]
            l=max(1,hypot(x-a,y-b));r=max(1,hypot(c-x,d-y))
            nx=(b-y)/l+(y-d)/r;ny=(x-a)/l+(c-x)/r
            m=max(.8,hypot(nx,ny));nx/=m;ny/=m
            p=(s-1)*32
            if 362<=y<=446 and abs(ny)>.7:
                p=(s*30.36-40)
            else:p+=(nx*ny*15+nx*nx*2-ny*ny*6)
            if y in (364,444) and (x<=0 or x>=adv):
                result.append(flow(x,404+(y-404)*.76*s))
            else:result.append(flow(x+p*nx,y+p*ny))
    g.coordinates=GlyphCoordinates(result)
    g.coordinates.toInt()

def master(src,w,variable=False):
    f=TTFont(BytesIO(src),recalcTimestamp=False)
    f['head'].fontRevision=.1
    f['head'].macStyle=int(w==700)
    f['head'].flags|=2
    f['head'].modified=3880180800
    os=f['OS/2']
    os.usWeightClass=w
    os.achVendID='HOVR'
    os.fsSelection=128 | (32 if w==700 else 64 if w==400 else 0)
    os.ulCodePageRange1=os.ulCodePageRange2=0
    os.sTypoAscender=f['hhea'].ascent=1457
    os.sTypoDescender=f['hhea'].descent=-500
    os.usWinAscent=2000
    os.usWinDescent=750
    os.recalcUnicodeRanges(f)
    style=STYLES[w]
    full='Bichig '+style
    link=w in (400,700)
    ps='Bichig-'+style
    n=f['name']
    n.names=[entry for entry in n.names if entry.nameID in (13,14)]
    for i,text in {
        0:OWNERS,1:'Bichig' if link else full,2:style if link else 'Regular',
        3:'0.100;HOVR;'+ps,4:full,5:'Version 0.100',6:ps,
        8:'hovr.type',9:'hovr.type and the Noto Project Authors',
        10:'hovr / 012. A brush hand built on Noto Sans Mongolian 3.103. Private proof.',
        11:'https://github.com/Tsogbat/hovr-type',16:'Bichig',17:style
    }.items():n.setName(text,i,3,1,1033)
    scale=.46+(w-100)*.0018 if w<=400 else 1+(w-400)*.00124
    t=f['glyf'];metrics=f['hmtx']
    for name in f.getGlyphOrder():
        g=t[name]
        if g.isComposite() or not g.numberOfContours:continue
        advance=metrics[name][0]
        new=draw(name,advance,scale)
        if new:t[name]=new
        else:redraw(g,scale,advance)
    for name in f.getGlyphOrder():
        g=t[name];g.recalcBounds(t)
        adv=metrics[name][0]
        if name.startswith('uni181') and len(name)==7:adv+=90
        metrics[name]=(adv,g.xMin)
    os.recalcAvgCharWidth(f)
    return f

def main():
    FONTS.mkdir(exist_ok=True)
    src=prepare()
    ds=DesignSpaceDocument()
    ds.addAxisDescriptor(name="Weight",tag="wght",minimum=100,default=400,maximum=900)
    for w,style in STYLES.items():
        f=master(src,w)
        f.save(FONTS/f'Bichig-{style}.ttf')
        if w in [100,400,900]:
            ds.addSourceDescriptor(name=style,font=f,location={'Weight':w},familyName="Bichig",styleName=style)
        ds.addInstanceDescriptor(name=style,location={'Weight':w},familyName="Bichig",styleName=style)
    vf,_,_=varLib.build(ds,optimize=True)
    buildStatTable(vf,[dict(tag='wght',name='Weight',values=[dict(value=w,name=style,flags=2 if w==400 else 0) for w,style in STYLES.items()])])
    vf.recalcTimestamp=False
    vf.save(FONTS/'Bichig[wght].ttf')
    vf.flavor="woff2"
    vf.save(FONTS/'Bichig[wght].woff2')

if __name__=='__main__':main()
