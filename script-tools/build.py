"""Build the Rekha and Ritsa Latin and Mongolian Cyrillic proofs."""
from pathlib import Path
import re
import sys
import argparse
from math import pi
from functools import lru_cache

import numpy as np
import shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union as union
from shapely.affinity import affine_transform
from fontTools.agl import UV2AGL
from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parent / 'novelette' / 'sources'
sys.path.insert(1, str(STUDIO))
from ink import paths, draw, transform
from features import symbols, accents, spacing

WEIGHTS = {100:'Thin',200:'ExtraLight',300:'Light',400:'Regular',500:'Medium',
           600:'SemiBold',700:'Bold',800:'ExtraBold',900:'Black'}
STANDARD = 'ffi ffl ffj ff fi fl ft fj tt'.split()
SPECIAL = 'st ct fb fh fk oo ОО sp sk rt ri ll ss th ch ck ti tr ſt Th ST OO ӨӨ ҮҮ ТТ ЛЛ ст от пр тр тт лл оо өө үү уу аа ээ нг'.split()
COMPAT = dict(zip('ff fi fl ffi ffl ſt st'.split(), 'ﬀﬁﬂﬃﬄﬅﬆ'))
MONGOL = 'АБВГДЕЁЖЗИЙКЛМНОӨПРСТУҮФХЦЧШЩЪЫЬЭЮЯ'

def name(c):
    if len(c)>1: return '_'.join(map(name,c))
    return UV2AGL.get(ord(c), 'uni%04X'%ord(c))

def skew(shape,slant):
    return affine_transform(shape, (1,slant,0,1,0,0))

@lru_cache(None)
def trace(source):
    return [np.asarray(points) for points in paths(source)]

