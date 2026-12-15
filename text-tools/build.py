"""Build the 54 installable cuts. Pass e.g. relay:400 or folio:800i to build one."""
from pathlib import Path
from math import radians,tan
import sys,json
from concurrent.futures import ProcessPoolExecutor
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.ttLib.tables._g_l_y_f import flagOverlapSimple
from fontTools.misc.roundTools import otRound
from draw import Drawing
from extras import symbols,ligatures

ROOT=Path(__file__).resolve().parent.parent
# aspect ratio, x-height shift, width/optical-size design coordinate
FACES={'relay':('Roboto',.97,.019,{'wdth':78}),
       'datum':('Inter',1.112,-.012,{'opsz':26}),
       'folio':('NotoSerifDisplay',1.,-.050,{'wdth':89})}
RELEASE={row['slug']:row['id'] for row in json.loads((ROOT/'catalogue.json').read_text())['families']}
WEIGHTS='Thin ExtraLight Light Regular Medium SemiBold Bold ExtraBold Black'.split()


def set_names(f,d,w,it):
    style=WEIGHTS[w//100-1]; family='Hovr '+d.title()
    subfamily='Italic' if style=='Regular' and it else style+(' Italic' if it else '')
    legacy=family if w in (400,700) else family+' '+style
    legacyStyle=subfamily if w in (400,700) else ('Italic' if it else 'Regular')
    full=family+' '+subfamily;ps=family.replace(' ','')+'-'+subfamily.replace(' ','')
    tab=f['name']
    notice=(ROOT/d/'OFL.txt').read_text().split('\n\n')[0]
    names={0:notice,1:legacy,2:legacyStyle,
           3:'0.100;HOVR;'+ps,4:full,5:'Version 0.100',6:ps,8:'hovr.type',
           9:tab.getDebugName(9)+' / hovr.type',10:RELEASE[d]+' · '+family+' · Adapted from '+tab.getDebugName(1),
           16:family,17:subfamily}
    tab.names=[n for n in tab.names if n.nameID not in (*names,7,11,12,18,20,21,22,25)]
    for x,s in names.items():tab.setName(s,x,3,1,0x409)
    f['head'].fontRevision=.1
    f['head'].macStyle=(1 if w==700 else 0)+(2 if it else 0)
    os=f['OS/2'];os.achVendID='HOVR';os.usWeightClass=w
    os.usWidthClass={'relay':3,'datum':6,'folio':4}[d]
    os.fsSelection=(os.fsSelection & ~0x261)|(1 if it else 0)|(32 if w==700 else 0)|(64 if w!=700 and not it else 0)
    f['post'].italicAngle=({'relay':-9.57,'datum':-10.4,'folio':-12}[d] if it else 0)
    f['hhea'].caretSlopeRise=1000;f['hhea'].caretSlopeRun=round(tan(radians(-f['post'].italicAngle))*1000)
    return subfamily.replace(' ','')


def proportion(f,d):
    """Warp design lines and move component origins and OpenType anchors with them."""
    _,sx,shift,_=FACES[d];o=f['OS/2'];x=o.sxHeight;h=o.sCapHeight
    inc=round(shift*f['head'].unitsPerEm)
    def X(n):return otRound(n*sx)
    def Y(n):return otRound(n+inc*max(0,min(n/x,(h-n)/(h-x))))
    gly=f['glyf']
    for n in f.getGlyphOrder():
        g=gly[n];g.removeHinting()
        if g.isComposite():
            for c in g.components:
                if hasattr(c,'x'):c.x=X(c.x);c.y=Y(c.y)
        elif g.numberOfContours:
            for index,(u,v) in enumerate(g.coordinates):g.coordinates[index]=(X(u),Y(v))
        a,b=f['hmtx'][n];f['hmtx'][n]=(X(a),X(b))
    o.sxHeight+=inc
    seen=set()
    def visit(obj):
        if isinstance(obj,(float,str,int,bytes)) or obj is None or id(obj) in seen:return
        seen.add(id(obj))
        if isinstance(obj,list):
            for item in obj: visit(item)
        elif hasattr(obj,'__dict__'):
            for name,value in vars(obj).items():
                if name in ('XCoordinate','XAdvance','XPlacement') and isinstance(value,int):setattr(obj,name,X(value))
                elif name=='YCoordinate':setattr(obj,name,Y(value))
                else:visit(value)
    visit(f['GPOS'].table);visit(f['GDEF'].table)


def build(job):
    d,style=job.split(':');it=style.endswith('i');w=int(style.rstrip('i'))
    master,sx,shift,pins=FACES[d]
    src=ROOT/d/'upstream'/(master+('-Italic' if it else '')+'.ttf')
    f=TTFont(src,recalcTimestamp=False)
    instantiateVariableFont(f,dict(wght=w,**pins),inplace=True)
    for tag in ('STAT','DSIG','prep','fpgm','cvt ','gasp','hdmx','LTSH','VDMX'):
        if tag in f:del f[tag]
    suffix=set_names(f,d,w,it)
    proportion(f,d)
    drawing=Drawing(f,d,w,it);drawing.run()
    symbols(drawing)
    ligatures(drawing)
    for n in f.getGlyphOrder():
        g=f['glyf'][n]
        if g.numberOfContours:
            g.recalcBounds(f['glyf'])
            f['hmtx'][n]=f['hmtx'][n][0],g.xMin
            if g.numberOfContours>1:g.flags[0]|=flagOverlapSimple
    f['OS/2'].recalcAvgCharWidth(f);f['OS/2'].recalcUnicodeRanges(f)
    out=ROOT/d/'fonts'/(d.title()+'-'+suffix+'.ttf')
    out.parent.mkdir(exist_ok=True)
    f.save(out)
    print(out.name,flush=True)


if __name__=='__main__':
    jobs=sys.argv[1:] or [f'{d}:{w}{i}' for w in (400,700,900,100,200,300,500,600,800) for d in FACES for i in ('','i')]
    with ProcessPoolExecutor(max_workers=3) as pool:list(pool.map(build,jobs))
