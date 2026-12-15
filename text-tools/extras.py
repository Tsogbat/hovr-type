"""Draw symbols and extend existing GSUB without flattening language systems."""
from math import sin,cos,pi,sqrt
from fontTools.ttLib.tables import otTables as ot
from fontTools.otlLib.builder import buildLookup,buildLigatureSubstSubtable
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from draw import poly,stroke


def symbols(D):
    em=D.em; v=D.v
    ink=max(.025*em,min(.086*em,.70*v))
    if D.d=='folio':ink*=.68
    for c in '←↑→↓↔↕↖↗↘↙':
        angle=pi/4*'→↗↑↖←↙↓↘'.index(c) if c not in '↔↕' else (pi/2 if c=='↕' else 0)
        raw=TTGlyphPen(None)
        p=TransformPen(raw,(cos(angle),sin(angle),-sin(angle),cos(angle),em*.42,D.cap/2))
        end=.33*em;head=.208*em
        stroke(p,(-end+ink*.4,0),(end-ink*.45,0),ink*.86)
        for sign in ([1,-1] if c in '↔↕' else [1]):
            for side in (-1,1):
                stroke(p,(sign*(end-ink*.34),0),(sign*(end-ink*.34-head),head*side),ink)
        D.register(c,raw.glyph(),em*.84)
    if ord('₮') not in D.cm:
        raw,p=D.pen()
        a=.574*em;t=D.cap;x=a/2
        stroke(p,(x,0),(x,t-D.h*.5),v)
        stroke(p,(em*.032,t-D.h/2),(a-em*.032,t-D.h/2),D.h)
        for y in (.22*em,.36*em):stroke(p,(.105*em,y-.08*em),(a-.105*em,y+.08*em),ink*.84)
        D.register('₮',raw.glyph(),a)
    for c in '∞≈≥≤−≠√∫∑∆∏◊○●□■△▲▶★♥':
        if ord(c) in D.cm:continue
        raw=TTGlyphPen(None)
        p=TransformPen(raw,(em,0,0,em,.404*em,.335*em));k=ink/em
        def line(a,b):stroke(p,a,b,k)
        if c in '−≠':
            for y in ([0] if c=='−' else [-.096,.096]):line((-.30,y),(.30,y))
            if c=='≠':line((-.136,-.242),(.136,.242))
        elif c in '≤≥':
            side=1 if c=='≤' else -1
            line((-.285,-.239),(.285,-.239))
            for y in [-.106,.286]:line((side*.285,y),(-side*.277,.090))
        elif c=='≈':
            for y in [-.113,.113]:
                p.moveTo((-.30,y-k*.5));p.qCurveTo((-.16,y+.10-k*.5),(0,y-k*.5))
                p.qCurveTo((.16,y-.10-k*.5),(.30,y-k*.5));p.lineTo((.30,y+k*.5))
                p.qCurveTo((.16,y-.10+k*.5),(0,y+k*.5));p.qCurveTo((-.16,y+.10+k*.5),(-.30,y+k*.5));p.closePath()
        elif c=='∞':
            for i in range(64):
                def pt(j):return (.327*cos(pi*j/32),.144*sin(pi*j/16))
                line(pt(i-.12),pt(i+1.12))
        elif c=='√':
            poly(p,[(-.34,-.06),(-.216,.031),(-.086,-.198),(.104,.309),(.36,.309),(.36,.309-k),(.14,.309-k),(-.06,-.309),(-.107,-.309),(-.231,-.063),(-.316,-.107)])
        elif c=='∫':
            p.moveTo((-.21,-.364));p.qCurveTo((-.09,-.42),(-k*.5,0))
            p.qCurveTo((.026,.459),(.217,.40));p.lineTo((.21,.32))
            p.qCurveTo((.09,.40),(k*.5,0));p.qCurveTo((-.024,-.51),(-.221,-.44));p.closePath()
        elif c=='∑':
            pts=[(.29,.33),(-.24,.33),(.05,0),(-.24,-.33),(.29,-.33)]
            for a,b in zip(pts,pts[1:]):line(a,b)
        elif c=='∏':
            line((-.32,.32),(.32,.32))
            for x in [-.19,.19]:line((x,.32),(x,-.33))
        elif c=='★':
            poly(p,[((.325 if j%2==0 else .132)*sin(pi*j/5),(.325 if j%2==0 else .132)*cos(pi*j/5)) for j in range(10)])
        elif c=='♥':
            p.moveTo((0,-.29));p.qCurveTo((-.33,-.01),(-.33,.12))
            p.qCurveTo((-.33,.38),(-.07,.31),(0,.17));p.qCurveTo((.07,.31),(.33,.38),(.33,.12))
            p.qCurveTo((.33,-.01),(0,-.29));p.closePath()
        else:
            if c=='◊':pts=[(0,.35),(.235,0),(0,-.35),(-.235,0)]
            elif c in '□■':pts=[(-.28,-.28),(-.28,.28),(.28,.28),(.28,-.28)]
            elif c in '○●':pts=[(.294*sin(pi*j/24),.294*cos(pi*j/24)) for j in range(48)]
            elif c=='▶':pts=[(-.24,.31),(.31,0),(-.24,-.31)]
            else:pts=[(-.313,-.29),(0,.335),(.313,-.29)]
            poly(p,pts)
            if c in '∆◊○□△':
                from fontTools.pens.reverseContourPen import ReverseContourPen
                ratio=1-k*(5.3 if c in '△∆' else 3.5)
                poly(ReverseContourPen(p),[(u*ratio,y*ratio-((1-ratio)*.085 if c in '△∆' else 0)) for u,y in pts])
        D.register(c,raw.glyph(),.808*em)


