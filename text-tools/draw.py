"""Curve construction for the three hovr.type reading faces. All coordinates
are in font units, y up. Draw upright first, preserving the italic's bearing."""
from math import sin,cos,pi,hypot
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.misc.transform import Transform


def poly(p,pts):
    if sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))>0: pts=pts[::-1]
    p.moveTo(pts[0])
    for xy in pts[1:]:p.lineTo(xy)
    p.closePath()


def stroke(p,a,b,t):
    x,y=a; u,v=b
    d=t/(2*hypot(x-u,y-v)); dx=(y-v)*d; dy=(u-x)*d
    poly(p,[(x+dx,y+dy),(u+dx,v+dy),(u-dx,v-dy),(x-dx,y-dy)])


def box(pts):
    x,y=zip(*pts)
    return min(x),min(y),max(x),max(y)


def contours(g,glyf):
    points,ends,flags=g.getCoordinates(glyf)
    start=0
    for end in ends:
        yield points[start:end+1]
        start=end+1


def bowl(p,d,l,b,r,t,inside=False):
    if inside:p=ReverseContourPen(p)
    w=r-l;h=t-b;x=l+w/2;y=b+h/2
    def at(u,v):return l+w*u,b+h*v
    if d=='relay':
        # The two opposing deep facets echo a sliced piece of steel tube.
        a=.28 if not inside else .27
        v=min(.22,w/h*.29)
        h2=.49 if not inside else .5; v2=min(.34,w/h*.49)
        poly(p,[at(0,v2),at(0,1-v),at(a,1),at(1-h2,1),
                at(1,1-v2),at(1,v),at(1-a,0),at(h2,0)])
    elif d=='datum':
        # Broad flats with a tighter inside turn.
        u=.36 if not inside else .325
        v=min(.41,w/h*(.42 if not inside else .4))
        p.moveTo(at(0,v));p.lineTo(at(0,1-v));p.qCurveTo(at(0,1),at(u,1))
        p.lineTo(at(1-u,1));p.qCurveTo(at(1,1),at(1,1-v));p.lineTo(at(1,v))
        p.qCurveTo(at(1,0),at(1-u,0));p.lineTo(at(u,0));p.qCurveTo(at(0,0),at(0,v));p.closePath()
    else:
        # A vertical almond with an opposing flat on either shoulder.
        p.moveTo(at(.50,1))
        p.qCurveTo(at(.93,.985),at(1,.80),at(1,.46))
        p.qCurveTo(at(1,.09),at(.74,.012),at(.5,0))
        p.qCurveTo(at(.07,.015),at(0,.20),at(0,.54))
        p.qCurveTo(at(0,.91),at(.26,.988),at(.50,1));p.closePath()