class Studio:
    win_ascent=1040
    x_height=470
    cap_height=673

    def __init__(self,family,w):
        self.family,self.w = family,w
        self.ritsa = family=='Ritsa'
        self.book = family=='Rekha'
        self.ink = (w-100)/800
        self.nib = 15 + self.ink*56
        self.width = 0.98+self.ink*.195
        self.letter = {}
        self.features = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'languagesystem cyrl dflt;', 'languagesystem cyrl MNG;']
        self.caret = {}
        self.header = {}
        # Cut the quill across a right rising diagonal in the caps of Ritsa.
        t=np.linspace(0,pi*2,16,endpoint=False)
        x,y=np.cos(t),np.sin(t)
        if self.book:
            self.nib=13+58*self.ink
            self.width=.915+.208*self.ink
            self.quill=np.stack([x*1.078, -x*.275+y*.725],axis=-1)
        elif self.ritsa:
            self.quill = np.stack([x*.87, x*.63 + y*.96],axis=-1)
        else:
            self.quill = np.stack([x*1.03, -x*.42+y*.59],axis=-1)

    def line(self,source,factor=1.,fading=False):
        strokes=[]
        for pts in trace(source):
            a = np.linspace(0,1,len(pts))
            scale = np.full_like(a,self.nib*factor)
            if fading:
                scale*=np.where(a<.4,1., np.maximum(.045,1-(np.maximum(0,a-.4)/.6)**1.55))
            if self.book:
                # The pen opens on the downstroke and lifts off at both ends.
                if np.linalg.norm(pts[-1]-pts[0])>15:
                    scale *= .60+.40*np.minimum(1.,np.minimum(a,1-a)*6)
                scale *= 1+.07*np.sin(a*2*pi)
            elif len(pts)<6: scale*=1.2
            dabs = pts[:,None,:]+scale[:,None,None]*self.quill
            edges = np.concatenate([dabs[:-1],dabs[1:]],axis=1)
            strokes.append(shapely.union_all(shapely.convex_hull(shapely.multipoints(edges))))
        return union(strokes)

    def flag(self,x,y):
        n=self.nib
        return Polygon([(x-128,y-10),(x-53,y+n*1.02),(x+97,y+n*1.4),
                        (x+74,y-n*.55),(x-20,y-n*.95)])

    def stamp(self,x,y):
        r=26+.63*self.nib
        if self.ritsa:
            return Polygon([(x-r*1.3,y-5),(x+18,y+r),(x+r*1.3,y+5),(x-18,y-r)])
        if self.book:
            return self.line(f'M{x-r*.62} {y+r*.60} C{x-r*.40} {y} {x+r*.06} {y-r*.27} {x+r*.73} {y-r*.48}',.56+.22*(1-self.ink))
        return Polygon([(x-r,y+15),(x,y+r*1.11),(x+r,y-10),(x,y-r*1.11)])

    def body(self,path,lower=False,thick=1):
        shapes=[]
        for segment in re.findall(r'[MSVHDUN][^MSVHDUN]*',path):
            kind=segment[0]
            if kind in 'UN':
                size=(.65-.15*self.ink if kind=='U' else .59+.06*self.ink)
                shapes.append(self.line('M'+segment[1:],thick*size))
                continue
            if kind in 'MS':
                shapes.append(self.line('M'+segment[1:],thick,kind=='S'))
                continue
            vals=list(map(int,segment[1:].split()))
            if kind=='D': shapes.append(self.stamp(*vals))
            if kind=='H': shapes.append(self.flag(*vals))
            if kind=='V':
                x=vals[0]
                y=vals[1] if len(vals)>1 else (470 if lower else 640)
                z=vals[2] if len(vals)>2 else 32
                n=self.nib*thick
                if self.ritsa:
                    shapes.append(self.flag(x,y))
                    shapes.append(self.line(f'M{x} {y} C{x-19} {y-132} {x+30} {z+135} {x-17} {z-59}',thick,True))
                else:
                    shapes.append(Polygon([(x-n,y-15),(x+n,y+23),(x+n,z-n*.77),(x-n,z+n*.44)]))
        return union(shapes)

    def center(self,c,ink,pad=None,roof=0,fixed=None):
        a,_,b,_=ink.bounds
        if pad is None: pad=52-self.ink*19
        width=fixed or round(b-a+pad*2)
        shape=transform(ink,dx=round((width-b-a)/2))
        if roof and not self.ritsa:
            self.header[c]=roof
            shape=shape.union(self.bar(roof,-3,width+3))
        self.letter[c]=(shape,width)

    def bar(self,y,x0,x1):
        n=self.nib*.81
        return Polygon([(x0,y-n),(x0,y+n),(x1,y+n),(x1,y-n)])

    def master_path(self):
        return HERE/(self.family.lower()+".txt")

    def skeletons(self):
        data=dict(line.split(maxsplit=1) for line in
                  self.master_path().read_text().splitlines() if line and not line.startswith('#'))
        master=data.copy()
        if self.book:
            for c in 'ЖЗЦЧШЩЪЫЬЭЮ':
                data[c]=master[c.lower()]
            data['Ү']=data['Y']
        for pair in 'AА BВ CС EЕ HН MМ OО PР TТ XХ aа cс eе oо pр xх yу IІ iі JЈ jј SЅ sѕ hһ'.split():
            data[pair[1]]=data[pair[0]]
        data.setdefault("К",data["K"])
        data['Ө']=data['О']+(' M27 320 L435 345' if self.ritsa else ' M27 324 L421 324')
        data['ө']=data['о']+(' M33 207 L290 230' if self.ritsa else ' M28 248 L338 248')
        data['ү']='H22 640 H401 641 M22 638 L211 292 L399 638 S211 292 L199 -222' if self.ritsa else 'M22 638 L211 292 L399 638 M211 292 L211 -222'
        data['б']='S393 677 C311 592 117 715 53 419 L24 202 M24 202 C48 435 380 521 364 220 C352 -20 3 -25 24 202'
        data['ф']='V344 720 -192 M344 375 C-38 604 -72 -64 344 98 C740 -77 717 593 344 375'
        data['ı']=data['i'].split(' D')[0]
        data['ȷ']=data['j'].split(' D')[0]
        data['ſ']='M68 42 L68 537 C68 693 265 764 299 596'
        data['ß']='V32 526 -143 M32 502 C43 800 386 711 336 505 C315 420 238 402 189 373 C517 233 359 -2 158 65'
        data['ð']='M25 584 L297 748 M40 720 C465 555 425 71 207 43 C-74 8 -6 525 285 402'
        data['Þ']='V45 M45 488 C443 626 444 106 45 219'
        data['þ']='V44 699 -188 M44 338 C422 615 477 -19 44 84'
        data['Ł']=data['L']+' M-50 274 L198 422'
        data['ł']=data['l']+' M-50 281 L174 421'
        data['Ð']=data['Đ']=data['D']+' M-62 321 L240 340'
        data['đ']=data['d']+' M196 570 L430 583'
        data['Ø']=data['O']+' M8 0 L438 678'
        data['ø']=data['o']+' M4 0 L349 490'
        data['æ']='M18 343 C179 520 297 400 300 204 C295 10 7 -12 32 151 C52 252 158 270 296 215 C501 214 637 360 534 412 C386 501 180 229 378 72 C452 12 553 59 608 98'
        data['Æ']='M0 34 L339 635 L633 643 M337 638 L337 54 L630 54 M337 319 L561 325 M96 219 L337 224'
        for c in 'вгджзиклмнтцчшщъыьэюяп':
            data[c]=data[c.upper()]
        data['Ħ']=data['H']+' M-52 476 L485 486'
        data['ħ']=data['h']+' M-45 570 L174 586'
        data['ĸ']=data['К']
        data['Ŀ']=data['L']+' D267 334'
        data['ŀ']=data['l']+' D240 334'
        data['ŉ']=data['n']+' M-101 741 L-176 567'
        data['Ŋ']=data['N']+' M383 158 C388 6 403 -166 202 -178'
        data['ŋ']=data['n']+' M339 139 C326 -65 345 -148 181 -174'
        data['Ŧ']=data['T']+' M51 261 L359 277'
        data['ŧ']=data['t']+' M-6 262 L247 271'
        data['Џ']='U38 638 L254 642 M40 638 L40 52 L367 52 L367 524 M202 45 L189 -117' if self.book else data['Ц'].split('L459')[0]+'L367 52 M202 45 L189 -117'
        data['џ']=data['Џ']
        data['Ћ']='V97 M-12 630 L305 640 M97 255 C197 531 433 493 421 255 L421 48'
        data['Ђ']='V97 M-12 630 L305 640 M97 255 C197 531 433 493 421 255 C414 116 343 34 198 59'
        data['ћ']='V77 693 M-2 551 L234 556 M77 174 C183 483 371 421 354 211 L354 44'
        data['ђ']='V77 693 M-2 551 L234 556 M77 174 C183 483 371 421 354 211 C342 -61 376 -172 178 -172'
        if self.book:
            data.update(master)
            data.update({'К':data['K'], 'ĸ':data['к'], 'ү':master['ү']})
        return data

    def alphabet(self):
        data=self.skeletons()
        for c,paths_ in data.items():
            if self.book:
                tall=c in 'ЖЗЦЧШЩЪЫЬЭЮ'
                # Preserve the aperture in the lower loop at poster weights.
                reduction=.155 if c in 'aаeеsвгзэөы' else .065 if c.islower() else 0.
                body=self.body(paths_,c.islower(),(.88 if tall else 1.)-reduction*self.ink**2)
                body=transform(body,self.width*(1.16 if tall else 1.),1.41 if tall else (.735 if c=='џ' else 1.))
                pad=32-10*self.ink+(12 if c in 'ilıI' else 0)
                self.center(c,body,pad)
                continue
            short = c in 'вгджзиклмнтцчшщъыьэюяпүĸџ'
            roof=470 if c.islower() else 638
            if c in '0123456789фбßÞþð': roof=0
            body=self.body(paths_,c.islower() and not short,.90 if short else 1.)
            body=transform(body, self.width*(.88 if short else 1),(.735 if short else 1))
            if self.ritsa:
                body=skew(body,.055)
            pad=(48-self.ink*18)+(15 if c in 'ilıI' else 0)
            self.center(c,body,pad,roof)
        self.finish_alphabet()

    def finish_alphabet(self):
        for c,base in [('Є','Э'),('є','э')]:
            shape,width=self.letter[base]
            self.letter[c]=transform(shape,-1,1,width,0),width
        for c,left,right in [('Љ','Л','Ь'),('Њ','Н','Ь'),('љ','л','ь'),('њ','н','ь')]:
            a,w=self.letter[left]
            b,k=self.letter[right]
            shift=w-round(89+self.ink*77)
            self.letter[c]=a.union(transform(b,dx=shift)),k+shift
        digits='0123456789'
        fig=max(self.letter[c][1] for c in digits)
        for c in digits:
            self.center(c,self.letter[c][0],fixed=fig)
        for c,word in [('œ','oe'),('Œ','OE'),('Ĳ','IJ'),('ĳ','ij'),('ẞ','SS')]:
            self.join(c,word,.84)

    def join(self,c,word,factor=.94):
        offset=0
        pieces=[]
        carets=[]
        for i,ch in enumerate(word):
            shape,width=self.letter[ch]
            if i:
                carets.append(offset)
                if self.ritsa:
                    # A single cross stroke leaves the first member and picks up the next.
                    y=425 if word[i-1] in 'fſt' else 231
                    reach=box(-999,y-4,2999,y+4)
                    start=pieces[-1].intersection(reach)
                    end=shape.intersection(reach)
                    if start.is_empty or end.is_empty:
                        y=218
                        reach=box(-999,y-4,2999,y+4)
                        start=pieces[-1].intersection(reach)
                        end=shape.intersection(reach)
                    a=start.bounds[2]-3
                    b=offset+end.bounds[0]+3
                    pieces.append(self.line(f'M{a} {y} C{a+43} {y+45} {b-62} {y-59} {b} {y}',.69))
                else:
                    # Join the two short head strokes at their own pen heights.
                    # Only sequences in liga / dlig get this bridge.
                    def head(glyph,letter,right):
                        target=640 if letter.isupper() or letter in 'lhbk' else (420 if letter in 'tf' else 453)
                        if letter=='ſ': target=460
                        section=glyph.intersection(box(-999,target-3,3000,target+3))
                        if section.is_empty: raise ValueError((word,letter))
                        return (section.bounds[2]-5 if right else section.bounds[0]+5),target
                    x0,y0=head(pieces[-1],word[i-1],True)
                    x1,y1=head(shape,ch,False)
                    x1+=offset
                    pieces.append(self.line(f'M{x0} {y0} C{x0+35} {y0+15} {x1-24} {y1-10} {x1} {y1}',.59))
            pieces.append(transform(shape,dx=offset))
            offset+=width
            prev_width=width
        if len(c)>1:
            self.caret[c]=[round(x*factor) for x in carets]
        self.letter[c]=(transform(union(pieces),factor,1),round(offset*factor))

    def extras(self):
        for c in STANDARD+SPECIAL:
            self.join(c,c)
        self.feature('liga',[f'sub {" ".join(map(name,c))} by {name(c)};' for c in STANDARD])
        self.feature('dlig',[f'sub {" ".join(map(name,c))} by {name(c)};' for c in SPECIAL])
        self.center('.notdef',box(0,0,410,667).difference(box(31,31,379,636)))
        symbols(self,name,skew)
        accents(self,name)
        spacing(self,name)

    def feature(self,tag,items):
        self.features.extend([f'feature {tag} {{',*items,'} '+tag+';'])

    def build(self):
        self.alphabet()
        self.extras()
        outlines={}
        metrics={}
        charmap={}
        for c,(shape,advance) in self.letter.items():
            glyph='.notdef' if c=='.notdef' else name(c)
            pen=TTGlyphPen(None)
            draw(shape,pen)
            outlines[glyph]=pen.glyph()
            metrics[glyph]=advance
            if len(c)==1: charmap[ord(c)]=glyph
        charmap.update({ord(ch):name(word) for word,ch in COMPAT.items()})
        fb=FontBuilder(1000,isTTF=True)
        fb.setupGlyphOrder(['.notdef']+[g for g in outlines if g!='.notdef'])
        fb.setupCharacterMap(charmap)
        fb.setupGlyf(outlines,calcGlyphBounds=True)
        fb.setupHorizontalMetrics({g:(metrics[g],getattr(outlines[g],'xMin',0)) for g in outlines})
        fb.setupHorizontalHeader(ascent=995,descent=-270,lineGap=0)
        family,style=self.family,WEIGHTS[self.w]
        ps=family.replace(' ','')+'-'+style
        version='0.200' if self.book else '0.100'
        fb.setupNameTable({
            'familyName':family if self.w in (400,700) else family+' '+style,
            'styleName':'Bold' if self.w==700 else 'Regular',
            'typographicFamily':family,'typographicSubfamily':style,
            'uniqueFontIdentifier':'hovr.type;'+version+';'+ps,
            'fullName':family+' '+style,'psName':ps,'version':'Version '+version,
            'copyright':'Copyright 2026 The hovr.type Project Authors',
            'licenseDescription':'Licensed under the SIL Open Font License, Version 1.1.',
            'licenseInfoURL':'https://openfontlicense.org/','manufacturer':'hovr.type','designer':'hovr.type',
        })
        fb.setupOS2(version=4,sTypoAscender=995,sTypoDescender=-270,sTypoLineGap=0,
                    usWinAscent=self.win_ascent,usWinDescent=330,sxHeight=self.x_height,sCapHeight=self.cap_height,
                    usWeightClass=self.w,fsSelection=128+(64 if self.w==400 else 32 if self.w==700 else 0))
        fb.setupPost(underlinePosition=-145,underlineThickness=45,keepGlyphNames=True)
        fb.setupHead(fontRevision=float(version),created=3879792000,modified=3879792000,macStyle=int(self.w==700))
        fb.font.recalcTimestamp=False
        addOpenTypeFeaturesFromString(fb.font,'\n'.join(self.features))
        path=HERE.parent/family.lower().replace(' ','-')/'fonts'/ps
        fb.font.save(path.with_suffix('.ttf'))
        fb.font.flavor='woff2'
        fb.font.save(path.with_suffix('.woff2'))
        print(ps,len(charmap),len(outlines),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--families',nargs='+',default=['Rekha','Ritsa'])
    p.add_argument('--weights',nargs='+',type=int,default=list(WEIGHTS))
    args=p.parse_args()
    for w in args.weights:
        for family in args.families:
            Studio(family,w).build()