BASE='ff fi fl ffi ffl'.split()
EXTRA='st ct ft tt fj fb fh fk Th OO oo ОО оо ӨӨ өө ҮҮ үү ТТ'.split()


def add_lookup(f,tag,entries):
    g=f['GSUB'].table
    sub=buildLigatureSubstSubtable(entries)
    lookup=buildLookup([sub],table='GSUB')
    # Install before inherited shorter substitutions and preserve their indices.
    g.LookupList.Lookup.insert(0,lookup)
    g.LookupList.LookupCount+=1
    for record in g.FeatureList.FeatureRecord:
        data=record.Feature
        data.LookupListIndex=[j+1 for j in data.LookupListIndex]
    seen=set()
    def shift(obj):
        if isinstance(obj,(float,str,int,bytes)) or obj is None or id(obj) in seen:return
        seen.add(id(obj))
        if isinstance(obj,list):
            for item in obj:shift(item)
        elif isinstance(obj,ot.SubstLookupRecord):obj.LookupListIndex+=1
        elif hasattr(obj,'__dict__'):
            for item in vars(obj).values():shift(item)
    shift(g.LookupList)
    records=g.FeatureList.FeatureRecord
    rec=ot.FeatureRecord();rec.FeatureTag=tag;rec.Feature=ot.Feature()
    rec.Feature.FeatureParams=None;rec.Feature.LookupListIndex=[0];rec.Feature.LookupCount=1
    ix=next((i for i,r in enumerate(records) if r.FeatureTag>=tag),len(records))
    records.insert(ix,rec);g.FeatureList.FeatureCount+=1
    for sr in g.ScriptList.ScriptRecord:
        for lang,ls in [('dflt',sr.Script.DefaultLangSys)]+[(r.LangSysTag,r.LangSys) for r in sr.Script.LangSysRecord]:
            if ls is None:continue
            ls.FeatureIndex=[j+(j>=ix) for j in ls.FeatureIndex]
            if ls.ReqFeatureIndex!=65535 and ls.ReqFeatureIndex>=ix:ls.ReqFeatureIndex+=1
            if sr.ScriptTag in ('DFLT','latn','cyrl') and not (tag=='liga' and lang in ('TRK ','AZE ','CRT ','TAT ')):
                ls.FeatureIndex=sorted([*ls.FeatureIndex,ix])
            ls.FeatureCount=len(ls.FeatureIndex)


def ligatures(D):
    f=D.f;gs=f.getGlyphSet();em=D.em
    default={};special={}
    for word in BASE+EXTRA:
        keys=tuple(D.name(c) for c in word)
        code=ord('ﬀ')+BASE.index(word) if word in BASE else (ord('ﬆ') if word=='st' else None)
        if code in D.cm and word in BASE:
            default[keys]=D.cm[code]
            continue
        n='join_'+('_'.join('%04X'%ord(c) for c in word))
        raw,p=D.pen()
        x=0;origins=[]
        for i,c in enumerate(word):
            origins.append(x)
            rec=DecomposingRecordingPen(gs);gs[D.name(c)].draw(rec)
            rec.replay(TransformPen(raw,(1,0,0,1,x,0)))
            x+=D.adv(c)
            if i+1<len(word):
                # Keep the f hook clear of the following ascender.
                if D.d=='folio' and c=='f':x+=round(.049*em)
                elif word in ['OO','oo','ОО','оо','ӨӨ','өө']:x-=round(.022*em)
                else:x-=round(.006*em)
        h=D.xh;bar=min(.09*em,max(.010*em,.77*D.h))
        for origin,split,c in zip(origins,origins[1:],word):
            if c=='f' or word=='tt':
                y=h-bar*.6
                # Crossbar to crossbar. The right edge enters the following stem.
                left=origin+D.adv(c)*.60
                right=split+min(.17*em,(x-split)*.5)
                stroke(p,(left,y),(right,y),bar*.88)
            elif c in 'OoОоӨө':
                y=(D.cap if c.isupper() else h)*.5
                # End inside the two facing stems, even in the lightest cuts.
                xy=D.glyph(c).getCoordinates(D.gly)[0]
                flat=[x-D.k*z+D.tx for x,z in xy]
                inset=D.v*.38
                stroke(p,(origin+max(flat)-inset,y),(split+min(flat)+inset,y),bar*.8)
            elif word in ('ТТ','ҮҮ','үү'):
                top=h if c=='ү' else D.cap
                stroke(p,(split-.083*em,top-bar*.48),(split+.083*em,top-bar*.48),bar*.90)
            elif word=='Th':
                stroke(p,(split-.1*em,D.cap-bar*.5),(split+.156*em,D.cap-bar*.5),bar*.8)
            elif word in ('ct','st'):
                l=origin+D.adv(c)*.57;r=split+.115*em
                y=h*.977;z=h+.272*em;d=bar*.61
                p.moveTo((l,y));p.qCurveTo((l,z-d),(r,z-d),(r,h))
                p.lineTo((r+d,h));p.qCurveTo((r+d,z),(l-d,z),(l-d,y));p.closePath()
        D.set(n,raw.glyph(),x)
        if code is not None:
            for table in f['cmap'].tables:
                if table.isUnicode() and table.format in (4,12):table.cmap[code]=n
        if word in BASE:default[keys]=n
        else:special[keys]=n
        if 'GDEF' in f and f['GDEF'].table.GlyphClassDef:
            f['GDEF'].table.GlyphClassDef.classDefs[n]=2
    add_lookup(f,'liga',default)
    add_lookup(f,'dlig',special)