class Drawing:
    def __init__(self,f,d,w,italic):
        self.f,self.d,self.w=f,d,w
        self.em=f['head'].unitsPerEm; self.cap=f['OS/2'].sCapHeight
        self.xh=f['OS/2'].sxHeight; self.gly=f['glyf']; self.cm=f.getBestCmap()
        self.k=({'relay':.174,'datum':.178,'folio':.212}[d] if italic else 0)
        self.tx=self.k*self.cap*.46
        self.v,self.h=self.stems('O')
    def name(self,c):
        return self.cm[ord(c)]
    def glyph(self,c):return self.gly[self.name(c)]
    def adv(self,c):return self.f['hmtx'][self.name(c)][0]
    def set(self,n,g,adv=None):
        g.recalcBounds(self.gly)
        if adv is None:adv=self.f['hmtx'][n][0]
        self.gly[n]=g; self.f['hmtx'][n]=round(adv),g.xMin
    def register(self,c,g,adv):
        n='uni%04X'%ord(c)
        if ord(c) in self.cm:n=self.name(c)
        self.set(n,g,adv)
        for t in self.f['cmap'].tables:
            if t.isUnicode() and t.format in (4,12):t.cmap[ord(c)]=n
    def pen(self):
        raw=TTGlyphPen(None)
        return raw,TransformPen(raw,(1,0,self.k,1,-self.tx,0))
    def stems(self,c):
        rings=list(contours(self.glyph(c),self.gly))
        intervals=sorted((box([(x-self.k*y,y) for x,y in pts]) for pts in rings),key=lambda r:r[1])
        l,b,r,t=intervals[0]; il,ib,ir,it=intervals[1]
        return ((r-l)-(ir-il))/2,((t-b)-(it-ib))/2
    def rounds(self):
        for c in 'OoОоӨөQ0':
            src='o' if c in 'oоө' else ('0' if c=='0' else 'O')
            adv=self.adv(c);g=self.glyph(src);g.recalcBounds(self.gly)
            v,h=self.stems(src); b,t=g.yMin,g.yMax
            # Measure the overshoot and outside of the native round. Inside
            # masters can be narrow at 900, so cap the vertical stress here.
            pts=g.getCoordinates(self.gly)[0]
            l,_,r,_=box([(x-self.k*y+self.tx,y) for x,y in pts])
            l+=(adv-self.adv(src))*.5;r+=(adv-self.adv(src))*.5
            w=r-l; v=min(v,.413*w)
            if self.d=='relay':h*=.93;v*=.98
            if self.d=='folio':h=max(h*1.40,.010*self.em)
            raw,p=self.pen()
            bowl(p,self.d,l,b,r,t)
            bowl(p,self.d,l+v,b+h,r-v,t-h,True)
            if c in 'Өө':
                y=(b+t)*.50;bar=h*(.86 if self.d!='folio' else 1.12)
                if self.d=='folio':
                    p.moveTo((l+v*.56,y))
                    p.qCurveTo((l+.47*w,y+bar*2),(r-v*.56,y+bar*.26))
                    p.lineTo((r-v*.56,y-bar*.45))
                    p.qCurveTo((l+.46*w,y+bar*.33),(l+v*.56,y-bar*.70));p.closePath()
                elif self.d=='relay':
                    stroke(p,(l+v*.47,y-w*.052),(r-v*.47,y+w*.052),bar)
                else:stroke(p,(l+v*.46,y),(r-v*.46,y),bar)
            if c=='Q':
                if self.d=='folio':
                    p.moveTo((l+w*.4,b+h*.6))
                    p.qCurveTo((l+w*.68,b-self.em*.18),(r+self.em*.10,b-self.em*.115))
                    p.lineTo((r+self.em*.10,b-self.em*.115-h))
                    p.qCurveTo((l+w*.57,b-self.em*.26),(l+w*.4-v*.6,b+h*.4))
                    p.closePath()
                elif self.d=='relay':
                    stroke(p,(l+.55*w,b+h*.73),(r,b-.15*self.cap),v*.79)
                else:
                    x=l+.64*w;y=.22*t
                    poly(p,[(x-v*.4,y),(x+v*.4,y),(x+v*.4,-.09*t),(r,-.09*t),
                            (r,-.09*t-v*.8),(x-v*.4,-.09*t-v*.8)])
            self.set(self.name(c),raw.glyph())
    def dots(self):
        for c in 'ij.:!?¡¿˙¨\u0307\u0308':
            if ord(c) not in self.cm:continue
            g=self.glyph(c)
            rec=RecordingPen()
            from fontTools.pens.recordingPen import DecomposingRecordingPen
            pen=DecomposingRecordingPen(self.f.getGlyphSet())
            self.f.getGlyphSet()[self.name(c)].draw(pen)
            raw=TTGlyphPen(None)
            for op,args in pen.value:
                getattr(rec,op)(*args)
                if op!='closePath':continue
                pts=[xy for _,points in rec.value for xy in points if xy]
                l,b,r,t=box(pts);w=r-l;h=t-b
                if h>.28*self.em or w>.29*self.em or h>.1*self.em+w*1.45 or (c in 'ij' and b<self.xh*.95):
                    rec.replay(raw)
                else:
                    x=(l+r)/2;y=(b+t)/2
                    p=TransformPen(raw,(1,0,self.k,1,x-self.k*y,y))
                    if self.d=='relay':
                        poly(p,[(-w*.47,-h*.47),(-w*.47,h*.08),(0,h*.5),(w*.47,h*.5),(w*.47,-.08*h),(0,-.47*h)])
                    elif self.d=='datum':
                        poly(p,[(-.52*w,-.35*h),(-.52*w,.35*h),(.52*w,.35*h),(.52*w,-.35*h)])
                    else:
                        p.moveTo((w*.36,h*.65));p.qCurveTo((w*.9,-.15*h),(-.36*w,-h*.65))
                        p.qCurveTo((-.9*w,.15*h),(w*.36,h*.65));p.closePath()
                rec=RecordingPen()
            self.set(self.name(c),raw.glyph())
    def angular(self):
        if self.d=='folio':return
        for c in 'Лл':
            a=self.adv(c);h=self.cap if c.isupper() else self.xh
            raw,p=self.pen()
            v=self.v*(1 if c.isupper() else .94);x=a*.5
            if self.d=='relay':
                pad=.035*self.em
                poly(p,[(pad,0),(a*.31,h),(a-.06*self.em,h),(a-.06*self.em,0),
                        (a-.06*self.em-v,0),(a-.06*self.em-v,h-self.h*.91),
                        (a*.31+v*.79,h-self.h*.91),(pad+v,0)])
            else:
                pad=.023*self.em
                poly(p,[(pad,0),(x-.67*v,h),(x+.67*v,h),(a-pad,0),
                        (a-pad-1.01*v,0),(x,h-.89*v),(pad+1.01*v,0)])
            self.set(self.name(c),raw.glyph())
        for c in 'ҮүY':
            adv=self.adv(c);cap=self.xh if c=='ү' else self.cap
            b=-.206*self.em if c=='ү' else 0
            mid=cap*(.133 if c=='ү' else .39)
            x=adv*.5;v=self.v*(.96 if c=='ү' else 1.0)
            p0=.017*self.em
            raw,p=self.pen()
            k=1.07*v
            if self.d=='relay':
                rise=.132*self.em if c!='ү' else .094*self.em
                poly(p,[(x-v/2,b),(x-v/2,mid),(p0,cap-rise),(p0,cap),
                        (p0+k,cap),(p0+k,cap-rise),(x,mid+.79*v),(adv-k-p0,cap-rise),
                        (adv-k-p0,cap),(adv-p0,cap),(adv-p0,cap-rise),(x+v/2,mid),(x+v/2,b)])
            else:
                poly(p,[(x-v/2,b),(x-v/2,mid),(p0,cap),(p0+k,cap),(x,mid+.91*v),
                        (adv-k-p0,cap),(adv-p0,cap),(x+v/2,mid),(x+v/2,b)])
            self.set(self.name(c),raw.glyph())
        for c in 'EFЕГг':
            a=self.adv(c);t=self.xh if c=='г' else self.cap
            raw,p=self.pen()
            v=self.v*.95;h=.91*self.h;left=(.063 if c=='г' else .078)*self.em
            r=a-.04*self.em;end=h*.53 if self.d=='relay' else 0
            poly(p,[(left,0),(left,t),(r,t),(r-end,t-h),(left+v,t-h),(left+v,0)])
            if c in 'EFЕ':
                y=t*(.60 if self.d=='relay' else .49)
                poly(p,[(left+v*.5,y-h*.46),(left+v*.5,y+h*.46),(r*.82,y+h*.46),(r*.82-end,y-h*.46)])
                if c!='F':poly(p,[(left+v*.5,0),(left+v*.5,h),(r,h),(r-end,0)])
            self.set(self.name(c),raw.glyph())
    def run(self):
        self.rounds();self.dots();self.angular();self.letters();self.shoulders();self.figures()

    def letters(self):
        """Open the same bowls into C, e and G. Keep apertures generous
        enough for the heaviest cut, where exact geometric scaling closes e."""
        import pathops
        if self.d=='folio':
            self.blades()
            return
        faceted=self.d=='relay'
        for c in 'cсCСGeе':
            cap=c.isupper();e=c in 'eе'
            a=self.adv(c);raw,p=self.pen();h=self.cap if cap else self.xh
            b=-.009*self.em;t=h-b
            l=(.058 if cap else .044)*self.em;r=a-(.055 if c=='G' else .033)*self.em
            v=min(self.v*(.96 if cap else .91),.366*(r-l))
            w=r-l
            cut=min(self.h*(.95 if cap else .89),.207*h if e else .27*h)
            cross=.5*h
            ring=pathops.Path();rp=ring.getPen()
            bowl(rp,self.d,l,b,r,t);bowl(rp,self.d,l+v,b+cut,r-v,t-cut,True)
            slit=pathops.Path()
            top=cross-.31*cut if e else (.70*h if not faceted else .645*h)
            bottom=min(.31*h,top-.10*h)
            if e:bottom=top-max(.13*h,.52*cut)
            if c=='G':bottom=.50*h
            if e:bottom=max(bottom,b+cut*1.32)
            # Include only the outer wall of the bowl.
            poly(slit.getPen(),[(l+w*.5,bottom),(r+20,bottom),(r+20,top),(l+w*.5,top)])
            pathops.op(ring,slit,pathops.PathOp.DIFFERENCE,clockwise=True).draw(p)
            if e:
                poly(p,[(l+v*.5,top),(l+v*.5,top+.79*cut),(r-v*.54,top+.79*cut),(r-v*.54,top)])
            if c=='G':
                poly(p,[(l+.51*w,bottom),(r,bottom),(r,bottom-cut),(l+.51*w,bottom-cut)])
            self.set(self.name(c),raw.glyph())
        for c in 'bdpqр':
            a=self.adv(c);raw,p=self.pen();h=self.xh
            left=c in 'bpр';bottom=-.205*self.em if c in 'pqр' else 0
            top=h if c in 'pqр' else self.cap+(.04*self.em if faceted else 0)
            l=(.065 if left else .043)*self.em;r=a-(.043 if left else .065)*self.em
            v=min(self.v*.93,.388*(r-l));cut=self.h*.918
            s=l if left else r-v
            bowl(p,self.d,l,-.009*self.em,r,h+.009*self.em)
            bowl(p,self.d,l+v,cut-.009*self.em,r-v,h+.009*self.em-cut,True)
            poly(p,[(s,bottom),(s,top),(s+v,top),(s+v,bottom)])
            self.set(self.name(c),raw.glyph())
        for c in 'DPRР':
            a=self.adv(c);raw,p=self.pen();h=self.cap
            l=.075*self.em;r=a-.055*self.em
            v=self.v;cut=self.h*.955
            y=0 if c=='D' else (.422 if faceted else .405)*h
            if c=='R':r-=.025*self.em
            # Straight left stem with separately dimensioned counters.
            def right(p,l,b,r,t,inside):
                if inside:p=ReverseContourPen(p)
                w=r-l;hh=t-b
                if faceted:
                    poly(p,[(l,b),(l,t),(r-w*.4,t),(r,t-min(.39*hh,.407*w)),
                            (r,b+min(.3*hh,.26*w)),(r-w*.26,b),(l,b)])
                else:
                    rad=min(hh*.43,w*.44)
                    p.moveTo((l,b));p.lineTo((l,t));p.lineTo((r-rad,t))
                    p.qCurveTo((r,t),(r,t-rad));p.lineTo((r,b+rad));p.qCurveTo((r,b),(r-rad,b));p.closePath()
            right(p,l,y,r,h,False);right(p,l+v,y+cut,r-v,h-cut,True)
            if c!='D':poly(p,[(l,0),(l,y+cut*.5),(l+v,y+cut*.5),(l+v,0)])
            if c=='R':
                x=l+(r-l)*.52
                if faceted:
                    poly(p,[(x-v*.48,y+cut*.5),(x+v*.48,y+cut*.5),(a-.035*self.em,.113*h),
                            (a-.035*self.em,0),(a-.035*self.em-v,0),(a-.035*self.em-v,.09*h)])
                else:poly(p,[(x-v*.51,y+cut*.5),(x+v*.57,y+cut*.5),(a-.026*self.em,0),(a-.026*self.em-1.1*v,0)])
            self.set(self.name(c),raw.glyph())

    def blades(self):
        """Cut a slant on the fine upper flags of lowercase stems."""
        for c in 'bilhmnpr':
            g=self.glyph(c)
            if g.isComposite() or self.k:continue
            t=g.yMax
            if c in 'mnpr':t=self.xh
            if c=='i':t=self.xh
            points=g.coordinates
            left=min([x for x,y in points if t-.025*self.em<=y<=t] or [0])
            for i,(x,y) in enumerate(points):
                if left<=x<left+.20*self.em and t-.102*self.em<y<=t:
                    points[i]=(x,y+round((x-left)*.239*min(1,(y-t+.102*self.em)/(.072*self.em))))
            self.set(self.name(c),g)

    def shoulders(self):
        if self.d!='relay':return
        # One repeated shoulder links the upper cuts in R, n, h and m.
        for c in 'nhmu':
            a=self.adv(c);raw,p=self.pen();t=self.xh;v=self.v*.927
            l=.063*self.em;r=a-l
            n=2 if c=='m' else 1
            pitch=(r-v-l)/n
            if c=='u':p=TransformPen(p,(-1,0,0,-1,a,t))
            poly(p,[(l,0),(l,self.cap+.04*self.em if c=='h' else t),
                    (l+v,self.cap+.04*self.em if c=='h' else t),(l+v,0)])
            for j in range(n):
                left=l+j*pitch;right=left+pitch+v
                cut=self.h*.929
                y=t+.009*self.em
                w=right-left
                # Approaching Black the counter loses its flat before the
                # shoulder closes. Cap the two inner facets independently.
                innerL=min(left+.355*w+.37*v,(left+right)/2-.018*w)
                innerR=max(right-.39*w-.43*v,(left+right)/2+.018*w)
                poly(p,[(left+v*.45,y-.19*w),(left+.355*w,y),
                        (right-.39*w,y),(right,y-.39*w),(right,0),(right-v,0),
                        (right-v,y-.39*w-.47*cut),(innerR,y-cut),
                        (innerL,y-cut),(left+v*.45,y-.19*w-cut)])
            self.set(self.name(c),raw.glyph())

    def figures(self):
        if self.d=='folio':return
        for c in '178':
            raw,p=self.pen()
            a=self.adv(c);t=self.cap;v=self.v*.93;h=self.h*.93
            if c=='1':
                x=a*.533
                if self.d=='relay':
                    poly(p,[(x-v/2,0),(x-v/2,t-v*1.15),(a*.142,t*.71-v*.29),
                            (a*.142,t*.81),(x-v*.43,t),(x+v/2,t),(x+v/2,0)])
                else:
                    poly(p,[(x-v/2,0),(x-v/2,t-v),(a*.147,t-v*1.13-.093*t),
                            (a*.147,t-.093*t),(x-v*.58,t),(x+v/2,t),(x+v/2,0)])
                poly(p,[(a*.15,0),(a*.15,h*.86),(a*.91,h*.86),(a*.91,0)])
            elif c=='7':
                l=.045*self.em;r=a-l
                poly(p,[(l,t),(r,t),(r,t-h),(a*.39+v*.49,0),
                        (a*.39-v*.54,0),(r-1.08*v,t-h),(l,t-h)])
                if self.d=='relay':
                    stroke(p,(a*.27,t*.454),(a*.823,t*.454),h*.59)
            else:
                for j in range(2):
                    l=(.05+.023*j)*self.em;r=a-l
                    base=(-.008*self.em if j==0 else t*.53-h*.47)
                    top=(t*.53+h*.47 if j==0 else t+.008*self.em)
                    cut=min(.92*h,(top-base)*.34);stem=min(v,.357*(r-l))
                    bowl(p,self.d,l,base,r,top)
                    bowl(p,self.d,l+stem,base+cut,r-stem,top-cut,True)
            self.set(self.name(c),raw.glyph())
